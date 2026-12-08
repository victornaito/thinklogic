# Galeria de edição

Um clipe curto (9:16, 2 a 4 s) de cada elemento, efeito e transição que os planos citam. No plano, use o código: `ref: galeria #orbita`.

- Galeria interativa (todos tocando, busca e filtro): `index.html` (abrir no navegador ou pelo artefato publicado).
- Gravar de novo: `node gravar.mjs` (todos) ou `node gravar.mjs --ids orbita,checklist`. Depois, `node indice.mjs` refaz este arquivo.
- Pessoa, números e manchetes nos clipes são de exemplo. Regras de uso e acabamento: `../referencias/elementos-visuais.md` e `../referencias/transicoes.md`.

## Elementos

| Clipe | Nome e código | Quando | Feito com |
|---|---|---|---|
| <img src="clipes/card-rosto.gif" width="135" alt="Card ao lado do rosto"> | **Card ao lado do rosto**<br>`#card-rosto` | um dado ou conceito enquanto você fala, sem tirar o rosto da tela | Remotion (overlay) ou CapCut: modelo de texto + forma |
| <img src="clipes/tabela-lateral.gif" width="135" alt="Tabela lateral"> | **Tabela lateral**<br>`#tabela-lateral` | comparação A x B com 2 a 4 linhas | Remotion (componentes do Extrato: .row, data-count) |
| <img src="clipes/numero-contando.gif" width="135" alt="Número contando"> | **Número contando**<br>`#numero-contando` | o número que é a notícia do vídeo; conta de 0 até ele em 0,8 a 1,2 s | Remotion data-count; CapCut: modelo de número |
| <img src="clipes/print-destaque.gif" width="135" alt="Print com destaque"> | **Print com destaque**<br>`#print-destaque` | prova real: extrato, fatura, notícia; zoom no campo e círculo desenhando | CapCut Highlight / PASRAH; sem CapCut: Remotion |
| <img src="clipes/tela-dividida.gif" width="135" alt="Tela dividida"> | **Tela dividida**<br>`#tela-dividida` | rosto em cima e prova embaixo: dado, print, B-roll ou animação; padrão do Instagram | Remotion com recorte no rosto; formatos placar, dois-caminhos, tela-pip |
| <img src="clipes/ab-lado-a-lado.gif" width="135" alt="A x B lado a lado"> | **A x B lado a lado**<br>`#ab-lado-a-lado` | comparação direta entre duas escolhas; rosto pequeno no meio ou ausente | Remotion; formatos placar, dois-caminhos |
| <img src="clipes/rosto-reacao.gif" width="135" alt="Rosto + reação"> | **Rosto + reação**<br>`#rosto-reacao` | comentar notícia ou print de rede social; o rosto fica com 60% da tela | CapCut sobreposição; formato noticia |
| <img src="clipes/animacao-contexto.gif" width="135" alt="Animação de contexto"> | **Animação de contexto**<br>`#animacao-contexto` | conceito ou conta que vídeo nenhum mostra; cada parte entra na palavra que a cita | Remotion + motion-design, sincronizada com a fala |
| <img src="clipes/preso-ao-corpo.gif" width="135" alt="Elemento preso ao corpo"> | **Elemento preso ao corpo**<br>`#preso-ao-corpo` | opcional: gesto que faz parte da mensagem (apontar o número); exige motion tracking | rastrear.py + Seguir (efeitos-video-dinamico) |
| <img src="clipes/broll-relampago.gif" width="135" alt="B-roll relâmpago"> | **B-roll relâmpago**<br>`#broll-relampago` | 0,4 a 0,8 s de vídeo de apoio entre duas frases, para mostrar o objeto real | plano de imagens e vídeos; CapCut corte seco |
| <img src="clipes/punch-in.gif" width="135" alt="Punch-in"> | **Punch-in**<br>`#punch-in` | ênfase numa frase; o take seguinte entra 110 a 120% mais fechado, sem animação | etapa 4 (câmera); CapCut: escala no corte |
| <img src="clipes/speed-ramp.gif" width="135" alt="Speed ramp"> | **Speed ramp**<br>`#speed-ramp` | B-roll em movimento: acelera no meio e volta ao normal no detalhe | etapa 4 (câmera); CapCut: Velocidade > Curva |
| <img src="clipes/carimbo.gif" width="135" alt="Carimbo ou selo"> | **Carimbo ou selo**<br>`#carimbo` | o veredito do vídeo batendo na tela, uma vez só | Extrato data-a="stamp"; CapCut Fast Swoosh Pop |
| <img src="clipes/palavra-chave.gif" width="135" alt="Palavra-chave na tela"> | **Palavra-chave na tela**<br>`#palavra-chave` | a palavra que você quer que fique; 0,8 a 1,2 s, sem mexer no vídeo | CapCut texto + animação Pop; Remotion |

