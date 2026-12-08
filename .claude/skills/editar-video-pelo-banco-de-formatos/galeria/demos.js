// Galeria de edição · demonstrações 9:16 (palco lógico 360x640)
// Cada demo: { id, nome, grupo, dur, kf, quando, feito, init(palco) -> frame(t) }
// frame(t) é função pura do tempo: a galeria toca em loop e gravar.mjs grava quadro a quadro.
{
const K = '#0a0a0a', OU = '#c9a961', CR = '#f2ede0', VM = '#ff0030', CZ = '#8a8478', PN = '#15130f';
const TD = '"Bricolage Grotesque", "Work Sans", sans-serif';
const TM = '"JetBrains Mono", ui-monospace, monospace';
const TW = '"Work Sans", system-ui, sans-serif';

const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, a, b) => cl((t - a) / (b - a));
const lerp = (a, b, k) => a + (b - a) * k;
const oc = x => 1 - (1 - x) ** 3;
const ioc = x => x < .5 ? 4 * x * x * x : 1 - ((-2 * x + 2) ** 3) / 2;
const ob = x => { const c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };
const oe = x => x >= 1 ? 1 : 1 - 2 ** (-10 * x);
const brl = n => Math.round(n).toLocaleString('pt-BR');
const rnd = s => () => (s = s * 16807 % 2147483647) / 2147483647;

function el(par, css, html = '', tag = 'div') {
  const e = document.createElement(tag);
  e.style.cssText = 'position:absolute;' + css;
  if (html) e.innerHTML = html;
  par.appendChild(e);
  return e;
}
const cheio = 'left:0;top:0;width:360px;height:640px;';

// grão de filme 4%: o acabamento que tira a cara de "renderizado"
let GRAO = '';
function grao(par, op = .07) {
  if (!GRAO) {
    const c = document.createElement('canvas'); c.width = c.height = 128;
    const x = c.getContext('2d'), d = x.createImageData(128, 128), r = rnd(7);
    for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
    x.putImageData(d, 0, 0); GRAO = c.toDataURL();
  }
  return el(par, cheio + `background:url(${GRAO});opacity:${op};mix-blend-mode:overlay;pointer-events:none;z-index:50`);
}

// a "sala": fundo de talking head com luz de abajur
function sala(par) {
  const s = el(par, cheio + 'background:radial-gradient(120% 70% at 78% 18%,#3b3026 0,#1d1814 42%,#0d0c0a 100%)');
  el(s, 'left:236px;top:120px;width:96px;height:150px;border-radius:4px;background:#2a231c;box-shadow:inset 0 -6px 0 #211b16');
  el(s, 'left:250px;top:136px;width:12px;height:118px;background:#4a3b2c');
  el(s, 'left:266px;top:146px;width:10px;height:108px;background:#5b4a37');
  el(s, 'left:280px;top:128px;width:14px;height:126px;background:#3a3026');
  return s;
}
const PESSOA = `<svg viewBox="0 0 300 380" width="100%" height="100%" style="display:block">
<path d="M14 380 C18 284 66 250 150 248 C234 250 282 284 286 380Z" fill="#26221d"/>
<path d="M112 250 L150 300 L188 250" fill="none" stroke="#3a342c" stroke-width="5"/>
<path d="M126 196 h48 v52 c0 12 -48 12 -48 0z" fill="#a4765b"/>
<ellipse cx="150" cy="140" rx="60" ry="74" fill="#bd8e6f"/>
<path d="M90 134 C86 66 120 52 152 52 C190 52 216 70 210 134 C202 102 182 90 152 92 C122 92 100 104 90 134Z" fill="#221b16"/>
<path d="M207 112 C215 146 207 190 182 208" stroke="#efcfae" stroke-width="3" fill="none" opacity=".6"/>
<path d="M124 168 C138 178 162 178 176 168" stroke="#7d4f3c" stroke-width="4" fill="none" stroke-linecap="round"/>
<circle cx="128" cy="132" r="5" fill="#2b1f19"/><circle cx="172" cy="132" r="5" fill="#2b1f19"/></svg>`;
function pessoa(par, css = '') {
  return el(par, 'left:30px;top:260px;width:300px;height:380px;transform-origin:150px 140px;' + css, PESSOA);
}
function cenaA(par, rotulo = 'cena A') {
  const c = el(par, cheio + 'overflow:hidden');
  sala(c); const p = pessoa(c);
  if (rotulo) el(c, `left:20px;top:28px;font:500 11px ${TM};color:${CR};opacity:.65`, rotulo);
  c.p = p; return c;
}
function cenaB(par, rotulo = 'cena B') {
  const c = el(par, cheio + `overflow:hidden;background:${PN}`);
  el(c, `left:28px;top:150px;font:400 14px ${TW};color:${CR};opacity:.7`, 'Em 10 anos, a diferença vira');
  el(c, `left:28px;top:174px;font:700 50px/1 ${TD};color:${CR};font-variant-numeric:tabular-nums;letter-spacing:-.02em`, 'R$ 28.850');
  el(c, `left:28px;top:236px;width:180px;height:3px;background:${OU}`);
  [60, 92, 128, 170, 220].forEach((h, i) => el(c, `left:${28 + i * 46}px;top:${470 - h}px;width:30px;height:${h}px;background:${i === 4 ? OU : '#3a352c'}`));
  el(c, `left:28px;top:478px;width:220px;height:1px;background:#3a352c`);
  if (rotulo) el(c, `left:20px;top:28px;font:500 11px ${TM};color:${CR};opacity:.65`, rotulo);
  return c;
}
// régua de tempo no topo, para ver onde fica o corte
function regua(par, dur, marcas = []) {
  const r = el(par, 'left:20px;top:56px;width:320px;height:20px;z-index:40');
  el(r, `left:0;top:9px;width:320px;height:2px;background:${CR};opacity:.25`);
  marcas.forEach(m => {
    const x = m.t / dur * 320;
    if (m.ate != null) el(r, `left:${x}px;top:5px;width:${(m.ate - m.t) / dur * 320}px;height:10px;background:repeating-linear-gradient(45deg,${VM} 0 3px,transparent 3px 6px);opacity:.8`);
    else el(r, `left:${x - 1}px;top:3px;width:2px;height:14px;background:${m.cor || OU}`);
  });
  const ph = el(r, `left:0;top:5px;width:10px;height:10px;border-radius:5px;background:${CR};margin-left:-5px`);
  return t => { ph.style.left = (t / dur * 320) + 'px'; };
}
function cartao(par, css, linhas = 4, seed = 3) {
  const c = el(par, `background:${CR};border-radius:6px;overflow:hidden;box-shadow:0 3px 0 rgba(0,0,0,.35);` + css);
  const r = rnd(seed);
  el(c, `left:8px;top:8px;right:8px;height:34%;background:${['#3a352c', OU, '#bfb6a2', '#26221d'][seed % 4]}`);
  for (let i = 0; i < linhas; i++) el(c, `left:8px;top:${44 + i * 11}%;width:${50 + r() * 40}%;height:5%;background:#cfc8b8`);
  return c;
}
const transicao = (fn, dur = 2.4) => p => { const A = cenaA(p), B = cenaB(p); const f = fn(p, A, B); return t => f(t); };

const D = [];
const add = d => D.push(d);

