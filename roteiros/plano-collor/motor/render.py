"""Motor do vídeo Plano Collor (formato vox-documentario-transicoes).

Cada cena é uma função f(t) -> quadro RGB 1080x1920. Os tempos vêm da narração
(narracao/palavras.json). Acabamento global: grão "on twos", vinheta, push lento.

Uso: python3 motor/render.py [--de 0] [--ate 42.2] [--saida render/previa.mp4]
"""
import argparse, json, math, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

RAIZ = Path(__file__).resolve().parent.parent
CAM = RAIZ / "camadas"; IMG = RAIZ / "imagens"; FON = Path(__file__).resolve().parent / "fontes"
W, H, FPS = 1080, 1920, 30
SERIF = str(FON / "PlayfairDisplay-Italic-Variable.ttf")
COND = str(FON / "Anton-Regular.ttf")
SANS = str(FON / "Inter-Variable.ttf")
VERMELHO = (200, 16, 38)

PAL = json.load(open(RAIZ / "narracao/palavras.json"))
def tw(i):  # início da palavra i
    return PAL[i]["de"]

# ---------------------------------------------------------------- utilidades
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x ** 2.4
def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x ** 3
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)

@lru_cache(maxsize=None)
def carregar(nome, alfa=False):
    p = (CAM / nome) if (CAM / nome).exists() else (IMG / nome)
    im = Image.open(p).convert("RGBA" if alfa else "RGB")
    return np.array(im).astype(np.float32)

def cobrir(img, escala=1.0, cx=0.5, cy=0.5, dx=0.0, dy=0.0, ang=0.0, borda=cv2.BORDER_REFLECT):
    """Coloca img cobrindo o quadro, com zoom/escala, centro (cx,cy) da imagem e deslocamento em px."""
    h, w = img.shape[:2]
    s = max(W / w, H / h) * escala
    M = cv2.getRotationMatrix2D((cx * w, cy * h), ang, s)
    M[0, 2] += W / 2 - cx * w + dx
    M[1, 2] += H / 2 - cy * h + dy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=borda)

def sobrepor(base, rgba, opac=1.0):
    a = rgba[..., 3:4] / 255.0 * opac
    return base * (1 - a) + rgba[..., :3] * a

@lru_cache(maxsize=256)
def fonte(caminho, tam, peso=None):
    f = ImageFont.truetype(caminho, tam)
    if peso is not None:
        try: f.set_variation_by_axes([peso])
        except Exception: pass
    return f

def texto_rgba(txt, caminho, tam, cor=(255, 255, 255), peso=None, sombra=True, espac=0):
    """Texto num RGBA do tamanho do quadro? Não: devolve (img RGBA, largura, altura) recortado."""
    f = fonte(caminho, tam, peso)
    bbox = f.getbbox(txt)
    w = bbox[2] - bbox[0] + 80 + espac * len(txt); h = bbox[3] - bbox[1] + 80
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x, y = 40 - bbox[0], 40 - bbox[1]
    if espac:
        for ch in txt:
            d.text((x, y), ch, font=f, fill=cor + (255,)); x += f.getlength(ch) + espac
    else:
        d.text((x, y), txt, font=f, fill=cor + (255,))
    arr = np.array(im).astype(np.float32)
    if sombra:
        sh = np.array(im.split()[3].filter(ImageFilter.GaussianBlur(14))).astype(np.float32) * 0.55
        base = np.zeros_like(arr); base[..., 3] = sh
        a = arr[..., 3:4] / 255.0
        out = base.copy(); out[..., :3] = arr[..., :3] * a
        out[..., 3] = np.maximum(arr[..., 3], sh)
        out[..., :3] = np.where(out[..., 3:4] > 0, out[..., :3] / np.maximum(out[..., 3:4] / 255.0, 1e-3), 0)
        return out
    return arr

def colar(base, rgba, cx, cy, opac=1.0, escala=1.0, blur=0.0, dy=0.0):
    """Cola um RGBA pequeno centrado em (cx,cy) do quadro."""
    if opac <= 0.001: return base
    img = rgba
    if escala != 1.0:
        img = cv2.resize(img, None, fx=escala, fy=escala, interpolation=cv2.INTER_LINEAR)
    if blur > 0.3:
        k = int(blur * 3) * 2 + 1
        img = cv2.GaussianBlur(img, (k, k), blur)
    h, w = img.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2 + dy)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return base
    sub = img[ya - y0:yb - y0, xa - x0:xb - x0]
    a = sub[..., 3:4] / 255.0 * opac
    base[ya:yb, xa:xb] = base[ya:yb, xa:xb] * (1 - a) + sub[..., :3] * a
    return base

def palavra_entra(base, rgba, cx, cy, t, t0, dur=0.35):
    """Entrada de palavra: sobe 30 px, desfoque some, opacidade sobe (estilo da referência)."""
    p = ease_out(prog(t, t0, t0 + dur))
    if p <= 0: return base
    return colar(base, rgba, cx, cy, opac=p, blur=(1 - p) * 6, dy=(1 - p) * 30)

def circulo_mao(base, cx, cy, rx, ry, t, t0, dur=0.45, cor=VERMELHO, esp=9, semente=1):
    """Círculo desenhado à mão, com tremor redesenhado a 9 fps (boil)."""
    p = ease_out(prog(t, t0, t0 + dur))
    if p <= 0: return base
    passo = int(t * 9)
    rng = np.random.default_rng(semente * 1000 + passo)
    n = 90
    voltas = 1.12
    ang0 = -1.9
    pts = []
    for i in range(int(n * p) + 1):
        a = ang0 + 2 * math.pi * voltas * i / n
        j = 1 + 0.025 * math.sin(i * 0.37 + semente) + rng.normal(0, 0.004)
        r_mul = 1 + 0.06 * (i / n)
        pts.append((cx + rx * r_mul * j * math.cos(a), cy + ry * j * math.sin(a)))
    if len(pts) < 2: return base
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line(pts, fill=cor + (255,), width=esp, joint="curve")
    arr = np.array(im).astype(np.float32)
    return sobrepor(base, arr)

