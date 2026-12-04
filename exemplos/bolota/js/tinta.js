// tinta.js — revelação por mancha de tinta: círculos numa máscara SVG, deformados por turbulência.
// <svg class="tinta" viewBox="0 0 1600 900"> ... criada por tinta(el, src) ... </svg>
import { clamp, ease } from './motor.js';

let n = 0;
export function tinta(el, src, { manchas = 7, semente = 4, w = 1600, h = 900 } = {}) {
  const id = `tinta${++n}`;
  let s = semente;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const cs = Array.from({ length: manchas }, (_, i) => ({
    x: w * (0.12 + 0.76 * rnd()), y: h * (0.15 + 0.7 * rnd()), a: (i / manchas) * 0.45, r: Math.hypot(w, h) * (0.45 + 0.3 * rnd()),
  }));
  el.setAttribute('viewBox', `0 0 ${w} ${h}`);
  el.setAttribute('preserveAspectRatio', 'xMidYMid slice');
  el.innerHTML = `
    <defs>
      <filter id="${id}f" x="-20%" y="-20%" width="140%" height="140%">
        <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="3" seed="${semente}"/>
        <feDisplacementMap in="SourceGraphic" scale="120" xChannelSelector="R" yChannelSelector="G"/>
      </filter>
      <mask id="${id}m"><g filter="url(#${id}f)">${cs.map((c) => `<circle cx="${c.x}" cy="${c.y}" r="0" fill="#fff"/>`).join('')}</g></mask>
    </defs>
    <image href="${src}" width="${w}" height="${h}" preserveAspectRatio="xMidYMid slice" mask="url(#${id}m)"/>`;
  const circ = [...el.querySelectorAll('circle')];
  return (u) => cs.forEach((c, i) => circ[i].setAttribute('r', (ease.out(clamp((u - c.a) / 0.55)) * c.r).toFixed(1)));
}