// ===================== ELEMENTOS =====================
add({ id: 'card-rosto', nome: 'Card ao lado do rosto', grupo: 'elemento', dur: 3.2, kf: 2.2,
  quando: 'um dado ou conceito enquanto você fala, sem tirar o rosto da tela', feito: 'Remotion (overlay) ou CapCut: modelo de texto + forma',
  init(s) { sala(s); const p = pessoa(s);
    const c = el(s, `left:196px;top:170px;width:146px;height:150px;background:${CR};border-radius:6px;box-shadow:0 4px 0 rgba(0,0,0,.4);padding:14px`);
    el(c, `left:14px;top:14px;font:500 12px ${TW};color:#5a554a`, 'Parcela do carro');
    const n = el(c, `left:14px;top:36px;font:700 30px/1 ${TD};color:${K};font-variant-numeric:tabular-nums;letter-spacing:-.02em;white-space:nowrap`);
    el(c, `left:14px;top:80px;width:40px;height:3px;background:${OU}`);
    el(c, `left:14px;top:94px;font:400 11px/1.4 ${TM};color:#5a554a`, '60x · taxa 1,9% a.m.');
    return t => { const k = ioc(pr(t, 0, .5)); p.style.transform = `translateX(${-80 * k}px) scale(${1 - .1 * k})`;
      const e = ob(pr(t, .45, .85)); c.style.opacity = pr(t, .45, .6); c.style.transform = `translateY(${(1 - e) * 26}px)`;
      n.textContent = 'R$ ' + brl(1890 * oe(pr(t, .7, 1.7))); }; } });

add({ id: 'tabela-lateral', nome: 'Tabela lateral', grupo: 'elemento', dur: 3.6, kf: 2.8,
  quando: 'comparação A x B com 2 a 4 linhas', feito: 'Remotion (componentes do Extrato: .row, data-count)',
  init(s) { sala(s); pessoa(s, 'transform:translateX(-90px) scale(.88)');
    const tb = el(s, `left:150px;top:150px;width:198px;height:200px;background:rgba(10,10,10,.82);border-radius:6px`);
    el(tb, `left:10px;top:12px;width:178px;display:grid;grid-template-columns:44px 1fr 1fr;text-align:right;font:600 10px ${TM};color:${OU}`, '<span></span><span>Assinar</span><span>Comprar</span>');
    const L = [['Entrada', '0', '30 mil'], ['Mês', '2.890', '1.890'], ['5 anos', '173 mil', '143 mil']];
    const rows = L.map((r, i) => el(tb, `left:10px;top:${40 + i * 44}px;width:178px;height:36px;display:grid;grid-template-columns:44px 1fr 1fr;align-items:center;white-space:nowrap;font:500 11px ${TM};color:${CR};text-align:right;border-top:1px solid #3a352c;font-variant-numeric:tabular-nums`,
      `<span style="text-align:left;font-family:${TW};opacity:.7">${r[0]}</span><span>${r[1]}</span><span style="${i === 2 ? 'color:' + OU + ';font-weight:700' : ''}">${r[2]}</span>`));
    return t => rows.forEach((r, i) => { const k = oc(pr(t, .3 + i * .55, .7 + i * .55)); r.style.opacity = k; r.style.transform = `translateX(${(1 - k) * 18}px)`; }); } });

add({ id: 'numero-contando', nome: 'Número contando', grupo: 'elemento', dur: 2.8, kf: 2.2,
  quando: 'o número que é a notícia do vídeo; conta de 0 até ele em 0,8 a 1,2 s', feito: 'Remotion data-count; CapCut: modelo de número',
  init(s) { el(s, cheio + `background:${K}`);
    el(s, `left:32px;top:226px;font:400 16px ${TW};color:${CR};opacity:.7`, 'Em 10 anos');
    const n = el(s, `left:30px;top:252px;font:700 56px/1 ${TD};color:${CR};font-variant-numeric:tabular-nums;letter-spacing:-.03em;white-space:nowrap`);
    const l = el(s, `left:32px;top:322px;height:4px;background:${OU}`);
    el(s, `left:32px;top:340px;font:400 11px ${TM};color:${CZ}`, 'a 10% a.a. líquido · estimativa');
    return t => { n.textContent = 'R$ ' + brl(28850 * oe(pr(t, .3, 1.4))); l.style.width = 250 * ioc(pr(t, 1.3, 1.8)) + 'px'; }; } });

add({ id: 'print-destaque', nome: 'Print com destaque', grupo: 'elemento', dur: 3.4, kf: 2.4,
  quando: 'prova real: extrato, fatura, notícia; zoom no campo e círculo desenhando', feito: 'CapCut Highlight / PASRAH; sem CapCut: Remotion',
  init(s) { el(s, cheio + `background:${K}`); const cam = el(s, cheio + 'transform-origin:180px 352px');
    const ap = el(cam, `left:40px;top:100px;width:280px;height:440px;background:#f4f2ec;border-radius:18px;overflow:hidden`);
    el(ap, `left:18px;top:18px;font:700 18px ${TW};color:${K}`, 'Extrato');
    const L = [['Mercado', '-212,40'], ['Pix recebido', '+1.200,00'], ['Farmácia', '-48,90'], ['Tarifa de pacote', '-59,90'], ['Combustível', '-180,00'], ['Streaming', '-39,90']];
    L.forEach((r, i) => el(ap, `left:18px;top:${70 + i * 52}px;width:244px;display:flex;justify-content:space-between;font:500 13px ${TW};color:#2a2723;border-bottom:1px solid #e2ddd0;padding-bottom:12px`, `<span>${r[0]}</span><span style="font-family:${TM}">${r[1]}</span>`));
    const sv = el(cam, 'left:40px;top:320px;width:280px;height:64px', `<svg width="280" height="64"><ellipse cx="140" cy="30" rx="132" ry="26" fill="none" stroke="${VM}" stroke-width="3.5" stroke-linecap="round" transform="rotate(-2 140 30)" pathLength="100" stroke-dasharray="100" /></svg>`);
    const e = sv.querySelector('ellipse');
    return t => { const k = ioc(pr(t, .5, 1.3)); cam.style.transform = `scale(${1 + .75 * k})`; e.style.strokeDashoffset = 100 * (1 - oc(pr(t, 1.4, 2.0))); }; } });

add({ id: 'tela-dividida', nome: 'Tela dividida', grupo: 'elemento', dur: 3.4, kf: 2.6,
  quando: 'rosto em cima e prova embaixo: dado, print, B-roll ou animação; padrão do Instagram', feito: 'Remotion com recorte no rosto; formatos placar, dois-caminhos, tela-pip',
  init(s) { const top = el(s, cheio + 'overflow:hidden'); sala(top); const p = pessoa(top);
    const bx = el(s, `left:0;top:320px;width:360px;height:320px;background:${PN};overflow:hidden`);
    el(bx, `left:24px;top:28px;font:400 13px ${TW};color:${CR};opacity:.7`, 'Gasolina, preço médio');
    const bars = [5.79, 5.92, 6.04, 6.29].map((v, i) => { const b = el(bx, `left:${24 + i * 78}px;bottom:70px;width:52px;background:${i === 3 ? OU : '#3a352c'}`);
      el(bx, `left:${24 + i * 78}px;bottom:44px;width:60px;font:500 11px ${TM};color:${CR};opacity:.7`, ['jul', 'ago', 'set', 'out'][i]); b.v = v; return b; });
    el(bx, `left:24px;bottom:16px;font:400 10px ${TM};color:${CZ}`, 'valores de exemplo');
    const ln = el(s, `top:318px;height:4px;background:${OU};left:180px`);
    return t => { const k = ioc(pr(t, .4, .9)); p.style.transform = `translateY(${-110 * k}px)`; bx.style.transform = `translateY(${(1 - k) * 320}px)`;
      const w = 360 * oc(pr(t, .8, 1.1)); ln.style.width = w + 'px'; ln.style.left = (180 - w / 2) + 'px';
      bars.forEach((b, i) => b.style.height = ((b.v - 5.5) * 260) * oc(pr(t, 1 + i * .12, 1.5 + i * .12)) + 'px'); }; } });

