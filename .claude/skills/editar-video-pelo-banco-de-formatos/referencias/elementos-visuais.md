# Elementos visuais · edição profissional no vídeo todo

Tela dividida, animações de contexto, cards, tabelas, gráficos, listas, motion tracking, B-roll, transições e som não são só do hook: valem **do primeiro ao último segundo**. O hook é o trecho mais denso; o resto do vídeo mantém o ritmo com uma cadência menor e re-ganchos.

## Galeria visual: nome + clipe de cada item

Todo elemento, efeito e transição citado aqui tem um clipe curto (2 a 4 s, 9:16, com o nome e o código no rodapé) em `galeria/clipes/<código>.gif`, listados em `galeria/README.md`. A galeria interativa (`galeria/index.html`, publicada como artefato privado do Victor: https://claude.ai/artifact/3gp9FAWqEhf3gw1tYKcKRM) toca todos em loop, com busca e filtro.

- No plano, todo item visual leva o código: `ref: galeria #orbita`. Quem lê o plano abre o GIF e sabe exatamente o que vai entrar.
- No `02-plano/plano.md`, a coluna "Elemento" traz o nome e o código; a contact sheet da etapa 2 pode trazer o GIF ao lado do beat.
- Item novo na biblioteca entra com demo em `galeria/demos.js` e clipe gravado por `node galeria/gravar.mjs --ids <código>`. Sem clipe, não entra.
- Os clipes mostram o movimento com uma pessoa ilustrada e números de exemplo; o vídeo final usa o Victor recortado, dados reais e o acabamento da receita.

## A referência escolhida manda

1. A **receita do formato** escolhido no Banco de formatos (`edicao/mapa-de-edicao.json`: camadas, beats, ritmo, elementos) é a base de cada beat do vídeo inteiro.
2. Esta biblioteca **completa** a receita onde ela não diz nada, sem quebrar o estilo dela (ex.: o `pb-impacto` não ganha card colorido; o `extrato` não ganha B-roll).
3. Se o Victor mandou uma referência própria, ela tem o mesmo peso da receita: mapeie os elementos dela primeiro.

No plano (etapa 2), cada beat diz qual elemento entra e de onde ele vem: "receita" ou "biblioteca".

## Densidade ao longo do vídeo

| Trecho | Curto (Reels, TikTok, Shorts) | Longo (YouTube) |
|---|---|---|
| Hook | mudança a cada 0,7 a 1,2 s até 3 s (`hook.md`) | a cada 1 a 2 s nos primeiros 15 s; teaser |
| Desenvolvimento | um elemento novo a cada 2 a 4 s; tela dividida ou animação de contexto para cada dado ou conceito | a cada 4 a 8 s; capítulos com card de abertura; tela dividida e animação para cada conceito |
| Re-gancho | entre 40 e 60% da duração: elemento que ainda não apareceu + som | a cada 60 a 90 s: card de capítulo, pergunta nova, teaser do que vem |
| Payoff | o elemento mais forte guardado para cá (revelação, carimbo, gráfico final) | o mesmo, mais um resumo em lista ao lado do rosto |
| CTA | rosto em tela cheia, limpo, com o pedido escrito | rosto + card do próximo vídeo |

Respiro: depois de 2 ou 3 elementos seguidos, volte ao rosto em tela cheia por 2 a 3 s. O rosto é o que gera confiança.

## Tela dividida (padrão forte no Instagram)

Em vídeo curto (e também no longo), a tela dividida é um padrão de primeira linha, no hook e no meio do vídeo: o rosto mantém a confiança e a outra metade entrega a prova ao mesmo tempo, sem tirar o Victor da tela.

| Variação | Layout 1080x1920 | Quando |
|---|---|---|
| **Rosto em cima, prova embaixo** | metade de cima: rosto (recorte centrado no rosto rastreado); metade de baixo: print, gráfico, tabela ou B-roll | hook e explicação de dado; a mais usada |
| **Prova em cima, rosto embaixo** | invertida | quando a prova é o gancho (o print abre o vídeo) |
| **A x B lado a lado** | duas colunas de 540 px, cada uma com um lado da comparação; rosto pequeno em círculo no centro ou ausente | comparação (formatos `placar`, `dois-caminhos`) |
| **Rosto + reação** | rosto ocupando 60% e um quadro menor com o que ele comenta | notícia, print de rede social (formato `noticia`) |

**O que vai na outra metade:**
- **Vídeo** (o esperado): B-roll, gravação de tela, print sendo rolado, o objeto real. Sai do plano de imagens e vídeos.
- **Animação que contextualiza e exemplifica**: quando o assunto é um conceito, uma conta ou uma comparação que vídeo nenhum mostra bem. Exemplos:
  - a conta montando passo a passo (preço − entrada = financiado, com os números entrando);
  - linha do tempo com os anos e o dinheiro crescendo (juros compostos);
  - duas pilhas de moedas ou barras crescendo lado a lado (A x B);
  - ícones explicando o mecanismo (a locadora compra com desconto → aluga → revende);
  - mapa ou termômetro (preço por estado, inflação esquentando);
  - recibo ou extrato sendo impresso linha a linha (gramática do Extrato).
  Feita em Remotion na identidade de movimento da marca (`motion-design`), sincronizada com a fala: cada parte da animação entra na palavra que a cita.
- Regra prática: se dá para **filmar**, vídeo; se precisa **explicar**, animação; se é **prova**, print ou gravação de tela.

Regras:
- Divisão com linha fina (4 px) dourada `#c9a961` ou sem linha, com a prova sobre fundo `#0a0a0a`.
- O recorte da metade do rosto fica centrado no rosto. Se o Victor se mexe bastante, use o rastreio para o recorte acompanhar; com ele parado, a posição fixa basta.
- Texto do hook na emenda das duas metades ou no terço de cima, nunca nos 20% de baixo.
- Entra com o hook ou com o dado e dura enquanto a prova precisa ser lida (2 a 8 s); depois volta para o rosto em tela cheia para respirar. Dá para voltar a ela várias vezes no vídeo, sempre com a mesma variação.

## Motion tracking (rosto, mãos, corpo)

**Opcional, decidido vídeo a vídeo.** No hook e no resto do vídeo pode ser uma boa opção, mas não é obrigatório: muitos trechos funcionam melhor sem ele. No plano, diga se usa ou não e por quê, em uma linha.

Vale usar quando:
- o Victor se mexe no quadro (anda, inclina, gesticula muito) e o zoom ou a tela dividida perderiam o rosto;
- o gesto é parte da mensagem (aponta para o número, conta nos dedos);
- um elemento precisa ficar colado no corpo por vários segundos.

Não precisa quando:
- câmera e pessoa estão paradas: posição fixa tirada do quadro de referência dá o mesmo resultado;
- o hook é prova em tela cheia (print, gráfico, manchete) ou tela dividida com enquadramento estável;
- o elemento aparece por menos de 1 s.

Quando usado, o vídeo é rastreado com `efeitos-video-dinamico/scripts/rastrear.py`, só nas partes e nos trechos necessários:

| Uso | Parte | Exemplo |
|---|---|---|
| Zoom e punch-in que seguem o rosto | `rosto.centro` | o zoom do hook não perde o rosto se ele se mexer |
| Card ou tabela ao lado do rosto | `rosto.caixa` | o card fica sempre a 40 px da orelha, mesmo andando |
| Texto ou número preso à mão | `mao.direita.indicador` | ele aponta e "R$ 28.850" aparece na ponta do dedo |
| Círculo ou seta no gesto | `mao.*.palma` | mostra 3 dedos e cada dedo ganha um item da lista |
| Elemento no ombro ou atrás da pessoa | `corpo.centro_ombros` + recorte | título atrás da cabeça (com o recorte do fundo) |
| Tela dividida estável | `rosto.caixa` | a metade do rosto acompanha o rosto |

Planeje no roteiro os gestos que vão receber elemento ("aqui você aponta para cima à direita"), para o Victor gravar sabendo. Gesto pensado rende mais que tracking em gesto aleatório.

## Biblioteca de elementos

No hook: 2 ou 3 no curto, 4 a 6 no longo. No resto do vídeo: ver "Densidade ao longo do vídeo". Nunca o mesmo elemento duas vezes seguidas.

| Elemento | Galeria | Como fica | Feito com |
|---|---|---|---|
| Card ao lado do rosto | #card-rosto | rosto no terço esquerdo, card com o dado ocupando o resto | Remotion (overlay com alpha) ou CapCut: modelos de texto + forma |
| Tabela lateral | #tabela-lateral | 2 colunas A x B entrando linha a linha ao lado do rosto | Remotion; base: componentes do Extrato (`.row`, `data-count`) |
| Número contando | #numero-contando | o valor sobe de 0 até o número final em 0,8 a 1,2 s | Remotion `data-count`, efeito "Gráfico subindo" |
| Gráfico subindo | #grafico-subindo | linha ou barras crescendo, com o ponto final destacado | `efeitos-video-dinamico`: Gráfico subindo |
| Lista revelada | #checklist | itens entrando um a um, com check | `efeitos-video-dinamico`: Checklist; formato `lista-revelada` |
| Print com destaque | #print-destaque | print real, zoom no campo, círculo vermelho desenhando | CapCut Highlight / PASRAH; `sem-capcut.md` |
| Manchete | #mural-manchete | recorte de notícia entrando torto, com sombra | `efeitos-video-dinamico`: Mural de manchete; formato `noticia` |
| Mockup de celular | #mockup-celular | o app dentro de um celular que entra girando | `efeitos-video-dinamico`: Mockup de celular / Dentro do app |
| Tela dividida | #tela-dividida, #ab-lado-a-lado, #rosto-reacao | rosto em cima e prova embaixo, ou A x B lado a lado (ver seção acima) | Remotion com recorte centrado no rosto (fixo ou rastreado); formatos `placar`, `dois-caminhos`, `tela-pip` |
| Animação de contexto | #animacao-contexto | a ideia explicada visualmente (conta montando, linha do tempo, ícones do mecanismo), em tela cheia ou na metade da tela dividida | Remotion + `motion-design`, sincronizada com a fala |
| Elemento preso ao corpo (opcional) | #preso-ao-corpo | número na ponta do dedo, card que acompanha o rosto | motion tracking (`rastrear.py` + `Seguir`), só se o vídeo pedir |
| B-roll relâmpago | #broll-relampago | 0,4 a 0,8 s de vídeo de apoio entre duas frases | plano de imagens e vídeos |
| Punch-in e speed ramp | #punch-in, #speed-ramp | zoom seco no rosto; aceleração no B-roll | etapa 4 (câmera) |
| Carimbo ou selo | #carimbo | o veredito batendo na tela | Extrato `stamp`; CapCut Fast Swoosh Pop |
| Palavra-chave na tela | #palavra-chave | uma palavra da fala, grande, 0,8 a 1,2 s, sem mexer no vídeo | CapCut texto + Pop; Remotion |

## Efeitos do Claude (skill `efeitos-video-dinamico`)

Os 17 efeitos da skill `efeitos-video-dinamico` também fazem parte desta biblioteca. Ficha completa (gatilho na fala, duração, prompt-base, implementação em Remotion) em `.claude/skills/efeitos-video-dinamico/referencias/catalogo-efeitos.md`. Aqui está o uso na marca. ✂ = precisa do fundo removido. **Pesado** muda a tela inteira e conta na densidade; **tempero** é rápido e pode repetir.

| # | Efeito | Galeria | Peso | Use quando | Na marca |
|---|---|---|---|---|---|
| 01 | Órbita ✂ | #orbita | pesado | apresentar o conjunto: "todos os Extratos", "os 5 carros que comparei" | prints reais da série girando; nada de ícones genéricos |
| 02 | Parede de posts ✂ | #parede-posts | pesado | volume e constância: "4 episódios", "anotei 12 meses de gasto" | capas reais da série; nunca mockup inventado |
| 03 | Dentro do app | #dentro-app | pesado | passo a passo numa ferramenta (planilha, app do banco, simulador) | interface neutra, sem logo de banco ou corretora |
| 04 | Saindo da tela ✂ | #saindo-tela | pesado | gancho com quebra de expectativa | moldura creme fina, fundo #0a0a0a |
| 05 | Zoom digital | #zoom-digital | tempero | palavra de impacto ou número | 1,15 a 1,3x, seco, centrado no rosto |
| 06 | Mockup de celular | #mockup-celular | pesado | conversa, notificação, resultado no app | bolhas creme e dourado; texto real, curto |
| 07 | Checklist | #checklist | pesado | lista de passos ou critérios | check dourado, caixa #0a0a0a a 85% |
| 08 | Mural de manchete ✂ | #mural-manchete | pesado | notícia, dado do momento | recortes de manchetes reais com fonte e data |
| 09 | Corte no zoom | #corte-zoom | tempero | mudança de assunto ("agora…") | no máximo 2 por vídeo |
| 10 | Gráfico subindo ✂ | #grafico-subindo | pesado | juros compostos, crescimento, antes e depois | linha dourada, área a 14%, valor final com fonte |
| 11 | Revelação | #revelacao | pesado | bastidor: "como eu fiz a conta" | a planilha ou o roteiro de verdade |
| 12 | Chroma key ✂ | #chroma-key | pesado | link, material gratuito, página | só material próprio do Victor |
| 13 | Recorte de papel ✂ | #recorte-papel | pesado | tom leve, quebra de ritmo | papel kraft, contorno branco, 8 qps; raro em vídeo de dados |
| 14 | Rabisco vivo ✂ | #rabisco-vivo | pesado | ênfase pessoal, "olha isso" | traço creme ou dourado, 1 ou 2 rabiscos, nunca a tela cheia |
| 15 | Vertigem ✂ | #vertigem | pesado | pergunta provocativa antes da virada | linhas douradas, sem cor extra |
| 16 | Capa de revista ✂ | #capa-revista | pesado | título do episódio, autoridade, payoff | vermelho #ff0030 ou da série; chamadas reais |
| 17 | Letra de vidro ✂ | #letra-vidro | pesado | palavra-tema única ("JUROS", "RESERVA") | Bricolage 800, creme translúcido com contorno |

Regras de uso:
- A receita escolhida continua mandando: no `pb-impacto` só entram os que funcionam em preto e branco; no `extrato` nenhum deles (a série tem gramática própria).
- No máximo 3 efeitos pesados num Reel de 60 s, nunca dois iguais, nunca dois pesados colados (deixe 4 s ou um tempero entre eles).
- Efeitos ✂ pedem recorte do fundo (`efeitos-video-dinamico`, etapa de recorte); conte esse tempo no plano.
- A versão original de alguns efeitos usa neon, roxo e brilho. Na marca, troque sempre pela paleta abaixo.

## Tratamento profissional (sem cara de IA)

O que denuncia "feito por IA" não é a ferramenta, é a falta de decisão: tudo brilhando, tudo centralizado, tudo com a mesma importância. O padrão aqui é o de um estúdio de motion: poucas escolhas, repetidas com rigor.

**Cor**
- Paleta da marca e nada mais: fundo #0a0a0a, creme #f2ede0, dourado #c9a961, vermelho #ff0030 (série Extrato: a paleta do cupom). Proporção 60/30/10: fundo, texto, destaque.
- Vermelho só para o que é negativo ou urgente (custo, perda, erro), uma vez por tela. Dourado só para o número ou a palavra que importa.
- Nada de gradiente roxo e azul, neon, brilho (glow) em volta de texto, arco-íris ou cor "por enfeite".

**Tipografia**
- Duas fontes por vídeo: Bricolage Grotesque para título e número, Work Sans para apoio (JetBrains Mono só em fonte de dado e legenda técnica).
- Números com algarismos tabulares (não "dançam" ao contar), formato brasileiro (R$ 28.850), unidade junto.
- Peso contrastando: título 700 a 800, apoio 400 a 500. Nada de texto todo em maiúsculas com espaçamento largo, nada de itálico decorativo.

**Composição**
- Grade com margem fixa (64 px em 1080) e alinhamento à esquerda; centralizar só a palavra única ou o carimbo.
- Um foco por tela. Se tem número, ele é o maior elemento; o resto diminui.
- Respeite as zonas seguras do Reels e deixe ar: um card ocupa no máximo 40% da tela.

**Movimento** (detalhe na skill `motion-design`)
- Entrada desacelerando, saída acelerando, nunca linear em deslocamento; elementos em sequência com 60 a 120 ms entre eles, o principal primeiro.
- Um tipo de entrada por vídeo, repetido. Nada de quique exagerado, rotação 3D gratuita ou tudo tremendo.

**Textura e acabamento**
- Grão de filme leve (3 a 5%) por cima de animação e de imagem gerada: tira o aspecto plástico e casa com o vídeo filmado.
- Sombras curtas e duras (deslocamento de 2 a 4 px, 30 a 40% de preto) em vez de sombras grandes e borradas.
- Bordas com raio pequeno (4 a 8 px) e consistente. Nada de vidro fosco em tudo (glassmorphism), nada de contorno brilhante.
- Imperfeição controlada onde o formato pede mão humana: rabisco, recorte de papel em 8 qps, carimbo levemente torto.

**Imagem e vídeo gerados**
- Print real, foto real do Victor e gravação de tela vêm antes de qualquer imagem gerada.
- Imagem gerada nunca leva texto, logo, mão em primeiro plano ou rosto que finja ser alguém real. Texto e números entram depois, na edição.
- Depois de gerar: confira mãos, dedos, reflexos, placas e texto escondido; ajuste a cor para a paleta (ou o filtro do vídeo a 20 a 40%), aplique o grão e corte para a composição. Imagem gerada sem tratamento não entra.
- Nada de ícone 3D brilhante, emoji como ícone, robô, cérebro com circuito ou "dinheiro voando" de banco de imagem.

**Conferência antes de entregar (etapas 3 e 4)**
- [ ] Só cores da paleta; vermelho e dourado com função.
- [ ] Duas fontes; números tabulares e no formato brasileiro.
- [ ] Um foco por tela; alinhamento à esquerda numa grade.
- [ ] Um tipo de entrada repetido; nada linear em deslocamento.
- [ ] Grão aplicado em animação e imagem gerada; sombras curtas.
- [ ] Nenhum item das listas "nada de" acima.
- [ ] Todo item visual tem código da galeria no plano.
