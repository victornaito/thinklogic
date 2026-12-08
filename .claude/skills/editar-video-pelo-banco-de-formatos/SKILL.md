---
name: "editar-video-pelo-banco-de-formatos"
description: "Ao editar um vídeo, oferece o seletor do Banco de formatos (busca, 5 em 5, formato próprio) e monta a edição pela receita mapeada, em 5 etapas com revisão (cortes, plano das animações, animações, câmera, efeitos sonoros), com elementos CapCut e direção de movimento pela skill motion-design."
---

# Editar vídeo pelo Banco de formatos

Use sempre que o pedido for editar, montar ou deixar dinâmico um vídeo (Reels, TikTok, Shorts, YouTube) de @victornaito.financas.

A edição acontece em etapas. **Cada etapa termina com uma entrega para revisão e só avança com o ok do Victor.** Nunca junte duas etapas numa resposta só e nunca pule a revisão, mesmo que a etapa pareça simples. Corrigir um corte depois do áudio pronto custa refazer tudo que veio depois dele.

```
0 FORMATO → 1 CORTES → 2 PLANO DAS ANIMAÇÕES → 3 ANIMAÇÕES → 4 CÂMERA → 5 EFEITOS SONOROS → FINAL
              ✓ revisão     ✓ revisão               ✓ revisão     ✓ revisão   ✓ revisão         ✓ revisão
```

## Controle das etapas

Na pasta do projeto do vídeo, mantenha `etapas.json`:

```json
{
  "video": "bruto.mp4",
  "formato": { "principal": "extrato", "alternativos": ["placar"] },
  "etapa_atual": 2,
  "etapas": {
    "1-cortes":            { "status": "aprovado", "versao": 2, "entrega": "01-cortes/v2.mp4", "notas": "tirar a gaguejada em 0:14" },
    "2-plano-animacoes":   { "status": "em_revisao", "versao": 1, "entrega": "02-plano/plano.md" },
    "3-animacoes":         { "status": "pendente" },
    "4-camera":            { "status": "pendente" },
    "5-efeitos-sonoros":   { "status": "pendente" }
  }
}
```

- Status: `pendente`, `em_andamento`, `em_revisao`, `aprovado`.
- Toda resposta de entrega começa com uma linha de progresso, por exemplo: `Etapa 2 de 5 · Plano das animações · v1 · aguardando sua revisão`.
- Ao retomar um projeto, leia `etapas.json` primeiro e continue de onde parou. Não refaça etapas aprovadas.
- Se uma etapa aprovada precisar mudar, volte a ela, gere nova versão e marque as etapas seguintes como `pendente` (diga quais serão refeitas antes de mexer).
- Guarde cada versão (`v1`, `v2`...). Não sobrescreva entregas já revisadas.

## Etapa 0 · Formato e receita

1. Antes de qualquer edição, mostre o seletor de formatos inline (show_widget) com todos os formatos do banco:
   - campo de texto que filtra ao digitar (nome, uso, proporção)
   - lista que mostra 5 itens e carrega mais 5 ao rolar (com botão Mostrar mais 5)
   - clique marca até 3: o primeiro é o principal, os outros alternativos
   - caixa Usar um formato próprio, fora do banco, com campo de descrição
   - botão que devolve a escolha ao chat com sendPrompt
2. Leia a receita dos formatos escolhidos em `edicao/mapa-de-edicao.json` do artefato Banco de formatos (slug b709000d-f5c3-42dd-b0a1-3fbc78940f1e, read_file) ou em `E:\Videos\Edicao\Investimentos\Referencias\_analise\mapa-de-edicao.json`. Não reanalise os vídeos de referência.
3. Formato próprio: rode a mesma análise no vídeo do usuário (ffprobe, cortes com scene detect, silêncio, LUFS, contact sheet), monte a receita no mesmo esquema e pergunte se salva no banco.
4. Crie `etapas.json` e resuma em 3 linhas o que a receita pede (ritmo, camadas, áudio). Siga para a etapa 1 só depois do ok.

## Etapa 1 · Cortes

**Objetivo:** a fala limpa e no ritmo da receita, sem nenhum efeito ainda.

