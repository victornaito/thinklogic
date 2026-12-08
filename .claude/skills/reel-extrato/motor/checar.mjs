// Checagem de um episódio antes de publicar.
//
// Uso: node checar.mjs posts/<tema> [--imagens]
//   --imagens  salva posts/<tema>/zonas-cena-N.png: o fim de cada cena com as zonas proibidas pintadas por cima.
//
// Saída: lista de ERROS (bloqueiam a publicação, código de saída 1) e AVISOS (olhar com atenção).
// O que é checado:
//   1. zonas seguras do Reels (legenda/descrição embaixo, botões à direita, barra do topo)
//   2. texto saindo da tela ou da caixa
//   3. tempo de leitura de cada bloco de texto e densidade de palavras por cena
//   4. intervalo entre linhas de tabela (regra da série: pelo menos 2,5 s)
//   5. fontes e imagens carregadas
//   6. cenas encadeadas sem buraco e events.json atualizado
//   7. travessão no texto da tela e na legenda.md
//   8. volume do -com-som.mp4 (-14 LUFS, pico até -1 dBTP)
import { existsSync, readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { H, W, abrir, config, opcao, pastaDoEpisodio } from './comum.mjs';

// Zonas que a interface do Instagram cobre num Reel 1080x1920.
const ZONAS = [
  { nome: 'topo (barra do app)', x0: 0, y0: 0, x1: W, y1: 110 },
  { nome: 'base (legenda e @ do perfil)', x0: 0, y0: Math.round(H * 0.8), x1: W, y1: H },
  { nome: 'direita (curtir, comentar, compartilhar)', x0: W - 120, y0: Math.round(H * 0.5), x1: W, y1: H },
];
// Limites calibrados nos Extratos #1 a #4 (o #4 é a referência do ritmo atual da série).
// Tempo de leitura: o bloco precisa ficar legível pelo menos BASE + palavras / PALAVRAS_POR_S segundos.
const LEITURA = { BASE: 1.0, PALAVRAS_POR_S: 6 };
const DENSIDADE_MAX = 5.0;   // palavras por segundo na cena inteira (#1 e #2 passavam de 6 e a audiência pediu mais calma)
const LINHA_MIN = 2.5;       // segundos entre linhas de tabela (.row, .case), regra da série
const LINHA_FOLGA = 0.25;
const ALVO_PICO = -1.0;    // dBTP, medido no arquivo final (depois do AAC)

const dir = pastaDoEpisodio(process.argv[2]);
const cfg = config(dir);
const imagens = !!opcao('--imagens');
const erros = [], avisos = [];
const erro = m => erros.push(m), aviso = m => avisos.push(m);

const { browser, page } = await abrir(dir);

// 5. fontes e imagens
const recursos = await page.evaluate(async () => {
  await document.fonts.ready;
  const fontes = [...document.fonts].map(f => ({ familia: f.family.replace(/"/g, ''), status: f.status }));
  const usadas = new Set();
  document.querySelectorAll('#stage *').forEach(el => usadas.add(getComputedStyle(el).fontFamily.split(',')[0].replace(/["']/g, '').trim()));
  const imgs = [...document.images].map(i => ({ src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0 }));
  return { fontes, usadas: [...usadas], imgs };
});
for (const fam of recursos.usadas) {
  if (['sans-serif', 'serif', 'monospace'].includes(fam)) continue;
  const f = recursos.fontes.filter(x => x.familia === fam);
  if (!f.length || !f.some(x => x.status === 'loaded')) erro(`fonte "${fam}" não carregou: o vídeo sairia com a fonte reserva. Confira a internet ou baixe a fonte para o projeto.`);
}
for (const i of recursos.imgs) if (!i.ok) erro(`imagem não carregou: ${i.src}`);

// 6. cenas e events.json
const cenas = await page.evaluate(() => [...document.querySelectorAll('.scene')].map(s => ({
  inicio: +s.dataset.start, fim: +s.dataset.end, saida: s.dataset.fadeout !== undefined ? +s.dataset.fadeout : 0.3,
  titulo: (s.querySelector('.cap')?.innerText || s.innerText).replace(/\s+/g, ' ').trim().slice(0, 50),
})));
const duracao = await page.evaluate(() => window.DURATION);
cenas.forEach((c, i) => {
  if (i > 0 && Math.abs(c.inicio - cenas[i - 1].fim) > 0.01) erro(`cena ${i + 1} começa em ${c.inicio}s, mas a cena ${i} termina em ${cenas[i - 1].fim}s (buraco ou sobreposição)`);
});
const evFile = path.join(dir, 'events.json');
if (existsSync(evFile)) {
  const ev = JSON.parse(readFileSync(evFile, 'utf8'));
  const ini = ev.events.filter(e => e.type === 'scene').map(e => e.t);
  if (ev.duration !== duracao || ini.length !== cenas.length || ini.some((t, i) => Math.abs(t - cenas[i].inicio) > 0.01)) {
    erro('events.json está desatualizado em relação ao post.html: rode events.mjs e trilha.py de novo');
  }
} else aviso('ainda não existe events.json (rode events.mjs antes da trilha)');
if (cfg.virada_cena >= cenas.length) erro(`extrato.json: virada_cena=${cfg.virada_cena}, mas só existem ${cenas.length} cenas (índice começa em 0)`);
if (duracao > 90) aviso(`duração de ${duracao}s: acima de 90 s o Reel perde alcance`);

// 1 a 4 e 7, cena por cena
// elementos fixos (fora das cenas): cabeçalho, rodapé, marca
const fixos = await page.evaluate(() => {
  const out = [];
  document.querySelectorAll('#stage > *:not(.scene)').forEach(el => {
    const texto = el.innerText.replace(/\s+/g, ' ').trim();
    if (!texto) return;
    const r = el.getBoundingClientRect();
    out.push({ texto, caixa: { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom } });
  });
  return out;
});
for (const b of fixos) {
  for (const z of ZONAS) {
    if (b.caixa.x0 < z.x1 && b.caixa.x1 > z.x0 && b.caixa.y0 < z.y1 && b.caixa.y1 > z.y0) {
      aviso(`elemento fixo "${b.texto.slice(0, 40)}" fica o vídeo todo na zona ${z.nome}: aceitável para decoração, ruim se for CTA`);
    }
  }
  if (b.texto.includes('—')) erro(`travessão no elemento fixo "${b.texto.slice(0, 40)}"`);
}

for (let i = 0; i < cenas.length; i++) {
  const c = cenas[i];
  const tMedida = +(c.fim - c.saida - 0.02).toFixed(3);
  await page.evaluate(t => window.render(t), tMedida);
  const blocos = await page.evaluate(({ i, W }) => {
    const s = document.querySelectorAll('.scene')[i];
    const st = +s.dataset.start;
    const num = (el, k, d) => el.dataset[k] !== undefined ? parseFloat(el.dataset[k]) : d;
    const out = [];
    s.querySelectorAll('[data-a]').forEach(el => {
      const texto = el.innerText.replace(/\s+/g, ' ').trim();
      if (!texto) return;
      // tempo em que o bloco fica legível: o próprio data-a + o maior contador ou risco dentro dele
      let pronto = num(el, 't', 0) + num(el, 'd', .45);
      el.querySelectorAll('[data-count]').forEach(n => { pronto = Math.max(pronto, num(n, 't', 0) + num(n, 'cd', 1)); });
      const r = el.getBoundingClientRect();
      // texto que vaza da própria caixa (comparando o retângulo das linhas com o do bloco)
      let vaza = false;
      el.querySelectorAll('*').forEach(f => { if (f.scrollWidth > f.clientWidth + 2 && getComputedStyle(f).overflow !== 'visible') vaza = true; });
      const rng = document.createRange(); rng.selectNodeContents(el);
      const rt = rng.getBoundingClientRect();
      out.push({
        texto, palavras: texto.split(' ').filter(w => /[\p{L}\p{N}]/u.test(w)).length,
        aparece: st + num(el, 't', 0), pronto: st + pronto,
        tabela: el.matches('.row:not(.colh), .case'),
        caixa: { x0: Math.min(r.left, rt.left), y0: Math.min(r.top, rt.top), x1: Math.max(r.right, rt.right), y1: Math.max(r.bottom, rt.bottom) },
        vaza,
      });
    });
    return out;
  }, { i, W });

  const nome = `cena ${i + 1} (${c.inicio}–${c.fim}s, "${c.titulo}")`.replace('–', ' a ');
  let palavrasCena = 0, ultimaLinha = null;
  for (const b of blocos) {
    palavrasCena += b.palavras;
    const curto = b.texto.length > 40 ? b.texto.slice(0, 40) + '…' : b.texto;
    for (const z of ZONAS) {
      if (b.caixa.x0 < z.x1 && b.caixa.x1 > z.x0 && b.caixa.y0 < z.y1 && b.caixa.y1 > z.y0) {
        erro(`${nome}: "${curto}" cai na zona ${z.nome} (y ${Math.round(b.caixa.y0)} a ${Math.round(b.caixa.y1)}, x ${Math.round(b.caixa.x0)} a ${Math.round(b.caixa.x1)})`);
      }
    }
    if (b.caixa.x0 < 0 || b.caixa.x1 > W) erro(`${nome}: "${curto}" sai da tela na horizontal`);
    if (b.vaza) aviso(`${nome}: "${curto}" está cortado dentro da própria caixa`);
    if (b.pronto > c.fim - c.saida) erro(`${nome}: "${curto}" termina de animar em ${b.pronto.toFixed(1)}s, depois que a cena já começou a sair`);
    const naTela = c.fim - b.pronto;
    const precisa = LEITURA.BASE + b.palavras / LEITURA.PALAVRAS_POR_S;
    if (naTela < precisa) aviso(`${nome}: "${curto}" (${b.palavras} palavras) fica ${naTela.toFixed(1)}s legível; o ideal é pelo menos ${precisa.toFixed(1)}s`);
    if (b.tabela) {
      if (ultimaLinha !== null && b.aparece - ultimaLinha < LINHA_MIN - LINHA_FOLGA) {
        aviso(`${nome}: linha "${curto}" entra ${(b.aparece - ultimaLinha).toFixed(1)}s depois da anterior (regra da série: ${LINHA_MIN}s)`);
      }
      ultimaLinha = b.aparece;
    }
    if (b.texto.includes('—')) erro(`${nome}: travessão no texto da tela: "${curto}"`);
  }
  const dens = palavrasCena / (c.fim - c.inicio);
  if (dens > DENSIDADE_MAX) aviso(`${nome}: ${palavrasCena} palavras em ${(c.fim - c.inicio).toFixed(1)}s (${dens.toFixed(1)} por segundo; o limite é ${DENSIDADE_MAX})`);

  if (imagens) {
    await page.evaluate(({ ZONAS }) => {
      const d = document.createElement('div'); d.id = '__zonas';
      d.innerHTML = ZONAS.map(z => `<div style="position:absolute;left:${z.x0}px;top:${z.y0}px;width:${z.x1 - z.x0}px;height:${z.y1 - z.y0}px;background:rgba(255,0,48,.28);outline:3px dashed #ff0030"></div>`).join('');
      d.style.cssText = 'position:absolute;inset:0;pointer-events:none;z-index:99';
      document.getElementById('stage').appendChild(d);
    }, { ZONAS });
    await page.screenshot({ path: path.join(dir, `zonas-cena-${i + 1}.png`) });
    await page.evaluate(() => document.getElementById('__zonas').remove());
  }
}
await browser.close();

// 7. legenda
const legenda = path.join(dir, 'legenda.md');
if (existsSync(legenda) && readFileSync(legenda, 'utf8').includes('—')) erro('legenda.md tem travessão');

// 8. volume do arquivo final
const final = path.join(dir, `${cfg.nome}-com-som.mp4`);
if (existsSync(final)) {
  const r = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', final, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8' });
  const resumo = r.stderr.slice(r.stderr.lastIndexOf('Summary:'));
  const lufs = parseFloat(resumo.match(/I:\s+(-?[\d.]+) LUFS/)?.[1]);
  const pico = parseFloat(resumo.match(/Peak:\s+(-?[\d.]+) dBFS/)?.[1]);
  if (Number.isNaN(lufs)) aviso('não consegui medir o volume do -com-som.mp4');
  else {
    if (Math.abs(lufs - -14) > 1) erro(`volume de ${lufs} LUFS no ${path.basename(final)} (alvo -14 ± 1). Rode juntar.py`);
    if (pico > ALVO_PICO) erro(`pico de ${pico} dBTP no ${path.basename(final)} (máximo -1). Rode juntar.py`);
    console.log(`volume: ${lufs} LUFS, pico ${pico} dBTP`);
  }
} else aviso(`ainda não existe ${path.basename(final)} (rode juntar.py)`);

console.log(`\nExtrato · ${cfg.nome} · ${cenas.length} cenas · ${duracao}s`);
if (erros.length) console.log(`\nERROS (${erros.length})\n` + erros.map(m => '  ✗ ' + m).join('\n'));
if (avisos.length) console.log(`\nAVISOS (${avisos.length})\n` + avisos.map(m => '  ! ' + m).join('\n'));
if (!erros.length && !avisos.length) console.log('\ntudo certo');
if (imagens) console.log(`\nimagens: ${dir}/zonas-cena-N.png`);
process.exit(erros.length ? 1 : 0);
