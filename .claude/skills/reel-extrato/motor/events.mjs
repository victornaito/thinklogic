// Lê os tempos das animações do post.html e grava events.json (usado pela trilha sonora).
// Uso: node events.mjs posts/<tema>
import { writeFileSync } from 'node:fs';
import path from 'node:path';
import { abrir, pastaDoEpisodio } from './comum.mjs';

const dir = pastaDoEpisodio(process.argv[2]);
const { browser, page } = await abrir(dir);

const data = await page.evaluate(() => {
  const ev = [];
  const scenes = [...document.querySelectorAll('.scene')];
  scenes.forEach((s, i) => {
    const st = +s.dataset.start;
    ev.push({ type: 'scene', t: st, idx: i });
    const rel = (el, k, d = 0) => el.dataset[k] !== undefined ? parseFloat(el.dataset[k]) : d;
    s.querySelectorAll('[data-a]').forEach(el => {
      const a = el.dataset.a;
      if (a === 'up' || a === 'fade') return;
      ev.push({ type: a, t: st + rel(el, 't'), d: rel(el, 'd', .45) });
    });
    s.querySelectorAll('[data-count]').forEach(el => ev.push({ type: 'count', t: st + rel(el, 't'), d: rel(el, 'cd', 1) }));
    s.querySelectorAll('[data-pulse]').forEach(el => ev.push({ type: 'pulse', t: st + +el.dataset.pulse }));
    s.querySelectorAll('[data-strike]').forEach(el => ev.push({ type: 'strike', t: st + +el.dataset.strike }));
    if (s.querySelector('#beam')) ev.push({ type: 'balance', t: st + 1.2 });
  });
  return { duration: window.DURATION, events: ev.sort((a, b) => a.t - b.t) };
});

writeFileSync(path.join(dir, 'events.json'), JSON.stringify(data, null, 1));
await browser.close();
console.log('ok events.json', data.events.length, 'eventos,', data.duration, 's');
