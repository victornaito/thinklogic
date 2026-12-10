"""Peças do Modo C (vídeo narrado sem rosto, estilo Vox documentário), em Python puro.

Extraído do motor do vídeo Plano Collor (roteiros/plano-collor/motor no repositório thinklogic).
Cada cena do vídeo é uma função f(t) -> quadro float32 RGB HxWx3; estas são as peças reutilizáveis.

Uso típico num motor de vídeo:
    import sys; sys.path.insert(0, "<skill>/scripts/modo-c")
    from pecas_vox import *
    configurar(imagens="<pasta>/imagens", camadas="<pasta>/camadas")
    def quadro(n): t = n / FPS; fr = ...; return finalizar(fr, n)
    renderizar(quadro, dur=76.0, audio="render/audio-final.wav", saida="render/final.mp4")

Peças (código da galeria entre parênteses):
    cobrir/parallax (#parallax-25d), palavra_entra (entrada de palavra), texto_rgba, colar, colar_rot,
    circulo_mao (#rabisco-vivo), iris (#iris), fechadura (#iris buraco de fechadura), marca_texto (#marca-texto),
    tarja (#tarja-rotulo), empurrar (whoosh), papel/borda_rasgada (recorte de jornal), sobrepor_faixa (#texto-digitado),
    acabamento (grão on twos + vinheta), grade (cor).
"""
import json, math, subprocess
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FON = Path(__file__).resolve().parent / "fontes"
W, H, FPS = 1080, 1920, 30
SERIF = str(FON / "PlayfairDisplay-Italic-Variable.ttf")   # serifada itálica (frases)
COND = str(FON / "Anton-Regular.ttf")                       # condensada (datas, tarjas, números)
SANS = str(FON / "Inter-Variable.ttf")                      # fontes e rótulos pequenos (>= 40 px)
VERMELHO = (200, 16, 38)
CREME = (244, 238, 224)
TINTA = (22, 20, 18)

_PASTAS = {"imagens": Path("imagens"), "camadas": Path("camadas")}

def configurar(imagens=None, camadas=None):
    if imagens: _PASTAS["imagens"] = Path(imagens)
    if camadas: _PASTAS["camadas"] = Path(camadas)
    carregar.cache_clear()

@lru_cache(maxsize=None)
def carregar(nome, alfa=False):
    """Imagem como float32; procura primeiro em camadas/ (recortes, placas limpas), depois em imagens/."""
    p = _PASTAS["camadas"] / nome
    if not p.exists(): p = _PASTAS["imagens"] / nome
    return np.array(Image.open(p).convert("RGBA" if alfa else "RGB")).astype(np.float32)

def existe(nome):
    return (_PASTAS["imagens"] / nome).exists() or (_PASTAS["camadas"] / nome).exists()

_rng = np.random.default_rng(7)
GRAOS = [cv2.GaussianBlur(_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (0, 0), 0.9) for _ in range(12)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VINHETA = (1 - 0.42 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2))[..., None].clip(0.45, 1)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3

def ease_in(x): x = clamp(x); return x ** 2.4

def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x ** 3

def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)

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

def sobrepor_faixa(fr, rgba, y0):
    h = rgba.shape[0]; ya, yb = max(0, y0), min(H, y0 + h)
    sub = rgba[ya - y0: yb - y0]
    a = sub[..., 3:4] / 255.0
    fr[ya:yb] = fr[ya:yb] * (1 - a) + sub[..., :3] * a
    return fr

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

def fechadura(r, cx, cy):
    m = np.zeros((H, W), np.float32)
    cv2.circle(m, (int(cx), int(cy - r * 0.45)), int(r), 1.0, -1)
    pts = np.array([(cx - r * 0.42, cy), (cx + r * 0.42, cy), (cx + r * 0.85, cy + r * 1.9), (cx - r * 0.85, cy + r * 1.9)], np.int32)
    cv2.fillPoly(m, [pts], 1.0)
    return cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]

# ---------------------------------------------------------------- saída
def finalizar(fr, n, grao=7.0):
    """Acabamento global (grão on twos + vinheta) e bytes RGB24 para o ffmpeg."""
    return np.clip(acabamento(fr, n, grao), 0, 255).astype(np.uint8).tobytes()

def salvar_quadros(quadro, segundos, pasta="render"):
    Path(pasta).mkdir(exist_ok=True)
    for s in segundos:
        Image.frombytes("RGB", (W, H), quadro(int(round(s * FPS)))).save(Path(pasta) / f"q_{s:05.2f}.png")

def renderizar(quadro, dur, audio, saida, de=0.0, processos=4):
    """Renderiza quadro(n) de `de` a `dur` em paralelo e junta o áudio (AAC 256k, 48 kHz)."""
    n0, n1 = int(de * FPS), int(dur * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-ss", str(de), "-t", str(dur - de), "-i", str(audio),
                           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", str(saida)], stdin=subprocess.PIPE)
    with Pool(processos) as pool:
        for i, b in enumerate(pool.imap(quadro, range(n0, n1), chunksize=4)):
            ff.stdin.write(b)
            if i % 150 == 0: print(f"{(n0 + i) / FPS:5.1f}s", flush=True)
    ff.stdin.close(); ff.wait()
    leve = str(saida).replace(".mp4", "_leve.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(saida), "-vf", "scale=720:1280", "-c:v", "libx264",
                    "-crf", "23", "-c:a", "aac", "-b:a", "160k", leve], check=True)
    print("ok", saida, "e", leve)
