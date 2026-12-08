// Grava um GIF curto (270x480, 15 fps) de cada demo da galeria em clipes/<id>.gif
// Uso: node gravar.mjs [--ids orbita,checklist] [--stills pasta]   (--stills só salva o quadro-chave em PNG)
import { createRequire } from 'module';
import { execFileSync } from 'child_process';
import { mkdtempSync, mkdirSync, rmSync } from 'fs';
import { tmpdir } from 'os';
import { join, dirname } from 'path';
import { fileURLToPath, pathToFileURL } from 'url';

const { chromium } = createRequire(import.meta.url)('playwright');
const aqui = dirname(fileURLToPath(import.meta.url));
const arg = n => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : null; };
const FPS = 15, W = 270, H = 480;
const stills = arg('--stills');
const saida = join(aqui, 'clipes');
mkdirSync(stills || saida, { recursive: true });

const nav = await chromium.launch();
const pg = await nav.newPage({ viewport: { width: 360, height: 640 } });
await pg.goto(pathToFileURL(join(aqui, 'index.html')).href);
let ids = await pg.evaluate(() => DEMOS.map(d => d.id));
if (arg('--ids')) ids = arg('--ids').split(',');

for (const id of ids) {
  await pg.goto(pathToFileURL(join(aqui, 'index.html')).href + '?cap=' + id);
  await pg.waitForFunction(() => window.pronto === true);
  const { dur, kf } = await pg.evaluate(i => { const d = DEMOS.find(x => x.id === i); return { dur: d.dur, kf: d.kf }; }, id);
  if (stills) {
    await pg.evaluate(t => quadro(t), kf);
    await pg.screenshot({ path: join(stills, id + '.png'), clip: { x: 0, y: 0, width: 360, height: 640 } });
    continue;
  }
  const tmp = mkdtempSync(join(tmpdir(), 'gal-'));
  const n = Math.round(dur * FPS);
  for (let i = 0; i < n; i++) {
    await pg.evaluate(t => quadro(t), i / FPS);
    await pg.screenshot({ path: join(tmp, String(i).padStart(4, '0') + '.png'), clip: { x: 0, y: 0, width: 360, height: 640 } });
  }
  const gif = join(saida, id + '.gif');
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', join(tmp, '%04d.png'),
    '-vf', `scale=${W}:${H}:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle`,
    '-loop', '0', gif]);
  rmSync(tmp, { recursive: true, force: true });
  console.log('ok', id);
}
await nav.close();