## Efeitos

| Clipe | Nome e código | Quando | Feito com |
|---|---|---|---|
| <img src="clipes/orbita.gif" width="135" alt="Órbita"> | **Órbita** (efeito 01)<br>`#orbita` | apresentar o conjunto do trabalho ou dos resultados; gancho ou payoff | efeitos-video-dinamico #01 (precisa de recorte e prints) |
| <img src="clipes/parede-posts.gif" width="135" alt="Parede de posts"> | **Parede de posts** (efeito 02)<br>`#parede-posts` | volume e constância: "postei todo dia", "100 vídeos" | efeitos-video-dinamico #02 (recorte) |
| <img src="clipes/dentro-app.gif" width="135" alt="Dentro do app"> | **Dentro do app** (efeito 03)<br>`#dentro-app` | passo a passo numa ferramenta: "é só soltar aqui" | efeitos-video-dinamico #03 |
| <img src="clipes/saindo-tela.gif" width="135" alt="Saindo da tela"> | **Saindo da tela** (efeito 04)<br>`#saindo-tela` | quebra de expectativa no gancho: você "pula" para fora do quadro | efeitos-video-dinamico #04 (recorte) |
| <img src="clipes/zoom-digital.gif" width="135" alt="Zoom digital"> | **Zoom digital** (efeito 05)<br>`#zoom-digital` | tempero: palavra de impacto, verbo-chave ou número; pode repetir | efeitos-video-dinamico #05; CapCut Zoom Lens |
| <img src="clipes/mockup-celular.gif" width="135" alt="Mockup de celular"> | **Mockup de celular** (efeito 06)<br>`#mockup-celular` | conversa, notificação, resultado no app | efeitos-video-dinamico #06 |
| <img src="clipes/checklist.gif" width="135" alt="Checklist"> | **Checklist** (efeito 07)<br>`#checklist` | lista e passos: "1, 2, 3", "é só isso, isso e isso" | efeitos-video-dinamico #07; formato lista-revelada |
| <img src="clipes/mural-manchete.gif" width="135" alt="Mural de manchete"> | **Mural de manchete** (efeito 08)<br>`#mural-manchete` | afirmação forte, notícia, "todo mundo está falando disso" | efeitos-video-dinamico #08 (recorte) |
| <img src="clipes/corte-zoom.gif" width="135" alt="Corte no zoom"> | **Corte no zoom** (efeito 09)<br>`#corte-zoom` | tempero de transição: mudança de assunto, "agora…" | efeitos-video-dinamico #09; CapCut Pull In |
| <img src="clipes/grafico-subindo.gif" width="135" alt="Gráfico subindo"> | **Gráfico subindo** (efeito 10)<br>`#grafico-subindo` | crescimento, juros compostos, antes e depois | efeitos-video-dinamico #10 (recorte) |
| <img src="clipes/revelacao.gif" width="135" alt="Revelação"> | **Revelação** (efeito 11)<br>`#revelacao` | bastidor: "como eu fiz", o processo por trás | efeitos-video-dinamico #11 |
| <img src="clipes/chroma-key.gif" width="135" alt="Chroma key"> | **Chroma key** (efeito 12)<br>`#chroma-key` | produto, site, oferta ou link atrás de você | efeitos-video-dinamico #12 (recorte) |
| <img src="clipes/recorte-papel.gif" width="135" alt="Recorte de papel"> | **Recorte de papel** (efeito 13)<br>`#recorte-papel` | tom leve, quebra de ritmo, humor | efeitos-video-dinamico #13 (recorte) |
| <img src="clipes/rabisco-vivo.gif" width="135" alt="Rabisco vivo"> | **Rabisco vivo** (efeito 14)<br>`#rabisco-vivo` | "olha isso", conquista, ênfase pessoal | efeitos-video-dinamico #14 (recorte) |
| <img src="clipes/vertigem.gif" width="135" alt="Vertigem"> | **Vertigem** (efeito 15)<br>`#vertigem` | pergunta provocativa, choque, tensão antes da virada | efeitos-video-dinamico #15 (recorte) |
| <img src="clipes/capa-revista.gif" width="135" alt="Capa de revista"> | **Capa de revista** (efeito 16)<br>`#capa-revista` | autoridade, título do assunto, apresentação | efeitos-video-dinamico #16 (recorte) |
| <img src="clipes/letra-vidro.gif" width="135" alt="Letra de vidro"> | **Letra de vidro** (efeito 17)<br>`#letra-vidro` | uma palavra-tema única atrás de você: "JUROS", "RESERVA" | efeitos-video-dinamico #17 (recorte) |

