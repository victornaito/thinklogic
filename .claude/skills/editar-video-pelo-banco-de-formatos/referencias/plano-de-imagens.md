# Plano de imagens

Faz parte da etapa 2 (plano das animações). Toda cena que precisa de imagem (B-roll, fundo, objeto recortado, print de prova, capa) entra no plano **antes** de gerar qualquer coisa. Entrega: `02-plano/imagens.md`, no formato do fim deste arquivo. Modelo de referência já usado no projeto: `carrosseis/carro-quitado/IMAGENS.md`.

## Ordem: primeiro o que já existe, depois gerar

### 1. Procurar nas referências existentes
Para cada necessidade, procure nesta ordem e anote onde achou:
- **No repositório:** `posts/*/img/`, `carrosseis/*/assets/` (originais, recortes, tratadas), `animacoes/*/public/`, e os `IMAGENS.md` existentes, inclusive a seção "Alternativas", que pode ter prompts prontos e ainda não gerados.
- **No Higgsfield:** gerações e mídias anteriores (`show_medias`, `show_generations`, `list_project_assets`). Uma imagem já paga e aprovada vale mais que uma nova.
- **Do Victor:** prints reais (extrato, app da corretora, carteira), fotos próprias, gravações de tela. Prova real é sempre melhor que imagem gerada.
- **Banco de formatos:** serve para saber *que tipo* de imagem o formato usa (enquadramento, recorte, quantidade), nunca para copiar a imagem de terceiros.

Reaproveitar exige: resolução suficiente para 1080x1920 (ou para o recorte que vai aparecer), coerência com as outras imagens do vídeo e direito de uso.

### 2. Gerar só o que faltou

| Ferramenta | Como | Quando |
|---|---|---|
| **Higgsfield** (conectado ao Claude) | o Claude gera direto: `generate_image` (padrão `nano_banana_pro`, 2k, 9:16), `remove_background`, `upscale_image`, e `generate_video` para dar movimento a uma imagem aprovada | primeira opção: fotorrealismo, consistência com imagem de referência, recorte e upscale no mesmo lugar |
| **ChatGPT** (gerador de imagens) | o Claude escreve o prompt pronto; o Victor gera e manda o arquivo | ilustração, ícone, mockup de interface, imagem com texto curto legível, estilo desenho |
| **InnerAI** | o Claude escreve o prompt pronto; o Victor escolhe o modelo de imagem lá, gera e manda o arquivo | comparar o mesmo prompt em outro modelo quando o resultado do Higgsfield não convenceu |

ChatGPT e InnerAI não estão conectados ao Claude. Se um dia estiverem, eles podem ser chamados direto, mas a ordem de preferência continua a mesma.

**Custo (Higgsfield):** antes de gerar, consulte o saldo (`balance`) e estime (`estimate_image_cost`). Mostre o orçamento total no plano (cenas × variações × créditos) e só gere depois do ok do Victor na revisão da etapa 2. Sem saldo, o plano sai com os prompts prontos e status "não gerada", como no `IMAGENS.md` do carro quitado.

## Fórmula do prompt

Uma linha para cada parte, em inglês (os modelos respondem melhor), sempre nesta ordem:

1. **O que fica igual** (quando há imagem de referência): "Keep exactly the same: …". É isso que mantém o mesmo carro, a mesma pessoa e o mesmo lugar entre as cenas.
2. **Cena com coisas reais e brasileiras:** objeto, lugar, luz, hora do dia, detalhes que dão verdade (piso, parede, objetos do cotidiano). Contexto do Brasil: placa Mercosul em branco, padrão de casa, carro e comércio daqui.
3. **Câmera:** "Photorealistic photo shot on an iPhone 15 Pro", lente, altura da câmera, vertical 9:16.
4. **Layout em números**, pensando no Reel: onde fica o assunto (ex.: "fills the middle 50% of the frame"), **espaço livre no topo** para título e **nada importante nos 20% de baixo nem na faixa direita** (zonas seguras).
5. **Sempre:** "No text, no logos, no brand badges, no people" (tire "no people" só se a cena pedir uma pessoa genérica).

Para o estilo da marca: tons que conversem com o preto `#0a0a0a` e o dourado `#c9a961`, luz quente e baixa, sem cores saturadas de banco de imagem.

**Consistência:** quando várias cenas mostram o mesmo objeto, gere primeiro a imagem **âncora**, aprove, e use como referência nas outras.

## Direitos e cuidados
- Nada de logo, marca, placa real ou rosto de pessoa real (só o Victor, com foto dele).
- Foto de anúncio, de site ou de outro criador: só com autorização. Na dúvida, gere uma equivalente.
- Print com dado pessoal (CPF, saldo de terceiros, número de conta): borrar antes de usar.
- Imagem gerada que mostra um produto real (carro, app) não pode parecer foto oficial da marca.

## Formato de `02-plano/imagens.md`

```
# Imagens · <projeto>

Orçamento: N imagens novas × V variações × C créditos = TOTAL créditos (saldo atual: S)

| # | Beat / tempo | Precisa de | Fonte | Arquivo ou prompt | Ferramenta | Status |
|---|---|---|---|---|---|---|
| I1 | 00:00 gancho | carro prata de frente, garagem à noite | existente | carrosseis/carro-quitado/assets/kicks-papel.png | | em uso |
| I2 | 00:14 prova | print da carteira | do Victor | pedir ao Victor | | aguardando |
| I3 | 00:31 re-gancho | posto de gasolina à noite, bomba em primeiro plano | gerar | prompt P3 abaixo | Higgsfield nano_banana_pro 2k 9:16 · 2 var | não gerada |
| I4 | 00:48 payoff | ícone de cofrinho em traço dourado | gerar | prompt P4 abaixo | ChatGPT (Victor gera) | não gerada |

## P3 · posto à noite (âncora)
<prompt completo>
Depois: remover fundo? upscale? movimento?
```

Depois de gerada e aprovada, a imagem vai para a pasta do projeto (`assets/`), e a linha muda para "em uso" com o caminho do arquivo e o id da geração no Higgsfield.
