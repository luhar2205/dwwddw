// cards.mjs - transforma cartões em HTML em PNG transparente (Playwright, grátis).
// Uso: node cards.mjs cartoes.json pasta_saida
//
// cartoes.json = [
//   {"id": "c1", "tipo": "comentario", "nome": "m***a", "texto": "texto real, sem mudar",
//    "cor": "#FF7A59", "curtidas": 12},
//   {"id": "n1", "tipo": "notificacao", "app": "Pedidos", "titulo": "Novo pedido", "texto": "..."},
//   {"id": "t1", "tipo": "titulo", "texto": "Uma frase curta", "cor": "#111"},
//   {"id": "x1", "tipo": "html", "html": "<div class='card'>...</div>", "largura": 900}
// ]
// Regras do método: comentários reais, texto intocado, nomes escondidos.
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const here = path.dirname(fileURLToPath(import.meta.url));
// require funciona com o Playwright global e com o local do projeto
const { chromium } = createRequire(import.meta.url)('playwright');
const font = path.resolve(here, '..', 'assets', 'fonts', 'FunnelDisplay.ttf');
const [, , specFile, outDir] = process.argv;
if (!specFile || !outDir) { console.error('uso: node cards.mjs cartoes.json saida/'); process.exit(1); }
const cards = JSON.parse(fs.readFileSync(specFile, 'utf8'));
fs.mkdirSync(outDir, { recursive: true });

const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const initial = s => esc((s || '?').trim()[0]?.toUpperCase() || '?');

const css = `
@font-face { font-family: 'Funnel'; src: url(data:font/ttf;base64,${fs.readFileSync(font).toString('base64')}); font-weight: 300 800; }
* { box-sizing: border-box; margin: 0; }
body { background: transparent; font-family: 'Funnel', system-ui, sans-serif; padding: 40px; }
.card { width: var(--w, 900px); background: #fff; border-radius: 44px; padding: 40px 46px;
        box-shadow: 0 0 0 2px rgba(0,0,0,.05); color: #15171a; }
.row { display: flex; gap: 26px; align-items: flex-start; }
.av { flex: none; width: 96px; height: 96px; border-radius: 50%; display: grid; place-items: center;
      color: #fff; font-weight: 700; font-size: 46px; }
.nm { font-weight: 700; font-size: 34px; color: #5b6068; margin-bottom: 8px; }
.tx { font-size: 44px; line-height: 1.2; font-weight: 500; letter-spacing: -0.01em; }
.meta { margin-top: 18px; font-size: 30px; color: #8a9099; display: flex; gap: 22px; }
.app { display: flex; gap: 18px; align-items: center; font-size: 30px; color: #6b7079; font-weight: 600; margin-bottom: 16px; }
.ic { width: 54px; height: 54px; border-radius: 14px; }
.ti { font-size: 42px; font-weight: 700; margin-bottom: 6px; }
.big { font-size: 96px; font-weight: 700; line-height: 1.0; letter-spacing: -0.03em; background: none; box-shadow: none; padding: 0; text-align: center; }
`;

function html(c) {
  const w = c.largura || 900;
  if (c.tipo === 'html') return `<div style="--w:${w}px">${c.html}</div>`;
  if (c.tipo === 'titulo')
    return `<div class="card big" style="--w:${w}px;color:${c.cor || '#15171a'}">${esc(c.texto)}</div>`;
  if (c.tipo === 'notificacao')
    return `<div class="card" style="--w:${w}px"><div class="app"><div class="ic" style="background:${c.cor || '#2FCB6A'}"></div>${esc(c.app)}<span style="margin-left:auto">agora</span></div>
      <div class="ti">${esc(c.titulo)}</div><div class="tx" style="font-size:38px;color:#3a3f46">${esc(c.texto)}</div></div>`;
  return `<div class="card" style="--w:${w}px"><div class="row">
      <div class="av" style="background:${c.cor || '#7C5CFF'}">${initial(c.nome)}</div>
      <div><div class="nm">${esc(c.nome)}</div><div class="tx">${esc(c.texto)}</div>
      <div class="meta"><span>♥ ${esc(c.curtidas ?? '')}</span><span>Responder</span></div></div></div></div>`;
}

const browser = await chromium.launch();
const page = await browser.newPage({ deviceScaleFactor: 2, viewport: { width: 1200, height: 800 } });
for (const c of cards) {
  await page.setContent(`<html><head><style>${css}</style></head><body>${html(c)}</body></html>`);
  await page.evaluate(() => document.fonts.ready);
  const el = await page.$('body > *');
  const out = path.join(outDir, `${c.id}.png`);
  await el.screenshot({ path: out, omitBackground: true });
  console.log(out);
}
await browser.close();