## Transições

| Clipe | Nome e código | Quando | Feito com |
|---|---|---|---|
| <img src="clipes/corte-seco.gif" width="135" alt="Corte seco"> | **Corte seco**<br>`#corte-seco` | a maioria das trocas; zero quadros | CapCut: só cortar; ffmpeg concat |
| <img src="clipes/jump-cut.gif" width="135" alt="Jump cut"> | **Jump cut**<br>`#jump-cut` | tirar pausas da fala; alterne com punch-in para não parecer pulo | etapa 1 (cortes) |
| <img src="clipes/j-cut.gif" width="135" alt="J-cut e L-cut"> | **J-cut e L-cut**<br>`#j-cut` | J: a voz da próxima cena entra antes da imagem; L: a voz continua sobre a imagem nova | CapCut: separar áudio e deslocar |
| <img src="clipes/match-cut.gif" width="135" alt="Match cut"> | **Match cut**<br>`#match-cut` | antes e depois, A x B, "um ano depois": forma igual nos dois planos | gravação planejada + corte seco |
| <img src="clipes/empurrar.gif" width="135" alt="Empurrar"> | **Empurrar**<br>`#empurrar` | troca de tópico ou item de lista; sempre na mesma direção | CapCut Push; @remotion/transitions slide; ffmpeg xfade slideleft |
| <img src="clipes/exchange.gif" width="135" alt="Exchange (troca)"> | **Exchange (troca)**<br>`#exchange` | antes x depois, A x B, entrada de print | CapCut Exchange; Remotion |
| <img src="clipes/zoom-in.gif" width="135" alt="Zoom in (transição)"> | **Zoom in (transição)**<br>`#zoom-in` | re-gancho, revelar um número, entrar no detalhe do print | CapCut Zoom In / Pull In; xfade zoomin |
| <img src="clipes/desfocado-cruzado.gif" width="135" alt="Desfocado cruzado"> | **Desfocado cruzado**<br>`#desfocado-cruzado` | passagem de tempo, tom reflexivo, entrada no CTA final | CapCut Blur; xfade fade + boxblur |
| <img src="clipes/fade-preto.gif" width="135" alt="Fade para preto"> | **Fade para preto**<br>`#fade-preto` | antes da virada ("mas…") e no fim; 0,5 s com silêncio | CapCut Fade to Black; xfade fadeblack |
| <img src="clipes/apagamento.gif" width="135" alt="Apagamento lateral"> | **Apagamento lateral**<br>`#apagamento` | narrativa passo a passo: "primeiro… depois…" | CapCut Wipe; xfade wiperight |
| <img src="clipes/apagamento-diagonal.gif" width="135" alt="Apagamento diagonal"> | **Apagamento diagonal**<br>`#apagamento-diagonal` | revelação controlada de tabela ou gráfico | CapCut Diagonal Wipe; xfade diagtl |
| <img src="clipes/revelar-meio.gif" width="135" alt="Revelar (abre ao meio)"> | **Revelar (abre ao meio)**<br>`#revelar-meio` | o payoff: o resultado da conta, o "uau" do vídeo | CapCut Open; xfade vertopen |
| <img src="clipes/virar-pagina.gif" width="135" alt="Virar página"> | **Virar página**<br>`#virar-pagina` | séries e capítulos: "Extrato #5", "parte 2" | CapCut Page Turn; Remotion |
| <img src="clipes/falha.gif" width="135" alt="Falha (glitch)"> | **Falha (glitch)**<br>`#falha` | uma vez por vídeo: quebrar uma crença, erro na conta | CapCut Glitch; Remotion |
| <img src="clipes/persianas.gif" width="135" alt="Persianas"> | **Persianas**<br>`#persianas` | revelação lenta de uma lista | CapCut Blinds; xfade hlslice |
