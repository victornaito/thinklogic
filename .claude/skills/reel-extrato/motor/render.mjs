// Renderiza o post.html de um episódio quadro a quadro e monta o MP4 (sem som) com ffmpeg.
//
// Uso:
//   node render.mjs posts/<tema>                    -> posts/<tema>/<nome>.mp4 (1080x1920, 30 fps)
//   node render.mjs posts/<tema> --rascunho         -> posts/<tema>/rascunho.mp4 (540x960, rápido, para revisão)
//   node render.mjs posts/<tema> --stills 0,5.4,12  -> posts/<tema>/still-<t>.png
//   node render.mjs posts/<tema> --stills cenas     -> um still no fim de cada cena (tudo já animado)
//   node render.mjs posts/<tema> --saida outro.mp4
import { spawn } from 'node:child_process';
import path from 'node:path';
import { FPS, abrir, config, opcao, pastaDoEpisodio } from './comum.mjs';

const dir = pastaDoEpisodio(process.argv[2]);
const cfg = config(dir);
const rascunho = !!opcao('--rascunho');
const stills = opcao('--stills');
const { browser, page } = await abrir(dir, { escala: rascunho ? 0.5 : 1 });

if (stills) {
  let tempos;
  if (stills === 'cenas' || stills === true) {
    tempos = await page.evaluate(() => [...document.querySelectorAll('.scene')].map(s => +(+s.dataset.end - 0.05).toFixed(2)));
  } else {
    tempos = String(stills).split(',').map(Number);
  }
  for (const t of tempos) {
    await page.evaluate(x => window.render(x), t);
    const f = path.join(dir, `still-${t}.png`);
    await page.screenshot({ path: f });
    console.log(f);
  }
  await browser.close();
  process.exit(0);
}

const saidaOpt = opcao('--saida');
const out = typeof saidaOpt === 'string' ? path.resolve(saidaOpt)
  : path.join(dir, rascunho ? 'rascunho.mp4' : `${cfg.nome}.mp4`);
const duration = await page.evaluate(() => window.DURATION);
const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', rascunho ? '28' : '18', '-preset', rascunho ? 'veryfast' : 'medium',
  '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });

const frames = Math.round(duration * FPS);
for (let i = 0; i < frames; i++) {
  await page.evaluate(x => window.render(x), i / FPS);
  const buf = await page.screenshot({ type: 'jpeg', quality: rascunho ? 80 : 95 });
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  if (i % 150 === 0) console.log(`quadro ${i}/${frames}`);
}
ff.stdin.end();
await new Promise(r => ff.on('close', r));
await browser.close();
console.log('ok', out);