add({ id: 'ab-lado-a-lado', nome: 'A x B lado a lado', grupo: 'elemento', dur: 3.2, kf: 2.4,
  quando: 'comparação direta entre duas escolhas; rosto pequeno no meio ou ausente', feito: 'Remotion; formatos placar, dois-caminhos',
  init(s) { el(s, cheio + `background:${K}`);
    const cols = [['Assinar', 173, '#3a352c'], ['Comprar', 143, OU]].map((c, i) => {
      const x = i * 180; el(s, `left:${x + 20}px;top:150px;font:700 22px ${TD};color:${CR}`, c[0]);
      const b = el(s, `left:${x + 20}px;bottom:150px;width:140px;background:${c[2]}`);
      const n = el(s, `left:${x + 20}px;top:186px;font:600 15px ${TM};color:${i ? OU : CR};font-variant-numeric:tabular-nums`); return { b, n, v: c[1] }; });
    el(s, `left:179px;top:140px;width:2px;height:360px;background:#2a2620`);
    const f = el(s, `left:145px;top:66px;width:70px;height:70px;border-radius:50%;overflow:hidden;border:3px solid ${OU};background:#1d1814`);
    el(f, 'left:-46px;top:-8px;width:160px;height:200px', PESSOA);
    el(s, `left:20px;top:506px;font:400 10px ${TM};color:${CZ}`, 'total em 5 anos, mil reais · exemplo');
    return t => cols.forEach((c, i) => { const k = oe(pr(t, .3 + i * .25, 1.5 + i * .25)); c.b.style.height = c.v * 1.6 * k + 'px'; c.n.textContent = 'R$ ' + brl(c.v * k) + ' mil'; }); } });

add({ id: 'rosto-reacao', nome: 'Rosto + reação', grupo: 'elemento', dur: 3.0, kf: 2.0,
  quando: 'comentar notícia ou print de rede social; o rosto fica com 60% da tela', feito: 'CapCut sobreposição; formato noticia',
  init(s) { sala(s); const p = pessoa(s);
    const c = el(s, `left:18px;top:96px;width:186px;height:130px;background:${CR};border-radius:4px;padding:12px;box-shadow:0 4px 0 rgba(0,0,0,.4)`);
    el(c, `left:12px;top:12px;font:600 9px ${TM};color:${VM}`, 'ECONOMIA');
    el(c, `left:12px;top:30px;width:162px;font:700 17px/1.15 ${TD};color:${K};letter-spacing:-.01em`, 'Gasolina sobe pela terceira semana seguida');
    el(c, `left:12px;top:106px;font:400 9px ${TM};color:#7a766c`, 'manchete de exemplo');
    return t => { const k = ob(pr(t, .3, .8)); c.style.opacity = pr(t, .3, .45); c.style.transform = `rotate(${-3 * k}deg) scale(${.7 + .3 * k})`; p.style.transform = `translateX(${40 * ioc(pr(t, .2, .7))}px)`; }; } });

add({ id: 'animacao-contexto', nome: 'Animação de contexto', grupo: 'elemento', dur: 4.0, kf: 3.4,
  quando: 'conceito ou conta que vídeo nenhum mostra; cada parte entra na palavra que a cita', feito: 'Remotion + motion-design, sincronizada com a fala',
  init(s) { el(s, cheio + `background:${PN}`); el(s, `left:28px;top:120px;font:400 13px ${TW};color:${CR};opacity:.6`, 'a conta do financiamento');
    const L = [['Preço do carro', '120.000', CR, .3], ['− Entrada', '30.000', CR, .9], ['= Financiado', '90.000', OU, 1.7], ['Pago em 60x', '133.200', VM, 2.5]];
    const rows = L.map((r, i) => el(s, `left:28px;top:${170 + i * 58 + (i > 1 ? 14 : 0)}px;width:304px;display:flex;justify-content:space-between;align-items:baseline;font:500 16px ${TW};color:${CR}`,
      `<span>${r[0]}</span><span style="font:700 26px ${TD};color:${r[2]};font-variant-numeric:tabular-nums;letter-spacing:-.02em">${r[1]}</span>`));
    const rule = el(s, `left:28px;top:290px;height:2px;background:${CR};opacity:.5`);
    el(s, `left:28px;top:430px;font:400 10px ${TM};color:${CZ}`, 'números de exemplo');
    return t => { rows.forEach((r, i) => { const k = oc(pr(t, L[i][3], L[i][3] + .35)); r.style.opacity = k; r.style.transform = `translateY(${(1 - k) * 14}px)`; });
      rule.style.width = 304 * ioc(pr(t, 1.4, 1.7)) + 'px'; }; } });

add({ id: 'preso-ao-corpo', nome: 'Elemento preso ao corpo', grupo: 'elemento', dur: 3.4, kf: 2.0,
  quando: 'opcional: gesto que faz parte da mensagem (apontar o número); exige motion tracking', feito: 'rastrear.py + Seguir (efeitos-video-dinamico)',
  init(s) { sala(s); pessoa(s);
    const m = el(s, 'left:0;top:0;width:90px;height:120px', `<svg viewBox="0 0 90 120" width="90" height="120"><path d="M30 120 L28 70 C26 56 44 52 48 64 L50 20 C50 8 64 8 64 20 L64 66 C70 58 84 62 80 76 L70 120Z" fill="#bd8e6f"/><path d="M62 22 C64 40 64 56 62 64" stroke="#efcfae" stroke-width="2" fill="none" opacity=".6"/></svg>`);
    const mira = el(s, `width:18px;height:18px;border:1.5px solid ${OU};border-radius:50%;margin:-9px 0 0 -9px`);
    const chip = el(s, `background:${CR};color:${K};font:700 18px ${TD};padding:6px 10px;border-radius:4px;white-space:nowrap;box-shadow:0 3px 0 rgba(0,0,0,.4);font-variant-numeric:tabular-nums`, 'R$ 28.850');
    return t => { const a = t / 3.4 * Math.PI * 2; const x = 238 + 34 * Math.sin(a), y = 330 + 60 * Math.cos(a * .5) - 40 * oc(pr(t, 0, .6));
      m.style.left = (x - 57) + 'px'; m.style.top = (y - 14) + 'px'; mira.style.left = x + 'px'; mira.style.top = y + 'px';
      chip.style.left = (x - 70) + 'px'; chip.style.top = (y - 58) + 'px'; chip.style.opacity = pr(t, .5, .7); }; } });

add({ id: 'broll-relampago', nome: 'B-roll relâmpago', grupo: 'elemento', dur: 2.6, kf: 1.2,
  quando: '0,4 a 0,8 s de vídeo de apoio entre duas frases, para mostrar o objeto real', feito: 'plano de imagens e vídeos; CapCut corte seco',
  init(s) { const A = cenaA(s, '');
    const B = el(s, cheio + 'background:linear-gradient(#1b2024,#0c0e10)');
    el(B, 'left:120px;top:170px;width:130px;height:300px;background:#c7372f;border-radius:8px 8px 0 0');
    el(B, `left:136px;top:196px;width:98px;height:70px;background:#101214;border-radius:4px`);
    const vis = el(B, `left:142px;top:212px;font:700 26px ${TM};color:#ffb347;font-variant-numeric:tabular-nums`);
    el(B, 'left:0;top:470px;width:360px;height:170px;background:#16191c');
    const tag = el(s, `left:270px;top:28px;font:600 11px ${TM};color:${OU}`, '0,6 s');
    return t => { const on = t >= .9 && t < 1.5; B.style.display = on ? 'block' : 'none'; tag.style.display = on ? 'block' : 'none';
      vis.textContent = (6.29 + Math.floor((t - .9) * 20) * .01).toFixed(2).replace('.', ',');
      A.p.style.transform = t >= 1.5 ? 'scale(1.12)' : 'none'; }; } });

