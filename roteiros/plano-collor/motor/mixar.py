"""Mixagem do Plano Collor: narração + efeitos (Epidemic Sound) + trilha opcional.

Saída: render/audio-final.wav (48 kHz, -14 LUFS, pico <= -1.5 dBTP).
Uso: python3 motor/mixar.py [--trilha arquivo.mp3 --inicio 12] [--abaixo 22]
"""
import argparse, json, subprocess
from pathlib import Path
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
SR = 48000
PAL = json.load(open(RAIZ / "narracao/palavras.json"))
def tw(i): return PAL[i]["de"]
E = json.load(open(RAIZ / "narracao/emendas.json"))
P1, P2, DL, DC, PRE = E["P1"], E["P2"], E["DL"], E["DC"], E["pre_ato3"]
DUR = round(42.6 + DL + DC, 2)
C0 = P2 + DL
LOOP = json.load(open(RAIZ / "narracao/insert-loop-palavras.json"))
A3 = json.load(open(RAIZ / "narracao/ato3-editado-palavras.json"))
def lw(i): return P1 + LOOP[i]["de"]
def a3(i): return C0 + PRE + A3[i]["de"]
def a3f(i): return C0 + PRE + A3[i]["ate"]
def novo(t):
    """Tempo da v1 -> tempo da v2."""
    return t if t < P1 else (t + DL if t < P2 else t + DL + DC)

