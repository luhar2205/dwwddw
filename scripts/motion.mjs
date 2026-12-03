// motion.mjs — servidor de quadros do motor 2D (chamado pelo motion.py; não precisa rodar à mão).
// node motion.mjs cena.html ESCALA
// stdout 1ª linha: JSON com os dados da cena. Depois, para cada linha {"t":[...],"out":"prefixo"} no stdin,
// renderiza cada tempo em prefixo_<i>.png e responde "ok".
import { createRequire } from 'module';
import fs from 'fs'; import path from 'path'; import readline from 'readline'; import { fileURLToPath, pathToFileURL } from 'url';
const require = createRequire(import.meta.url);
let pw;
try { pw = require('playwright'); } catch { pw = createRequire('/opt/node22/lib/node_modules/')('playwright'); }
const HERE = path.dirname(fileURLToPath(import.meta.url));
const [cena, escalaS = '1'] = process.argv.slice(2);
const escala = parseFloat(escalaS);

const fonte = fs.readFileSync(path.join(HERE, '..', 'assets', 'fonts', 'FunnelDisplay.ttf')).toString('base64');
const browser = await pw.chromium.launch();
// 1º passo: descobrir o tamanho da cena
let page = await browser.newPage();
await page.addInitScript({ path: path.join(HERE, '..', 'assets', 'motion', 'motion.js') });
await page.goto(pathToFileURL(path.resolve(cena)).href);
const info0 = await page.evaluate(() => ({ w: CENA.w || 1080, h: CENA.h || 1920 }));
await page.close();
const W = Math.round(info0.w * escala), H = Math.round(info0.h * escala);
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
page = await ctx.newPage();
page.on('pageerror', e => process.stderr.write('ERRO NA CENA: ' + e.message + '\n'));
await page.addInitScript({ path: path.join(HERE, '..', 'assets', 'motion', 'motion.js') });
await page.goto(pathToFileURL(path.resolve(cena)).href);
await page.addStyleTag({ content: `@font-face{font-family:'Marca';src:url(data:font/ttf;base64,${fonte});font-weight:100 900}` });
await page.evaluate(async () => { await document.fonts.load('800 40px Marca'); await document.fonts.ready; });
const info = await page.evaluate(() => {
  const c = window.CENA;
  return { dur: c.dur, fps: c.fps || 30, w: c.w || 1080, h: c.h || 1920, bpm: c.bpm || null,
           transparente: !!c.transparente, pausa: c.pausa ?? false, sons: c.sons || [], momentos: c.momentos || {} };
});
info.W = W; info.H = H;
process.stdout.write(JSON.stringify(info) + '\n');
const rl = readline.createInterface({ input: process.stdin });
for await (const line of rl) {
  if (!line.trim()) continue;
  const job = JSON.parse(line);
  if (job.fim) break;
  for (let i = 0; i < job.t.length; i++) {
    await page.evaluate(t => window.CENA.render(t), job.t[i]);
    await page.screenshot({ path: `${job.out}_${i}.png`, omitBackground: info.transparente });
  }
  process.stdout.write('ok\n');
}
await browser.close();