add({ id: 'punch-in', nome: 'Punch-in', grupo: 'elemento', dur: 2.4, kf: 1.6,
  quando: 'ênfase numa frase; o take seguinte entra 110 a 120% mais fechado, sem animação', feito: 'etapa 4 (câmera); CapCut: escala no corte',
  init(s) { const A = cenaA(s, ''); const rg = regua(s, 2.4, [{ t: 1.2 }]);
    return t => { rg(t); A.style.transform = t >= 1.2 ? 'scale(1.18)' : 'none'; A.style.transformOrigin = '180px 400px'; }; } });

add({ id: 'speed-ramp', nome: 'Speed ramp', grupo: 'elemento', dur: 3.0, kf: 1.5,
  quando: 'B-roll em movimento: acelera no meio e volta ao normal no detalhe', feito: 'etapa 4 (câmera); CapCut: Velocidade > Curva',
  init(s) { el(s, cheio + 'background:#1a1a1a');
    const fx = el(s, 'left:0;top:-200px;width:360px;height:1040px');
    for (let i = 0; i < 13; i++) el(fx, `left:174px;top:${i * 80}px;width:12px;height:44px;background:${OU}`);
    el(s, 'left:40px;top:0;width:6px;height:640px;background:#cfc8b8'); el(s, 'left:314px;top:0;width:6px;height:640px;background:#cfc8b8');
    const lb = el(s, `left:62px;top:56px;font:700 28px ${TM};color:${CR};font-variant-numeric:tabular-nums`);
    const v = t => 1 + 4 * Math.exp(-(((t - 1.5) / .4) ** 2));
    return t => { let d = 0; for (let x = 0; x < t; x += 1 / 60) d += v(x) / 60; fx.style.transform = `translateY(${(d * 140) % 80}px)`; lb.textContent = v(t).toFixed(1).replace('.', ',') + 'x'; }; } });

add({ id: 'carimbo', nome: 'Carimbo ou selo', grupo: 'elemento', dur: 2.4, kf: 1.6,
  quando: 'o veredito do vídeo batendo na tela, uma vez só', feito: 'Extrato data-a="stamp"; CapCut Fast Swoosh Pop',
  init(s) { el(s, cheio + 'background:#fbf9f3');
    for (let i = 0; i < 9; i++) el(s, `left:40px;top:${130 + i * 34}px;width:280px;display:flex;justify-content:space-between;font:400 13px 'Courier Prime',${TM};color:#1c1c1c;border-bottom:1px dashed #c9c4b4;padding-bottom:6px`, `<span>${['Entrada', 'Parcelas', 'Seguro', 'IPVA', 'Revisões', 'Pneus', 'Depreciação', 'Juros', 'TOTAL'][i]}</span><span>${['30.000', '113.400', '14.200', '11.800', '6.900', '3.600', '52.000', '43.200', '275.100'][i]}</span>`);
    const st = el(s, `left:70px;top:250px;width:220px;padding:14px 0;border:5px solid #b5442e;border-radius:10px;font:700 34px/1 ${TD};color:#b5442e;text-align:center;letter-spacing:.02em`, 'SAI CARO');
    return t => { const k = pr(t, .8, .92); st.style.opacity = k; const sh = t > .92 && t < 1.1 ? Math.sin(t * 90) * 2 : 0; st.style.transform = `translate(${sh}px,${sh}px) rotate(-8deg) scale(${lerp(2.2, 1, oc(k))})`; }; } });

add({ id: 'palavra-chave', nome: 'Palavra-chave na tela', grupo: 'elemento', dur: 2.2, kf: 1.0,
  quando: 'a palavra que você quer que fique; 0,8 a 1,2 s, sem mexer no vídeo', feito: 'CapCut texto + animação Pop; Remotion',
  init(s) { sala(s); pessoa(s);
    const w = el(s, `left:28px;top:150px;font:800 78px/1 ${TD};color:${CR};letter-spacing:-.03em;text-shadow:0 4px 0 rgba(0,0,0,.45)`, 'JUROS');
    return t => { const on = t >= .4 && t < 1.6; w.style.display = on ? 'block' : 'none'; w.style.transform = `scale(${lerp(.9, 1, oc(pr(t, .4, .55)))})`; }; } });

// ===================== EFEITOS (efeitos-video-dinamico) =====================
const ef = (n, d) => add(Object.assign({ grupo: 'efeito', num: n }, d));

ef('01', { id: 'orbita', nome: 'Órbita', dur: 4.0, kf: 1.2, quando: 'apresentar o conjunto do trabalho ou dos resultados; gancho ou payoff', feito: 'efeitos-video-dinamico #01 (precisa de recorte e prints)',
  init(s) { sala(s); const p = pessoa(s, 'z-index:3');
    const cs = [0, 1, 2, 3, 4, 5].map(i => cartao(s, 'width:70px;height:92px', 4, i + 2));
    return t => cs.forEach((c, i) => { const a = t / 4 * Math.PI * 2 + i * Math.PI / 3; const z = Math.sin(a);
      c.style.left = (145 + 150 * Math.cos(a)) + 'px'; c.style.top = (300 + 46 * z) + 'px'; c.style.zIndex = z > 0 ? 5 : 1; c.style.transform = `scale(${.78 + .22 * (z + 1) / 2}) rotate(${Math.cos(a) * 8}deg)`; c.style.opacity = .55 + .45 * (z + 1) / 2; }); } });

ef('02', { id: 'parede-posts', nome: 'Parede de posts', dur: 3.2, kf: 2.4, quando: 'volume e constância: "postei todo dia", "100 vídeos"', feito: 'efeitos-video-dinamico #02 (recorte)',
  init(s) { el(s, cheio + `background:${K}`); const w = el(s, cheio); const r = rnd(11); const ts = [];
    for (let y = 0; y < 8; y++) for (let x = 0; x < 5; x++) { const c = cartao(w, `left:${6 + x * 70}px;top:${6 + y * 80}px;width:64px;height:74px`, 3, x + y * 5); c.o = r() * 1.4; ts.push(c); }
    const p = pessoa(s, 'z-index:3');
    return t => { ts.forEach(c => { const k = ob(pr(t, c.o, c.o + .25)); c.style.transform = `scale(${k})`; c.style.opacity = pr(t, c.o, c.o + .1); }); w.style.transform = `scale(${1.15 - .15 * ioc(pr(t, 0, 3.2))})`; }; } });

ef('03', { id: 'dentro-app', nome: 'Dentro do app', dur: 4.0, kf: 2.8, quando: 'passo a passo numa ferramenta: "é só soltar aqui"', feito: 'efeitos-video-dinamico #03',
  init(s) { const ui = el(s, cheio + 'background:#ebe7dc');
    el(ui, 'left:0;top:0;width:360px;height:44px;background:#dcd6c8'); el(ui, 'left:0;top:44px;width:54px;height:596px;background:#e2ddd0');
    [0, 1, 2, 3].forEach(i => el(ui, `left:16px;top:${70 + i * 46}px;width:22px;height:22px;border-radius:5px;background:${i === 1 ? OU : '#c9c2b2'}`));
    el(ui, `left:70px;top:14px;font:600 13px ${TW};color:#3a352c`, 'Projeto · corte 03');
    const v = el(s, cheio + 'overflow:hidden;transform-origin:0 0;border-radius:0'); sala(v); pessoa(v);
    const f = el(s, `left:200px;top:470px;width:120px;height:44px;background:${CR};border:1px solid #c9c2b2;border-radius:6px;font:500 11px ${TM};color:#3a352c;padding:14px 10px`, 'extrato.png');
    const cur = el(s, 'width:18px;height:22px', `<svg width="18" height="22"><path d="M1 1 L1 18 L6 13 L9 21 L12 20 L9 12 L16 12Z" fill="${K}" stroke="#fff" stroke-width="1.2"/></svg>`);
    return t => { const k = ioc(pr(t, .5, 1.2)); v.style.transform = `translate(${70 * k}px,${70 * k}px) scale(${1 - .2 * k})`; v.style.borderRadius = 10 * k + 'px';
      const d = ioc(pr(t, 2.0, 3.0)); const fx = lerp(200, 150, d), fy = lerp(470, 300, d); f.style.left = fx + 'px'; f.style.top = fy + 'px'; f.style.opacity = t < 1.6 ? 0 : 1 - pr(t, 3.1, 3.3);
      const c0 = pr(t, 1.4, 2.0); cur.style.left = (t < 2 ? lerp(320, 260, c0) : fx + 60) + 'px'; cur.style.top = (t < 2 ? lerp(600, 490, c0) : fy + 20) + 'px'; }; } });

