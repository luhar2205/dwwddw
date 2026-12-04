// revela.js — entradas para o que fica FORA dos palcos fixos: [data-revela] ganha .dentro uma vez.
export function revelar(raiz = document) {
  const alvos = () => raiz.querySelectorAll('[data-revela]:not(.dentro)');
  if (!('IntersectionObserver' in window)) return alvos().forEach((el) => el.classList.add('dentro'));
  const io = new IntersectionObserver((es) => {
    for (const e of es) if (e.isIntersecting) { e.target.classList.add('dentro'); io.unobserve(e.target); }
  }, { rootMargin: '0px 0px -12% 0px' });
  alvos().forEach((el) => io.observe(el));
  setTimeout(() => alvos().forEach((el) => el.getBoundingClientRect().top < innerHeight && el.classList.add('dentro')), 2000);
}
