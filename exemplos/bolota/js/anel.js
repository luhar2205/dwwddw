// anel.js — carrossel em anel 3D: arrasta com inércia, encaixa com mola criticamente amortecida,
// profundidade (desfoque e brilho pelo ângulo), teclado, autoplay que respeita o visitante.
import { aoQuadro, mola, reduzido } from './motor.js';

export function anel(raiz, { aoMudar, aoAbrir, intervalo = 4.5 } = {}) {
  const palco = raiz.querySelector('.anel__palco');
  const itens = [...raiz.querySelectorAll('.anel__item')];
  const n = itens.length, passo = 360 / n;
  const barra = raiz.querySelector('.anel__barra i');
  const m = mola(95);
  let R = 400, frente = -1, arrastando = false, x0 = 0, alvo0 = 0, vx = 0, ultX = 0, ultT = 0, moveu = 0;
  let parado = 0, visivel = false, alvoToque = null;

  const medir = () => {
    const w = itens[0].offsetWidth;
    R = (w / 2) / Math.tan(Math.PI / n) * 1.18;
    palco.style.setProperty('--R', `${R}px`);
  };
  medir(); new ResizeObserver(medir).observe(raiz);
  new IntersectionObserver(([e]) => (visivel = e.isIntersecting)).observe(raiz);

  const ir = (i) => { m.alvo = Math.round(m.alvo / passo) * passo + i * passo; parado = 0; };
  const indice = (rot) => ((Math.round(rot / passo) % n) + n) % n;

  raiz.addEventListener('pointerdown', (e) => {
    alvoToque = e.target.closest?.('.anel__item');
    arrastando = true; moveu = 0; x0 = ultX = e.clientX; ultT = performance.now(); alvo0 = m.alvo; vx = 0;
    raiz.setPointerCapture(e.pointerId); raiz.classList.add('arrastando');
  });
  raiz.addEventListener('pointermove', (e) => {
    if (!arrastando) return;
    const agora = performance.now();
    vx = (e.clientX - ultX) / Math.max(1, agora - ultT); ultX = e.clientX; ultT = agora;
    moveu = Math.max(moveu, Math.abs(e.clientX - x0));
    m.alvo = alvo0 - (e.clientX - x0) * (passo / (itens[0].offsetWidth * 0.9));
    if (reduzido) m.x = m.alvo;
  });
  const soltar = (e) => {
    if (!arrastando) return;
    arrastando = false; raiz.classList.remove('arrastando'); parado = 0;
    const lanc = -vx * 260 * (passo / itens[0].offsetWidth);       // inércia do gesto
    m.alvo = Math.round((m.alvo + lanc) / passo) * passo;
    if (moveu < 6) {                                                // foi um clique
      const it = alvoToque;   // com pointer capture, o alvo do pointerup é o anel, não o cartão
      if (!it) return;
      const i = itens.indexOf(it);
      const d = ((i - indice(m.alvo)) % n + n + Math.floor(n / 2)) % n - Math.floor(n / 2);
      if (d === 0) aoAbrir?.(i, it); else ir(d);
    }
  };
  raiz.addEventListener('pointerup', soltar);
  raiz.addEventListener('pointercancel', soltar);
  raiz.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') { ir(1); e.preventDefault(); }
    if (e.key === 'ArrowLeft') { ir(-1); e.preventDefault(); }
    if (e.key === 'Enter') aoAbrir?.(frente, itens[frente]);
  });

  aoQuadro((dt) => {
    if (!arrastando && visivel && !reduzido && intervalo) {
      parado += dt;
      if (barra) barra.style.transform = `scaleX(${Math.min(1, parado / intervalo)})`;
      if (parado > intervalo) ir(1);
    }
    const rot = reduzido && !arrastando ? (m.x = m.alvo) : m.passo(dt);
    for (let i = 0; i < n; i++) {
      let a = i * passo - rot;
      a = ((a + 180) % 360 + 360) % 360 - 180;
      const f = Math.cos((a * Math.PI) / 180);                       // 1 de frente, -1 atrás
      const it = itens[i];
      it.style.transform = `rotateY(${a}deg) translateZ(var(--R))`;
      it.style.opacity = (0.18 + 0.82 * Math.max(0, f) ** 1.5).toFixed(3);
      it.style.filter = reduzido || f > 0.97 ? '' : `blur(${((1 - f) * 3).toFixed(2)}px)`;
      it.style.zIndex = String(Math.round(f * 100) + 100);
    }
    const agora = indice(rot);
    if (agora !== frente) {
      frente = agora;
      itens.forEach((it, i) => { it.setAttribute('aria-current', String(i === frente)); it.tabIndex = i === frente ? 0 : -1; });
      aoMudar?.(frente);
    }
  });
  return { ir, get frente() { return frente; } };
}

/** FLIP: o painel nasce do retângulo do cartão e cresce até o lugar dele (e volta ao fechar). */
export function abrirDeCartao(origem, painel, img, { aoFechar } = {}) {
  const de = origem.getBoundingClientRect();
  painel.hidden = false;
  painel.classList.add('aberto');
  const para = img.getBoundingClientRect();
  const t = `translate(${de.left - para.left}px, ${de.top - para.top}px) scale(${de.width / para.width}, ${de.height / para.height})`;
  const curva = 'cubic-bezier(.16,1,.3,1)';
  const dur = reduzido ? 1 : 760;
  img.animate([{ transform: t, borderRadius: '28px' }, { transform: 'none', borderRadius: '20px' }], { duration: dur, easing: curva });
  painel.animate([{ backgroundColor: 'rgba(14,17,16,0)' }, { backgroundColor: 'rgba(14,17,16,.86)' }], { duration: dur * 0.6, fill: 'forwards' });
  const antes = document.activeElement;
  const fechar = painel.querySelector('[data-fechar]');
  fechar?.focus({ preventScroll: true });
  const sair = () => {
    const para2 = img.getBoundingClientRect(), de2 = origem.getBoundingClientRect();
    const t2 = `translate(${de2.left - para2.left}px, ${de2.top - para2.top}px) scale(${de2.width / para2.width}, ${de2.height / para2.height})`;
    painel.classList.remove('aberto');
    painel.animate([{ backgroundColor: 'rgba(14,17,16,.86)' }, { backgroundColor: 'rgba(14,17,16,0)' }], { duration: dur * 0.7, fill: 'forwards' });
    img.animate([{ transform: 'none' }, { transform: t2, borderRadius: '28px' }], { duration: dur * 0.7, easing: curva })
      .finished.then(() => { painel.hidden = true; antes?.focus?.({ preventScroll: true }); aoFechar?.(); });
    removeEventListener('keydown', tecla);
  };
  const tecla = (e) => e.key === 'Escape' && sair();
  addEventListener('keydown', tecla);
  fechar.onclick = sair;
  painel.onclick = (e) => e.target === painel && sair();
}