ef('04', { id: 'saindo-tela', nome: 'Saindo da tela', dur: 3.0, kf: 2.2, quando: 'quebra de expectativa no gancho: você "pula" para fora do quadro', feito: 'efeitos-video-dinamico #04 (recorte)',
  init(s) { el(s, cheio + `background:${K}`); const fr = el(s, `left:40px;top:120px;width:280px;height:420px;border-radius:14px;overflow:hidden`); sala(fr);
    el(s, `left:40px;top:120px;width:280px;height:420px;border-radius:14px;border:3px solid ${CR};z-index:2`);
    const w = el(s, cheio + 'z-index:3;clip-path:inset(0 0 100px 0)'); const p = pessoa(w);
    return t => { const k = ioc(pr(t, 1.0, 1.6)); p.style.transform = `translateY(${-150 * k}px) scale(${1 + .35 * k})`; }; } });

ef('05', { id: 'zoom-digital', nome: 'Zoom digital', dur: 2.6, kf: 1.2, quando: 'tempero: palavra de impacto, verbo-chave ou número; pode repetir', feito: 'efeitos-video-dinamico #05; CapCut Zoom Lens',
  init(s) { const A = cenaA(s, ''); A.style.transformOrigin = '180px 400px';
    return t => { const k = t < 1.6 ? oe(pr(t, .6, .75)) : 1 - oe(pr(t, 1.6, 1.75)); A.style.transform = `scale(${1 + .32 * k})`; }; } });

ef('06', { id: 'mockup-celular', nome: 'Mockup de celular', dur: 3.6, kf: 2.8, quando: 'conversa, notificação, resultado no app', feito: 'efeitos-video-dinamico #06',
  init(s) { const bg = cenaA(s, ''); bg.style.filter = 'blur(6px) brightness(.55)';
    const ph = el(s, `left:90px;top:120px;width:180px;height:380px;border-radius:30px;background:#111;padding:10px;box-shadow:0 6px 0 rgba(0,0,0,.4)`);
    const sc = el(ph, `left:8px;top:8px;width:164px;height:364px;border-radius:24px;background:#f4f2ec;overflow:hidden`);
    el(sc, 'left:64px;top:8px;width:36px;height:8px;border-radius:4px;background:#111');
    const b = [['Quanto rende 10 mil em 5 anos?', 1, OU, K], ['A 10% ao ano, cerca de R$ 16.100.', 0, '#e2ddd0', K], ['E na poupança?', 1, OU, K]].map((m, i) =>
      el(sc, `${m[1] ? 'right' : 'left'}:10px;top:${40 + i * 70}px;max-width:124px;background:${m[2]};color:${m[3]};font:500 12px/1.3 ${TW};padding:8px 10px;border-radius:12px`, m[0]));
    return t => { const k = ob(pr(t, 0, .7)); ph.style.transform = `translateY(${(1 - k) * 300}px) rotate(${(1 - k) * 12}deg)`; b.forEach((x, i) => { const e = ob(pr(t, 1 + i * .6, 1.3 + i * .6)); x.style.opacity = pr(t, 1 + i * .6, 1.1 + i * .6); x.style.transform = `scale(${.6 + .4 * e})`; }); }; } });

ef('07', { id: 'checklist', nome: 'Checklist', dur: 3.4, kf: 2.8, quando: 'lista e passos: "1, 2, 3", "é só isso, isso e isso"', feito: 'efeitos-video-dinamico #07; formato lista-revelada',
  init(s) { sala(s); pessoa(s, 'transform:translateY(60px)');
    const bx = el(s, `left:24px;top:120px;width:312px;height:170px;background:rgba(10,10,10,.85);border-radius:8px`);
    const its = ['Reserva de emergência', 'Dívida cara zerada', 'Aporte todo mês'].map((x, i) => {
      const r = el(bx, `left:18px;top:${20 + i * 48}px;width:280px;height:34px;font:600 17px/34px ${TW};color:${CR};padding-left:44px`, x);
      const c = el(r, `left:0;top:4px;width:26px;height:26px;border:2px solid ${CR};border-radius:5px`);
      const v = el(c, `left:4px;top:0px;font:700 18px/22px ${TW};color:${OU}`, '✓'); return { r, v }; });
    return t => its.forEach((x, i) => { const a = .5 + i * .7; x.r.style.opacity = .35 + .65 * pr(t, a - .2, a); x.v.style.transform = `scale(${ob(pr(t, a, a + .2))})`; }); } });

ef('08', { id: 'mural-manchete', nome: 'Mural de manchete', dur: 3.4, kf: 2.6, quando: 'afirmação forte, notícia, "todo mundo está falando disso"', feito: 'efeitos-video-dinamico #08 (recorte)',
  init(s) { el(s, cheio + 'background:#1b1916');
    const H = ['Selic: o que muda no seu bolso', 'Rotativo do cartão segue entre os juros mais altos', 'Elétrico ou flex: a conta que ninguém faz', 'Inflação de alimentos volta a subir'];
    const P = [[20, 90, -6], [170, 150, 5], [14, 250, 4], [180, 300, -4]];
    const cs = H.map((h, i) => el(s, `left:${P[i][0]}px;top:${P[i][1]}px;width:170px;padding:12px;background:#f3eee2;box-shadow:0 3px 0 rgba(0,0,0,.45);font:800 17px/1.1 ${TD};color:${K}`, h + `<div style="position:static;margin-top:8px;height:4px;width:60%;background:#cfc8b8"></div>`));
    pessoa(s, 'z-index:3'); el(s, `left:20px;top:56px;font:400 10px ${TM};color:${CZ}`, 'manchetes de exemplo');
    return t => cs.forEach((c, i) => { const a = .2 + i * .45, k = pr(t, a, a + .14); c.style.opacity = k; c.style.transform = `rotate(${P[i][2]}deg) scale(${lerp(1.4, 1, oc(k))})`; }); } });

ef('09', { id: 'corte-zoom', nome: 'Corte no zoom', dur: 2.2, kf: 1.0, quando: 'tempero de transição: mudança de assunto, "agora…"', feito: 'efeitos-video-dinamico #09; CapCut Pull In',
  init(s) { const B = cenaB(s); const A = cenaA(s); A.style.transformOrigin = B.style.transformOrigin = '180px 380px';
    return t => { const a = pr(t, .7, 1.0), b = pr(t, 1.0, 1.3); A.style.display = t < 1 ? 'block' : 'none';
      A.style.transform = `scale(${1 + 1.2 * a * a})`; A.style.filter = `blur(${10 * a}px)`; B.style.transform = `scale(${1.5 - .5 * oc(b)})`; B.style.filter = `blur(${10 * (1 - b)}px)`; }; } });

