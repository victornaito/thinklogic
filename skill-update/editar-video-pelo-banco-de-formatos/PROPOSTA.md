# Atualização da skill editar-video-pelo-banco-de-formatos (v. Plano Collor, 10/12/2026)

Origem: o vídeo "Plano Collor" (formato vox-documentario-transicoes), feito inteiro numa sessão na nuvem
pelo celular, com narração pela voz clonada do Victor e sem gravação de câmera. A skill não tinha caminho
para isso e o motor (`editor-auto`) não estava acessível, então o processo foi improvisado. Esta proposta
transforma o que funcionou em passo fixo.

Tudo o que é citado aqui está no repositório `victornaito/thinklogic`, branch `claude/optimistic-hypatia-5glz62`:
- `skill-update/editar-video-pelo-banco-de-formatos/scripts/modo-c/`: os scripts novos, já testados.
- `roteiros/plano-collor/`: o vídeo completo como exemplo (roteiro, plano, motor, narração, sfx, trilha).

---

## Para o Claude do PC: o que fazer, em ordem

1. `git fetch origin claude/optimistic-hypatia-5glz62` no repositório thinklogic e ler este arquivo inteiro.
2. Achar a fonte da skill no PC (a pasta que o `_analise\skill-editar-video\atualizar_skill.py` empacota).
3. Copiar `skill-update/editar-video-pelo-banco-de-formatos/scripts/modo-c/` (com a pasta `fontes/`)
   para dentro da skill, em `scripts/modo-c/`. São cerca de 1,4 MB, a maior parte fontes OFL.
4. Aplicar as mudanças de texto das seções A a F abaixo (SKILL.md, referencia-motor.md, referencia-galeria.md,
   fluxo.html e a descrição do plugin).
5. Rodar `python _analise\skill-editar-video\atualizar_skill.py` (gera fluxo.png, demos.js e o zip).
6. Mostrar o diff para o Victor aprovar e subir o zip no mesmo lugar onde a skill já está no Claude
   (Meus uploads). Ela sincroniza sozinha para o PC, o celular e as sessões na nuvem.
7. Teste rápido: `python scripts/modo-c/narracao.py --help`, `python scripts/modo-c/mixar.py` com o
   `som.json` de exemplo do fim do mixar.py, apontando para `roteiros/plano-collor`.

---

## A. SKILL.md

### A1. Descrição (frontmatter e plugin.json)

Trocar por:

> Edita vídeo do @victornaito.financas em três modos: A (roteiro do zero pelo formato, com as peças da Galeria
> de edição em cada beat), B (vídeo bruto até o MP4 final: corte, formato, peças renderizadas sobre o vídeo
> real, legenda, SFX, trilha, -14 LUFS e conferência) e C (vídeo narrado sem rosto, estilo Vox: voz clonada,
> imagens e grafismos animados em código, até o MP4 final). Use ao pedir roteiro, editar, montar ou deixar
> dinâmico um vídeo.

### A2. Seção "Qual modo": substituir o parágrafo por

> Pergunte só se não estiver claro: **Modo A** (roteiro do zero; a pessoa grava depois), **Modo B** (mandou a
> gravação; entrega `render/final.mp4` conferido) ou **Modo C** (sem gravação de câmera: narração pela voz
> clonada e o vídeo todo em imagens e grafismos, como os formatos Vox). O modo A termina num plano que o modo B
> usa quando a gravação chegar; o modo C vai do roteiro ao MP4 sem esperar ninguém gravar.

### A3. Modo A, passo 2: acrescentar ao fim do passo

> **Checagem do roteiro antes de gravar qualquer voz** (vale para o Modo C também):
> - O gancho abre um loop explícito ("e o pior só ia aparecer quando...") e o ato final fecha esse loop
>   com um fato concreto ANTES da pergunta ou do CTA. Final que só faz a pergunta fica em aberto: foi o
>   problema da v1 do Plano Collor (42 s), resolvido na v2 (76 s) com o ato 3.
> - Uma segunda virada no meio ou no terço final ("E o dinheiro preso? Voltou.") segura a retenção.
> - Documentário narrado: mire em 60 a 80 s. Abaixo de 45 s a história não tem espaço para o payoff.
> - Todo fato com data ou número é conferido na web (fonte oficial: lei, IBGE, STF, BC) e entra no roteiro com a fonte.

### A4. Nova seção depois do Modo B

