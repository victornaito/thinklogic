// Gera galeria/README.md a partir de demos.js (node indice.mjs)
import { readFileSync, writeFileSync } from 'fs';
import vm from 'vm';
const ctx = { window: {} }; vm.runInNewContext(readFileSync(new URL('demos.js', import.meta.url), 'utf8'), ctx);
const { DEMOS, GRUPOS } = ctx.window;
let md = `# Galeria de edição\n\nUm clipe curto (9:16, 2 a 4 s) de cada elemento, efeito e transição que os planos citam. No plano, use o código: \`ref: galeria #orbita\`.\n\n- Galeria interativa (todos tocando, busca e filtro): \`index.html\` (abrir no navegador ou pelo artefato publicado).\n- Gravar de novo: \`node gravar.mjs\` (todos) ou \`node gravar.mjs --ids orbita,checklist\`. Depois, \`node indice.mjs\` refaz este arquivo.\n- Pessoa, números e manchetes nos clipes são de exemplo. Regras de uso e acabamento: \`../referencias/elementos-visuais.md\` e \`../referencias/transicoes.md\`.\n`;
for (const g of Object.keys(GRUPOS)) {
  md += `\n## ${GRUPOS[g]}\n\n| Clipe | Nome e código | Quando | Feito com |\n|---|---|---|---|\n`;
  for (const d of DEMOS.filter(x => x.grupo === g))
    md += `| <img src="clipes/${d.id}.gif" width="135" alt="${d.nome}"> | **${d.nome}**${d.num ? ' (efeito ' + d.num + ')' : ''}<br>\`#${d.id}\` | ${d.quando} | ${d.feito} |\n`;
}
writeFileSync(new URL('README.md', import.meta.url), md);
console.log(DEMOS.length, 'itens');
