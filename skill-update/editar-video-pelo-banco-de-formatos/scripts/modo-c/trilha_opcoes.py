"""Opções de trilha já mixadas com a narração, no nível final, para o Victor escolher ouvindo no celular.

  python trilha_opcoes.py --voz narracao/narracao-14lufs.wav --saida trilha-opcoes \
      --opcao "1-deception-uncovered=https://audiocdn.epidemicsound.com/lqmp3/....mp3@0" \
      --opcao "2-there-is-still-time=https://audiocdn.epidemicsound.com/lqmp3/....mp3@12" \
      [--silencio 31.5:32.4] [--abaixo 22]

Cada --opcao é nome=arquivo_ou_url@início_em_segundos. Use o lqmp3Url do SearchRecordings (prévia grátis,
sem baixar a faixa); só a escolhida é baixada em MP3 FULL. Antes da mixagem, imprime o mapa de energia
(RMS em janelas de 4 s) de cada faixa, para escolher o início: a subida deve cair no clímax do roteiro.
Eu (Claude) não ouço música: a escolha vem das tags, do BPM e dessa curva; diga isso ao Victor.
"""
import argparse, subprocess, tempfile
from pathlib import Path
import numpy as np

def mapa(f):
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", f, "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32); w = 8000 * 4
    rms = [20 * np.log10(np.sqrt(np.mean(a[i:i + w] ** 2)) + 1e-9) for i in range(0, len(a) - w, w)]
    top = max(rms)
    return "".join(" .:-=+*#%@"[min(9, max(0, int((r - top + 30) / 3)))] for r in rms)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voz", required=True); ap.add_argument("--saida", default="trilha-opcoes")
    ap.add_argument("--opcao", action="append", required=True); ap.add_argument("--abaixo", type=float, default=22)
    ap.add_argument("--silencio", action="append", default=[])
    a = ap.parse_args()
    Path(a.saida).mkdir(exist_ok=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.voz],
                               capture_output=True, text=True).stdout)
    vol = ",".join(f"volume='if(between(t,{s.split(':')[0]},{s.split(':')[1]}),0.08,1)':eval=frame" for s in a.silencio)
    tmp = Path(tempfile.mkdtemp())
    for op in a.opcao:
        nome, resto = op.split("=", 1); fonte, ini = resto.rsplit("@", 1)
        local = tmp / f"{nome}.mp3"
        if fonte.startswith("http"): subprocess.run(["curl", "-s", "-o", str(local), fonte], check=True)
        else: local = Path(fonte)
        print(f"{nome:28s} |{mapa(str(local))}|  (cada caractere = 4 s; início em {ini} s)")
        filtro = f"aresample=48000,loudnorm=I=-{14 + a.abaixo}:TP=-9:LRA=11" + (f",{vol}" if vol else "") + \
                 f",afade=t=in:d=0.6,afade=t=out:st={dur - 0.8}:d=2"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", ini, "-t", str(dur + 2), "-i", str(local), "-af", filtro,
                        "-ar", "48000", str(tmp / f"{nome}_m.wav")], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.voz, "-i", str(tmp / f"{nome}_m.wav"), "-filter_complex",
                        "[0][1]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.84", "-ar", "48000", "-b:a", "192k",
                        f"{a.saida}/{nome}.mp3"], check=True)
    print("ok", a.saida)

if __name__ == "__main__":
    main()