# ---------------------------------------------------------------- acabamento
_rng = np.random.default_rng(7)
GRAOS = [cv2.GaussianBlur(_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (0, 0), 0.9) for _ in range(12)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VINHETA = (1 - 0.42 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2))[..., None].clip(0.45, 1)

def acabamento(fr, n, grao=7.0, vinheta=1.0):
    g = cv2.resize(GRAOS[(n // 2) % 12], (W, H))[..., None] * grao
    v = 1 - (1 - VINHETA) * vinheta
    return np.clip(fr * v + g, 0, 255)

def grade(fr, sat=1.0, quente=0.0, contraste=1.0, brilho=0.0):
    if sat != 1.0:
        cinza = fr.mean(axis=2, keepdims=True)
        fr = cinza + (fr - cinza) * sat
    if quente:
        fr = fr * np.array([1 + quente, 1, 1 - quente], np.float32)
    if contraste != 1.0 or brilho:
        fr = (fr - 128) * contraste + 128 + brilho
    return fr

# ---------------------------------------------------------------- cenas
# Cena 1: agência, sujeito recortado com contorno brilhante e parallax (ref. 0,3 s e 3,0 s)
@lru_cache(maxsize=1)
def brilho_contorno():
    suj = carregar("01-agencia-sujeito.png", True)
    a = suj[..., 3]
    dil = cv2.dilate(a, np.ones((9, 9), np.uint8))
    borda = np.clip(dil - a, 0, 255)
    borda = cv2.GaussianBlur(borda, (0, 0), 6) * 2.2
    out = np.zeros_like(suj); out[..., 0] = 255; out[..., 1] = 236; out[..., 2] = 200
    out[..., 3] = np.clip(borda, 0, 255)
    return out

def cena1(t):
    p = t / 3.2
    fundo = carregar("01-agencia-fundo.png"); suj = carregar("01-agencia-sujeito.png", True)
    fr = cobrir(fundo, 1.10 + 0.03 * p, cy=0.47)
    s = cobrir(suj, 1.10 + 0.075 * p, cy=0.47, dy=10 * p, borda=cv2.BORDER_CONSTANT)
    g = cobrir(brilho_contorno(), 1.10 + 0.075 * p, cy=0.47, dy=10 * p, borda=cv2.BORDER_CONSTANT)
    fr = sobrepor(fr, g, opac=ease_out(prog(t, 0.25, 0.8)) * 0.9)
    fr = sobrepor(fr, s)
    fr = grade(fr, sat=0.85, quente=-0.04)
    fr = palavra_entra(fr, texto_rgba("1990", SERIF, 230, peso=500), W / 2, 470, t, tw(4) - 0.05)
    return fr

# Cena 2: cofre; entra por íris rabiscada a partir do homem (ref. 1,4 s)
def cena2(t, texto=True):
    cofre = carregar("02-cofre.png")
    p = (t - 2.6) / 4.0
    ang = -38 * ease_io(prog(t, 2.9, 5.55))  # a roda gira até travar
    fr = cobrir(cofre, 1.12 + 0.05 * p, cy=0.44)
    # roda central girando (máscara circular suave)
    rot = cobrir(cofre, 1.12 + 0.05 * p, cy=0.44, ang=ang)
    m = np.zeros((H, W), np.float32)
    cv2.circle(m, (W // 2, int(H * 0.47)), int(W * 0.47), 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 18)[..., None]
    fr = fr * (1 - m) + rot * m
    # batida da porta: tranco de 4 quadros e escurece
    tb = tw(16)
    if t >= tb:
        k = prog(t, tb, tb + 0.12)
        sh = (1 - k) * 14 * math.sin(t * 90)
        fr = np.roll(fr, int(sh), axis=0)
        fr = fr * (1 - 0.25 * ease_out(prog(t, tb, tb + 0.3)))
    fr = grade(fr, sat=0.7, quente=-0.06, contraste=1.08)
    linhas = [("não era", [13, 14], 1330), ("mais dele.", [15, 16], 1470)] if texto else []
    for txt, idx, y in linhas:
        fr = palavra_entra(fr, texto_rgba(txt, SERIF, 128, peso=500), W / 2, y, t, tw(idx[0]) - 0.05)
    return fr

def iris(fa, fb, t, t0, dur, cx, cy, semente=3):
    """Íris rabiscada: círculo cresce revelando fb dentro, com traço de marcador na borda."""
    p = ease_in(prog(t, t0, t0 + dur)) if False else ease_io(prog(t, t0, t0 + dur))
    if p <= 0: return fa
    if p >= 1: return fb
    r = 1 + p * 1300
    m = np.zeros((H, W), np.float32)
    cv2.circle(m, (int(cx), int(cy)), int(r), 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 2)[..., None]
    out = fa * (1 - m) + fb * m
    passo = int(t * 9); rng = np.random.default_rng(semente * 100 + passo)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(3):
        pts = []
        for i in range(73):
            a = 2 * math.pi * i / 72
            rr = r * (1 + rng.normal(0, 0.012)) + k * 6
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        d.line(pts, fill=(245, 240, 228, 230), width=7 - k * 2, joint="curve")
    return sobrepor(out, np.array(im).astype(np.float32))

# Cena 3: data digitada com cursor e sublinhado vermelho (ref. 6,5 s)
def cena3(t):
    fr = np.full((H, W, 3), (16, 17, 20), np.float32)
    marcos = [(tw(17), "16 "), (tw(18), "DE "), (tw(19), "MARÇO"), (tw(20), "\nDE "), (tw(21), "1990")]
    fim = PAL[21]["ate"]
    total = "".join(s for _, s in marcos)
    # cada pedaço é digitado durante a própria palavra
    vis = ""
    for i, (t0, s) in enumerate(marcos):
        t1 = marcos[i + 1][0] if i + 1 < len(marcos) else fim
        k = prog(t, t0 - 0.05, t1 - 0.05)
        vis += s[: int(round(len(s) * k))]
    l1, _, l2 = vis.partition("\n")
    f = fonte(COND, 190)
    ys = [800, 1020]
    cur_x, cur_y = None, None
    for txt, y in [(l1, ys[0]), (l2, ys[1])]:
        if not txt: continue
        full = "16 DE MARÇO" if y == ys[0] else "DE 1990"
        x0 = W / 2 - f.getlength(full) / 2
        im = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((x0, 30), txt, font=f, fill=(244, 241, 234, 255))
        fr = sobrepor_faixa(fr, np.array(im).astype(np.float32), y - 150)
        cur_x, cur_y = x0 + f.getlength(txt) + 10, y
    # cursor piscando
    if cur_x is not None and t < fim + 0.6 and int(t * 3.2) % 2 == 0:
        cv2.rectangle(fr, (int(cur_x), int(cur_y - 105)), (int(cur_x + 14), int(cur_y + 95)), (244, 241, 234), -1)
    # sublinhado vermelho desenhado sob o ano
    pu = ease_out(prog(t, fim - 0.1, fim + 0.35))
    if pu > 0:
        x0 = W / 2 - f.getlength("DE 1990") / 2; x1 = x0 + f.getlength("DE 1990")
        xs = x0 + (x1 - x0) * pu
        cv2.line(fr, (int(x0), 1140), (int(xs), 1146), VERMELHO[::1], 16)
    return fr

def sobrepor_faixa(fr, rgba, y0):
    h = rgba.shape[0]; ya, yb = max(0, y0), min(H, y0 + h)
    sub = rgba[ya - y0: yb - y0]
    a = sub[..., 3:4] / 255.0
    fr[ya:yb] = fr[ya:yb] * (1 - a) + sub[..., :3] * a
    return fr

# Cena 4: sala, casal recortado com parallax; tarja vermelha abre de um traço (ref. 9,2 s)
TV = (215, 632, 470, 842)  # retângulo da tela na imagem original 1152x2048

def cena4(t, t_ini=9.5):
    p = (t - t_ini) / 4.0
    fundo = carregar("04-sala-tv-fundo.png"); suj = carregar("04-sala-tv-sujeito.png", True)
    fr = cobrir(fundo, 1.06 + 0.035 * p, cy=0.5, dx=-30 * p)
    # tela da TV pisca (estática viva)
    s = cobrir(suj, 1.06 + 0.08 * p, cy=0.5, dx=-30 * p - 25 * p, borda=cv2.BORDER_CONSTANT)
    fr = sobrepor(fr, s)
    fr = grade(fr, sat=0.9, quente=0.03)
    # tarja: traço vermelho cresce, depois abre na altura, depois o texto
    t0 = tw(32) - 0.02
    a = ease_out(prog(t, t0, t0 + 0.22)); b = ease_out(prog(t, t0 + 0.18, t0 + 0.36))
    if a > 0:
        txt = texto_rgba("PLANO BRASIL NOVO", COND, 92, sombra=False, espac=3)
        tw_, th_ = txt.shape[1] - 40, 136
        cx, cy = W / 2, 430
        larg = tw_ * a; alt = 10 + (th_ - 10) * b
        cv2.rectangle(fr, (int(cx - larg / 2), int(cy - alt / 2)), (int(cx + larg / 2), int(cy + alt / 2)), VERMELHO, -1)
        if b > 0.6:
            fr = colar(fr, txt, cx, cy + 4, opac=prog(b, 0.6, 1.0))
    fr = palavra_entra(fr, texto_rgba("um dia depois da posse", SERIF, 70, peso=450), W / 2, 300, t, tw(22) - 0.05)
    return fr


# ---------------------------------------------------------------- texturas e apoio
import calendar
CREME = (244, 238, 224)
TINTA = (22, 20, 18)

@lru_cache(maxsize=8)
def papel(w, h, cor=(238, 232, 216), semente=0):
    """Papel com fibra e manchas suaves."""
    rng = np.random.default_rng(semente)
    base = np.ones((h, w, 3), np.float32) * np.array(cor, np.float32)
    n1 = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2) * 5
    n2 = cv2.resize(rng.normal(0, 1, (h // 40 + 2, w // 40 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 7
    return np.clip(base + (n1 + n2)[..., None], 0, 255)

def borda_rasgada(h, w, semente=0, amp=14):
    """Máscara alfa de papel rasgado em cima e embaixo."""
    rng = np.random.default_rng(semente)
    m = np.zeros((h, w), np.float32)
    xs = np.arange(0, w + 12, 12)
    topo = amp + np.cumsum(rng.normal(0, 3, len(xs))).clip(-amp, amp)
    base = h - amp - np.cumsum(rng.normal(0, 3, len(xs))).clip(-amp, amp)
    pts = [(int(x), int(y)) for x, y in zip(xs, topo)] + [(int(x), int(y)) for x, y in zip(xs[::-1], base[::-1])]
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255.0)
    return cv2.GaussianBlur(m, (0, 0), 0.8)

def desenhar(im_w, im_h):
    im = Image.new("RGBA", (im_w, im_h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

def colar_rot(base, rgba, cx, cy, ang=0.0, escala=1.0, opac=1.0, sombra=0.0):
    """Cola RGBA com rotação e escala, centrado em (cx,cy). Sombra projetada opcional."""
    h, w = rgba.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, escala)
    M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    lay = cv2.warpAffine(rgba, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    if sombra > 0:
        a = cv2.GaussianBlur(lay[..., 3], (0, 0), 22)
        a = np.roll(np.roll(a, 18, 0), 10, 1) / 255.0 * sombra * opac
        base = base * (1 - a[..., None])
    return sobrepor(base, lay, opac)

def marca_texto(arr, caixa, p, cor, semente=1):
    """Marca-texto varrendo a caixa (x0,y0,x1,y1) da esquerda para a direita, em multiplicação."""
    if p <= 0: return arr
    x0, y0, x1, y1 = caixa
    xe = int(x0 + (x1 - x0) * p)
    rng = np.random.default_rng(semente)
    m = np.zeros(arr.shape[:2], np.float32)
    pts_t = [(x, y0 + int(rng.normal(0, 2.5))) for x in range(x0, xe + 1, 16)] + [(xe, y0)]
    pts_b = [(x, y1 + int(rng.normal(0, 2.5))) for x in range(xe, x0 - 1, -16)] + [(x0, y1)]
    cv2.fillPoly(m, [np.array(pts_t + pts_b, np.int32)], 1.0)
    m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None] * 0.85
    out = arr.copy()
    out[..., :3] = arr[..., :3] * (1 - m) + arr[..., :3] * (np.array(cor, np.float32) / 255.0) * m
    return out

def empurrar(fa, fb, p, eixo="x"):
    """Transição de empurrão com desfoque de movimento (whoosh)."""
    e = ease_io(p)
    d = int((W if eixo == "x" else H) * e)
    if eixo == "x":
        out = np.concatenate([fa[:, d:], fb[:, :d]], axis=1) if d > 0 else fa
    else:
        out = np.concatenate([fa[d:], fb[:d]], axis=0) if d > 0 else fa
    k = int(40 * math.sin(math.pi * p)) * 2 + 1
    if k > 3:
        out = cv2.blur(out, (k, 1) if eixo == "x" else (1, k))
    return out

def tarja(fr, txt, cx, cy, t, t0, tam=92):
    a = ease_out(prog(t, t0, t0 + 0.22)); b = ease_out(prog(t, t0 + 0.18, t0 + 0.36))
    if a <= 0: return fr
    rot = texto_rgba(txt, COND, tam, sombra=False, espac=3)
    tw_, th_ = rot.shape[1] - 40, int(tam * 1.48)
    larg = tw_ * a; alt = 10 + (th_ - 10) * b
    cv2.rectangle(fr, (int(cx - larg / 2), int(cy - alt / 2)), (int(cx + larg / 2), int(cy + alt / 2)), VERMELHO, -1)
    if b > 0.6:
        fr = colar(fr, rot, cx, cy + 4, opac=prog(b, 0.6, 1.0))
    return fr

def existe(nome):
    return (IMG / nome).exists() or (CAM / nome).exists()

# ---------------------------------------------------------------- cena 5: recorte de jornal + marca-texto (ref. 11,8 s)
JW, JH = 900, 1160

@lru_cache(maxsize=1)
def jornal():
    """Devolve (papel RGBA sem texto, camada de texto RGBA, caixas dos destaques)."""
    pap = papel(JW, JH, (236, 230, 214), 5)
    a = borda_rasgada(JH, JW, 11)
    fundo = np.dstack([pap, a])
    im, d = desenhar(JW, JH)
    m = 60
    fk = fonte(SANS, 40, 700)
    d.text((m, 58), "ECONOMIA", font=fk, fill=VERMELHO + (255,))
    d.line([(m, 118), (JW - m, 118)], fill=TINTA + (255,), width=4)
    fh = fonte(COND, 122)
    linhas = ["SALDO ACIMA DE", "NCz$ 50 MIL", "FICA RETIDO", "POR 18 MESES"]
    y = 140; caixas = {}
    for ln in linhas:
        d.text((m, y), ln, font=fh, fill=TINTA + (255,))
        bb = d.textbbox((m, y), ln, font=fh)
        if ln.startswith("NCz$"):
            caixas["50"] = (bb[0] - 12, bb[1] - 8, bb[2] + 12, bb[3] + 10)
        if ln.startswith("POR"):
            x0 = m + fh.getlength("POR ")
            caixas["18"] = (int(x0) - 12, bb[1] - 8, bb[2] + 12, bb[3] + 10)
        y += 150
    fs = fonte(SERIF, 48, 500)
    d.text((m, y + 10), "Medida Provisória 168 bloqueia", font=fs, fill=(60, 56, 50, 255))
    d.text((m, y + 72), "poupança e conta corrente", font=fs, fill=(60, 56, 50, 255))
    yb = y + 170
    d.line([(m, yb - 18), (JW - m, yb - 18)], fill=(120, 112, 100, 255), width=2)
    rng = np.random.default_rng(4)
    col = (JW - 2 * m - 40) // 2
    for c in range(2):
        x = m + c * (col + 40)
        for k in range(9):
            lw = col if k % 4 != 3 else int(col * rng.uniform(0.4, 0.8))
            d.rectangle([x, yb + k * 30, x + lw, yb + k * 30 + 12], fill=(150, 142, 130, 200))
    fo = fonte(SANS, 40, 500)
    d.text((m, JH - 104), "Fonte: Lei 8.024/1990", font=fo, fill=(90, 84, 76, 255))
    return fundo, np.array(im).astype(np.float32), caixas

def cena5(t):
    # fundo: a sala congelada perde a cor e escurece
    fr = cena4(13.4)
    fr = grade(fr, sat=0.0, contraste=1.1)
    fr = cv2.GaussianBlur(fr, (0, 0), 6) * 0.38
    fundo, texto, cx = jornal()
    j = fundo.copy()
    j = marca_texto(j, cx["50"], ease_out(prog(t, tw(37) - 0.05, tw(38) + 0.1)), (255, 222, 40), 2)
    j = marca_texto(j, cx["18"], ease_out(prog(t, tw(50) - 0.05, PAL[51]["ate"])), (120, 220, 120), 3)
    a = j[..., 3:4] / 255.0
    j[..., :3] = j[..., :3] * (1 - texto[..., 3:4] / 255.0) + texto[..., :3] * (texto[..., 3:4] / 255.0)
    j[..., 3] = j[..., 3]
    # chega caindo e girando, depois push lento
    e = ease_out(prog(t, 13.42, 13.82))
    ang = -2.0 + (1 - e) * 9
    cy = 905 + (1 - e) * -1300
    esc = 1.0 + 0.05 * prog(t, 13.8, 19.6)
    cy -= 60 * ease_io(prog(t, 16.5, 18.6))  # desce o olhar para o "18 meses"
    return colar_rot(fr, j, W / 2, cy, ang, esc, sombra=0.75)

# ---------------------------------------------------------------- cena 6: grade azul, uma palavra por vez (ref. 14,7 s)
@lru_cache(maxsize=1)
def grade_azul():
    gh = H + 400
    g = np.ones((gh, W, 3), np.float32) * np.array([18, 52, 104], np.float32)
    g += cv2.GaussianBlur(np.random.default_rng(2).normal(0, 1, (gh, W)).astype(np.float32), (0, 0), 1.0)[..., None] * 4
    for x in range(0, W, 45):
        g[:, x:x + 1] = g[:, x:x + 1] * 0.82 + 255 * 0.18 * (0.35 if x % 225 else 1)
    for y in range(0, gh, 45):
        g[y:y + 1] = g[y:y + 1] * 0.82 + 255 * 0.18 * (0.35 if y % 225 else 1)
    return g

PALAVRAS6 = [("BLOQUEADO", 52, 800), ("CONGELADO", 53, 990), ("CONFISCADO", 54, 1180)]

def cena6(t):
    g = grade_azul()
    off = int(260 - 120 * prog(t, 19.6, 23.6))
    fr = g[off:off + H].copy()
    # marcas técnicas: cruzes e cotas
    for i, (pal, iw, y) in enumerate(PALAVRAS6):
        t0 = tw(iw) - 0.04
        p = prog(t, t0, t0 + 0.18)
        if p <= 0: continue
        ultimo = (i == len(PALAVRAS6) - 1)
        if ultimo:
            fr = tarja(fr, pal, W / 2, y, t, t0, tam=150)
            continue
        nxt = tw(PALAVRAS6[i + 1][1]) - 0.04 if i + 1 < len(PALAVRAS6) else 99
        opac = 1.0 - 0.6 * ease_out(prog(t, nxt, nxt + 0.25))
        rot = texto_rgba(pal, COND, 150, espac=4)
        fr = colar(fr, rot, W / 2, y, opac=opac * ease_out(p), escala=1.25 - 0.25 * ease_out(p))
        # cota técnica sob a palavra
        larg = (rot.shape[1] - 80) * ease_out(prog(t, t0 + 0.1, t0 + 0.4))
        if larg > 2:
            cl = (int(255 * opac), int(255 * opac), int(255 * opac))
            xa, xb, yy_ = int(W / 2 - larg / 2), int(W / 2 + larg / 2), y + 100
            cv2.line(fr, (xa, yy_), (xb, yy_), (200, 220, 255), 3)
            cv2.line(fr, (xa, yy_ - 14), (xa, yy_ + 14), (200, 220, 255), 3)
            cv2.line(fr, (xb, yy_ - 14), (xb, yy_ + 14), (200, 220, 255), 3)
    return fr

# ---------------------------------------------------------------- cena 7: etiquetas remarcadas + círculo no número (ref. 18,5 s)
PRECOS = [("NCz$ 12,40", 23.50, -3), ("NCz$ 19,90", 23.78, 4), ("NCz$ 31,50", 24.06, -5), ("NCz$ 57,80", 24.34, 2)]

@lru_cache(maxsize=8)
def etiqueta(txt):
    w, h = 560, 190
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, w - 6, h - 6], 26, fill=(252, 250, 244, 255), outline=(205, 196, 180, 255), width=3)
    f = fonte(COND, 116)
    tl = f.getlength(txt)
    d.text(((w - tl) / 2, 18), txt, font=f, fill=(92, 38, 130, 255))
    return np.array(im).astype(np.float32)

@lru_cache(maxsize=1)
def mercado_base():  # prateleira de mercado desfocada e escura, atrás das etiquetas
    img = cv2.GaussianBlur(carregar("07-mercado.png"), (0, 0), 2.6)
    return grade(img, sat=0.8, contraste=1.05)

def cena7(t):
    foto = existe("07-mercado.png")
    if foto:
        fr = cobrir(mercado_base(), 1.06 + 0.05 * prog(t, 23.4, 26.8)) * 0.42 * VINHETA
        tinta, cinza = CREME, (205, 198, 186)
    else:
        fr = papel(W, H, (232, 224, 206), 9).copy()
        tinta, cinza = TINTA, (80, 74, 66)
    for i, (txt, t0, ang) in enumerate(PRECOS):
        p = prog(t, t0, t0 + 0.13)
        if p <= 0: continue
        e = ease_out(p)
        fr = colar_rot(fr, etiqueta(txt), W / 2 - 20 + i * 14, 430 + i * 74, ang, 1.35 - 0.35 * e, opac=e, sombra=0.45)
    fr = palavra_entra(fr, texto_rgba("inflação em março de 1990", SERIF, 62, tinta, peso=500, sombra=foto), W / 2, 850, t, tw(55) - 0.05)
    num = texto_rgba("82,39%", COND, 250, tinta, sombra=foto)
    fr = palavra_entra(fr, num, W / 2, 1120, t, tw(60) - 0.08, dur=0.3)
    fr = circulo_mao(fr, W / 2, 1128, 440, 185, t, tw(60) + 0.12, dur=0.5, esp=11, semente=4)
    fr = palavra_entra(fr, texto_rgba("IPCA de março/1990 · Fonte: IBGE", SANS, 40, cinza, peso=500, sombra=foto), W / 2, 1400, t, tw(62))
    return grade(fr, contraste=1.04)

# ---------------------------------------------------------------- cena 8: mural de 4 fotos P&B chegando dos cantos (ref. 23,7 s)
def fotos8():
    nomes = ["08a-fila.png", "08b-caderneta.png", "08c-maos.png", "08d-porta.png"]
    reserva = ["01-agencia.png", "02-cofre.png", "04-sala-tv.png", "01-agencia.png"]
    return [n if existe(n) else r for n, r in zip(nomes, reserva)]

@lru_cache(maxsize=8)
def foto_pb(nome, w, h):
    img = carregar(nome)
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    r = cv2.resize(img, (int(iw * s) + 1, int(ih * s) + 1), interpolation=cv2.INTER_AREA)
    y0 = (r.shape[0] - h) // 2; x0 = (r.shape[1] - w) // 2
    r = r[y0:y0 + h, x0:x0 + w]
    r = grade(r, sat=0.0, contraste=1.18, brilho=-6)
    m = 14  # moldura branca de foto
    out = np.ones((h + 2 * m, w + 2 * m, 4), np.float32) * 255
    out[..., :3] = np.array([240, 236, 228], np.float32)
    out[m:m + h, m:m + w, :3] = r
    return out

def cena8(t):
    fr = papel(W, H, (40, 38, 36), 13).copy()
    fw, fh = 470, 700
    alvos = [(282, 590, -2.5), (798, 600, 2.0), (290, 1320, 1.8), (790, 1310, -1.5)]
    origens = [(-500, -400), (W + 500, -400), (-500, H + 400), (W + 500, H + 400)]
    for i, (nome, (ax, ay, ang), (ox, oy)) in enumerate(zip(fotos8(), alvos, origens)):
        t0 = 26.86 + i * 0.16
        e = ease_out(prog(t, t0, t0 + 0.42))
        if e <= 0: continue
        cx = ox + (ax - ox) * e; cy = oy + (ay - oy) * e
        fr = colar_rot(fr, foto_pb(nome, fw, fh), cx, cy, ang + (1 - e) * 14, 1.0 + 0.04 * prog(t, 27.4, 29.3), sombra=0.7)
    fx = ease_out(prog(t, tw(69) - 0.12, tw(69) + 0.18))  # faixa escura atrás do texto, abre do centro
    if fx > 0:
        x0, x1 = int(W / 2 - 520 * fx), int(W / 2 + 520 * fx)
        fr[885:1040, x0:x1] *= 0.22
    fr = palavra_entra(fr, texto_rgba("a vida inteira", SERIF, 110, peso=550), W / 2, 960, t, tw(69) - 0.05)
    return fr

# ---------------------------------------------------------------- cena 9: chave na mão vira mão vazia (match-cut)
def cena9(t):
    a, b = "09a-mao-chave.png", "09b-mao-vazia.png"
    p = (t - 29.2) / 3.0
    if existe(a) and existe(b):
        ia = cobrir(carregar(a), 1.06 + 0.04 * p)
        ib = cobrir(carregar(b), 1.06 + 0.04 * p)
        k = ease_io(prog(t, tw(75) - 0.1, tw(75) + 0.25))
        fr = ia * (1 - k) + ib * k
        fr = grade(fr, quente=0.05)
    else:  # provisório até as imagens chegarem: gradiente de pôr do sol
        yv = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        fr = (np.array([250, 170, 90], np.float32) * (1 - yv) + np.array([70, 30, 40], np.float32) * yv) * np.ones((1, W, 1), np.float32)
    fr = palavra_entra(fr, texto_rgba("uma casa", SERIF, 100, peso=500), W / 2, 420, t, tw(73) - 0.05)
    fr = palavra_entra(fr, texto_rgba("SEM NADA NA MÃO", COND, 130, espac=3), W / 2, 1380, t, tw(76) - 0.05)
    # silêncio antes da virada: a imagem afunda no escuro
    fr = fr * (1 - 0.88 * ease_in(prog(t, 31.66, 32.32)))
    return fr

# ---------------------------------------------------------------- cena 10: texto empilhado no vermelho escuro (ref. 27,5 s)
L10 = [("A promessa", 80), ("era acabar", 82), ("com a inflação.", 84)]

@lru_cache(maxsize=1)
def pulpito_base():  # púlpito com microfones em duotom vermelho escuro
    img = carregar("10-pulpito.png")
    g = (img.mean(axis=2, keepdims=True) / 255.0) ** 1.1
    return np.array([34, 3, 9], np.float32) * (1 - g) + np.array([196, 70, 66], np.float32) * g

def cena10(t):
    if existe("10-pulpito.png"):
        fr = cobrir(pulpito_base(), 1.04 + 0.05 * prog(t, 32.34, 34.7), cy=0.55) * 0.82
    else:
        fr = papel(W, H, (88, 12, 20), 17).copy()
    fr = fr * VINHETA
    tb = tw(80)
    # entradas com batida: leve zoom e clarão
    vis = [(txt, tw(i) - 0.06) for txt, i in L10 if t >= tw(i) - 0.06]
    k = 0.0
    for _, t0 in vis[1:]:
        k += ease_out(prog(t, t0, t0 + 0.3))
    k += 1 if vis else 0
    passo = 150
    for j, (txt, t0) in enumerate(vis):
        y = 960 + (j - (k - 1) / 2) * passo
        fr = palavra_entra(fr, texto_rgba(txt, SERIF, 128, CREME, peso=600), W / 2, y, t, t0, dur=0.3)
    # sublinhado à mão sob "inflação"
    pu = ease_out(prog(t, tw(86) + 0.15, tw(86) + 0.5))
    if pu > 0:
        f = fonte(SERIF, 128, 600)
        x0 = W / 2 - f.getlength("com a inflação.") / 2 + f.getlength("com a ")
        x1 = x0 + f.getlength("inflação") 
        y = 960 + 150 + 78
        pts = [(x0 + (x1 - x0) * u, y + 6 * math.sin(u * 7)) for u in np.linspace(0, pu, 30)]
        im, d = desenhar(W, H); d.line(pts, fill=CREME + (255,), width=9, joint="curve")
        fr = sobrepor(fr, np.array(im).astype(np.float32))
    z = ease_out(prog(t, tb, tb + 0.35))
    if z < 1:
        fr = cobrir(fr, 1.06 - 0.06 * z) + (1 - z) * 40
    return fr

# ---------------------------------------------------------------- cena 11: calendário até janeiro de 1991 + data digitada + tarja
MESES = ["JANEIRO", "FEVEREIRO", "MARÇO", "ABRIL", "MAIO", "JUNHO", "JULHO", "AGOSTO", "SETEMBRO", "OUTUBRO", "NOVEMBRO", "DEZEMBRO"]
CW, CH = 760, 880

@lru_cache(maxsize=16)
def folha(ano, mes):
    pap = papel(CW, CH, (242, 238, 228), mes)
    im, d = desenhar(CW, CH)
    d.rectangle([0, 0, CW, 190], fill=VERMELHO + (255,))
    fm = fonte(COND, 100)
    d.text(((CW - fm.getlength(MESES[mes - 1])) / 2, 6), MESES[mes - 1], font=fm, fill=(255, 255, 255, 255))
    fa = fonte(SANS, 44, 600)
    d.text(((CW - fa.getlength(str(ano))) / 2, 132), str(ano), font=fa, fill=(255, 235, 230, 255))
    fd = fonte(SANS, 40, 700); fn = fonte(SANS, 48, 500)
    cw = (CW - 60) / 7
    for i, s in enumerate("DSTQQSS"):
        d.text((30 + cw * i + (cw - fd.getlength(s)) / 2, 214), s, font=fd, fill=(150, 30, 40, 255))
    sem = calendar.Calendar(firstweekday=6).monthdayscalendar(ano, mes)
    pos = {}
    for r, semana in enumerate(sem):
        for c, dia in enumerate(semana):
            if not dia: continue
            x = 30 + cw * c + (cw - fn.getlength(str(dia))) / 2; y = 290 + r * 92
            d.text((x, y), str(dia), font=fn, fill=(40, 36, 32, 255))
            pos[dia] = (30 + cw * c + cw / 2, y + 30)
    fo = fonte(SANS, 40, 500)
    if (ano, mes) == (1991, 1):
        d.text((30, CH - 66), "Fonte: MP 294/1991", font=fo, fill=(110, 100, 90, 255))
    arr = np.dstack([pap, np.full((CH, CW), 255, np.float32)])
    txt = np.array(im).astype(np.float32); a = txt[..., 3:4] / 255.0
    arr[..., :3] = arr[..., :3] * (1 - a) + txt[..., :3] * a
    # furos da espiral
    for x in range(60, CW, 70):
        cv2.circle(arr, (x, 14), 7, (30, 30, 30, 255), -1)
    return arr, pos

SEQ11 = [(1990, m) for m in range(3, 13)] + [(1991, 1)]
CAL_C = (540, 690)

def cena11(t):
    fr = papel(W, H, (44, 70, 56), 21).copy() * VINHETA
    t0, t1 = 34.78, 35.56
    n = len(SEQ11)
    u = prog(t, t0, t1) * (n - 1)
    i = min(int(u), n - 1); f = u - i if i < n - 1 else 0
    cx, cy = CAL_C
    esc = 1.0 + 0.04 * prog(t, 35.6, 38.4)
    # página de baixo (próxima) e página de cima saindo para cima
    if i < n - 1:
        fr = colar_rot(fr, folha(*SEQ11[i + 1])[0], cx, cy, 0, esc, sombra=0.6)
        fr = colar_rot(fr, folha(*SEQ11[i])[0], cx, cy - f * 900, -f * 18, esc, opac=1 - f * 0.6)
    else:
        arr, pos = folha(*SEQ11[-1])
        fr = colar_rot(fr, arr, cx, cy, 0, esc, sombra=0.6)
        px, py = pos[31]
        fr = circulo_mao(fr, cx + (px - CW / 2) * esc, cy + (py - CH / 2) * esc, 58, 52, t, tw(90) - 0.05, dur=0.4, esp=8, semente=6)
    # data digitada letra a letra
    alvo = "31 · 01 · 1991"
    ta, tb = tw(90), tw(91) + 0.3
    nch = int(round(len(alvo) * prog(t, ta, tb)))
    if nch > 0:
        f = fonte(COND, 120)
        x0 = W / 2 - f.getlength(alvo) / 2
        im, d = desenhar(W, 220)
        d.text((x0, 30), alvo[:nch], font=f, fill=CREME + (255,))
        fr = sobrepor_faixa(fr, np.array(im).astype(np.float32), 1150)
        if t < 37.0 and int(t * 3.2) % 2 == 0:
            xc = x0 + f.getlength(alvo[:nch]) + 10
            cv2.rectangle(fr, (int(xc), 1200), (int(xc + 12), 1330), CREME, -1)
    fr = tarja(fr, "PLANO COLLOR II", W / 2, 1440, t, tw(94) - 0.02, tam=84)
    return fr

# ---------------------------------------------------------------- cena 12: buraco de fechadura volta para a sala, TV desligada (ref. 35,4 s)
@lru_cache(maxsize=1)
def sala_tv_desligada():
    f = carregar("04-sala-tv-fundo.png").copy()
    x0, y0, x1, y1 = TV
    w, h = x1 - x0, y1 - y0
    tela = np.zeros((h, w, 3), np.float32)
    yv, xv = np.mgrid[0:h, 0:w].astype(np.float32)
    tela[:] = 18 + 22 * np.exp(-(((xv - w * 0.3) / (w * 0.35)) ** 2 + ((yv - h * 0.25) / (h * 0.3)) ** 2))[..., None]
    m = np.zeros((h, w), np.float32); cv2.rectangle(m, (6, 6), (w - 6, h - 6), 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - m) + tela * m
    return f

def fechadura(r, cx, cy):
    m = np.zeros((H, W), np.float32)
    cv2.circle(m, (int(cx), int(cy - r * 0.45)), int(r), 1.0, -1)
    pts = np.array([(cx - r * 0.42, cy), (cx + r * 0.42, cy), (cx + r * 0.85, cy + r * 1.9), (cx - r * 0.85, cy + r * 1.9)], np.int32)
    cv2.fillPoly(m, [pts], 1.0)
    return cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]

def cena12_sala(t):
    p = (t - 38.4) / 4.2
    fr = cobrir(sala_tv_desligada(), 1.10 - 0.04 * p, cy=0.5)
    s = cobrir(carregar("04-sala-tv-sujeito.png", True), 1.10 - 0.05 * p, cy=0.5, borda=cv2.BORDER_CONSTANT)
    fr = sobrepor(fr, s)
    fr = grade(fr, sat=0.75, quente=0.05, brilho=-10)
    fr = palavra_entra(fr, texto_rgba("E na sua família,", SERIF, 76, peso=500), W / 2, 300, t, tw(97) - 0.05)
    fr = palavra_entra(fr, texto_rgba("quem perdeu dinheiro", SERIF, 98, peso=600), W / 2, 430, t, tw(101) - 0.05)
    fr = palavra_entra(fr, texto_rgba("no Plano Collor?", SERIF, 98, peso=600), W / 2, 560, t, tw(104) - 0.05)
    pu = ease_out(prog(t, tw(106), tw(106) + 0.4))
    if pu > 0:
        f = fonte(SERIF, 98, 600)
        x0 = W / 2 - f.getlength("no Plano Collor?") / 2 + f.getlength("no ")
        x1 = x0 + f.getlength("Plano Collor")
        cv2.line(fr, (int(x0), 632), (int(x0 + (x1 - x0) * pu), 638), VERMELHO, 12)
    fr = palavra_entra(fr, texto_rgba("Fontes: Lei 8.024/1990 · IBGE · MP 294/1991", SANS, 40, (236, 230, 218), peso=500), W / 2, 1470, t, 39.0)
    return fr

def cena12(t, anterior=None):
    sala = cena12_sala(t)
    k = ease_io(prog(t, 38.4, 39.5))
    if k >= 1: return sala
    r = 60 + k * 1500
    m = fechadura(r, W / 2, 820)
    fora = anterior if anterior is not None else np.zeros_like(sala)
    fora = fora * (1 - 0.7 * ease_out(prog(t, 38.4, 38.6)))
    return fora * (1 - m) + sala * m

# ---------------------------------------------------------------- linha do tempo (v1, em tempo antigo)
def quadro_v1(t):
    if t < 2.6:
        fr = cena1(t)
    elif t < 3.15:
        fr = iris(cena1(t), cena2(t), t, 2.6, 0.55, W / 2, 900)
    elif t < 6.5:
        fr = cena2(t)
    elif t < 9.5:
        fr = cena3(t)
        tt = prog(t, 9.25, 9.5)  # empurrão para dentro
        if tt > 0:
            fr = cobrir(fr, 1 + 0.9 * ease_in(tt))
            fr = cv2.GaussianBlur(fr, (0, 0), 1 + 10 * tt)
    elif t < 13.4:
        fr = cena4(t)
        tt = prog(t, 9.5, 9.8)
        if tt < 1:
            fr = cobrir(fr, 1 + 0.12 * (1 - ease_out(tt)))
        dz = prog(t, 13.1, 13.4)  # a foto da TV perde a cor
        if dz > 0:
            fr = grade(fr, sat=1 - dz, contraste=1 + 0.1 * dz)
    elif t < 19.6:
        fr = cena5(t)
    elif t < 19.85:
        fr = empurrar(cena5(t), cena6(t), prog(t, 19.6, 19.85), "y")
    elif t < 23.4:
        fr = cena6(t)
    elif t < 23.65:
        fr = empurrar(cena6(t), cena7(t), prog(t, 23.4, 23.65), "x")
    elif t < 26.8:
        fr = cena7(t)
    elif t < 29.2:
        fr = cena8(t)
        if t < 26.86:
            fr = cena7(t)
    elif t < 32.34:
        fr = cena9(t)
        tt = prog(t, 29.2, 29.45)
        if tt < 1:
            fr = fr * ease_out(tt) + cena8(t) * (1 - ease_out(tt))
    elif t < 34.7:
        fr = cena10(t)
    elif t < 38.4:
        fr = cena11(t)
        tt = prog(t, 34.55, 34.95)  # passa pelo preto
        if tt < 1:
            fr = (cena10(t) if t < 34.75 else fr) * abs(1 - 2 * ease_io(tt))
    else:
        fr = cena12(t, cena11(t))
    return fr

exec(open(Path(__file__).with_name("ato3.py"), encoding="utf-8").read())  # loop do gancho, ato 3 e linha do tempo nova (quadro)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--de", type=float, default=0.0)
    ap.add_argument("--ate", type=float, default=FIM)
    ap.add_argument("--saida", default=str(RAIZ / "render/previa.mp4"))
    ap.add_argument("--audio", default=str(RAIZ / "render/audio-final.wav"))
    ap.add_argument("--quadro", type=float, nargs="*", help="salva quadros PNG nestes segundos")
    a = ap.parse_args()
    (RAIZ / "render").mkdir(exist_ok=True)
    if a.quadro:
        for q in a.quadro:
            Image.frombytes("RGB", (W, H), quadro(int(round(q * FPS)))).save(RAIZ / f"render/q_{q:05.2f}.png")
        return
    n0, n1 = int(a.de * FPS), int(a.ate * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-ss", str(a.de), "-t", str(a.ate - a.de), "-i", a.audio,
                           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", a.saida], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for i, b in enumerate(pool.imap(quadro, range(n0, n1), chunksize=4)):
            ff.stdin.write(b)
            if i % 150 == 0: print(f"{(n0 + i) / FPS:5.1f}s", flush=True)
    ff.stdin.close(); ff.wait()
    print("ok", a.saida)

if __name__ == "__main__":
    main()
