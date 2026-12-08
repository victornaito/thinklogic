---
name: reel-extrato
description: "Produz episódios da série Extrato de @victornaito.financas (Reel 1080x1920 no estilo cupom fiscal comparando duas escolhas de dinheiro, ex.: elétrico x combustão, assinar x comprar) do roteiro ao MP4 com som, em etapas com revisão e checagem automática de zona segura, tempo de leitura, travessão e volume (-14 LUFS). Use quando pedirem um Extrato novo, \"próximo Extrato\", \"faz um vídeo comparando X e Y no estilo extrato\", para mexer num episódio em posts/, re-renderizar, refazer a trilha ou checar um episódio antes de publicar. Usa a skill motion-design para a linguagem de movimento. Não use para Reels filmados (editar-video-pelo-banco-de-formatos, efeitos-video-dinamico) nem para carrosséis."
---

# Reel Extrato

A série Extrato compara duas escolhas de dinheiro como se fosse um cupom fiscal: linha por linha, com dados reais, até a virada ("Mas depende de…") e a regra prática no fim. Cada episódio mora em `posts/<tema>/`. O motor (render, eventos, trilha, junção, checagem) fica aqui na skill e é o mesmo para todos.

Antes de começar, leia o `CLAUDE.md` da raiz (regras da série, paleta, escrita) e o `roteiro.md` do último episódio publicado, que é a melhor referência do ritmo atual.

## Arquivos de um episódio

