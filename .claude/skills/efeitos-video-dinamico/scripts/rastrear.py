#!/usr/bin/env python3
"""Motion tracking do corpo todo: rosto, mãos e corpo, quadro a quadro.

Gera um JSON com a posição (em px do vídeo) de cada ponto em cada quadro, suavizado,
para os overlays do Remotion seguirem a pessoa: texto preso à mão, card ao lado do rosto,
círculo seguindo o dedo, zoom centrado no rosto que se move, reenquadramento automático.

  pip install mediapipe opencv-python-headless numpy

Uso:
  python3 rastrear.py public/video.mp4 analise/rastreio.json
  python3 rastrear.py public/video.mp4 analise/rastreio.json --partes rosto,maos   # só o que precisa
  python3 rastrear.py public/video.mp4 analise/rastreio.json --janelas 0-3 15-19    # só esses trechos
  python3 rastrear.py public/video.mp4 analise/rastreio.json --conferir analise/rastreio-conferir.mp4

--conferir gera um vídeo com os pontos desenhados por cima, para revisar se o rastreio grudou.

Saída (por quadro, null quando a parte não aparece):
  rosto: centro, caixa {x,y,w,h}, testa, olho_esq, olho_dir, nariz, boca, queixo, orelha_esq, orelha_dir
  maos:  lista com lado_tela ("esquerda"/"direita"), pulso, palma, polegar, indicador, medio, anelar,
         minimo (pontas dos dedos) e caixa
  corpo: nariz, ombro_esq, ombro_dir, cotovelo_esq, cotovelo_dir, pulso_esq, pulso_dir, quadril_esq,
         quadril_dir, joelho_esq, joelho_dir, tornozelo_esq, tornozelo_dir, centro_ombros, caixa
  "esq"/"dir" é o lado da pessoa (não da tela), como o MediaPipe entrega.
"""
import argparse
import json
import math
import sys
import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

MODELOS = {
    "rosto": "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task",
    "maos": "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task",
    "corpo": "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task",
}
CACHE = Path.home() / ".cache" / "thinklogic-modelos"

# índices da malha do rosto (468 pontos) e do corpo (33 pontos)
ROSTO = {"testa": 10, "olho_esq": 263, "olho_dir": 33, "nariz": 1, "boca": 13, "queixo": 152,
         "orelha_esq": 454, "orelha_dir": 234}
CORPO = {"nariz": 0, "ombro_esq": 11, "ombro_dir": 12, "cotovelo_esq": 13, "cotovelo_dir": 14,
         "pulso_esq": 15, "pulso_dir": 16, "quadril_esq": 23, "quadril_dir": 24, "joelho_esq": 25,
         "joelho_dir": 26, "tornozelo_esq": 27, "tornozelo_dir": 28}
MAO = {"pulso": 0, "polegar": 4, "indicador": 8, "medio": 12, "anelar": 16, "minimo": 20}
PALMA = [0, 5, 9, 13, 17]


def modelo(parte):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / Path(MODELOS[parte]).name
    if not f.exists():
        print(f"baixando modelo de {parte}...", file=sys.stderr)
        urllib.request.urlretrieve(MODELOS[parte], f)
    return str(f)


class UmEuro:
    """Filtro One Euro: tira o tremido quando o ponto está parado sem atrasar quando ele se move."""

    def __init__(self, fps, min_corte=1.2, beta=0.02, d_corte=1.0):
        self.fps, self.min_corte, self.beta, self.d_corte = fps, min_corte, beta, d_corte
        self.x = self.dx = None

    @staticmethod
    def _alfa(corte, fps):
        tau = 1.0 / (2 * math.pi * corte)
        return 1.0 / (1.0 + tau * fps)

    def __call__(self, v):
        v = np.asarray(v, float)
        if self.x is None:
            self.x, self.dx = v, np.zeros_like(v)
            return v
        dx = (v - self.x) * self.fps
        a_d = self._alfa(self.d_corte, self.fps)
        self.dx = a_d * dx + (1 - a_d) * self.dx
        corte = self.min_corte + self.beta * np.abs(self.dx)
        a = self._alfa(corte, self.fps)
        self.x = a * v + (1 - a) * self.x
        return self.x


