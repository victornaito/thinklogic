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
