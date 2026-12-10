# Carregado dentro do render.py (exec): usa as funções e constantes de lá.
# v2 do roteiro: frase-loop no gancho ("E o pior só ia aparecer...") e o ato 3 (o dinheiro volta,
# Justiça, acordo de 2018, STF em 2025, "tem gente que não viveu pra ver") antes da pergunta final.

EMENDA = json.load(open(RAIZ / "narracao/emendas.json"))
P1, P2, DL, DC, PRE = EMENDA["P1"], EMENDA["P2"], EMENDA["DL"], EMENDA["DC"], EMENDA["pre_ato3"]
L0, L1 = P1, P1 + DL                 # trecho da frase-loop
C0, C1 = P2 + DL, P2 + DL + DC       # trecho do ato 3
FIM = round(42.6 + DL + DC, 2)
LOOP = json.load(open(RAIZ / "narracao/insert-loop-palavras.json"))
A3 = json.load(open(RAIZ / "narracao/ato3-editado-palavras.json"))
def lw(i): return L0 + LOOP[i]["de"]
def a3(i): return C0 + PRE + A3[i]["de"]
def a3f(i): return C0 + PRE + A3[i]["ate"]

def velho(t):
    """Tempo novo -> tempo da v1 (para as cenas que já existiam)."""
    if t < L0: return t
    if t < C0: return t - DL
    return t - DL - DC

# ---------------------------------------------------------------- frase-loop: o cofre fechado, "o pior só ia aparecer..."
@lru_cache(maxsize=2)
def cofre_fechado(texto):
    return cena2(6.24, texto)

def cena_loop(t):
    p = prog(t, L0, L1)
    fr = cofre_fechado(False)
    sai = ease_out(prog(t, L0, L0 + 0.3))
    if sai < 1:
        fr = cofre_fechado(True) * (1 - sai) + fr * sai
    fr = cobrir(fr, 1 + 0.06 * ease_io(p)) * (1 - 0.15 * p)
    fr = palavra_entra(fr, texto_rgba("E o pior", SERIF, 120, peso=600), W / 2, 1230, t, lw(0) - 0.05)
    fr = palavra_entra(fr, texto_rgba("só ia aparecer", SERIF, 76, peso=500), W / 2, 1355, t, lw(3) - 0.05)
    fr = palavra_entra(fr, texto_rgba("quando esse dinheiro voltasse.", SERIF, 64, peso=500), W / 2, 1460, t, lw(6) - 0.05)
    pu = ease_out(prog(t, lw(9), lw(9) + 0.35))
    if pu > 0:
        f = fonte(SERIF, 64, 500)
        x0 = W / 2 - f.getlength("quando esse dinheiro voltasse.") / 2 + f.getlength("quando esse dinheiro ")
        x1 = x0 + f.getlength("voltasse")
        cv2.line(fr, (int(x0), 1500), (int(x0 + (x1 - x0) * pu), 1505), VERMELHO, 9)
    return fr

