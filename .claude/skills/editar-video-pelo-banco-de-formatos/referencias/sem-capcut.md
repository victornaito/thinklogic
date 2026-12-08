# Plano B · mesma edição sem o CapCut

Usado **só quando não for possível editar no PC do Victor**: computador não conectado, controle de tela desligado ou recusado, CapCut ausente, ou o app falhando a ponto de impedir a etapa. Avise numa linha antes de começar: "Não consegui usar o CapCut no seu PC (motivo). Vou montar a edição em código com os mesmos padrões."

O plano (`02-plano/capcut.md`) não muda: cada linha é implementada pelo equivalente abaixo, em Remotion (estrutura e efeitos da skill `efeitos-video-dinamico`: `preparar.sh`, `transcrever.py`, `recortar.py`) e ffmpeg, aqui no ambiente do Claude. A conferência continua obrigatória.

## Fontes

Sem o limite do CapCut, use as **fontes da marca** (Google Fonts, `@remotion/google-fonts`):

| No kit | Em código |
|---|---|
| Cal Sans-SB, Metropolis-Bd, Gotham (título) | **Bricolage Grotesque** 700 a 800 |
| POSTMODERN, Spire (título estreito) | Bricolage Grotesque condensada (`font-stretch` 75%) ou Bebas Neue |
| Poppins-Bd, Rubik (número) | **JetBrains Mono** 700 (números alinhados) |
| Montserrat, Raleway (apoio) | **Work Sans** 400 a 600 |
| Scholar-It, Caslon, Érudit (itálico de destaque) | Instrument Serif Italic |
| SYSTEM (rótulo técnico) | JetBrains Mono 400 |

## Modelos de texto

| No kit | Componente em Remotion |
|---|---|
| Highlight (círculo vermelho) | SVG de elipse irregular desenhada com `strokeDashoffset` em 0,45 s, traço `#ff0030`, sobre o texto |
| PASRAH (linha de chamada) | linha SVG que cresce do ponto ao rótulo (0,3 s), bolinha na ponta, rótulo entrando com fade |
| CINEMATIC | título com tracking abrindo (de 0,05em a 0,2em) e fade, barras pretas opcionais |
| a few reminders for june (serifa + itálico) | Bricolage para o texto, Instrument Serif Italic na palavra-chave, entrada palavra a palavra |
| standing together in pride | o mesmo, com as duas fontes alternando por linha |
| THE END | Bebas Neue grande, fade lento (0,8 s) |
| Rate my Outfit (letra à mão com seta) | seta SVG rabiscada desenhando (efeito "Rabisco vivo" da `efeitos-video-dinamico`) |

Animação de entrada: a identidade de movimento da marca (sobe 40 px com fade, `cubic-bezier(0.05, 0.7, 0.1, 1)`).

## Transições

Remotion (`@remotion/transitions`) ou `xfade` do ffmpeg:

| No kit | Remotion | ffmpeg `xfade` |
|---|---|---|
| Para a esquerda | `slide({direction: 'from-right'})` | `slideleft` |
| Desfocar | fade com `filter: blur()` subindo de 0 a 20 px na saída | `hblur` |
| Afastar | escala de 1 para 0,85 na saída + fade | `zoomin` (invertido) |
| Combinar | `fade()` | `fade` / `dissolve` |
| Travessia do Blur | slide com blur de movimento (blur horizontal no meio) | `hblur` + `slideleft` |
| Varredura leve | `wipe({direction: 'from-left'})` | `wipeleft` |
| Afastar 2 | escala 1 → 0,8 com leve rotação de 2° | |
| Treme zoom, Agitar, Leve tremor | escala 1 → 1,12 + tremor de 6 px por 0,25 s | |
| Flash de falha | separação RGB (3 cópias com `mix-blend-mode: screen` deslocadas 8 a 14 px) + 2 quadros de corte | `pixelize` (só em último caso) |
| Flash branco | 3 quadros de branco com fade | `fadewhite` |
| Troca de ângulo | corte com punch-in (escala 1,15 no take seguinte) | |

Mesmas durações de `transicoes.md` (0,2 a 0,5 s).

## Filtros

ffmpeg sobre o vídeo inteiro, sempre suave (equivalente a 20 a 40% no CapCut). Confira lado a lado com o original antes de aplicar.

| No kit | ffmpeg |
|---|---|
| Ouro 200 | `colortemperature=temperature=5200,eq=saturation=1.08:contrast=1.04` |
| Filme | `curves=preset=lighter,eq=contrast=1.06:saturation=0.92,noise=alls=6:allf=t` |
| Foco | `unsharp=5:5:0.6,vignette=PI/5` |
| Laranja Azul | `colorbalance=rs=-0.06:bs=0.08:rh=0.08:bh=-0.06` |
| Oppenheimer | `eq=contrast=1.12:saturation=0.8,colortemperature=temperature=5600,vignette=PI/4` |
| BW 3, Preto e branco 3 | `hue=s=0,eq=contrast=1.15` |

## Efeitos sonoros

Primeiro o **Epidemic Sound** (`SearchSoundEffects`, licenciado); se não houver, sintetizado como no `trilha.py` do Extrato.

| No kit | Busca no Epidemic Sound |
|---|---|
| Swoosh Sound Effect, Woosh Sfx | "whoosh short", "swish transition" |
| Fast Swoosh Pop 01 | "swoosh pop", "pop ui" |
| Click, Click_Mouse_Click_02 | "mouse click", "ui click" |
| Keyboard Typing 01 | "keyboard typing short" |
| Camera disposable 01-6 | "camera shutter" |
| Picot / Notification | "notification soft", "ui ping" |
| 转场 E3, Realistic sound effects | "impact transition", "hit cinematic short" |
| Badminton | "hit swish", "thump" |
| Kirarin glitter chime | "sparkle chime", "magic shimmer short" |

Mixagem: voz em -14 LUFS, pico -1 dBTP, efeitos 6 a 10 dB abaixo da voz, trilha 18 a 26 dB abaixo.

## Conferência

A mesma de "Executar e conferir no CapCut": para cada linha do plano, extraia o quadro no tempo (`ffmpeg -ss <t> -frames:v 1`), compare com o mapeado e preencha `03-animacoes/conferencia-vN.md`, com a coluna "Aplicado" dizendo o equivalente usado (ex.: "Para a esquerda → slide from-right 0,25 s"). Meça o volume do arquivo final (`ebur128`). Entregue a prévia e a tabela.
