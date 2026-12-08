# Elementos visuais · edição profissional no vídeo todo

Tela dividida, animações de contexto, cards, tabelas, gráficos, listas, motion tracking, B-roll, transições e som não são só do hook: valem **do primeiro ao último segundo**. O hook é o trecho mais denso; o resto do vídeo mantém o ritmo com uma cadência menor e re-ganchos.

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

| Elemento | Como fica | Feito com |
|---|---|---|
| Card ao lado do rosto | rosto no terço esquerdo, card com o dado ocupando o resto | Remotion (overlay com alpha) ou CapCut: modelos de texto + forma |
| Tabela lateral | 2 colunas A x B entrando linha a linha ao lado do rosto | Remotion; base: componentes do Extrato (`.row`, `data-count`) |
| Número contando | o valor sobe de 0 até o número final em 0,8 a 1,2 s | Remotion `data-count`, efeito "Gráfico subindo" |
| Gráfico subindo | linha ou barras crescendo, com o ponto final destacado | `efeitos-video-dinamico`: Gráfico subindo |
| Lista revelada | itens entrando um a um, com check | `efeitos-video-dinamico`: Checklist; formato `lista-revelada` |
| Print com destaque | print real, zoom no campo, círculo vermelho desenhando | CapCut Highlight / PASRAH; `sem-capcut.md` |
| Manchete | recorte de notícia entrando torto, com sombra | `efeitos-video-dinamico`: Mural de manchete; formato `noticia` |
| Mockup de celular | o app dentro de um celular que entra girando | `efeitos-video-dinamico`: Mockup de celular / Dentro do app |
| Tela dividida | rosto em cima e prova embaixo, ou A x B lado a lado (ver seção acima) | Remotion com recorte centrado no rosto (fixo ou rastreado); formatos `placar`, `dois-caminhos`, `tela-pip` |
| Animação de contexto | a ideia explicada visualmente (conta montando, linha do tempo, ícones do mecanismo), em tela cheia ou na metade da tela dividida | Remotion + `motion-design`, sincronizada com a fala |
| Elemento preso ao corpo (opcional) | número na ponta do dedo, card que acompanha o rosto | motion tracking (`rastrear.py` + `Seguir`), só se o vídeo pedir |
| B-roll relâmpago | 0,4 a 0,8 s de vídeo de apoio entre duas frases | plano de imagens e vídeos |
| Punch-in e speed ramp | zoom seco no rosto; aceleração no B-roll | etapa 4 (câmera) |
| Carimbo ou selo | o veredito batendo na tela | Extrato `stamp`; CapCut Fast Swoosh Pop |