- Transcreva com tempo por palavra. Se existir `teleprompter.txt` do roteiro, compare os trechos LER com a transcrição e aponte frase que faltou ou saiu diferente. Nos trechos SOLTO, confira só tempo, pontos tocados e a lista "não diga" (regras no `CLAUDE.md`); se passou do tempo, proponha o corte com o melhor pedaço.
- Remova silêncios, respirações longas, gaguejadas, frases repetidas e takes errados. Mantenha a melhor versão de cada frase.
- Ajuste o ritmo ao formato (ex.: corte seco a cada frase no `palavra-gif`, respiro maior no `extrato`).
- Use os cortes profissionais de `referencias/transicoes.md` (jump cut com punch-in, J-cut, L-cut, match cut). Nesta etapa só há cortes; transições visíveis entram no plano.
- Hook (`referencias/hook.md`): o quadro 0 já tem fala ou movimento (corte no primeiro fonema, sem respiração, sem vinheta antes). Confirme que o gancho está nos primeiros 1,5 s. Se a melhor frase de gancho está no meio do bruto, proponha trazê-la para o início.

**Entrega para revisão:**
- `01-cortes/vN.mp4` (só os cortes, áudio original)
- tabela de cortes: trecho removido, tempo no bruto, motivo
- duração final x duração alvo da receita

**O que pedir ao Victor:** "O texto ficou completo? Algum corte comeu palavra ou mudou o sentido? O gancho está certo?"

## Etapa 2 · Plano das animações

**Objetivo:** decidir *o que* entra na tela e *quando*, antes de produzir qualquer coisa. É a etapa mais barata para mudar de ideia.

- Divida o vídeo em beats pela receita (gancho, desenvolvimento, re-gancho, payoff, CTA).
- **Hook primeiro:** planeje o hook pelo `referencias/hook.md` antes do resto. É o trecho mais denso do vídeo: no curto, mudança visual a cada 0,7 a 1,2 s até o segundo 3, com prova na tela até 2 s; no YouTube, abertura fria, teaser com recortes do próprio vídeo, mapa em cards ao lado do rosto, vinheta só depois. Cada mudança com som. Passe o checklist do hook.
- **Elementos visuais no vídeo todo** (`referencias/elementos-visuais.md`): depois do hook, planeje os elementos de todos os beats até o CTA, na densidade de cada trecho (desenvolvimento, re-gancho, payoff, CTA). A receita do formato escolhido (ou a referência do Victor) é a base; a biblioteca só completa onde a receita não diz nada, sem quebrar o estilo dela. Em cada beat, anote o elemento e se veio da "receita" ou da "biblioteca". Cada elemento, efeito (incluindo os 17 da `efeitos-video-dinamico`) e transição vai com o código da galeria (`ref: galeria #orbita`), para o Victor ver o clipe em `galeria/clipes/` e saber o que vai entrar.
  - **Tela dividida** é padrão forte no curto, no hook e no meio do vídeo. A outra metade é vídeo (o esperado) ou uma **animação que contextualiza e exemplifica** a ideia (conta montando, linha do tempo, ícones do mecanismo): se dá para filmar, vídeo; se precisa explicar, animação; se é prova, print.
  - **Motion tracking** (rosto, mãos, corpo) é opcional e decidido vídeo a vídeo, no hook e no resto. Se usar, marque os elementos que seguem o corpo e o gesto que o Victor faz na gravação; se não, diga por quê em uma linha.
- Para cada beat, defina: tempo de entrada e saída, frase falada, elemento visual (camada da receita, texto na tela, dado, B-roll, overlay), item do kit CapCut ou componente Remotion, e o motivo em uma linha.
- Todo número na tela tem fonte. Liste a fonte no plano.
- **Plano de imagens e vídeos** (`referencias/plano-de-imagens.md`): para cada beat, decida se pede imagem ou vídeo; quando vídeo for melhor, sugira e traga 3 a 5 opções numeradas para o Victor escolher (ou ele manda a referência). Para cada beat que precisa de imagem, procure primeiro nas referências existentes (repositório, gerações anteriores do Higgsfield, prints e fotos do Victor). Só o que faltar vira imagem nova: Higgsfield (o Claude gera), ChatGPT ou InnerAI (o Claude escreve o prompt, o Victor gera). Inclua o orçamento em créditos. Nada é gerado antes do ok desta etapa.
- Regras de retenção: nada de 4 s sem mudança visual, re-gancho entre 40 e 60% da duração, payoff e CTA visíveis nos últimos 15%.
- Kit CapCut: para cada beat, escolha em `referencias/kit-capcut.md`, pelo nome exato, a fonte, o modelo de texto, a transição e o efeito sonoro, e um filtro para o vídeo todo. Prefira itens **Padrão**; **Moderação** no máximo uma vez; nunca **Evitar**. Item Pro sempre com o substituto gratuito ao lado.
- Transições: marque no plano as 2 a 4 trocas de bloco que ganham transição visível, com estilo, duração em quadros e som, pelo mapa "por momento do vídeo" de `referencias/transicoes.md`. O resto é corte seco.
- Direção de movimento (skill `motion-design`, ver "Motion design" abaixo): para cada beat, anote a emoção-alvo (o que a pessoa deve sentir) e o movimento principal (posição, escala, rotação ou opacidade). Na primeira vez, aplique a identidade de movimento da marca; se o formato pedir outra personalidade, proponha no plano.

