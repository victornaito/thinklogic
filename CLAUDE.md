# thinklogic · produção de conteúdo de @victornaito.financas

Repositório de Reels, carrosséis e roteiros sobre finanças pessoais. Tudo é em português do Brasil.

## Estrutura

| Pasta | O que tem |
|---|---|
| `posts/<tema>/` | Reels animados da série **Extrato** (vídeo de comparação no estilo cupom fiscal). Um tema por pasta. |
| `animacoes/<tema>/` | Reels em Remotion com narração (ex.: `carteira-vs-ipca`, tipografia cinética). Cada um tem `README.md` com o passo a passo para refazer. |
| `roteiros/<tema>/` | `ROTEIRO.md` (estratégia, premissas, texto) e `narracao/` em blocos. |
| `carrosseis/<tema>/` | `BRIEF.md`, `STORYBOARD.md`, `IMAGENS.md`, `contas.py`, `src/slide-NN.html` + `base.css`/`base.js`, `resultados/`. |
| `dist/` | Skills empacotadas em `.zip` para subir no claude.ai. |
| `.claude/skills/` | Skills do projeto (`reel-extrato`, `efeitos-video-dinamico`, `editar-video-pelo-banco-de-formatos`, `motion-design` da LottieFiles). |

## Pipeline da série Extrato (`posts/<tema>/`)

Use a skill `reel-extrato` (`.claude/skills/reel-extrato/`). O motor dela serve todos os episódios: cada pasta só tem `roteiro.md`, `post.html`, `extrato.json`, `img/` e as saídas.

```bash
M=.claude/skills/reel-extrato/motor
bash    $M/novo.sh <tema> <episodio-base>          # episódio novo a partir de um parecido
node    $M/checar.mjs posts/<tema> --imagens       # zonas seguras, tempo de leitura, travessão, volume
node    $M/render.mjs posts/<tema> --rascunho      # prévia rápida 540x960
node    $M/events.mjs posts/<tema>                 # tempos das animações -> events.json
python3 $M/trilha.py  posts/<tema>                 # música + efeitos -> trilha.wav
node    $M/render.mjs posts/<tema>                 # <nome>.mp4 final
python3 $M/juntar.py  posts/<tema>                 # <nome>-com-som.mp4 a -14 LUFS, pico -1 dBTP
```

Os `render.mjs`, `events.mjs` e `trilha.py` dentro de cada episódio antigo são cópias de antes do motor (geram o mesmo resultado). Para trabalho novo, use o motor.

Regras da série (vêm dos roteiros aprovados):
- Pelo menos 2,5 s por linha de texto na tela. Ritmo lento, efeitos sonoros baixos.
- Dados reais com fonte e data (ANP, FIPE, Inmetro PBEV, tarifa da distribuidora etc.). Tudo que é estimativa aparece como estimativa na legenda.
- Investimento da diferença: 10% a.a. líquido, como no resto da série.
- Numere os episódios ("Extrato #N") e, quando fizer sentido, reaproveite o carro/caso de um episódio anterior.
- Visual do Extrato: papel creme `#fbf9f3`, tinta `#1c1c1c`, vermelho `#b5442e`, cinzas `#e8e4d8`, `#c9c4b4`, `#7a766c`. Fontes Courier Prime (cupom) e Archivo.

## Marca geral (Reels falados, carrosséis, Banco de formatos)

- Fundo `#0a0a0a`, dourado `#c9a961`, creme `#f2ede0`, vermelho `#ff0030`. Fontes Bricolage Grotesque, JetBrains Mono, Work Sans.
- Vídeo 1080x1920, 30 fps (YouTube 1920x1080). Voz em -14 LUFS, pico -1 dBTP, trilha 18 a 26 dB abaixo da voz.
- Zonas seguras do Reels: nada importante nos 20% de baixo nem na faixa direita dos botões.

## Escrita

- Sem travessão (—) em roteiro, legenda ou texto na tela. Sem cara de texto de IA.
- Nunca recomendar um ativo ou ação específica como dica. É comparação e educação, não recomendação.
- Legendas em `legenda.md`; roteiros marcam versão e status ("v1, aguardando aprovação").

## Como trabalhar aqui

- Edição de vídeo é feita por etapas com revisão do Victor em cada uma (ver skill `editar-video-pelo-banco-de-formatos`). Não junte etapas.
- Antes de renderizar um vídeo inteiro, mostre stills ou um rascunho em escala reduzida.
- Os MP4 finais são versionados no git hoje. Evite comitar rascunhos e versões intermediárias.