> ## Modo C: vídeo narrado sem rosto (Vox)
>
> Scripts em `scripts/modo-c/` (ao lado deste arquivo; `$C`). Exemplo completo: `roteiros/plano-collor/`
> no repositório thinklogic (motor/render.py + motor/ato3.py montam as cenas com `pecas_vox.py`).
>
> 1. **Formato e roteiro**: passo comum + Modo A (com a checagem do roteiro). Storyboard animado
>    (HTML com a narração) publicado como artifact antes de gerar imagens.
> 2. **Voz**: Epidemic Sound `GenerateVoiceover` com a clone do Victor (`ListUserGeneratedVoices`;
>    id ae2221ea-ca9c-4508-bdd3-224b5e7d8bc1), `languageCode: "pt"` e **sem** `speed` (com speed dá
>    INTERNAL_SERVER_ERROR). Algarismo romano por extenso ("Collor um"). Gere o texto inteiro numa chamada
>    só (prosódia contínua) e baixe com `DownloadVoiceover`.
> 3. **Tempos**: `python $C/narracao.py palavras <voz.mp3> --prompt "<nomes próprios>"` (o prompt corrige
>    nomes que o whisper erra: sem ele "Collor um" virou "Colorado"). Pausas internas longas:
>    `narracao.py encurtar` (máx. 0,6 s). Nível: `narracao.py nivel`.
> 4. **Mudou o roteiro depois da voz?** Gere só as frases novas e encaixe nas pausas da narração que
>    já existe: `narracao.py emendar <base> <saida> --insere <t>:<arquivo>[:antes:depois]`. As cenas já
>    feitas não mudam: o motor remapeia o tempo novo para o antigo com o `-emendas.json` (no exemplo,
>    `velho(t)` em motor/ato3.py).
> 5. **Imagens**: primeiro o que dá para fazer em código (jornal genérico, etiqueta, calendário, linha do
>    tempo, pilha de papéis, carimbo, tarja); só o resto vai para IA. No Plano Collor isso cortou de 9
>    para 6 imagens. Imagem de IA: veja "Imagens grátis" em referencia-galeria.md. Recorte do sujeito com
>    rembg (`u2net_human_seg`) para parallax; placa limpa sem o sujeito por preenchimento linha a linha
>    (função `balcao_vazio` em roteiros/plano-collor/motor/prep.py), que serve também para fazer a
>    pessoa "sumir" da cena.
> 6. **Cenas**: uma função f(t) por cena, montadas com `pecas_vox.py` (íris, buraco de fechadura,
>    marca-texto, tarja, círculo à mão com boil a 9 fps, texto digitado, empurrão com desfoque, grão
>    on twos e vinheta). Confira quadros soltos (`salvar_quadros`) e uma folha de contato antes do render.
> 7. **Trilha**: 3 a 4 opções do Epidemic **já mixadas com a narração** no nível final:
>    `python $C/trilha_opcoes.py --voz ... --opcao nome=<lqmp3Url>@<início>` (usa a prévia grátis e
>    imprime o mapa de energia de cada faixa). Diga ao Victor que a escolha vem das tags, do BPM e da
>    curva de energia, porque o Claude não ouve música. Só a escolhida é baixada (MP3 FULL).
> 8. **Som**: efeitos do Epidemic (`SearchSoundEffects` + `DownloadSoundEffect`) e `python $C/mixar.py som.json`
>    (ataque de cada efeito detectado sozinho; "fatia" para uma tecla por letra digitada; silêncio de
>    trilha antes da virada; respiro antes do ato final; -14 LUFS e pico ≤ -1,5 dBTP).
> 9. **Render**: `renderizar(quadro, dur, audio, saida)` gera o MP4 e a versão `_leve` (720p, para o celular).
>    Na nuvem, 4 processos: 42 s de vídeo em 2 min 40 s, 76 s em 4 min 46 s.
> 10. **Entrega**: igual ao Modo B, passo 8 (storyboard final, card do formato, Higgsfield).

### A5. Modo B, passo 3, "De onde vem cada B-roll": acrescentar antes do item 1

> 0) **Grafismo em código** quando a cena é um objeto simples ou um dado (recorte de jornal genérico,
> etiqueta, calendário, linha do tempo, carimbo): não gasta crédito e fica no estilo da galeria.

E no item 3 (IA), acrescentar:

