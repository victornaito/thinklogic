// Funções comuns do motor do Extrato: abre o post.html de um episódio no Chromium.
import { existsSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';

// require() acha o playwright no node_modules do motor, de pastas acima ou no NODE_PATH/global.
const { chromium } = createRequire(import.meta.url)('playwright');

export const W = 1080, H = 1920, FPS = 30;

export function pastaDoEpisodio(arg) {
  if (!arg || arg.startsWith('--')) {
    console.error('uso: node <script> posts/<tema> [opções]');
    process.exit(1);
  }
  const dir = path.resolve(arg);
  if (!existsSync(path.join(dir, 'post.html'))) {
    console.error(`não achei post.html em ${dir}`);
    process.exit(1);
  }
  return dir;
}

export function config(dir) {
  const f = path.join(dir, 'extrato.json');
  if (!existsSync(f)) {
    console.error(`falta ${f}. Copie de .claude/skills/reel-extrato/modelos/extrato.json`);
    process.exit(1);
  }
  return JSON.parse(readFileSync(f, 'utf8'));
}

export async function abrir(dir, { escala = 1 } = {}) {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: escala });
  await page.goto('file://' + path.join(dir, 'post.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(500);
  return { browser, page };
}

export function opcao(nome) {
  const i = process.argv.indexOf(nome);
  if (i < 0) return undefined;
  const v = process.argv[i + 1];
  return v === undefined || v.startsWith('--') ? true : v;
}
