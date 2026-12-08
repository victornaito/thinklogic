"""Junta o vídeo sem som com a trilha, normalizando o volume para o padrão do Instagram.

Uso: python3 juntar.py posts/<tema> [--video rascunho.mp4]
  entrada: posts/<tema>/<nome>.mp4 + posts/<tema>/trilha.wav
  saída:   posts/<tema>/<nome>-com-som.mp4  (-14 LUFS integrado, pico -1 dBTP, AAC 192k)

Normalização em duas passadas (loudnorm do ffmpeg): a primeira mede, a segunda corrige.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ALVO_LUFS, ALVO_TP, ALVO_LRA = -14.0, -1.0, 11.0
# o AAC sobe o pico real em até ~1 dB, então o loudnorm mira mais baixo que o alvo final
TP_LOUDNORM = ALVO_TP - 1.0

if len(sys.argv) < 2:
    sys.exit("uso: python3 juntar.py posts/<tema> [--video arquivo.mp4]")
DIR = Path(sys.argv[1]).resolve()
cfg = json.loads((DIR / "extrato.json").read_text())
video = DIR / f"{cfg['nome']}.mp4"
if "--video" in sys.argv:
    video = (DIR / sys.argv[sys.argv.index("--video") + 1]).resolve()
trilha = DIR / "trilha.wav"
rascunho = video.name == "rascunho.mp4"
saida = DIR / ("rascunho-com-som.mp4" if rascunho else f"{cfg['nome']}-com-som.mp4")

for f in (video, trilha):
    if not f.exists():
        sys.exit(f"falta {f}")

base = f"loudnorm=I={ALVO_LUFS}:TP={TP_LOUDNORM}:LRA={ALVO_LRA}"
med = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(trilha), "-af", base + ":print_format=json", "-f", "null", "-"],
                     capture_output=True, text=True)
m = json.loads(re.findall(r"\{[^{}]*\}", med.stderr)[-1])
filtro = (f"{base}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")

subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(trilha), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-af", filtro, "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(saida)],
               check=True)
print(f"ok {saida.name}  (trilha medida: {m['input_i']} LUFS, pico {m['input_tp']} dBTP -> alvo {ALVO_LUFS} LUFS, {ALVO_TP} dBTP)")
