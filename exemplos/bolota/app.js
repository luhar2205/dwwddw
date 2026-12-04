import { iniciar, aoQuadro, conduzir, atravessar, range, janela, clamp, reduzido, rolarPara } from './js/motor.js';
import { filme } from './js/filme.js';
import { mascarar, mascaraEm, caber, acender } from './js/texto.js';
import { revelar } from './js/revela.js';
import { cursor } from './js/cursor.js';
import { anel, abrirDeCartao } from './js/anel.js';
import { tinta } from './js/tinta.js';
import { sons, tocar } from './js/som.js';
import { materiais } from './conteudo.js';

const $ = (s, r = document) => r.querySelector(s);
const celular = matchMedia('(max-width: 760px)').matches;
iniciar();
cursor();
sons('media/sons', ['pop', 'click', 'whoosh', 'tick'], $('.som'));
document.querySelectorAll('a[href^="#"]').forEach((a) => a.addEventListener('click', (e) => {
  const alvo = a.getAttribute('href');
  if (alvo.length > 1 && $(alvo)) { e.preventDefault(); rolarPara(alvo); }
}));

document.querySelectorAll('[data-revela][data-mascara]').forEach(mascarar);
revelar();

// ---------- 1. filme de rolagem
const palco = $('.palco--filme');
const heroi = mascarar($('.heroi h1'));
const batidas = [...palco.querySelectorAll('.batida')].map((b) => ({ el: b, p: mascarar(b.querySelector('strong')), ativa: false }));
const janelas = [[0.19, 0.23, 0.33, 0.36], [0.45, 0.49, 0.60, 0.63], [0.89, 0.93, 2, 3]];
const heroiExtra = [palco.querySelector('.heroi')];
const tela = palco.querySelector('canvas');
const hudN = $('.hud__n'), hudT = $('.hud__t'), rolar = $('.rolar');
let intro = reduzido ? 1 : 0, pRol = 0;

const f = await filme(palco, 'media/filme', {
  modo: 'cover',
  foco: () => [0.5, 0.42],
  // [progresso da rolagem, segundo do filme]. Pares com o mesmo segundo = o filme segura ali.
  batidas: [[0, 0], [0.04, 0.3], [0.18, 2.3], [0.34, 2.3], [0.5, 4.0], [0.6, 4.0], [0.74, 5.8], [0.86, 7.35], [0.9, 7.85], [1, 8.45]],
  aoProgresso: (p, seg) => {
    pRol = p;
    batidas.forEach((b, i) => {
      const u = janela(p, ...janelas[i]);
      mascaraEm(b.p, u, 0.45);
      const on = u > 0.5;
      if (on !== b.ativa) { b.ativa = on; b.el.classList.toggle('ativa', on); if (on) tocar('pop', { vol: 0.25 }); }
    });
    hudN.textContent = String(Math.round(37 * clamp((seg - 2.3) / 3.5))).padStart(3, '0');
    hudT.textContent = `T+ 00:${String(Math.floor(seg)).padStart(2, '0')}`;
    rolar.style.opacity = String(1 - range(p, 0.005, 0.03));
    heroiExtra.forEach((el) => (el.style.opacity = String(1 - range(p, 0.015, 0.06))));
    if (!celular) tela.style.transform = `scale(${0.94 + 0.06 * range(p, 0, 0.1)})`;
  },
});
f.pronto.then(() => document.documentElement.classList.add('pronto'));
aoQuadro((dt) => {
  if (intro < 1 && document.documentElement.classList.contains('pronto')) intro = Math.min(1, intro + dt / 1.3);
  mascaraEm(heroi, Math.min(intro, 1 - range(pRol, 0.015, 0.07)), 0.5);
});

// ---------- 2. manifesto acende com a rolagem
const acende = acender($('.manifesto__txt'));
atravessar($('.manifesto__txt'), (p) => acende(range(p, 0.18, 0.62)));

// ---------- 3. anel de materiais
const palcoAnel = $('.anel__palco');
materiais.forEach((m, i) => {
  const it = document.createElement('div');
  it.className = 'anel__item'; it.role = 'option'; it.style.setProperty('--tom', m.tom);
  it.setAttribute('aria-label', m.nome); it.dataset.cursor = 'Ver';
  it.innerHTML = `<img src="${m.img}" alt="" draggable="false" loading="lazy">`;
  palcoAnel.append(it);
});
const nome = $('.anel__nome .mk__i'), txt = $('.anel__txt'), num = $('.anel__n');
const det = $('.detalhe');
anel($('.anel'), {
  aoMudar: (i) => {
    const m = materiais[i];
    nome.textContent = m.nome; txt.textContent = m.txt;
    num.textContent = `${String(i + 1).padStart(2, '0')} / ${String(materiais.length).padStart(2, '0')}`;
    if (!reduzido) nome.animate([{ transform: 'translateY(112%)' }, { transform: 'none' }], { duration: 700, easing: 'cubic-bezier(.16,1,.3,1)' });
    tocar('tick', { vol: 0.3, tom: i });
  },
  aoAbrir: (i, it) => {
    const m = materiais[i];
    const img = $('.detalhe__img', det);
    img.src = m.img; img.alt = `Bolota de ${m.nome.toLowerCase()}`; img.style.setProperty('--tom', m.tom);
    $('.detalhe__n', det).textContent = `Material ${String(i + 1).padStart(2, '0')}`;
    $('#detalhe-nome').innerHTML = `Bolota de <em>${m.nome.toLowerCase()}</em>`;
    $('.detalhe__desc', det).textContent = m.txt;
    tocar('whoosh', { vol: 0.25 });
    abrirDeCartao(it, det, img);
  },
});

// ---------- 4. cartões que empilham: o de baixo encolhe quando o próximo chega
const cartoes = [...document.querySelectorAll('.cartao')];
aoQuadro(() => {
  for (let i = 0; i < cartoes.length - 1; i++) {
    const prox = cartoes[i + 1].getBoundingClientRect().top;
    const fixo = parseFloat(getComputedStyle(cartoes[i + 1]).top);
    const u = clamp((innerHeight - prox) / (innerHeight - fixo));
    cartoes[i].style.transform = `scale(${1 - 0.05 * u})`;
    cartoes[i].style.filter = u > 0.01 ? `brightness(${1 - 0.18 * u})` : '';
  }
});

// ---------- 5. logo: claro vira escuro, a marca sobe
const palcoLogo = $('.palco--logo');
const marca = $('.caber');
const letras = mascarar(marca);
caber(marca);
const fecho = $('.fecho');
let fechoOn = false;
await filme(palcoLogo, 'media/logo', {
  modo: 'cover', foco: () => [0.5, 0.62],
  batidas: [[0, 0], [0.42, 0.3], [1, 0.3]],
  aoProgresso: (p) => {
    mascaraEm(letras, range(p, 0.42, 0.66), 0.4);
    const on = p > 0.6;
    if (on !== fechoOn) { fechoOn = on; fecho.classList.toggle('ativo', on); if (on) tocar('whoosh', { vol: 0.2 }); }
  },
});

// ---------- 6. rodapé com mancha de tinta
const rev = tinta($('.rodape__tinta'), 'media/pelo.webp');
atravessar($('.rodape'), (p) => rev(reduzido ? 1 : range(p, 0.05, 0.6)));

