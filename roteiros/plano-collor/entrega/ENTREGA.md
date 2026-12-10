# Plano Collor: versão final (v3, aprovada em 10/12/2026)

- Formato: `vox-documentario-transicoes` (Vox documentário com transições de objeto), Modo C (narrado, sem gravação).
- Duração: 76,0 s · 1080x1920 · 30 fps · AAC 48 kHz.
- Som: -14,3 LUFS integrado, pico -4,4 dBTP, trilha 22 dB abaixo da voz.
- Voz: clone "Victor Naito" (Epidemic Sound).
- Trilha: "There Is Still Time", de John Utah (Epidemic Sound, id 35742269-95a6-4f37-a2eb-1a497bda9623), a partir de 12 s.
- Final em alta (108 MB) no Higgsfield: https://d2ol7oe51mr4n9.cloudfront.net/user_3Exnm8jmRw2z1W5z0kFruGxTmQo/88bb6b78-2e21-46ee-b887-a9cbf0861b85.mp4
- Cópia leve (720p, 16 MB) nesta pasta: `plano-collor-final_leve.mp4`; miniatura: `miniatura.jpg`.
- Para refazer o final: `python3 motor/mixar.py --trilha "trilha/ES_There Is Still Time - John Utah.mp3" --inicio 12 --abaixo 22`
  e depois `python3 motor/render.py --saida render/final-v3.mp4`.

## Imagens

Geradas pelo Victor no site do Higgsfield (Nano Banana, Unlimited), 768x1344, ampliadas para 1098x1921:
07-mercado, 08a-fila, 08b-caderneta, 08c-maos, 08d-porta, 09a-mao-chave, 09b-mao-vazia, 10-pulpito,
a3-calendario. As de 01, 02 e 04 vieram do z_image.

## Fontes na tela

Lei 8.024/1990 (art. 6º e § 2º) · IBGE (IPCA de março/1990) · STF (acordo homologado em 01/03/2018) · ADPF 165 (STF, maio de 2025).

## Registro no Editor PRO (fazer no PC)

1. Baixar o final do link do Higgsfield acima para a pasta do vídeo.
2. Acrescentar em `_analise/editor-pro/gerados.json`:

```json
{"id": "plano-collor", "formato": "vox-documentario-transicoes", "titulo": "Plano Collor: o dia em que o banco ficou com o seu dinheiro",
 "canal": "victornaito.financas", "data": "2026-12-10", "origem": "<caminho do MP4 baixado>"}
```

3. Rodar `python _analise/editor-pro/gerados.py` e republicar no Editor PRO só `banco.html` e os 2 arquivos novos.
