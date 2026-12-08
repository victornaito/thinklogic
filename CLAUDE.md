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

## Roteiro: sempre com o texto do teleprompter

Todo roteiro gerado aqui (qualquer skill de roteiro, qualquer formato) termina com a seção **"Texto para o teleprompter"**, e o mesmo texto vai num arquivo `teleprompter.txt` na pasta do roteiro, pronto para colar no app.

- Só o que é falado, na ordem, sem rubrica, sem nome de cena, sem markdown no `.txt` (a única exceção é a linha `[SOLTO …]`, ver abaixo).
- Um bloco por cena ou beat, separado por linha em branco. No roteiro, cada bloco leva por cima o número da cena e a duração estimada (cerca de 2,5 palavras por segundo).
- Linhas curtas: até 40 caracteres, quebrando em pausa natural de respiração. Uma ideia por linha.
- `/` marca pausa curta; `//` pausa longa (antes da virada e do CTA). Palavra de ênfase em MAIÚSCULAS, no máximo uma por frase.
- Números escritos como se falam: "R$ 28.850" vira "vinte e oito mil e oitocentos e cinquenta reais"; "10% a.a." vira "dez por cento ao ano".
- O texto do teleprompter tem que bater palavra por palavra com o falado no roteiro; se mudar um, mude o outro.
- Vídeo sem narração (como o Extrato hoje): a seção traz a locução opcional que acompanha as cenas, no mesmo tempo delas, para uma versão narrada.

## Roteiro: sempre com hook planejado

Todo roteiro (curto ou longo) abre com a seção **"Hook"**: 5 opções de tipos diferentes, a recomendada primeiro e o porquê, e o **plano do hook** segundo a segundo (imagem, texto na tela, som, LER/SOLTO). Regras, tipos, ritmo e elementos visuais em `.claude/skills/editar-video-pelo-banco-de-formatos/referencias/hook.md`.
- Reels, TikTok, Shorts: hook de 0 a 3 s (até 7 s), mudança visual a cada 0,7 a 1,2 s.
- YouTube: hook de 30 a 60 s com abertura fria, teaser do vídeo (pergunta sem resposta), por que importa e mapa em cards; vinheta só depois do hook.
- O hook é sempre LER, e o vídeo precisa pagar a promessa dele.
- Os elementos de edição profissional (tela dividida com vídeo ou animação de contexto, cards, tabelas, gráficos, motion tracking, B-roll, transições, som) valem para o vídeo todo, não só para o hook, seguindo a referência escolhida: `.claude/skills/editar-video-pelo-banco-de-formatos/referencias/elementos-visuais.md`.

## Roteiro em tópicos: o que ler e o que falar do seu jeito

Todo roteiro com fala também traz a seção **"Roteiro em tópicos"**, antes do teleprompter: o vídeo inteiro em bullet points, cena por cena, com cada trecho marcado como **LER** ou **SOLTO**. Assim o Victor grava sem ficar preso ao texto.

**LER** (palavra por palavra, no teleprompter) é onde a frase exata importa:
- o gancho (primeiros 3 s);
- números, dados, nomes e fontes;
- a frase da virada;
- o CTA com a palavra exata (ex.: "comenta LIBERDADE");
- aviso de que é comparação e não recomendação.

**SOLTO** (fala do seu jeito, com opinião) é onde a naturalidade vale mais que a precisão:
- opinião sobre o dado ("o que eu acho disso");
- história ou experiência própria;
- exemplo, analogia, reação ao número;
- "por que isso importa pra você".

Formato de cada bullet:

```
- Cena 3 · 20 a 30 s
  - LER: "Em dez anos, a carteira diversificada / rendeu o DOBRO da inflação."
  - SOLTO · até 10 s: sua opinião sobre começar no vermelho.
    · pontos para tocar: o medo do primeiro mês / o que te fez não vender
    · não diga: nome de ativo, promessa de retorno
    · volte por: "E é aqui que a régua muda." (LER)
```

Regras:
- Proporção sugerida em talking head: cerca de 60% LER e 40% SOLTO. Em vídeo de dados puro, mais LER.
- Cada trecho SOLTO tem tempo máximo (até 15 s), 2 ou 3 pontos para tocar, o que não dizer e uma **frase-ponte** em LER para voltar ao roteiro.
- O roteiro sugere, o Victor decide: ele pode transformar qualquer LER em SOLTO e vice-versa antes de gravar.
- No `teleprompter.txt`, os trechos LER entram completos e cada trecho SOLTO vira uma linha só, entre colchetes, para ele saber que é hora de olhar para a câmera: `[SOLTO · 10 s · sua opinião sobre começar no vermelho]`.
- Na edição (etapa de cortes), os trechos LER são conferidos contra o teleprompter; nos SOLTO, confira só o tempo, se tocou nos pontos e se não entrou nada da lista "não diga". Se passar do tempo, proponha o corte com o melhor pedaço.

## Como trabalhar aqui

- Edição de vídeo é feita por etapas com revisão do Victor em cada uma (ver skill `editar-video-pelo-banco-de-formatos`). Não junte etapas.
- Antes de renderizar um vídeo inteiro, mostre stills ou um rascunho em escala reduzida.
- Os MP4 finais são versionados no git hoje. Evite comitar rascunhos e versões intermediárias.