> Gerar sem crédito é **no site** do Higgsfield (Unlimited); pelo conector, `use_unlim` é recusado
> ("faz parte do teste grátis"). Veja referencia-galeria.md.

### A6. Regras: novo item

> - **Sessão na nuvem (celular)**: a skill e os `scripts/modo-c` sincronizam pela conta do Claude, mas o
>   motor do Modo B (`editor-auto`, RVM na placa de vídeo), o Banco de Imagens, a pasta Music e a chave do
>   Pixabay só existem no PC. Na nuvem: Modo A e Modo C funcionam inteiros; Modo B espera o PC. O Pixabay
>   não roda na nuvem, porque a chave vai na URL (`key=`) e o cofre de credenciais da nuvem só injeta
>   cabeçalho; nunca coloque a chave na skill nem no repositório.

---

## B. referencia-motor.md: nova seção "Modo C"

> ### Modo C: scripts e medições (Plano Collor, 10/12/2026)
> - `pecas_vox.py`: biblioteca de peças. Cada cena é f(t) em float32; `finalizar` aplica grão (12 texturas,
>   trocadas a cada 2 quadros, σ 0,9) e vinheta. `carregar` procura primeiro em `camadas/` (recortes e placas
>   limpas), depois em `imagens/`.
> - Narração: a clone gera em 44,1 kHz a cerca de -24 LUFS; as frases geradas em dias diferentes saem no
>   mesmo nível (±1 LU), então a emenda não aparece.
> - Emenda: inserir sempre numa pausa ≥ 0,5 s (no fim de frase). Deslocamentos ficam no `-emendas.json`.
> - Whisper: `small` + `int8` + `initial_prompt` com os nomes próprios. Sem prompt, "Collor um" sai "Colorado".
> - rembg `u2net_human_seg` pode recortar só uma das pessoas quando há duas (sala do Plano Collor):
>   conferir o recorte antes de usar a placa "vazia".
> - Inpaint: o TELEA do OpenCV deixa borrão em área grande; para balcão, mesa e parede (estrutura
>   horizontal), o preenchimento linha a linha fica limpo.
> - Render: 1080x1920, libx264 crf 17, 4 processos; ~3,8 s de processamento por segundo de vídeo na nuvem.
> - conferir.py (Modo B): a regra "SFX ≤ 0,8/s" deve contar uma sequência de teclas de digitação como UM
>   efeito. No Plano Collor deu 87 efeitos em 76 s (1,14/s), quase todos teclas de datas digitadas.

## C. referencia-galeria.md: seção de imagens de IA

> **Imagens grátis (Higgsfield)**: o Unlimited só existe no site. Pelo conector MCP, `use_unlim: true` é
> recusado ("Unlimited generations are part of the Higgsfield free trial"). Fluxo: o Victor gera no site
> (Kling O1 Image, Unlimited ligado, 1 imagem por vez, 9:16, prompt começando com "Full-bleed camera
> photograph filling the entire frame edge to edge, shot on a 35mm lens. No phone screen, no app interface,
> no text, no borders, no collage.") e o Claude puxa pelo histórico com `show_generations` (type image):
> cada item traz `results.rawUrl`, o PNG em resolução cheia. Funciona também na sessão na nuvem.
> Créditos: z_image custa 0,15 por imagem e tem ótima qualidade quando houver saldo.

## D. fluxo.html

Acrescentar o Modo C ao lado dos modos A e B, com as etapas: roteiro com checagem → voz clonada →
tempos por palavra → storyboard → grafismo primeiro, IA no site → cenas em código → trilha mixada com a
voz → som → render e entrega. Na caixa de regras: "loop no gancho fecha no ato final" e "fato com data
conferido na web antes da voz". Rodar o atualizar_skill.py para regerar o fluxo.png.

## E. Índice dos formatos (SKILL.md)

Sem formato novo. A versão final do Plano Collor foi aprovada (v3, 10/12/2026): registrar no card de
`vox-documentario-transicoes` seguindo `roteiros/plano-collor/entrega/ENTREGA.md` (link do final, linha
pronta do gerados.json, gerados.py e republicar no Editor PRO).

## F. O que fica de fora por enquanto

- Empacotar o motor do Modo B (`editor-auto`) na skill: depende de caminhos do Windows, do RVM na placa de
  vídeo e das pastas locais. Pode virar uma próxima rodada, se o Victor quiser editar o bruto pelo celular.