| Arquivo | O que é |
|---|---|
| `roteiro.md` | Estratégia, dados com fonte, estimativas, a conta, cenas e legenda. Versão e status no título. |
| `post.html` | As cenas. `.scene[data-start][data-end]`; animações com `data-a` (`up`, `left`, `right`, `print`, `stamp`, `pop`, `grow`, `growx`, `fade`), `data-t` (início dentro da cena), `data-d` (duração); números com `data-count` + `data-cd`, `data-pre`, `data-suf`, `data-dec`; `data-dim` apaga o perdedor; `data-strike` risca; `data-pulse` pulsa. Expõe `window.render(t)` e `window.DURATION`. |
| `extrato.json` | `numero`, `nome` (nome dos MP4), `virada_cena` (índice, começa em 0, da cena onde a música faz silêncio e impacto), `sfx_gain` (0.5 é o padrão desde o #3). |
| `events.json`, `trilha.wav` | Gerados. `trilha.wav` fica fora do git. |
| `<nome>.mp4`, `<nome>-com-som.mp4` | Saídas finais. |

## Comandos

Rode da raiz do repositório. `M=.claude/skills/reel-extrato/motor`. Na primeira vez numa máquina: `npm install --prefix $M` (o Playwright precisa do Chromium: `npx playwright install chromium`).

```bash
bash   $M/novo.sh <tema> <episodio-base> [numero]     # cria posts/<tema> a partir de um episódio parecido
node   $M/render.mjs  posts/<tema> --stills cenas     # um PNG no fim de cada cena
node   $M/checar.mjs  posts/<tema> --imagens          # checagem + PNG de cada cena com as zonas proibidas pintadas
node   $M/render.mjs  posts/<tema> --rascunho         # rascunho.mp4 em 540x960, rápido
node   $M/events.mjs  posts/<tema>                    # tempos das animações -> events.json
python3 $M/trilha.py  posts/<tema>                    # música + efeitos -> trilha.wav
node   $M/render.mjs  posts/<tema>                    # <nome>.mp4 final, 1080x1920, 30 fps
python3 $M/juntar.py  posts/<tema>                    # <nome>-com-som.mp4 a -14 LUFS, pico -1 dBTP
python3 $M/juntar.py  posts/<tema> --video rascunho.mp4   # rascunho-com-som.mp4
```

Sempre que mudar um tempo no `post.html`, rode `events.mjs` e `trilha.py` de novo. A checagem acusa quando o `events.json` ficou velho.

## Etapas (cada uma termina com revisão do Victor)

Nunca junte duas etapas numa resposta. Comece cada entrega com a linha de progresso, por exemplo `Extrato #5 · Etapa 2 de 5 · Cenas · v1 · aguardando sua revisão`.

### 1 · Roteiro
- Pesquise os dados (preço, consumo, seguro, imposto, FIPE, taxas) com fonte e data, na cidade e no mês do episódio. O que não tiver fonte vira estimativa e vai para a legenda como estimativa.
- Hook: 5 opções de tipos diferentes (`editar-video-pelo-banco-de-formatos/referencias/hook.md`), a recomendada primeiro. No Extrato o hook é a cena 1: o título com o resultado ou o contraste, os dois lados entrando e o carimbo até 1,5 s, com a pergunta aberta ("Fiz a conta. Linha por linha.").
- Encontre a virada: a condição que inverte o resultado (km por dia, anos com o carro, ter ou não dinheiro à vista). Sem virada não é Extrato, é só uma tabela.
- Faça a conta num script (Python) e confira duas vezes. O número da tela tem que bater com o da legenda.
- Preencha o `roteiro.md` (modelo em `modelos/roteiro.md`, já copiado pelo `novo.sh`).
- Plano de imagens na seção "Imagens" do roteiro, pelas regras de `editar-video-pelo-banco-de-formatos/referencias/plano-de-imagens.md`: reaproveite primeiro (`posts/*/img/`, `carrosseis/*/assets/`, gerações anteriores do Higgsfield; o mesmo carro entre episódios mantém a série coerente), gere só o que faltar. No Extrato as imagens aparecem sobre o papel do cupom: objeto recortado, fundo branco ou transparente, sem cenário. Por isso o Extrato quase nunca usa vídeo; só sugira se o Victor pedir uma versão com B-roll.

**Entrega:** o `roteiro.md`, com a conta, as fontes, o plano de imagens (com custo) e o texto do teleprompter (também em `teleprompter.txt`). **Pergunte:** "Os dados e a conclusão estão certos? A virada convence?"

### 2 · Cenas
- Reescreva as cenas do `post.html` a partir do roteiro aprovado. Reaproveite os componentes que já existem (`.row`, `.case`, `.duo`, `.chart`, `.stamp`, `.tag`, `.moral`) antes de criar CSS novo.
- Ritmo: pelo menos 2,5 s entre linhas de tabela, a última frase da cena com tempo de ser lida antes do corte, no máximo 5 palavras por segundo na cena.
- Ajuste `virada_cena` no `extrato.json`.
- Movimento: carregue a skill `motion-design` e siga a gramática do Extrato (seção "Motion design" abaixo). Componente novo só entra se seguir essa gramática; passe o `reference/quality-checklist.md` da skill em cada um.
- Rode `checar.mjs --imagens` e corrija todos os erros antes de mostrar.

**Entrega:** os PNG `zonas-cena-N.png` e o resultado da checagem (erros zerados, avisos explicados). **Pergunte:** "Os textos e números estão certos? Alguma cena está cheia demais?"

### 3 · Rascunho em movimento
- `render.mjs --rascunho`. Opcionalmente com a trilha (`events.mjs`, `trilha.py`, `juntar.py --video rascunho.mp4`).

**Entrega:** `rascunho.mp4` (ou `rascunho-com-som.mp4`). **Pergunte:** "O ritmo está bom? Dá tempo de ler tudo no celular?"

### 4 · Trilha
- `events.mjs` e `trilha.py`. Se o Victor quiser trilha licenciada (Epidemic Sound) em vez da sintetizada, substitua o `trilha.wav` mantendo o nome e a duração.
- Efeitos sonoros baixos (`sfx_gain` 0.5). Silêncio e impacto na cena da virada.

**Entrega:** `rascunho-com-som.mp4`. **Pergunte:** "Algum efeito está alto ou chato? A virada ficou marcada?"

### 5 · Final
- `render.mjs` e `juntar.py`, depois `checar.mjs` de novo: precisa sair sem nenhum erro, com o volume medido.
- Escreva a legenda final (premissas, fontes, estimativas marcadas, pergunta para comentário, sem travessão) em `legenda.md` e sugira o quadro da capa.
- Atualize o título do `roteiro.md` para "aprovado".

**Entrega:** `<nome>-com-som.mp4`, `legenda.md`, capa sugerida e a saída da checagem.

## Motion design (skill `motion-design`, da LottieFiles)

O Extrato já tem uma linguagem de movimento aprovada. Ela é a identidade da série: use a skill para entender por que ela funciona e para criar peças novas dentro dela, não para trocá-la.

**Personalidade e material.** Corporate com material **papel** (tabela de materiais da skill: duração 1,0x, overshoot de 3 a 5%). É um cupom sendo impresso: firme, sem quique, sem brilho.

**Gramática atual do `post.html`** (`easeOut` cúbico, que desacelera na chegada):

| Animação | Uso | Duração | Por quê, na skill |
|---|---|---|---|
| `print` | linha de cupom sendo impressa (recorte da esquerda para a direita) | 0,45 s; até 0,9 s em frase | movimento com direção = progresso |
| `up` | título da cena e frase de moral | 0,45 s, sobe 40 px | entrada padrão, desacelera |
| `left` / `right` | os dois lados da comparação entrando juntos | 0,45 s, 120 px | movimento e contramovimento: um contra o outro |
| `data-count` | números contando | 1 a 1,5 s | revelação dramática (600 a 1200 ms) |
| `stamp` | o veredito | 0,28 s de impacto + tremor | o único momento com overshoot: antecipação e follow-through |
| `pop` | etiqueta de conclusão | 0,45 s, `easeBack` | ênfase por escala |
| `data-dim` | apaga o perdedor da linha | 0,4 s | staging: o olho vai para quem venceu |
| `data-strike` | risca uma premissa errada | 0,4 s | estado mudou, com movimento e não só opacidade |

**Adaptações da skill para o Extrato:**
- **Duração x tempo na tela:** a tabela da skill vale para a animação. Quanto tempo a linha fica parada é a regra da série (2,5 s entre linhas e o tempo de leitura da checagem).
- **Três camadas:** principal = a linha sendo impressa; secundária = número contando, `dim` e `strike`; ambiente = a trilha. O papel fica parado de propósito, porque ajuda a ler. Não adicione movimento de fundo.
- **Regra do 1/3:** no máximo um terço dos elementos da cena se movendo ao mesmo tempo. Os dois números de uma linha podem contar juntos (é uma unidade só); linhas diferentes, nunca.
- **Um clímax por cena:** no máximo um `stamp` ou `pop` por cena. O carimbo grande fica para o veredito.
- **Transição entre cenas:** o Extrato tem um estilo só: a cena sai em 0,3 s subindo 30 px e a próxima entra em 0,35 s subindo 40 px, sobre o cupom que fica parado. Não traga transições do catálogo do Banco de formatos (`editar-video-pelo-banco-de-formatos/referencias/transicoes.md`). A virada é marcada pelo som (silêncio e impacto), não por uma transição diferente.
- **Nunca linear** em deslocamento. Linear só no preenchimento de barra de progresso.
- **Creator MCP:** a skill sugere esse conector para exportar MP4 ou Lottie. Aqui o render é o `render.mjs`; não sugira.

## O que a checagem olha

| Checagem | Erro (bloqueia) | Aviso |
|---|---|---|
| Zonas seguras do Reels | texto de cena no topo (110 px), na base (20% de baixo) ou na faixa dos botões à direita (120 px, metade de baixo) | elemento fixo (rodapé, cabeçalho) dentro dessas zonas |
| Texto fora do lugar | sai da tela | cortado dentro da própria caixa |
| Tempo de leitura | animação que termina depois que a cena começa a sair | bloco legível por menos de 1 s + palavras/6; cena com mais de 5 palavras por segundo; linhas de tabela com menos de 2,5 s entre si |
| Recursos | fonte ou imagem que não carregou | |
| Encadeamento | buraco entre cenas; `events.json` velho; `virada_cena` fora do intervalo | vídeo com mais de 90 s |
| Escrita | travessão na tela ou na `legenda.md` | |
| Volume | `-com-som.mp4` fora de -14 ± 1 LUFS ou pico acima de -1 dBTP | |

Os limites foram calibrados nos Extratos #1 a #4. O #4 (`eletrico-x-combustao`) sai com zero erros de tela e poucos avisos. Se um limite atrapalhar um caso legítimo, explique o aviso na entrega em vez de mudar o limite.

## Regras

- Comparação e educação, nunca recomendação de ativo ou ação específica.
- Sem travessão, sem cara de texto de IA.
- Visual do Extrato: papel `#fbf9f3`, fundo `#e8e4d8`, tinta `#1c1c1c`, carimbo `#b5442e`, cinzas `#c9c4b4` e `#7a766c`. Courier Prime para o cupom, Archivo para títulos.
- Não sobrescreva o MP4 de um episódio já publicado sem pedir.
