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
def cena2(t):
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
    linhas = [("não era", [13, 14], 1330), ("mais dele.", [15, 16], 1470)]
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

# ---------------------------------------------------------------- linha do tempo
def quadro(n):
    t = n / FPS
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
    else:
        fr = np.zeros((H, W, 3), np.float32)
    fr = acabamento(fr, n)
    return np.clip(fr, 0, 255).astype(np.uint8).tobytes()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--de", type=float, default=0.0)
    ap.add_argument("--ate", type=float, default=13.4)
    ap.add_argument("--saida", default=str(RAIZ / "render/previa.mp4"))
    ap.add_argument("--quadro", type=float, help="salva só um quadro PNG neste segundo")
    a = ap.parse_args()
    (RAIZ / "render").mkdir(exist_ok=True)
    if a.quadro is not None:
        n = int(a.quadro * FPS)
        Image.frombytes("RGB", (W, H), quadro(n)).save(RAIZ / f"render/q_{a.quadro:05.2f}.png")
        return
    n0, n1 = int(a.de * FPS), int(a.ate * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-ss", str(a.de), "-t", str(a.ate - a.de), "-i", str(RAIZ / "narracao/narracao-14lufs.wav"),
                           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", a.saida], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for i, b in enumerate(pool.imap(quadro, range(n0, n1), chunksize=4)):
            ff.stdin.write(b)
            if i % 60 == 0: print(f"{(n0 + i) / FPS:5.1f}s", flush=True)
    ff.stdin.close(); ff.wait()
    print("ok", a.saida)

if __name__ == "__main__":
    main()