def ler(f, ss=0.0, t=None):
    cmd = ["ffmpeg", "-v", "quiet", "-ss", str(ss), "-i", str(f)]
    if t: cmd += ["-t", str(t)]
    raw = subprocess.run(cmd + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def db(x): return 10 ** (x / 20)

S = {k: ler(RAIZ / f"sfx/{k}.mp3") for k in ["sopro", "whoosh", "cofre", "papel", "caneta", "impacto", "tv"]}
TECLAS = [ler(RAIZ / "sfx/tecla.mp3", o - 0.01, 0.2) for o in [0.294, 1.422, 2.5, 3.632, 4.791, 5.809, 7.521, 9.377]]
# ponto de ataque de cada efeito (s): o som é posicionado para o ataque cair no tempo pedido
ATAQUE = {"sopro": 0.25, "whoosh": 0.40, "cofre": 0.07, "papel": 0.16, "caneta": 0.04, "impacto": 0.03, "tv": 0.07, "tecla": 0.01}

def eventos():
    ev = []
    add = lambda t, k, g: ev.append((novo(t), k, g))
    add(0.15, "sopro", -16)                     # gancho: só sopro
    add(2.62, "sopro", -15)                     # íris
    add(tw(16), "cofre", -9)                    # porta do cofre trava em "dele"
    # cena 3: data digitada, uma tecla por letra
    marcos = [(tw(17), "16 "), (tw(18), "DE "), (tw(19), "MARÇO"), (tw(20), "DE "), (tw(21), "1990")]
    fim = PAL[21]["ate"]
    for i, (t0, s) in enumerate(marcos):
        t1 = marcos[i + 1][0] if i + 1 < len(marcos) else fim
        letras = [c for c in s if c.strip()]
        for j in range(len(letras)):
            add(t0 - 0.05 + (t1 - t0) * (j + 0.5) / len(s), "tecla", -15)
    add(9.30, "whoosh", -16)                    # empurrão para a sala
    add(tw(32) - 0.02, "whoosh", -22)           # tarja abre
    add(13.30, "tv", -18)                       # a foto perde a cor
    add(13.78, "papel", -12)                    # recorte de jornal pousa
    add(tw(37), "caneta", -14)                  # marca-texto em 50 mil
    add(tw(50), "caneta", -14)                  # marca-texto em 18 meses
    add(19.68, "whoosh", -15)                   # entra a grade
    for i in (52, 53):
        add(tw(i) - 0.03, "tecla", -11)         # carimbo das palavras
    add(tw(54) - 0.03, "whoosh", -18)           # tarja CONFISCADO
    add(23.50, "whoosh", -16)                   # empurrão para o papel
    for t0 in (23.50, 23.78, 24.06, 24.34):
        add(t0 + 0.08, "papel", -17)            # etiquetas remarcadas
    add(tw(60) + 0.12, "caneta", -13)           # círculo no 82,39%
    add(26.90, "whoosh", -17)                   # fotos chegam dos cantos
    for i in range(4):
        add(26.86 + i * 0.16 + 0.36, "papel", -20)
    add(29.22, "sopro", -16)                    # pôr do sol
    add(tw(80) - 0.02, "impacto", -8)           # virada única, depois de 0,7 s de silêncio
    add(34.62, "sopro", -17)                    # passa pelo preto
    for k in range(4):
        add(34.85 + k * 0.2, "papel", -24)      # páginas do calendário
    add(tw(90), "caneta", -15)                  # círculo no 31
    alvo = "31 · 01 · 1991"; ta, tb = tw(90), tw(91) + 0.3
    for j, c in enumerate(alvo):
        if c.strip() and c != "·":
            add(ta + (tb - ta) * (j + 0.5) / len(alvo), "tecla", -16)
    add(tw(94) - 0.02, "whoosh", -20)           # tarja PLANO COLLOR II
    add(38.42, "sopro", -15)                    # buraco de fechadura
    add(tw(106), "caneta", -16)                 # sublinhado final
    # v2: frase-loop e ato 3 (tempos já no relógio novo)
    nv = lambda t, k, g: ev.append((t, k, g))
    nv(lw(9), "caneta", -17)                     # sublinha "voltasse"
    nv(C0 + 0.02, "whoosh", -15)                 # calendário empurra para o cofre
    nv(a3(4) - 0.15, "sopro", -13)               # "Voltou.": luz sai do cofre
    nv(a3(5) - 0.12, "tv", -22)
    alvo = "16 · 09 · 1991"; ta, tb = a3(5), a3f(10) - 0.2
    for j, c in enumerate(alvo):
        if c.strip() and c != "·":
            nv(ta + (tb - ta) * (j + 0.5) / len(alvo), "tecla", -16)
    for k in range(0, 12, 3):
        nv(a3(11) + (a3f(13) - a3(11)) * k / 12, "tecla", -19)   # parcelas acendendo
    nv(a3(14) - 0.12, "whoosh", -16)             # empurra para o papel
    nv(a3(19) - 0.05, "caneta", -13)             # risca o sinal de diferente
    for k in range(0, 14, 2):
        nv(a3(23) + (a3f(29) - a3(23)) * k / 14 + 0.14, "papel", -19)  # pastas caindo
    nv(a3(32) - 0.12, "whoosh", -16)             # linha do tempo
    nv(a3(48) + 0.1, "caneta", -14)              # marca-texto "35 anos"
    nv(a3(57), "cofre", -16)                     # carimbo CONSTITUCIONAL
    nv(a3(58) - 0.2, "sopro", -16)               # o homem some do balcão
    return ev

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trilha"); ap.add_argument("--inicio", type=float, default=0.0)
    ap.add_argument("--abaixo", type=float, default=22.0)
    ap.add_argument("--saida", default=str(RAIZ / "render/audio-final.wav"))
    a = ap.parse_args()
    n = int(DUR * SR)
    voz = ler(RAIZ / "narracao/narracao-v2-14lufs.wav")[:n]
    voz = np.pad(voz, (0, n - len(voz)))
    fx = np.zeros(n, np.float32)
    k = 0
    for t, nome, g in eventos():
        snd = TECLAS[k % len(TECLAS)] if nome == "tecla" else S[nome]
        k += nome == "tecla"
        i0 = int((t - ATAQUE[nome]) * SR)
        a0 = max(0, -i0); i0 = max(0, i0)
        seg = snd[a0:a0 + n - i0] * db(g)
        fx[i0:i0 + len(seg)] += seg
    mix = voz + fx
    if a.trilha:
        tr = ler(a.trilha, a.inicio, DUR + 1)[:n]
        tr = np.pad(tr, (0, n - len(tr)))
        # nível: trilha N dB abaixo da voz (RMS nos trechos com fala)
        rv = np.sqrt(np.mean(voz[np.abs(voz) > 0.01] ** 2)); rt = np.sqrt(np.mean(tr ** 2)) + 1e-9
        tr *= rv / rt * db(-a.abaixo)
        tt = np.arange(n) / SR
        env = np.ones(n, np.float32)
        env *= np.clip(tt / 0.8, 0, 1)                                  # entra
        s0, s1 = novo(31.60), novo(32.34)
        env *= 1 - 0.92 * np.clip((tt - s0) / 0.12, 0, 1) * np.clip((s1 - tt) / 0.04, 0, 1)  # silêncio antes da virada
        env *= np.where(tt > s1, 1.15, 1.0)                              # volta um pouco mais cheia depois da virada
        env *= 1 - 0.5 * np.clip((tt - (C0 - 0.6)) / 0.2, 0, 1) * np.clip((C0 + 0.3 - tt) / 0.3, 0, 1)  # respiro antes do ato 3
        env *= np.clip((DUR - tt) / 1.6, 0, 1)                           # sai
        mix = mix + tr * env
    tmp = RAIZ / "render/_mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    str(tmp)], input=mix.astype(np.float32).tobytes(), check=True)
    # loudnorm em duas passadas
    r = subprocess.run(["ffmpeg", "-i", str(tmp), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    filtro = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", filtro + ",aresample=48000",
                    "-ar", "48000", "-ac", "2", a.saida], check=True)
    tmp.unlink()
    r = subprocess.run(["ffmpeg", "-i", a.saida, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    resumo = r[r.rindex("Summary:"):]
    i = [l for l in resumo.splitlines() if l.strip().startswith("I:")][0].split()[1]
    p = [l for l in resumo.splitlines() if l.strip().startswith("Peak:")][0].split()[1]
    print(f"ok {a.saida}  {i} LUFS  pico {p} dBTP  efeitos: {len(eventos())}")

if __name__ == "__main__":
    main()
