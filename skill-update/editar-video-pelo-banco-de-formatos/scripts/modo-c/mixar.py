"""Mixagem do Modo C: narração + efeitos posicionados pelo ataque + trilha com silêncios e respiros.

Entrada: som.json (exemplo no fim deste arquivo). Saída: WAV 48 kHz estéreo, -14 LUFS, pico <= -1,5 dBTP.
  python mixar.py som.json

Cada efeito é posicionado para que o ATAQUE (o pico do som, detectado sozinho) caia no tempo pedido,
não o começo do arquivo. Arquivo com várias batidas (ex.: máquina de escrever) usa "fatia": k para tocar
só a k-ésima batida, então uma letra digitada = uma tecla.
"""
import json, subprocess, sys
from functools import lru_cache
import numpy as np

SR = 48000
def db(x): return 10 ** (x / 20)

def ler(f, ss=0.0, t=None):
    cmd = ["ffmpeg", "-v", "quiet", "-ss", str(ss), "-i", str(f)] + (["-t", str(t)] if t else [])
    raw = subprocess.run(cmd + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

@lru_cache(maxsize=None)
def efeito(arq):
    a = ler(arq)
    env = np.convolve(np.abs(a), np.ones(240) / 240, "same"); pk = env.max() + 1e-9
    ataques, armado = [], True
    for i in range(0, len(env), 48):
        if armado and env[i] > pk * 0.3: ataques.append(i); armado = False
        elif env[i] < pk * 0.08: armado = True
    return a, ataques or [int(np.argmax(env))]

def main(cfg_path):
    cfg = json.load(open(cfg_path))
    dur = cfg["dur"]; n = int(dur * SR)
    voz = ler(cfg["voz"])[:n]; voz = np.pad(voz, (0, n - len(voz)))
    fx = np.zeros(n, np.float32)
    for e in cfg["eventos"]:
        a, ataques = efeito(str(cfg.get("sfx_dir", ".")) + "/" + e["arquivo"])
        if "fatia" in e:  # uma batida só de um arquivo com várias
            k = ataques[e["fatia"] % len(ataques)]
            a = a[max(0, k - int(0.01 * SR)):k + int(0.19 * SR)]; at = min(k, int(0.01 * SR))
        else:
            at = ataques[0]
        i0 = int(e["t"] * SR) - at
        a0 = max(0, -i0); i0 = max(0, i0)
        seg = a[a0:a0 + n - i0] * db(e.get("ganho", -16))
        fx[i0:i0 + len(seg)] += seg
    mix = voz + fx
    tr_cfg = cfg.get("trilha")
    if tr_cfg:
        tr = ler(tr_cfg["arquivo"], tr_cfg.get("inicio", 0), dur + 1)[:n]; tr = np.pad(tr, (0, n - len(tr)))
        rv = np.sqrt(np.mean(voz[np.abs(voz) > 0.01] ** 2)); rt = np.sqrt(np.mean(tr ** 2)) + 1e-9
        tr *= rv / rt * db(-tr_cfg.get("abaixo_db", 22))
        tt = np.arange(n) / SR
        env = np.clip(tt / 0.8, 0, 1) * np.clip((dur - tt) / 1.6, 0, 1)
        for a, b in tr_cfg.get("silencios", []):      # quase zero antes de uma virada; volta 15% mais cheia
            env = env * (1 - 0.92 * np.clip((tt - a) / 0.12, 0, 1) * np.clip((b - tt) / 0.04, 0, 1))
            env = env * np.where(tt > b, 1.15, 1.0)
        for a, b, fator in tr_cfg.get("respiros", []):  # abaixa sem sumir
            env = env * (1 - (1 - fator) * np.clip((tt - a) / 0.2, 0, 1) * np.clip((b - tt) / 0.3, 0, 1))
        mix = mix + tr * env
    tmp = cfg["saida"] + ".tmp.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", tmp],
                   input=mix.astype(np.float32).tobytes(), check=True)
    r = subprocess.run(["ffmpeg", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    filtro = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", filtro, "-ar", "48000", "-ac", "2", cfg["saida"]], check=True)
    subprocess.run(["rm", "-f", tmp])
    r = subprocess.run(["ffmpeg", "-i", cfg["saida"], "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    res = [l.strip() for l in r[r.rindex("Summary:"):].splitlines() if l.strip().startswith(("I:", "Peak:"))]
    print("ok", cfg["saida"], res, f"efeitos: {len(cfg['eventos'])} ({len(cfg['eventos']) / dur:.2f}/s)")

if __name__ == "__main__":
    main(sys.argv[1])

# Exemplo de som.json:
# {"voz": "narracao/narracao-v2-14lufs.wav", "dur": 76.0, "sfx_dir": "sfx", "saida": "render/audio-final.wav",
#  "eventos": [{"t": 0.15, "arquivo": "sopro.mp3", "ganho": -16},
#              {"t": 5.52, "arquivo": "cofre.mp3", "ganho": -9},
#              {"t": 6.80, "arquivo": "tecla.mp3", "fatia": 0, "ganho": -15}],
#  "trilha": {"arquivo": "trilha/ES_There Is Still Time - John Utah.mp3", "inicio": 12, "abaixo_db": 22,
#             "silencios": [[35.15, 35.89]], "respiros": [[41.35, 42.25, 0.5]]}}
