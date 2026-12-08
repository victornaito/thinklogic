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
| `.claude/skills/` | Skills do projeto (`efeitos-video-dinamico`, `editar-video-pelo-banco-de-formatos`). |

## Pipeline da série Extrato (`posts/<tema>/`)

Arquivos: `roteiro.md` → `post.html` (cenas em `.scene[data-start]`, animações em `data-a`, `data-t`, `data-d`, `data-count`, `data-pulse`, `data-strike`; expõe `window.render(t)` e `window.DURATION`) → `events.mjs` → `trilha.py` → `render.mjs`.

```bash
cd posts/<tema>
node render.mjs --stills 0,5.4,12      # stills para revisar quadros antes do render
node events.mjs                        # lê os tempos do post.html -> events.json
python3 trilha.py                      # música + efeitos sintetizados -> trilha.wav
node render.mjs                        # quadro a quadro, 30 fps, 1080x1920 -> <tema>.mp4
ffmpeg -i <tema>.mp4 -i trilha.wav -c:v copy -c:a aac -shortest <tema>-com-som.mp4   # junta vídeo e som
```

A junção de vídeo e som ainda não tem script próprio: o comando acima é o padrão a usar.

Um episódio novo começa copiando a pasta do episódio anterior mais parecido. Troque o nome de saída padrão dentro de `render.mjs`. `trilha.wav` e `node_modules/` ficam fora do git.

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