ef('10', { id: 'grafico-subindo', nome: 'Gráfico subindo', dur: 3.6, kf: 3.0, quando: 'crescimento, juros compostos, antes e depois', feito: 'efeitos-video-dinamico #10 (recorte)',
  init(s) { el(s, cheio + `background:${PN}`);
    const pts = Array.from({ length: 11 }, (_, i) => [20 + i * 32, 470 - (10000 * 1.1 ** i - 10000) / 16000 * 340]);
    const d = 'M' + pts.map(p => p.join(' ')).join(' L');
    const sv = el(s, cheio, `<svg width="360" height="640">${[150, 250, 350, 450].map(y => `<line x1="20" x2="340" y1="${y}" y2="${y}" stroke="#2c2822"/>`).join('')}
      <path d="${d} L340 470 L20 470Z" fill="${OU}" opacity=".14"/><path d="${d}" fill="none" stroke="${OU}" stroke-width="4" stroke-linejoin="round" pathLength="100" stroke-dasharray="100"/></svg>`);
    const ln = sv.querySelectorAll('path')[1], ar = sv.querySelectorAll('path')[0];
    pessoa(s, 'z-index:3;transform:translateX(-40px) scale(.9)');
    const dot = el(s, `left:${pts[10][0] - 7}px;top:${pts[10][1] - 7}px;width:14px;height:14px;border-radius:7px;background:${OU};z-index:4`);
    const n = el(s, `left:212px;top:${pts[10][1] - 48}px;font:700 24px ${TD};color:${CR};font-variant-numeric:tabular-nums;z-index:4;white-space:nowrap`);
    return t => { const k = ioc(pr(t, .3, 2.0)); ln.style.strokeDashoffset = 100 * (1 - k); ar.style.opacity = .14 * k; dot.style.transform = `scale(${ob(pr(t, 2, 2.25))})`;
      n.style.opacity = pr(t, 2, 2.2); n.textContent = 'R$ ' + brl(10000 + 15937 * oe(pr(t, 2, 2.8))); }; } });

ef('11', { id: 'revelacao', nome: 'Revelação', dur: 4.0, kf: 2.8, quando: 'bastidor: "como eu fiz", o processo por trás', feito: 'efeitos-video-dinamico #11',
  init(s) { const ui = el(s, cheio + 'background:#1e1d1b');
    const tl = el(ui, 'left:0;top:440px;width:360px;height:200px;background:#161513');
    const cores = ['#6b5a3e', OU, '#4a4640', '#7a3a33'];
    [0, 1, 2].forEach(r => { let x = 10; const R = rnd(r + 4); while (x < 340) { const w = 30 + R() * 70; el(tl, `left:${x}px;top:${20 + r * 40}px;width:${w - 4}px;height:30px;border-radius:4px;background:${cores[(r + Math.floor(x)) % 4]}`); x += w; } });
    const ph = el(tl, `left:120px;top:8px;width:2px;height:140px;background:${VM}`);
    el(ui, `left:12px;top:60px;width:70px;height:360px;background:#262522;border-radius:6px`); el(ui, `left:278px;top:60px;width:70px;height:360px;background:#262522;border-radius:6px`);
    const v = el(s, cheio + 'overflow:hidden;transform-origin:180px 0'); sala(v); pessoa(v);
    return t => { const k = ioc(pr(t, .8, 1.8)); v.style.transform = `translateY(${60 * k}px) scale(${1 - .45 * k})`; v.style.borderRadius = 8 * k + 'px'; ph.style.left = (120 + 50 * t) + 'px'; }; } });

ef('12', { id: 'chroma-key', nome: 'Chroma key', dur: 3.2, kf: 2.4, quando: 'produto, site, oferta ou link atrás de você', feito: 'efeitos-video-dinamico #12 (recorte)',
  init(s) { const site = el(s, cheio + 'background:#f4f2ec');
    el(site, `left:0;top:0;width:360px;height:54px;background:${K}`); el(site, `left:20px;top:18px;font:700 14px ${TD};color:${CR}`, 'sua marca');
    el(site, `left:24px;top:100px;width:300px;font:800 34px/1.05 ${TD};color:${K};letter-spacing:-.02em`, 'Planilha de gastos do mês');
    el(site, `left:24px;top:200px;width:150px;height:44px;border-radius:6px;background:${OU};font:700 14px/44px ${TW};color:${K};text-align:center`, 'Baixar grátis');
    const g = el(s, cheio + 'background:#2fae4e'); pessoa(s, 'z-index:3');
    return t => { const k = ioc(pr(t, .8, 1.3)); g.style.clipPath = `inset(0 0 0 ${k * 100}%)`; }; } });

ef('13', { id: 'recorte-papel', nome: 'Recorte de papel', dur: 3.4, kf: 2.4, quando: 'tom leve, quebra de ritmo, humor', feito: 'efeitos-video-dinamico #13 (recorte)',
  init(s) { el(s, cheio + 'background:#cbb68e'); grao(s, .25);
    const p = pessoa(s, 'filter:drop-shadow(3px 0 0 #fff) drop-shadow(-3px 0 0 #fff) drop-shadow(0 3px 0 #fff) drop-shadow(0 -3px 0 #fff) drop-shadow(4px 5px 0 rgba(0,0,0,.25))');
    const fig = [[40, 120, VM, 'polygon(50% 0,61% 35%,98% 35%,68% 57%,79% 91%,50% 70%,21% 91%,32% 57%,2% 35%,39% 35%)'], [250, 100, OU, 'circle(50%)'], [270, 220, '#2b5d8a', 'polygon(0 30%,60% 30%,60% 0,100% 50%,60% 100%,60% 70%,0 70%)']];
    const fs = fig.map(f => el(s, `left:${f[0]}px;top:${f[1]}px;width:64px;height:64px;background:${f[2]};clip-path:${f[3]}`));
    return t => { const q = Math.floor(t * 8), r = rnd(q + 1); p.style.transform = `translate(${(r() - .5) * 4}px,${(r() - .5) * 4}px) rotate(${(r() - .5) * 1.6}deg)`;
      fs.forEach((f, i) => { const on = t > .5 + i * .4; f.style.opacity = on ? 1 : 0; f.style.transform = `rotate(${(r() - .5) * 10}deg)`; }); }; } });

ef('14', { id: 'rabisco-vivo', nome: 'Rabisco vivo', dur: 3.2, kf: 2.0, quando: '"olha isso", conquista, ênfase pessoal', feito: 'efeitos-video-dinamico #14 (recorte)',
  init(s) { sala(s); pessoa(s, 'z-index:3');
    const sv = el(s, cheio + 'z-index:4', `<svg width="360" height="640" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <path d="M120 250 L150 214 L180 246 L210 212 L240 250" stroke="${OU}" stroke-width="5" pathLength="100" stroke-dasharray="100"/>
      <path d="M40 200 C60 230 70 280 112 300 M98 284 L112 300 L92 306" stroke="${CR}" stroke-width="4" pathLength="100" stroke-dasharray="100"/>
      <path d="M300 300 l8 -18 l8 18 l-18 -10 h20 z" stroke="${CR}" stroke-width="3.5" pathLength="100" stroke-dasharray="100"/>
      <path d="M60 140 c30 -14 60 -14 96 -2" stroke="${VM}" stroke-width="4" pathLength="100" stroke-dasharray="100"/></svg>`);
    const ps = [...sv.querySelectorAll('path')];
    return t => { const q = Math.floor(t * 8), r = rnd(q + 3); sv.style.transform = `translate(${(r() - .5) * 2.5}px,${(r() - .5) * 2.5}px)`;
      ps.forEach((p, i) => p.style.strokeDashoffset = 100 * (1 - oc(pr(t, .3 + i * .3, .7 + i * .3)))); }; } });

