// motor.js — um único laço de animação para a página inteira, rolagem suave (Lenis) e palcos fixos.
// Ideias e partes adaptadas do scrolltide-ai-studio (MIT, © Scrolltide): beats como janelas de progresso.
import Lenis from '../vendor/lenis.mjs';

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, u) => a + (b - a) * u;
/** progresso 0..1 de p dentro da janela [a, b] — o "beat" */
export const range = (p, a, b) => clamp((p - a) / (b - a));
/** sobe em [a,b], fica, desce em [c,d] */
export const janela = (p, a, b, c, d) => Math.min(range(p, a, b), 1 - range(p, c, d));
export const ease = {
  out: (u) => 1 - (1 - u) ** 3,
  inOut: (u) => (u < 0.5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2),
  expo: (u) => (u >= 1 ? 1 : 1 - 2 ** (-10 * u)),
  smooth: (u) => u * u * (3 - 2 * u),
};
export const reduzido = matchMedia('(prefers-reduced-motion: reduce)').matches;
export const toque = matchMedia('(hover: none)').matches;

const tarefas = new Set();
let lenis = null;
let ultimo = performance.now();

/** Liga a rolagem suave e o laço. Chame uma vez. */
export function iniciar({ suave = true } = {}) {
  if (suave && !reduzido) {
    lenis = new Lenis({ lerp: 0.09, smoothWheel: true, syncTouch: false });
    document.documentElement.classList.add('lenis');
  }
  const laco = (agora) => {
    const dt = Math.min(0.05, (agora - ultimo) / 1000);
    ultimo = agora;
    lenis?.raf(agora);
    for (const f of tarefas) f(dt, agora / 1000);
    requestAnimationFrame(laco);
  };
  requestAnimationFrame(laco);
  return lenis;
}

/** Roda fn(dt, t) em todo quadro. Retorna a função que desliga. */
export function aoQuadro(fn) {
  tarefas.add(fn);
  return () => tarefas.delete(fn);
}

/** Palco fixo: chama fn(p) com o progresso 0..1 enquanto a seção atravessa a tela.
 *  Só recalcula quando p muda, e só perto da tela (economiza bateria). */
export function conduzir(secao, fn) {
  let antes = -1, visivel = true;
  new IntersectionObserver(([e]) => (visivel = e.isIntersecting), { rootMargin: '50% 0px' }).observe(secao);
  return aoQuadro(() => {
    if (!visivel && antes !== -1) return;
    const r = secao.getBoundingClientRect();
    const total = r.height - innerHeight;
    const p = total > 0 ? clamp(-r.top / total) : clamp(1 - r.top / innerHeight);
    if (Math.abs(p - antes) < 1e-5) return;
    antes = p;
    fn(p);
  });
}

/** Progresso de um elemento comum (não fixo): 0 quando o topo entra por baixo, 1 quando a base sai por cima. */
export function atravessar(el, fn) {
  return aoQuadro(() => {
    const r = el.getBoundingClientRect();
    fn(clamp((innerHeight - r.top) / (innerHeight + r.height)));
  });
}

export const rolarPara = (alvo, o) => (lenis ? lenis.scrollTo(alvo, o) : document.querySelector(alvo)?.scrollIntoView({ behavior: 'smooth' }));

/** Mola criticamente amortecida, independente da taxa de quadros: x persegue alvo. */
export function mola(k = 95) {
  const s = { x: 0, v: 0, alvo: 0 };
  s.passo = (dt) => {
    const w = Math.sqrt(k);
    const f = -k * (s.x - s.alvo) - 2 * w * s.v;   // amortecimento crítico
    s.v += f * dt;
    s.x += s.v * dt;
    return s.x;
  };
  return s;
}
/** Persegue exponencialmente: x += (alvo - x) * (1 - e^(-taxa·dt)). */
export const persegue = (x, alvo, taxa, dt) => x + (alvo - x) * (1 - Math.exp(-taxa * dt));