**Entrega para revisão:** `02-plano/plano.md` com a tabela de beats, `02-plano/capcut.md` (lista por tempo do que aplicar no CapCut, no formato do fim de `kit-capcut.md`), `02-plano/imagens.md` (o que reaproveita, o que gera, prompts e custo), e uma contact sheet do vídeo cortado com os pontos de entrada marcados.

**O que pedir ao Victor:** "Os dados e textos estão certos? Tem beat sobrando ou faltando? Algum elemento não combina com o que você está falando? Aprova as imagens a reaproveitar, os prompts e o custo das novas? Qual opção de vídeo em cada beat?"

## Etapa 3 · Animações

**Objetivo:** produzir os elementos aprovados no plano, exatamente como descritos.

- Imagens primeiro: gere no Higgsfield as aprovadas (âncora antes das que dependem dela), peça ao Victor as de ChatGPT/InnerAI e os prints dele, recorte e faça upscale quando o plano pedir. Atualize `02-plano/imagens.md` com o caminho e o id de cada imagem.

- Overlays com alpha em Remotion (ProRes 4444 ou PNG sequence), na marca: fundo #0a0a0a, dourado #c9a961, creme #f2ede0, vermelho #ff0030; fontes Bricolage Grotesque, JetBrains Mono, Work Sans.
- Kit CapCut primeiro: itens do kit do formato, a lista `capcut_gratis_base` e o padrão de qualidade de `referencias/kit-capcut.md`. Itens Pro só quando o formato depende deles, avisando antes.
- **Onde a edição é feita, nesta ordem:**
  1. **CapCut no PC do Victor**, pelo controle de tela (ver "Executar e conferir no CapCut" abaixo). É sempre a primeira tentativa.
  2. **Só se o PC não for possível** (computador não conectado, controle de tela desligado ou recusado, CapCut ausente ou travando): a mesma edição em código, com os equivalentes de `referencias/sem-capcut.md`. Avise numa linha antes, dizendo o motivo. Não use o plano B por ser mais rápido.
  Nos dois caminhos o plano é o mesmo `02-plano/capcut.md` e a conferência item por item é obrigatória. Overlays em Remotion entram no CapCut como arquivos com alpha.
- Respeite as zonas seguras do Reels: nada importante nos 20% de baixo nem na faixa direita dos botões.
- Use só a estrutura da referência, nunca imagem, frase, personagem ou áudio de terceiros.
- Siga o "Tratamento profissional (sem cara de IA)" de `referencias/elementos-visuais.md`: paleta com função, duas fontes, grade, grão de 3 a 5%, sombras curtas, imagem gerada tratada antes de entrar. Passe a conferência do fim daquela seção antes de entregar.
- Antes de animar, carregue a skill `motion-design` e siga a identidade de movimento da marca: easing de entrada desacelerando, de saída acelerando, nunca linear em deslocamento, coreografia com o elemento principal entrando primeiro. Antes de entregar, passe o `reference/quality-checklist.md` dela em cada animação e o checklist de `referencias/transicoes.md` nas transições.

**Entrega para revisão:** prévia `03-animacoes/vN.mp4` (cortes + animações, em resolução reduzida se o render for pesado) e um still de cada animação, com a zona segura desenhada por cima.