ef('15', { id: 'vertigem', nome: 'Vertigem', dur: 2.8, kf: 1.8, quando: 'pergunta provocativa, choque, tensão antes da virada', feito: 'efeitos-video-dinamico #15 (recorte)',
  init(s) { el(s, cheio + `background:${K}`); const tn = el(s, cheio);
    for (let i = 0; i < 9; i++) { const w = 40 + i * 44, h = w * 1.7; el(tn, `left:${180 - w / 2}px;top:${300 - h / 2}px;width:${w}px;height:${h}px;border:2px solid ${i % 2 ? '#3a352c' : OU};opacity:${1 - i * .08}`); }
    const p = pessoa(s, 'z-index:3');
    return t => { const k = ioc(pr(t, .3, 2.4)); tn.style.transform = `scale(${1 + 1.1 * k})`; p.style.transform = `scale(${1 - .06 * k})`; }; } });

ef('16', { id: 'capa-revista', nome: 'Capa de revista', dur: 3.6, kf: 2.8, quando: 'autoridade, título do assunto, apresentação', feito: 'efeitos-video-dinamico #16 (recorte)',
  init(s) { el(s, cheio + 'background:#e9e2d2');
    const mt = el(s, `left:14px;top:40px;font:800 84px/1 ${TD};color:${VM};letter-spacing:-.05em`, 'EXTRATO');
    pessoa(s, 'z-index:3;transform:translateY(-30px) scale(1.05)');
    const L = ['O fim do carro financiado?', 'A conta que a concessionária não mostra', 'Elétrico x flex em 5 anos'];
    const ls = L.map((x, i) => el(s, `left:18px;top:${330 + i * 62}px;width:120px;font:800 15px/1.1 ${TD};color:${K};z-index:4;border-top:3px solid ${K};padding-top:6px`, x));
    el(s, `left:262px;top:556px;width:80px;height:46px;background:repeating-linear-gradient(90deg,${K} 0 2px,transparent 2px 4px,${K} 4px 5px,transparent 5px 8px);z-index:4`);
    el(s, `left:16px;top:146px;font:600 10px ${TM};color:${K};z-index:4`, 'nº 5 · dezembro 2026');
    return t => { mt.style.transform = `translateY(${(1 - oc(pr(t, 0, .5))) * -140}px)`; ls.forEach((l, i) => { const k = oc(pr(t, .7 + i * .3, 1 + i * .3)); l.style.opacity = k; l.style.transform = `translateX(${(1 - k) * -30}px)`; }); }; } });

ef('17', { id: 'letra-vidro', nome: 'Letra de vidro', dur: 3.2, kf: 2.4, quando: 'uma palavra-tema única atrás de você: "JUROS", "RESERVA"', feito: 'efeitos-video-dinamico #17 (recorte)',
  init(s) { sala(s); const w = el(s, `left:0;top:150px;width:360px;text-align:center;font:800 112px/1 ${TD};letter-spacing:-.04em;color:rgba(242,237,224,.16);-webkit-text-stroke:1.5px rgba(242,237,224,.7);transform-origin:180px 60px`, 'JUROS');
    pessoa(s, 'z-index:3'); s.style.perspective = '600px';
    return t => { const k = oc(pr(t, .2, .9)); w.style.transform = `rotateX(${80 * (1 - k)}deg)`; w.style.filter = `blur(${16 * (1 - k)}px)`; w.style.opacity = k; }; } });

// ===================== TRANSIÇÕES =====================
const tr = d => add(Object.assign({ grupo: 'transicao', dur: 2.4, kf: 1.15 }, d));

tr({ id: 'corte-seco', nome: 'Corte seco', quando: 'a maioria das trocas; zero quadros', feito: 'CapCut: só cortar; ffmpeg concat',
  init: transicao((p, A, B) => { const rg = regua(p, 2.4, [{ t: 1.2 }]); return t => { rg(t); A.style.display = t < 1.2 ? 'block' : 'none'; }; }) });

tr({ id: 'jump-cut', nome: 'Jump cut', quando: 'tirar pausas da fala; alterne com punch-in para não parecer pulo', feito: 'etapa 1 (cortes)',
  init(s) { const A = cenaA(s, ''); const rg = regua(s, 2.4, [{ t: 1.0, ate: 1.3 }]);
    el(s, `left:20px;top:84px;font:500 10px ${TM};color:${VM}`, 'pausa removida');
    return t => { rg(t); A.p.style.transform = t > 1.15 ? 'translateX(6px) rotate(2deg)' : 'none'; }; } });

tr({ id: 'j-cut', nome: 'J-cut e L-cut', dur: 3.4, kf: 1.7, quando: 'J: a voz da próxima cena entra antes da imagem; L: a voz continua sobre a imagem nova', feito: 'CapCut: separar áudio e deslocar',
  init(s) { const tela = el(s, 'left:30px;top:90px;width:300px;height:300px;overflow:hidden;border-radius:6px');
    const A = el(tela, 'left:0;top:0;width:360px;height:640px;transform:scale(.833);transform-origin:0 0'); const a = cenaA(A, ''); const B = cenaB(A, '');
    el(s, cheio + 'z-index:-1;background:' + K);
    const tl = el(s, 'left:30px;top:420px;width:300px;height:140px');
    el(tl, `left:0;top:0;font:500 10px ${TM};color:${CZ}`, 'vídeo'); el(tl, `left:0;top:64px;font:500 10px ${TM};color:${CZ}`, 'áudio');
    el(tl, `left:0;top:16px;width:170px;height:36px;background:#3a352c;border-radius:4px;font:600 12px/36px ${TW};color:${CR};padding-left:8px`, 'A');
    el(tl, `left:172px;top:16px;width:128px;height:36px;background:${OU};border-radius:4px;font:600 12px/36px ${TW};color:${K};padding-left:8px`, 'B');
    el(tl, `left:0;top:80px;width:118px;height:36px;background:#3a352c;border-radius:4px;font:600 12px/36px ${TW};color:${CR};padding-left:8px`, 'voz A');
    const vb = el(tl, `left:120px;top:80px;width:180px;height:36px;background:${OU};border-radius:4px;font:600 12px/36px ${TW};color:${K};padding-left:8px`, 'voz B já entra');
    const ph = el(tl, `left:0;top:12px;width:2px;height:110px;background:${VM}`);
    return t => { const x = t / 3.4 * 300; ph.style.left = x + 'px'; B.style.display = x > 172 ? 'block' : 'none'; vb.style.boxShadow = x > 120 && x < 172 ? `0 0 0 3px ${VM}` : 'none'; }; } });

tr({ id: 'match-cut', nome: 'Match cut', quando: 'antes e depois, A x B, "um ano depois": forma igual nos dois planos', feito: 'gravação planejada + corte seco',
  init(s) { el(s, cheio + `background:${K}`);
    const m = el(s, `left:100px;top:220px;width:160px;height:160px;border-radius:50%;background:${OU};font:800 52px/160px ${TD};color:${K};text-align:center`, 'R$');
    const r = el(s, 'left:100px;top:220px;width:160px;height:160px', `<svg viewBox="0 0 160 160"><circle cx="80" cy="80" r="78" fill="#1c1c1c"/><circle cx="80" cy="80" r="50" fill="#9a958a"/>${[0, 72, 144, 216, 288].map(a => `<rect x="76" y="34" width="8" height="46" fill="#5a564e" transform="rotate(${a} 80 80)"/>`).join('')}<circle cx="80" cy="80" r="12" fill="#2a2a2a"/></svg>`);
    const rg = regua(s, 2.4, [{ t: 1.2 }]);
    return t => { rg(t); const a = t * 90; m.style.transform = r.style.transform = `rotate(${a}deg)`; m.style.display = t < 1.2 ? 'block' : 'none'; r.style.display = t < 1.2 ? 'none' : 'block'; }; } });