def caixa(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return {"x": min(xs), "y": min(ys), "w": max(xs) - min(xs), "h": max(ys) - min(ys)}


def ponto(lm, W, H):
    return [lm.x * W, lm.y * H]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("saida")
    ap.add_argument("--partes", default="rosto,maos,corpo")
    ap.add_argument("--janelas", nargs="*", help="trechos em segundos, ex.: 0-3 15-19")
    ap.add_argument("--conferir", help="mp4 com os pontos desenhados")
    ap.add_argument("--sem-suavizar", action="store_true")
    a = ap.parse_args()
    partes = [p.strip() for p in a.partes.split(",") if p.strip()]

    cap = cv2.VideoCapture(a.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    janelas = [tuple(map(float, j.split("-"))) for j in (a.janelas or [])]
    dentro = (lambda t: any(i <= t <= f for i, f in janelas)) if janelas else (lambda t: True)

    V = mp.tasks.vision
    base = lambda p: mp.tasks.BaseOptions(model_asset_path=modelo(p))
    modo = V.RunningMode.VIDEO
    det = {}
    if "rosto" in partes:
        det["rosto"] = V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=base("rosto"), running_mode=modo, num_faces=1))
    if "maos" in partes:
        det["maos"] = V.HandLandmarker.create_from_options(V.HandLandmarkerOptions(base_options=base("maos"), running_mode=modo, num_hands=2))
    if "corpo" in partes:
        det["corpo"] = V.PoseLandmarker.create_from_options(V.PoseLandmarkerOptions(base_options=base("corpo"), running_mode=modo))

    filtros = {}

    def suave(chave, v):
        if a.sem_suavizar:
            return [round(float(x), 1) for x in v]
        if chave not in filtros:
            filtros[chave] = UmEuro(fps)
        return [round(float(x), 1) for x in filtros[chave](v)]

    def suave_dict(prefixo, d):
        out = {}
        for k, v in d.items():
            out[k] = {kk: round(float(vv), 1) for kk, vv in zip("xywh", suave(f"{prefixo}.{k}", [v["x"], v["y"], v["w"], v["h"]]))} if isinstance(v, dict) else suave(f"{prefixo}.{k}", v)
        return out

    escritor = None
    if a.conferir:
        escritor = cv2.VideoWriter(a.conferir, cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))

    quadros, i = [], 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        t = i / fps
        q = {"q": i, "t": round(t, 3), "rosto": None, "maos": [], "corpo": None}
        if dentro(t):
            mpimg = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
            ms = int(t * 1000)
            if "rosto" in det:
                r = det["rosto"].detect_for_video(mpimg, ms)
                if r.face_landmarks:
                    lm = r.face_landmarks[0]
                    todos = [ponto(p, W, H) for p in lm]
                    d = {k: ponto(lm[idx], W, H) for k, idx in ROSTO.items()}
                    cx = caixa(todos)
                    d["centro"] = [cx["x"] + cx["w"] / 2, cx["y"] + cx["h"] / 2]
                    d["caixa"] = cx
                    q["rosto"] = suave_dict("rosto", d)
            if "maos" in det:
                r = det["maos"].detect_for_video(mpimg, ms)
                for lm in r.hand_landmarks:
                    pts = [ponto(p, W, H) for p in lm]
                    lado = "esquerda" if np.mean([p[0] for p in pts]) < W / 2 else "direita"
                    d = {k: pts[idx] for k, idx in MAO.items()}
                    d["palma"] = list(np.mean([pts[j] for j in PALMA], axis=0))
                    d["caixa"] = caixa(pts)
                    q["maos"].append({"lado_tela": lado, **suave_dict(f"mao.{lado}", d)})
            if "corpo" in det:
                r = det["corpo"].detect_for_video(mpimg, ms)
                if r.pose_landmarks:
                    lm = r.pose_landmarks[0]
                    d = {k: ponto(lm[idx], W, H) for k, idx in CORPO.items() if lm[idx].visibility > 0.5}
                    if "ombro_esq" in d and "ombro_dir" in d:
                        d["centro_ombros"] = list(np.mean([d["ombro_esq"], d["ombro_dir"]], axis=0))
                    vis = [ponto(p, W, H) for p in lm if p.visibility > 0.5]
                    if vis:
                        d["caixa"] = caixa(vis)
                    q["corpo"] = suave_dict("corpo", d) if d else None
        else:
            filtros.clear()  # recomeça a suavização no próximo trecho
        quadros.append(q)

        if escritor is not None:
            des = img.copy()
            if q["rosto"]:
                c = q["rosto"]["caixa"]
                cv2.rectangle(des, (int(c["x"]), int(c["y"])), (int(c["x"] + c["w"]), int(c["y"] + c["h"])), (0, 220, 255), 3)
                for k in ROSTO:
                    cv2.circle(des, tuple(map(int, q["rosto"][k])), 6, (0, 220, 255), -1)
            for m in q["maos"]:
                for k in MAO:
                    cv2.circle(des, tuple(map(int, m[k])), 7, (48, 0, 255), -1)
                cv2.circle(des, tuple(map(int, m["palma"])), 12, (48, 0, 255), 3)
            if q["corpo"]:
                for k, v in q["corpo"].items():
                    if k != "caixa":
                        cv2.circle(des, tuple(map(int, v)), 8, (97, 169, 201), -1)
            cv2.putText(des, f"{t:.2f}s", (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (255, 255, 255), 3)
            escritor.write(des)

        i += 1
        if i % 150 == 0:
            print(f"quadro {i}/{total}", file=sys.stderr)

    cap.release()
    if escritor is not None:
        escritor.release()

    achou = {p: sum(1 for q in quadros if (q[p] if p != "maos" else q["maos"])) for p in partes}
    out = {"video": Path(a.video).name, "fps": fps, "largura": W, "altura": H, "quadros_total": len(quadros),
           "partes": partes, "detectado": achou, "quadros": quadros}
    Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
    Path(a.saida).write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    print(f"ok {a.saida} · {len(quadros)} quadros · detectado: " + ", ".join(f"{p} {n}" for p, n in achou.items()))


if __name__ == "__main__":
    main()
