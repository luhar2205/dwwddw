// texto.js — tipografia que se mexe: máscara que desliza (sem fade), linha que cabe exato, letras pela rolagem.
import { clamp, ease } from './motor.js';

/** Quebra o texto em palavras dentro de máscaras. <h2 data-mascara>Texto</h2>
 *  Preserva <em> (a palavra em serifa itálica). Retorna as palavras internas. */
export function mascarar(el) {
  const palavras = [];
  const montar = (no, alvo) => {
    for (const filho of [...no.childNodes]) {
      if (filho.nodeType === 3) {
        for (const p of filho.textContent.split(/(\s+)/)) {
          if (!p) continue;
          if (/^\s+$/.test(p)) { alvo.append(' '); continue; }
          const m = document.createElement('span'); m.className = 'mk';
          const i = document.createElement('span'); i.className = 'mk__i'; i.textContent = p;
          m.append(i); alvo.append(m); palavras.push(i);
        }
      } else if (filho.nodeName === 'BR') {
        alvo.append(document.createElement('br'));
      } else {
        const copia = filho.cloneNode(false); alvo.append(copia); montar(filho, copia);
      }
    }
  };
  const orig = el.cloneNode(true);
  el.textContent = '';
  montar(orig, el);
  el.setAttribute('aria-label', orig.textContent.replace(/\s+/g, ' ').trim());
  palavras.forEach((p, k) => { p.style.setProperty('--i', k); p.setAttribute('aria-hidden', 'true'); });
  return palavras;
}

/** Para palcos fixos: u 0..1 faz as palavras subirem em cascata (u<0 desce de volta). */
export function mascaraEm(palavras, u, cascata = 0.5) {
  const n = palavras.length;
  palavras.forEach((p, k) => {
    const a = (k / Math.max(1, n - 1)) * cascata;
    const v = ease.out(clamp((u - a) / (1 - cascata)));
    p.style.transform = `translate3d(0, ${(1 - v) * 112}%, 0)`;
  });
}

/** Uma linha que vai de borda a borda em qualquer largura (mede e escala; nada de chutar vw). */
export function caber(el) {
  const pai = el.parentElement;
  const ajusta = () => {
    el.style.fontSize = '100px';
    const cs = getComputedStyle(pai);
    const livre = pai.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    if (el.offsetWidth > 0) el.style.fontSize = `${(100 * livre) / el.offsetWidth}px`;
  };
  ajusta();
  document.fonts?.ready.then(ajusta);
  new ResizeObserver(ajusta).observe(pai);
}

/** Parágrafo que "acende" letra a letra conforme a rolagem. Retorna fn(u). */
export function acender(el) {
  const txt = el.textContent; el.textContent = '';
  el.setAttribute('aria-label', txt);
  const letras = [...txt].map((c) => {
    const s = document.createElement('span'); s.textContent = c; s.setAttribute('aria-hidden', 'true');
    el.append(s); return s;
  });
  let antes = -1;
  return (u) => {
    const n = Math.round(clamp(u) * letras.length);
    if (n === antes) return;
    letras.forEach((s, k) => s.classList.toggle('aceso', k < n));
    antes = n;
  };
}