tr({ id: 'empurrar', nome: 'Empurrar', quando: 'troca de tópico ou item de lista; sempre na mesma direção', feito: 'CapCut Push; @remotion/transitions slide; ffmpeg xfade slideleft',
  init: transicao((p, A, B) => t => { const k = ioc(pr(t, 1.0, 1.3)); A.style.transform = `translateX(${-360 * k}px)`; B.style.transform = `translateX(${360 * (1 - k)}px)`; }) });

tr({ id: 'exchange', nome: 'Exchange (troca)', quando: 'antes x depois, A x B, entrada de print', feito: 'CapCut Exchange; Remotion',
  init: transicao((p, A, B) => { A.style.zIndex = 2; return t => { const k = ioc(pr(t, .95, 1.4)); A.style.transform = `scale(${1 - .7 * k})`; A.style.opacity = 1 - pr(t, 1.2, 1.4); B.style.transform = `scale(${.3 + .7 * k})`; B.style.borderRadius = 20 * (1 - k) + 'px'; }; }) });

tr({ id: 'zoom-in', nome: 'Zoom in (transição)', quando: 're-gancho, revelar um número, entrar no detalhe do print', feito: 'CapCut Zoom In / Pull In; xfade zoomin',
  init: transicao((p, A, B) => { A.style.zIndex = 2; A.style.transformOrigin = '180px 400px'; return t => { const k = pr(t, .95, 1.25); A.style.transform = `scale(${1 + 2.5 * k * k})`; A.style.opacity = 1 - pr(t, 1.15, 1.25); B.style.transform = `scale(${1.25 - .25 * oc(pr(t, 1.15, 1.5))})`; }; }) });

tr({ id: 'desfocado-cruzado', nome: 'Desfocado cruzado', quando: 'passagem de tempo, tom reflexivo, entrada no CTA final', feito: 'CapCut Blur; xfade fade + boxblur',
  init: transicao((p, A, B) => { A.style.zIndex = 2; return t => { const k = ioc(pr(t, .9, 1.5)); A.style.opacity = 1 - k; A.style.filter = `blur(${12 * k}px)`; B.style.filter = `blur(${12 * (1 - k)}px)`; }; }) });

tr({ id: 'fade-preto', nome: 'Fade para preto', quando: 'antes da virada ("mas…") e no fim; 0,5 s com silêncio', feito: 'CapCut Fade to Black; xfade fadeblack',
  init: transicao((p, A, B) => { const pt = el(p, cheio + `background:${K};z-index:5`); return t => { A.style.display = t < 1.2 ? 'block' : 'none'; pt.style.opacity = t < 1.2 ? pr(t, .95, 1.2) : 1 - pr(t, 1.2, 1.45); }; }) });

tr({ id: 'apagamento', nome: 'Apagamento lateral', quando: 'narrativa passo a passo: "primeiro… depois…"', feito: 'CapCut Wipe; xfade wiperight',
  init: transicao((p, A, B) => { B.style.zIndex = 2; const l = el(p, `top:0;width:3px;height:640px;background:${OU};z-index:3`); return t => { const k = ioc(pr(t, 1.0, 1.4)); B.style.clipPath = `inset(0 ${100 - k * 100}% 0 0)`; l.style.left = 360 * k + 'px'; l.style.opacity = k > 0 && k < 1 ? 1 : 0; }; }) });

tr({ id: 'apagamento-diagonal', nome: 'Apagamento diagonal', quando: 'revelação controlada de tabela ou gráfico', feito: 'CapCut Diagonal Wipe; xfade diagtl',
  init: transicao((p, A, B) => { B.style.zIndex = 2; return t => { const k = ioc(pr(t, 1.0, 1.5)) * 200; B.style.clipPath = `polygon(0 0,${k}% 0,0 ${k}%)`; }; }) });

tr({ id: 'revelar-meio', nome: 'Revelar (abre ao meio)', quando: 'o payoff: o resultado da conta, o "uau" do vídeo', feito: 'CapCut Open; xfade vertopen',
  init(s) { cenaB(s); const t1 = cenaA(s, ''), t2 = cenaA(s, ''); t1.style.clipPath = 'inset(0 50% 0 0)'; t2.style.clipPath = 'inset(0 0 0 50%)';
    return t => { const k = ioc(pr(t, 1.0, 1.5)); t1.style.transform = `translateX(${-180 * k}px)`; t2.style.transform = `translateX(${180 * k}px)`; }; } });

tr({ id: 'virar-pagina', nome: 'Virar página', quando: 'séries e capítulos: "Extrato #5", "parte 2"', feito: 'CapCut Page Turn; Remotion',
  init: transicao((p, A, B) => { p.style.perspective = '900px'; A.style.zIndex = 2; A.style.transformOrigin = '0 50%'; A.style.backfaceVisibility = 'hidden';
    const sh = el(p, cheio + 'z-index:1;background:linear-gradient(90deg,rgba(0,0,0,.5),transparent 60%)');
    return t => { const k = ioc(pr(t, .9, 1.5)); A.style.transform = `rotateY(${-120 * k}deg)`; A.style.display = k >= 1 ? 'none' : 'block'; sh.style.opacity = 1 - k; }; }) });

tr({ id: 'falha', nome: 'Falha (glitch)', quando: 'uma vez por vídeo: quebrar uma crença, erro na conta', feito: 'CapCut Glitch; Remotion',
  init(s) { const base = []; const fx = [];
    const A = cenaA(s, ''), B = cenaB(s, ''); base.push(A, B);
    for (let i = 0; i < 8; i++) { const w = el(s, `left:0;top:${i * 80}px;width:360px;height:80px;overflow:hidden;z-index:3`); const inn = el(w, `left:0;top:${-i * 80}px;width:360px;height:640px`); const c = (i % 2 ? cenaB : cenaA)(inn, ''); fx.push(w); }
    const rgb = el(s, cheio + `z-index:4;mix-blend-mode:screen;background:linear-gradient(90deg,rgba(255,0,48,.0),rgba(255,0,48,.18) 50%,rgba(0,200,255,.14))`);
    return t => { const on = t > 1.0 && t < 1.35, r = rnd(Math.floor(t * 30) + 1); A.style.display = t < 1.2 ? 'block' : 'none';
      fx.forEach(w => { w.style.display = on && r() > .35 ? 'block' : 'none'; w.style.transform = `translateX(${(r() - .5) * 60}px)`; }); rgb.style.display = on ? 'block' : 'none'; rgb.style.transform = `translateX(${(r() - .5) * 30}px)`; }; } });

tr({ id: 'persianas', nome: 'Persianas', quando: 'revelação lenta de uma lista', feito: 'CapCut Blinds; xfade hlslice',
  init(s) { cenaA(s, ''); const st = [];
    for (let i = 0; i < 6; i++) { const w = el(s, `left:${i * 60}px;top:0;width:60px;height:640px;overflow:hidden;z-index:2;transform-origin:0 0`); const inn = el(w, `left:${-i * 60}px;top:0;width:360px;height:640px`); cenaB(inn, ''); st.push(w); }
    return t => st.forEach((w, i) => w.style.transform = `scaleX(${ioc(pr(t, .9 + i * .07, 1.25 + i * .07))})`); } });

window.DEMOS = D;
window.GRUPOS = { elemento: 'Elementos', efeito: 'Efeitos', transicao: 'Transições' };
}
