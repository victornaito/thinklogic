"""Prepara as camadas: recorta o sujeito (rembg) e preenche o buraco no fundo (inpaint)."""
import sys, cv2, numpy as np
from PIL import Image
from pathlib import Path
IMG = Path(__file__).resolve().parent.parent / "imagens"
OUT = Path(__file__).resolve().parent.parent / "camadas"; OUT.mkdir(exist_ok=True)

def separar(nome, recorte):
    src = np.array(Image.open(IMG / f"{nome}.png").convert("RGB"))
    cut = np.array(Image.open(IMG / f"{recorte}.png").convert("RGBA"))
    a = cut[..., 3]
    m = (a > 40).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((25, 25), np.uint8))
    small = cv2.resize(src, None, fx=0.5, fy=0.5); ms = cv2.resize(m, None, fx=0.5, fy=0.5)
    fill = cv2.inpaint(cv2.cvtColor(small, cv2.COLOR_RGB2BGR), ms, 9, cv2.INPAINT_TELEA)
    fill = cv2.cvtColor(cv2.resize(fill, (src.shape[1], src.shape[0])), cv2.COLOR_BGR2RGB)
    k = cv2.GaussianBlur(m, (31, 31), 0)[..., None] / 255.0
    bg = (src * (1 - k) + fill * k).astype(np.uint8)
    Image.fromarray(bg).save(OUT / f"{nome}-fundo.png")
    Image.fromarray(cut).save(OUT / f"{nome}-sujeito.png")
    print(nome, "ok")

if __name__ == "__main__":
    separar("01-agencia", "01-agencia-homem")
    separar("04-sala-tv", "04-sala-casal")


def balcao_vazio():
    """camadas/01-agencia-vazia.png: o balcão sem o homem (preenchimento linha a linha, bom para estruturas horizontais)."""
    import numpy as np, cv2
    from PIL import Image
    raiz = Path(__file__).resolve().parent.parent
    im = np.array(Image.open(raiz / "imagens/01-agencia.png").convert("RGB")).astype(np.float32)
    suj = np.array(Image.open(raiz / "camadas/01-agencia-sujeito.png"))[..., 3]
    m = cv2.dilate((suj > 30).astype(np.uint8), np.ones((31, 31), np.uint8)).astype(bool)
    out = im.copy(); Hh, Ww = m.shape
    for y in range(Hh):
        xs = np.where(m[y])[0]
        if len(xs) == 0: continue
        cortes = np.where(np.diff(xs) > 1)[0]
        for a, b in zip(np.r_[xs[0], xs[cortes + 1]], np.r_[xs[cortes], xs[-1]]):
            l = out[y, max(a - 3, 0):a].mean(0); r = out[y, b + 1:min(b + 4, Ww)].mean(0)
            u = np.linspace(0, 1, b - a + 1)[:, None]
            out[y, a:b + 1] = l * (1 - u) + r * u
    sm = cv2.GaussianBlur(out, (0, 0), sigmaX=1, sigmaY=4)
    mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)[..., None]
    out = out * (1 - mf) + sm * mf + np.random.default_rng(1).normal(0, 2.2, out.shape) * mf
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(raiz / "camadas/01-agencia-vazia.png")
