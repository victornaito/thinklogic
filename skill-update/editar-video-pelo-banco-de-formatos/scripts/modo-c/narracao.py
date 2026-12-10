"""Narração do Modo C: tempos por palavra, pausas, emendas e nível.

A voz é gerada fora daqui, pelo Epidemic Sound (GenerateVoiceover com a clone do Victor,
voiceId ae2221ea-ca9c-4508-bdd3-224b5e7d8bc1, languageCode "pt", SEM o parâmetro speed, que dá erro).
Escreva número por extenso quando a leitura puder sair errada ("Collor um" em vez de "Collor I").

Comandos:
  python narracao.py palavras <audio> [--prompt "Plano Collor I e Plano Collor II."]
      -> <audio>-palavras.json  [{"w","de","ate"}]  (faster-whisper small; o prompt corrige nomes próprios)
  python narracao.py encurtar <entrada> <saida.wav> [--max 0.6 --alvo 0.5]
      -> encurta pausas internas maiores que --max para --alvo (s)
  python narracao.py emendar <base> <saida.wav> --insere 6.25:loop.mp3 --insere 38.4:ato3.wav:0.25:0.55
      -> insere trechos novos nas pausas da narração já gravada (tempo:arquivo[:silêncio_antes:silêncio_depois])
         e grava <saida>-emendas.json com o deslocamento de cada ponto, para remapear as cenas já feitas
  python narracao.py nivel <entrada> <saida.wav>
      -> 48 kHz, cerca de -14 LUFS, pico controlado (o nível final é acertado na mixagem)
"""
import argparse, json, subprocess, sys
import numpy as np

SR = 44100

def ler(f, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", str(f), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def gravar(a, f, sr=SR):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", str(f)],
                   input=a.astype(np.float32).tobytes(), check=True)

def palavras(audio, prompt=None):
    from faster_whisper import WhisperModel
    m = WhisperModel("small", compute_type="int8")
    a = ler(audio, 16000)
    segs, _ = m.transcribe(a, language="pt", word_timestamps=True, initial_prompt=prompt)
    ws = [{"w": w.word.strip(), "de": round(w.start, 2), "ate": round(w.end, 2)} for s in segs for w in s.words]
    saida = str(audio).rsplit(".", 1)[0] + "-palavras.json"
    json.dump(ws, open(saida, "w"), ensure_ascii=False)
    print(saida); print(" ".join(f"{i}:{x['w']}[{x['de']}]" for i, x in enumerate(ws)))

def encurtar(a, maxp=0.6, alvo=0.5, limiar_db=-45):
    w = int(0.02 * SR); n = len(a) // w
    rms = np.array([np.sqrt(np.mean(a[i * w:(i + 1) * w] ** 2)) for i in range(n)])
    sil = rms < 10 ** (limiar_db / 20)
    out, cortes, i = [], [], 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]: j += 1
            dur = (j - i) * w / SR
            if i > 0 and j < n and dur > maxp:
                k = int(alvo * SR); a0, a1 = i * w, j * w
                out += [a[a0:a0 + k // 2], a[a1 - k // 2:a1]]; cortes.append((round(a0 / SR, 2), round(dur - alvo, 2)))
            else:
                out.append(a[i * w:j * w])
            i = j
        else:
            out.append(a[i * w:(i + 1) * w]); i += 1
    out.append(a[n * w:])
    return np.concatenate(out), cortes

def emendar(base, saida, insercoes):
    a = ler(base)
    ins = []
    for s in insercoes:
        p = s.split(":")
        ins.append((float(p[0]), p[1], float(p[2]) if len(p) > 2 else 0.0, float(p[3]) if len(p) > 3 else 0.0))
    ins.sort()
    partes, pos, desloc, mapa = [], 0, 0.0, []
    for t, arq, antes, depois in ins:
        partes.append(a[int(pos * SR):int(t * SR)])
        b = np.concatenate([np.zeros(int(antes * SR), np.float32), ler(arq), np.zeros(int(depois * SR), np.float32)])
        partes.append(b)
        dur = len(b) / SR
        mapa.append({"em": t, "arquivo": arq, "dur": round(dur, 3), "silencio_antes": antes,
                     "novo_inicio": round(t + desloc, 3), "novo_fim": round(t + desloc + dur, 3)})
        desloc += dur; pos = t
    partes.append(a[int(pos * SR):])
    v = np.concatenate(partes); gravar(v, saida)
    json.dump({"insercoes": mapa, "total": round(len(v) / SR, 3)}, open(str(saida).rsplit(".", 1)[0] + "-emendas.json", "w"), indent=1)
    print(f"ok {saida}  {len(v) / SR:.2f} s"); [print(m) for m in mapa]

def nivel(entrada, saida):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(entrada), "-af",
                    "loudnorm=I=-14.6:TP=-2:LRA=11,volume=0.6dB,alimiter=limit=0.89:level=false", "-ar", "48000", str(saida)], check=True)
    r = subprocess.run(["ffmpeg", "-i", str(saida), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    print([l.strip() for l in r[r.rindex("Summary:"):].splitlines() if l.strip().startswith(("I:", "Peak:"))])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("palavras"); p.add_argument("audio"); p.add_argument("--prompt")
    p = sub.add_parser("encurtar"); p.add_argument("entrada"); p.add_argument("saida")
    p.add_argument("--max", type=float, default=0.6); p.add_argument("--alvo", type=float, default=0.5)
    p = sub.add_parser("emendar"); p.add_argument("base"); p.add_argument("saida"); p.add_argument("--insere", action="append", required=True)
    p = sub.add_parser("nivel"); p.add_argument("entrada"); p.add_argument("saida")
    a = ap.parse_args()
    if a.cmd == "palavras": palavras(a.audio, a.prompt)
    elif a.cmd == "encurtar":
        v, c = encurtar(ler(a.entrada), a.max, a.alvo); gravar(v, a.saida); print("cortes:", c)
    elif a.cmd == "emendar": emendar(a.base, a.saida, a.insere)
    elif a.cmd == "nivel": nivel(a.entrada, a.saida)