**O que pedir ao Victor:** "Texto legível no celular? Algum número ou palavra errada? Timing de entrada e saída certo?"

## Etapa 4 · Câmera

**Objetivo:** dar movimento ao rosto e aos trechos sem animação.

- Rastreie rosto e mãos (`efeitos-video-dinamico/scripts/rastrear.py`) só quando o plano pediu motion tracking; confira o vídeo `--conferir` antes de usar. No CapCut, use o rastreamento do próprio app para os elementos aplicados lá.
- Punch-in e zoom digital nas frases de ênfase, zoom out no respiro, reenquadramento quando o rosto sai do centro.
- Alterne o registro: depois de um overlay pesado, volte para o rosto cru antes do próximo movimento.
- Correção de cor básica e consistência entre takes; depois, o filtro escolhido no plano (`kit-capcut.md`, seção 4), igual em todos os takes, com intensidade de 20 a 40%.
- Não aplique zoom em cima de uma animação que já tem movimento próprio.

**Entrega para revisão:** `04-camera/vN.mp4` e a lista de movimentos (tempo, tipo, intensidade).

**O que pedir ao Victor:** "Algum zoom está exagerado ou cortando a cabeça? O ritmo ficou cansativo em algum trecho?"

## Etapa 5 · Efeitos sonoros e mixagem

**Objetivo:** o áudio que sustenta a edição sem competir com a voz.

- Efeitos sonoros do CapCut pelos nomes de `kit-capcut.md`, seção 5.
- Toda transição visível tem som (whoosh, ruído de falha, silêncio antes da virada), 6 a 10 dB abaixo da voz, conforme `referencias/transicoes.md`.
- Efeitos sonoros casados com os eventos visuais (entrada de texto, contagem, corte, risco, impacto do payoff). Menos é mais: nem toda animação precisa de som.
- Trilha da receita (Epidemic Sound quando houver; sem áudio de terceiros).
- Mixagem: voz em -14 LUFS, pico -1 dBTP, trilha 18 a 26 dB abaixo da voz, duck da trilha sob a fala.

**Entrega para revisão:** `05-sons/vN.mp4` e a medição de loudness (LUFS integrado, pico) do arquivo.

**O que pedir ao Victor:** "Algum som está alto ou chato? A trilha atrapalha a fala em algum ponto?"

## Final · Exportação

- 1080x1920 30fps (YouTube 1920x1080). Corte, cor e áudio finais no CapCut quando o formato pedir.
- Checklist antes de entregar: zonas seguras livres, dado com fonte na tela, loudness dentro do alvo, primeiro quadro já em movimento, último quadro com CTA.
- Entregue o arquivo final, a capa (frame sugerido) e um rascunho de legenda. Marque tudo como `aprovado` em `etapas.json` só depois do ok final.

## Índice dos formatos (id: nome)

escada: Escada de valores. lista-revelada: Lista revelada. tabela-fixa: Tabela fixa sobre B-roll. extrato: Extrato comparativo. palavra-gif: Frase palavra a palavra com cenas. dois-caminhos: Dois caminhos animados. podcast: Corte estilo podcast. pb-impacto: P&B com frase de impacto. placar: Placar A x B com barras. trailer: Trailer cinematográfico. tipografia: Tipografia cinética. prova: História com prova na tela. pilares: Explicador com pilares. grafico-corrida: Gráfico de corrida animado. noticia: Fala com recortes de notícia. tela-pip: Tutorial de tela com seu rosto. vinheta: Vinheta motion 16:9. yt-talking-cutaways: YouTube falando com recortes. yt-infografico-animado: YouTube infográfico sem rosto. yt-host-pip-dados: YouTube você no canto com dados. yt-colagem-recorte: YouTube colagem de recortes rasgados. yt-consultoria-quadro: Aulinha no quadro branco.

## Executar e conferir no CapCut (controle de tela)

Usado nas etapas 3, 4 e 5 quando o computador do Victor está conectado com o controle de tela (skill `computer-use`). O Claude faz, depois revisa, e só então entrega para a revisão do Victor.

**Antes de começar**
- Peça acesso só ao CapCut (e ao explorador de arquivos, se precisar importar overlays). Nunca clique em links de dentro do app.
- Trabalhe numa **cópia do projeto** (Duplicar projeto, nome `<projeto> · etapa N · vN`). O original fica intocado até a aprovação.
- Arquivos gerados aqui (overlays, trilha) precisam estar no computador do Victor: confirme o caminho antes de importar.

