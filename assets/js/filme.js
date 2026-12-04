// filme.js — filme de rolagem: sequência de quadros webp pintada num <canvas>.
// Carrega do grosso para o fino (1 a cada 16, depois 8, 4, 2, 1), assim o filme "rola" cedo.
// Remapeamento por cúbica monótona (Fritsch–Carlson) — adaptado do scrolltide-ai-studio (MIT).
import { clamp } from './motor.js';

export async function abrir(base) {
  const man = await (await fetch(`${base}/manifest.json`)).json();
  man.corte = innerWidth / innerHeight < 0.8 ? 'm' : 'd';
  man.base = base;
  return man;
}

const url = (man, i) => `${man.base}/${man.corte}/${String(i + 1).padStart(4, '0')}.webp`;

export function carregar(man, aoQuadro) {
  const fila = [], visto = new Set();
  for (const passo of [16, 8, 4, 2, 1])
    for (let i = 0; i < man.count; i += passo) if (!visto.has(i)) visto.add(i), fila.push(i);
  let parado = false;
  const um = (i) => new Promise((ok) => {
    const img = new Image();
    img.decoding = 'async';
    img.onload = () => img.decode().catch(() => {}).then(() => ok(img));
    img.onerror = () => ok(null);
    img.src = url(man, i);
  });
  const trabalhador = async () => {
    while (fila.length && !parado) {
      const i = fila.shift();
      const img = await um(i);
      if (img && !parado) aoQuadro(i, img);
    }
  };
  for (let k = 0; k < 6; k++) trabalhador();
  return () => (parado = true);
}

export function maisPerto(quadros, i) {
  if (quadros[i]) return quadros[i];
  for (let d = 1; d < quadros.length; d++) {
    if (quadros[i - d]) return quadros[i - d];
    if (quadros[i + d]) return quadros[i + d];
  }
  return null;
}

/** encaixa o quadro: 'cover' preenche (corta), 'contain' mostra inteiro. fx,fy = ponto focal 0..1 */
export function desenhar(ctx, img, modo = 'cover', fx = 0.5, fy = 0.5, escala = 1) {
  const { width: w, height: h } = ctx.canvas;
  const iw = img.naturalWidth, ih = img.naturalHeight;
  const s = (modo === 'cover' ? Math.max(w / iw, h / ih) : Math.min(w / iw, h / ih)) * escala;
  const dw = iw * s, dh = ih * s;
  let dx = w / 2 - fx * dw, dy = h / 2 - fy * dh;
  if (modo === 'cover' && escala === 1) { dx = clamp(dx, w - dw, 0); dy = clamp(dy, h - dh, 0); }
  ctx.clearRect(0, 0, w, h);
  ctx.drawImage(img, dx, dy, dw, dh);
}

export function dimensionar(canvas) {
  const dpr = Math.min(devicePixelRatio || 1, 2);
  canvas.width = Math.round(canvas.clientWidth * dpr);
  canvas.height = Math.round(canvas.clientHeight * dpr);
}

/** batidas [[progresso, segundo do filme], ...]; pares com o mesmo segundo = o filme PARA ali (hold). */
export function remap(batidas) {
  const xs = batidas.map((b) => b[0]), ys = batidas.map((b) => b[1]), n = xs.length;
  const d = [], m = new Array(n);
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
    if (s > 9) { const t = 3 / Math.sqrt(s); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]; }
  }
  return (u) => {
    const x = clamp(u, xs[0], xs[n - 1]);
    let i = 0;
    while (i < n - 2 && x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], t = (x - xs[i]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * m[i + 1];
  };
}

/** Liga tudo: filme(secao, base, {batidas, modo, foco(t)->[fx,fy], aoProgresso(p)}) */
export async function filme(secao, base, o = {}) {
  const canvas = secao.querySelector('canvas');
  const ctx = canvas.getContext('2d');
  const man = await abrir(base);
  const at = o.batidas ? remap(o.batidas) : (p) => p * (man.count - 1) / man.fps;
  const quadros = new Array(man.count);
  let atual = 0, pintado = null;
  const pintar = () => {
    const img = maisPerto(quadros, atual);
    if (!img || img === pintado) return;
    const [fx, fy] = o.foco ? o.foco(atual / man.fps) : [0.5, 0.5];
    desenhar(ctx, img, o.modo || 'cover', fx, fy, o.escala || 1);
    pintado = img;
  };
  dimensionar(canvas);
  new ResizeObserver(() => { dimensionar(canvas); pintado = null; pintar(); }).observe(canvas);
  let prontos = 0;
  const pronto = new Promise((ok) => {
    carregar(man, (i, img) => {
      quadros[i] = img;
      if (++prontos >= Math.ceil(man.count / 16)) ok();
      if (Math.abs(i - atual) < 3) { pintado = null; pintar(); }
    });
    setTimeout(ok, 6000); // não segura conexão lenta como refém
  });
  const { conduzir } = await import('./motor.js');
  conduzir(secao, (p) => {
    atual = Math.min(man.count - 1, Math.max(0, Math.round(at(p) * man.fps)));
    pintar();
    o.aoProgresso?.(p, atual / man.fps);
  });
  return { man, pronto };
}
