// cursor.js — cursor próprio com rótulo: [data-cursor="Arrastar"] muda o estado. Some em telas de toque.
import { aoQuadro, persegue, toque } from './motor.js';

export function cursor() {
  if (toque) return;
  const el = document.createElement('div');
  el.className = 'cursor'; el.setAttribute('aria-hidden', 'true');
  el.innerHTML = '<span class="cursor__rotulo"></span>';
  document.body.append(el);
  const rotulo = el.firstChild;
  let x = innerWidth / 2, y = innerHeight / 2, tx = x, ty = y, visto = false;
  const estado = (alvoEl) => {
    const txt = alvoEl?.closest?.('[data-cursor]')?.dataset.cursor || '';
    if (rotulo.textContent !== txt) rotulo.textContent = txt;
    el.classList.toggle('grande', !!txt);
    el.classList.toggle('link', !txt && !!alvoEl?.closest?.('a,button'));
  };
  addEventListener('pointermove', (e) => {
    tx = e.clientX; ty = e.clientY;
    if (!visto) { x = tx; y = ty; visto = true; el.classList.add('ligado'); }
    estado(e.target);
  }, { passive: true });
  // a página rola por baixo de um mouse parado: reavalia o que está sob ele
  let rolou = false;
  addEventListener('scroll', () => (rolou = true), { passive: true });
  setInterval(() => { if (rolou && visto) { rolou = false; estado(document.elementFromPoint(tx, ty)); } }, 120);
  addEventListener('pointerdown', () => el.classList.add('aperta'));
  addEventListener('pointerup', () => el.classList.remove('aperta'));
  document.addEventListener('mouseleave', () => el.classList.remove('ligado'));
  document.addEventListener('mouseenter', () => visto && el.classList.add('ligado'));
  aoQuadro((dt) => {
    x = persegue(x, tx, 18, dt); y = persegue(y, ty, 18, dt);
    el.style.transform = `translate3d(${x}px, ${y}px, 0)`;
  });
  document.documentElement.classList.add('cursor-proprio');
}