**Executar**
- Siga `02-plano/capcut.md` de cima para baixo, um item por vez: posicione o cursor no tempo, aplique, ajuste duração, intensidade e volume conforme a linha.
- Item que não existe no app, é Pro sem assinatura ou mudou de nome: use o substituto do `kit-capcut.md` e anote. Nunca invente um item fora da lista.
- Salve a cada bloco de 5 itens.

**Conferir (obrigatório, depois de aplicar tudo)**
- Volte ao início e, para cada linha da lista, posicione o cursor no tempo e faça uma captura da linha do tempo e da prévia.
- Compare com o mapeado: o item certo, no tempo certo (tolerância de 2 quadros), com a duração, a fonte, a cor, a intensidade e o volume pedidos, e fora das zonas seguras.
- Corrija o que divergir e confira de novo essa linha.
- Exporte uma prévia em 720p e assista do começo ao fim procurando: transição sobre número em leitura, som alto demais, texto cortado, item esquecido.

**Entrega para o Victor:** a tabela de conferência `03-animacoes/conferencia-vN.md`:

| Tempo | Item mapeado | Aplicado | Status | Observação |
|---|---|---|---|---|
| 00:12.4 | Modelos › Highlight "R$ 28.850" | Highlight, Poppins-Bd, #ff0030 | ✓ | |
| 00:21.0 | Para a esquerda 0,25 s + Woosh Sfx | Para a esquerda 0,3 s | ajustado | CapCut não aceita 0,25 s |

…mais a prévia exportada e as capturas dos itens com observação. Só depois do ok do Victor a cópia vira a versão da etapa.

## Motion design (skill `motion-design`, da LottieFiles)

A skill foi escrita para interface de app (botões, modais), em milissegundos. Em Reels, use os princípios dela (emoção, easing, coreografia, três camadas, os 12 princípios da Disney) e estas adaptações:

- **Duração da animação x tempo na tela são coisas diferentes.** A tabela de durações da skill vale para a entrada e a saída do elemento. Quanto tempo ele fica parado na tela é decidido pelo tempo de leitura e pela fala, não por ela.
- **Identidade de movimento da marca** (padrão; muda só com aprovação do Victor na etapa 2):
  - Personalidade **Premium**, combinando com o preto e dourado: sóbria, sem quique.
  - Easing principal `cubic-bezier(0.4, 0, 0.2, 1)`; entradas em `cubic-bezier(0.05, 0.7, 0.1, 1)`; saídas em `cubic-bezier(0.3, 0, 1, 1)`.
  - Três durações: rápida 250 ms (texto de apoio, ícone), padrão 450 ms (cards, números, títulos), lenta 800 ms (revelação do payoff).
  - Entrada padrão: sobe 40 px com fade. Overshoot só em selo ou carimbo de resultado, até 10%.
- **Camada ambiente** (regra "sempre três camadas"): no vídeo falado, o próprio rosto e o zoom da etapa 4 já fazem esse papel. Em vídeo sem rosto, use algo discreto (grão, leve deriva do fundo), nunca algo que dispute a leitura.
- **Regra do 1/3** (no máximo um terço dos elementos se movendo ao mesmo tempo): vale também para números contando em tabela. Escalone em vez de animar tudo junto.
- **Creator MCP**: a skill sugere esse conector da LottieFiles para exportar MP4, GIF ou Lottie. Aqui a exportação é feita em Remotion e CapCut; só mencione se o Victor pedir um arquivo Lottie.

## Regras

- Uma etapa por vez, sempre com revisão. Pedido de "faz tudo de uma vez" só pula a espera se o Victor disser isso explicitamente, e mesmo assim entregue as prévias de cada etapa juntas para ele conferir.
- Transições: um ou dois estilos por vídeo, nada da lista "evitar" de `referencias/transicoes.md`.
- Sem travessão, sem cara de IA. Nunca ação específica como dica.
- Marca: fundo #0a0a0a, dourado #c9a961, creme #f2ede0, vermelho #ff0030. Fontes Bricolage Grotesque, JetBrains Mono, Work Sans.
- Para novos vídeos no banco, atualizar o mapa e republicar o artefato.