# ---------------------------------------------------------------- A1: o cofre destrava ("E o dinheiro preso? Voltou.")
def a3_cofre(t):
    cofre = carregar("02-cofre.png")
    ang = -38 + 70 * ease_io(prog(t, C0 + 0.3, a3(4) + 0.1))
    z = ease_in(prog(t, a3(4), a3(5)))
    esc = 1.12 + 0.03 * prog(t, C0, a3(4)) + 0.9 * z
    fr = cobrir(cofre, esc, cy=0.44)
    rot = cobrir(cofre, esc, cy=0.44, ang=ang)
    m = np.zeros((H, W), np.float32)
    cv2.circle(m, (W // 2, int(H * 0.47)), int(W * 0.47 * esc / 1.12), 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 18)[..., None]
    fr = fr * (1 - m) + rot * m
    fr = grade(fr, sat=0.7, quente=-0.06 + 0.12 * prog(t, a3(4), a3(5)), contraste=1.08) * 0.8
    # luz que vaza do centro quando o dinheiro "volta"
    luz = ease_out(prog(t, a3(4) - 0.1, a3(5)))
    if luz > 0:
        g = np.exp(-(((xx - W / 2) / 260) ** 2 + ((yy - H * 0.47) / 260) ** 2))[..., None]
        fr = fr + g * np.array([255, 214, 150], np.float32) * 0.9 * luz
    fr = palavra_entra(fr, texto_rgba("E o dinheiro preso?", SERIF, 84, peso=500), W / 2, 320, t, a3(0) - 0.05)
    fr = palavra_entra(fr, texto_rgba("Voltou.", SERIF, 160, peso=600), W / 2, 1330, t, a3(4) - 0.05)
    return fr

# ---------------------------------------------------------------- A2: "a partir de setembro de 1991, em 12 parcelas"
def a3_parcelas(t):
    fr = np.full((H, W, 3), (16, 17, 20), np.float32)
    alvo = "16 · 09 · 1991"
    nch = int(round(len(alvo) * prog(t, a3(5), a3f(10) - 0.2)))
    f = fonte(COND, 150)
    x0 = W / 2 - f.getlength(alvo) / 2
    if nch > 0:
        im, d = desenhar(W, 260)
        d.text((x0, 30), alvo[:nch], font=f, fill=CREME + (255,))
        fr = sobrepor_faixa(fr, np.array(im).astype(np.float32), 400)
    if t < a3(11) and int(t * 3.2) % 2 == 0:
        xc = x0 + f.getlength(alvo[:nch]) + 10
        cv2.rectangle(fr, (int(xc), 455), (int(xc + 14), 615), CREME, -1)
    # 12 parcelas: blocos acendem um a um
    cw, ch, gap = 190, 140, 20
    gx0 = W / 2 - (4 * cw + 3 * gap) / 2; gy0 = 760
    fn = fonte(COND, 72)
    t0, t1 = a3(11), a3f(13)
    for k in range(12):
        tk = t0 + (t1 - t0) * k / 12
        e = ease_out(prog(t, tk, tk + 0.18))
        r, c = divmod(k, 4)
        x, y = gx0 + c * (cw + gap), gy0 + r * (ch + gap)
        if e <= 0:
            cv2.rectangle(fr, (int(x), int(y)), (int(x + cw), int(y + ch)), (60, 60, 64), 2)
            continue
        cor = np.array(CREME, np.float32) * e + np.array([16, 17, 20], np.float32) * (1 - e)
        cv2.rectangle(fr, (int(x), int(y)), (int(x + cw), int(y + ch)), tuple(float(v) for v in cor), -1)
        num = str(k + 1); im, d = desenhar(cw, ch)
        d.text(((cw - fn.getlength(num)) / 2, 14), num, font=fn, fill=TINTA + (int(255 * e),))
        a = np.array(im).astype(np.float32)
        fr[int(y):int(y) + ch, int(x):int(x) + cw] = sobrepor(fr[int(y):int(y) + ch, int(x):int(x) + cw], a)
    fr = palavra_entra(fr, texto_rgba("12 PARCELAS", COND, 96, VERMELHO, espac=3, sombra=False), W / 2, 1330, t, a3(12) - 0.05)
    fr = palavra_entra(fr, texto_rgba("Fonte: Lei 8.024/1990, art. 6º", SANS, 40, (170, 166, 158), peso=500, sombra=False), W / 2, 1450, t, a3(13))
    return fr

# ---------------------------------------------------------------- A3: correção ≠ inflação
def sinal_diferente(fr, cx, cy, t, t0, semente=5):
    p = ease_out(prog(t, t0, t0 + 0.45))
    if p <= 0: return fr
    rng = np.random.default_rng(semente * 10 + int(t * 9))
    im, d = desenhar(W, H)
    def traco(a, b, q):
        if q <= 0: return
        pts = [(a[0] + (b[0] - a[0]) * u + rng.normal(0, 1.5), a[1] + (b[1] - a[1]) * u + rng.normal(0, 1.5)) for u in np.linspace(0, q, 12)]
        d.line(pts, fill=VERMELHO + (255,), width=16, joint="curve")
    traco((cx - 110, cy - 34), (cx + 110, cy - 38), clamp(p * 3))
    traco((cx - 110, cy + 38), (cx + 110, cy + 34), clamp(p * 3 - 1))
    traco((cx + 60, cy - 110), (cx - 60, cy + 110), clamp(p * 3 - 2))
    return sobrepor(fr, np.array(im).astype(np.float32))

def a3_correcao(t):
    fr = papel(W, H, (232, 224, 206), 31).copy()
    fr = palavra_entra(fr, texto_rgba("CORREÇÃO", COND, 170, TINTA, sombra=False, espac=2), W / 2, 560, t, a3(14) - 0.05)
    fr = palavra_entra(fr, texto_rgba("pelo BTN Fiscal", SERIF, 60, (70, 64, 56), peso=500, sombra=False), W / 2, 690, t, a3(15))
    fr = sinal_diferente(fr, W / 2, 880, t, a3(19) - 0.05)
    fr = palavra_entra(fr, texto_rgba("INFLAÇÃO", COND, 170, TINTA, sombra=False, espac=2), W / 2, 1080, t, a3(22) - 0.05)
    fr = palavra_entra(fr, texto_rgba("Fonte: Lei 8.024/1990, art. 6º, § 2º", SANS, 40, (90, 84, 76), peso=500, sombra=False), W / 2, 1290, t, a3(22) + 0.2)
    return grade(fr, contraste=1.04)

# ---------------------------------------------------------------- A4: pilha de processos ("foi pra Justiça. E esperou.")
@lru_cache(maxsize=16)
def pasta(k):
    rng = np.random.default_rng(100 + k)
    w, h = int(rng.uniform(600, 700)), 66
    cores = [(214, 190, 140), (200, 174, 128), (226, 206, 160), (190, 166, 124)]
    cor = cores[k % 4]
    im = Image.new("RGBA", (w, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tx = int(rng.uniform(40, w - 200))
    d.rounded_rectangle([tx, 0, tx + 150, 24], 6, fill=tuple(int(c * 0.9) for c in cor) + (255,))
    d.rectangle([0, 14, w, h + 14], fill=cor + (255,), outline=tuple(int(c * 0.7) for c in cor) + (255,), width=2)
    for j in range(3):
        y = 24 + j * 14
        d.line([(16, y), (w - 16, y)], fill=tuple(int(c * 0.82) for c in cor) + (255,), width=2)
    d.rectangle([w // 2 - 4, 14, w // 2 + 4, h + 14], fill=(150, 40, 40, 255))  # cordão
    return np.array(im).astype(np.float32)

def a3_justica(t):
    fr = papel(W, H, (34, 31, 28), 41).copy() * VINHETA
    n = 14
    t0, t1 = a3(23), a3f(29)
    esc = 1.0 + 0.05 * prog(t, a3(30), C0 + PRE + A3[32]["de"])
    for k in range(n):
        tk = t0 + (t1 - t0) * k / n
        e = ease_in(prog(t, tk, tk + 0.16))
        if e <= 0: break
        rng = np.random.default_rng(200 + k)
        y_alvo = 1470 - k * 64
        y = y_alvo - (1 - e) * 500
        cx = W / 2 + rng.uniform(-40, 40)
        fr = colar_rot(fr, pasta(k), cx, 960 + (y - 960) * esc, rng.uniform(-2.5, 2.5), esc, sombra=0.5)
    fr = palavra_entra(fr, texto_rgba("foi pra Justiça.", SERIF, 92, CREME, peso=500), W / 2, 300, t, a3(27) - 0.05)
    if not existe("a3-calendario.png"):
        return palavra_entra(fr, texto_rgba("E esperou.", SERIF, 120, CREME, peso=600), W / 2, 450, t, a3(30) - 0.05)
    x = ease_io(prog(t, a3(30) - 0.18, a3(30) + 0.08))  # dissolve para o calendário velho na parede
    return fr if x <= 0 else fr * (1 - x) + a3_calendario(t) * x

def a3_calendario(t):
    p = prog(t, a3(30) - 0.18, a3(32) + 0.15)
    fr = cobrir(carregar("a3-calendario.png"), 1.05 + 0.07 * ease_out(p), cy=0.45)
    fr = grade(fr, sat=0.85, contraste=1.06) * VINHETA
    return palavra_entra(fr, texto_rgba("E esperou.", SERIF, 120, CREME, peso=600), W / 2, 1470, t, a3(30) - 0.05)

# ---------------------------------------------------------------- A5: linha do tempo 1990, 2018, 2025 (35 anos) e o carimbo
LX = 200
NOS = {1990: 400, 2018: 990, 2025: 1330}

@lru_cache(maxsize=1)
def carimbo():
    w, h = 820, 190
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, w - 8, h - 8], 18, outline=VERMELHO + (255,), width=12)
    f = fonte(COND, 120)
    d.text(((w - f.getlength("CONSTITUCIONAL")) / 2, 18), "CONSTITUCIONAL", font=f, fill=VERMELHO + (255,))
    a = np.array(im).astype(np.float32)
    rng = np.random.default_rng(9)
    ruido = cv2.GaussianBlur(rng.uniform(0, 1, (h, w)).astype(np.float32), (0, 0), 2)
    a[..., 3] *= np.clip((ruido - 0.25) * 2.2, 0.35, 1)  # tinta falhada de carimbo
    return a

def a3_linha(t):
    fr = papel(W, H, (236, 230, 214), 51).copy()
    tA, tB = a3(32), a3(46)
    yfim = NOS[1990] + (NOS[2018] - NOS[1990]) * ease_io(prog(t, tA, a3f(33)))
    yfim += (NOS[2025] - NOS[2018]) * ease_io(prog(t, tB, a3f(47)))
    cv2.line(fr, (LX, NOS[1990]), (LX, int(yfim)), TINTA, 8)
    def no(ano, t0, cor=TINTA):
        e = ease_out(prog(t, t0, t0 + 0.25))
        if e > 0:
            cv2.circle(fr, (LX, NOS[ano]), int(22 * e), cor, -1)
            cv2.circle(fr, (LX, NOS[ano]), int(22 * e), CREME, 4)
    no(1990, C1 - DC - 1, VERMELHO)  # já está lá
    no(2018, a3f(33) - 0.2); no(2025, a3f(47) - 0.2)
    def rot(txt, fnt, tam, cor, y, t0, peso=None):
        r = texto_rgba(txt, fnt, tam, cor, peso=peso, sombra=False)
        return palavra_entra(fr, r, LX + 70 + (r.shape[1] - 80) / 2, y, t, t0)
    fr = rot("1990", COND, 96, TINTA, NOS[1990], -1)
    fr = rot("dinheiro bloqueado", SERIF, 54, (70, 64, 56), NOS[1990] + 92, -1, 500)
    fr = rot("2018", COND, 96, TINTA, NOS[2018], a3(33) - 0.05)
    fr = rot("acordo com os bancos", SERIF, 54, (70, 64, 56), NOS[2018] + 92, a3(37), 500)
    fr = rot("Collor I ficou de fora", SANS, 44, VERMELHO, NOS[2018] + 160, a3(40) - 0.05, 700)
    fr = rot("2025", COND, 96, TINTA, NOS[2025], a3(47) - 0.05)
    fr = rot("STF: plano constitucional", SERIF, 54, (70, 64, 56), NOS[2025] + 92, a3(54), 500)
    fr = palavra_entra(fr, texto_rgba("Fontes: STF, acordo de 2018 e ADPF 165", SANS, 40, (100, 94, 86), peso=500, sombra=False), W / 2, 1500, t, a3(54) + 0.2)
    # 35 ANOS com marca-texto, entre 1990 e 2018
    t35 = a3(48) - 0.05
    sai = ease_out(prog(t, a3(56), a3(57)))
    if t >= t35 and sai < 1:
        r = texto_rgba("35 ANOS", COND, 180, TINTA, sombra=False, espac=3)
        h_, w_ = r.shape[:2]
        cx35, cy35 = W / 2 + 80, 720
        caixa = (int(cx35 - w_ / 2 + 24), int(cy35 - h_ / 2 + 52), int(cx35 + w_ / 2 - 24), int(cy35 + h_ / 2 - 34))
        marcado = marca_texto(fr, caixa, ease_out(prog(t, t35 + 0.15, t35 + 0.55)), (255, 222, 40), 7)
        fr = fr * sai + marcado * (1 - sai)
        fr = palavra_entra(fr, r, cx35, cy35, t, t35, dur=0.3) if sai == 0 else colar(fr, r, cx35, cy35, opac=1 - sai)
    # carimbo CONSTITUCIONAL
    tc = a3(57) - 0.03
    e = prog(t, tc, tc + 0.14)
    if e > 0:
        fr = colar_rot(fr, carimbo(), W / 2 + 60, 720, -7, 1.45 - 0.45 * ease_out(e), opac=0.92 * ease_out(e))
    z = prog(t, a3(32), a3(58))
    return cobrir(fr, 1.0 + 0.03 * z)

# ---------------------------------------------------------------- A6: o homem do começo some do balcão ("tem gente que não viveu pra ver")
def a3_vazio(t):
    p = prog(t, a3(58) - 0.2, C1 + 0.6)
    fundo = carregar("01-agencia-vazia.png"); suj = carregar("01-agencia-sujeito.png", True)
    fr = cobrir(fundo, 1.10 + 0.04 * p, cy=0.47)
    s = cobrir(suj, 1.10 + 0.06 * p, cy=0.47, borda=cv2.BORDER_CONSTANT)
    some = ease_io(prog(t, a3(61), a3f(66) + 0.2))
    fr = sobrepor(fr, s, opac=1 - some)
    fr = grade(fr, sat=0.15, contraste=1.05, brilho=-22) * (1 - 0.15 * p)
    fr = palavra_entra(fr, texto_rgba("Tem gente que", SERIF, 72, CREME, peso=500), W / 2, 1270, t, a3(58) - 0.05)
    fr = palavra_entra(fr, texto_rgba("não viveu pra ver.", SERIF, 104, CREME, peso=600), W / 2, 1400, t, a3(61) - 0.05)
    return fr

@lru_cache(maxsize=1)
def vazio_final():
    return a3_vazio(C1 - 0.02)

# ---------------------------------------------------------------- linha do tempo v2
CORTES3 = [a3(5) - 0.12, a3(14) - 0.12, a3(23) - 0.12, a3(32) - 0.12, a3(58) - 0.15]

def cena_ato3(t):
    k1, k2, k3, k4, k5 = CORTES3
    if t < C0 + 0.25:  # sai do calendário empurrando para o cofre
        return empurrar(cena11(velho(t) if t < C0 else 38.39), a3_cofre(t), prog(t, C0, C0 + 0.25), "x")
    if t < k1: return a3_cofre(t)
    if t < k1 + 0.2: return a3_cofre(t) * (1 - prog(t, k1, k1 + 0.2)) + a3_parcelas(t) * prog(t, k1, k1 + 0.2)
    if t < k2: return a3_parcelas(t)
    if t < k2 + 0.25: return empurrar(a3_parcelas(t), a3_correcao(t), prog(t, k2, k2 + 0.25), "y")
    if t < k3: return a3_correcao(t)
    if t < k4: return a3_calendario(t) if t > a3(30) + 0.08 and existe("a3-calendario.png") else a3_justica(t)
    if t < k4 + 0.25: return empurrar(a3_justica(t), a3_linha(t), prog(t, k4, k4 + 0.25), "x")
    if t < k5: return a3_linha(t)
    x = prog(t, k5, k5 + 0.6)
    if x < 1: return a3_linha(t) * (1 - ease_io(x)) + a3_vazio(t) * ease_io(x)
    return a3_vazio(t)

def quadro(n):
    t = n / FPS
    if t < L0:
        fr = quadro_v1(t)
    elif t < L1:
        fr = cena_loop(t)
    elif t < C0:
        fr = quadro_v1(t - DL)
    elif t < C1:
        fr = cena_ato3(t)
    else:
        tv = t - DL - DC
        fr = cena12(tv, vazio_final()) if tv < 39.5 else cena12(tv)
    fr = fr * (1 - ease_in(prog(t, FIM - 0.45, FIM)))
    fr = acabamento(fr, n)
    return np.clip(fr, 0, 255).astype(np.uint8).tobytes()
