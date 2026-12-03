/* motion.js — fluidez por código (motor 2D da skill).
 *
 * Regra de ouro: o quadro no tempo t é FUNÇÃO PURA de t. Nada de estado, nada de requestAnimationFrame.
 * Assim qualquer quadro (ou subquadro, para o borrão de movimento) pode ser renderizado sozinho.
 *
 * A cena (um .html) define:
 *   window.CENA = { dur, fps, w, h, bpm, transparente, pausa, sons: [[nome, seg, pan], ...],
 *                   momentos: {nome: seg}, render(t) { ...aplica estilos para o tempo t... } }
 * O motion.py carrega este arquivo ANTES da cena (M fica global) e a fonte da marca como 'Marca'.
 * Unidade: html{font-size:1vmin} na cena -> 1rem = 1% do lado menor; posições em rem.
 */
(function () {
  const M = {};
  const PI2 = Math.PI * 2;
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  M.clamp = clamp;
  M.lerp = (a, b, u) => a + (b - a) * u;
  M.u = (t, t0, t1) => clamp((t - t0) / (t1 - t0));                 // progresso 0..1 entre t0 e t1

  M.ease = {
    linear: u => u,
    in: u => u * u * u,
    out: u => 1 - (1 - u) ** 3,
    inOut: u => (u < 0.5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2),
    inExpo: u => (u <= 0 ? 0 : 2 ** (10 * u - 10)),
    outExpo: u => (u >= 1 ? 1 : 1 - 2 ** (-10 * u)),
    outBack: (u, k = 1.7) => 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2,
  };

  /* MOLA: resposta exata de uma mola a um degrau em t0 (vai de 0 a 1, passa do ponto e acomoda).
   * hz = rapidez (2 lento/pesado, 4-6 ágil), z = amortecimento (0.3 bem elástico, 0.5 natural, 1 sem passar). */
  M.mola = (t, t0, hz = 3, z = 0.45) => {
    const s = t - t0;
    if (s <= 0) return 0;
    const w = PI2 * hz;
    if (z < 1) {
      const wd = w * Math.sqrt(1 - z * z);
      return 1 - Math.exp(-z * w * s) * (Math.cos(wd * s) + (z * w / wd) * Math.sin(wd * s));
    }
    return 1 - Math.exp(-w * s) * (1 + w * s);
  };

  /* Vários alvos em sequência, cada troca com mola (superposição: exata para mola linear).
   * M.molas(t, 0, [[0.5, 10], [1.2, -4, 5, 0.3]])  -> [tempo, valor, hz?, z?] */
  M.molas = (t, v0, ks, hz = 3, z = 0.45) => {
    let v = v0, p = v0;
    for (const [ti, vi, h, zz] of ks) { v += (vi - p) * M.mola(t, ti, h || hz, zz ?? z); p = vi; }
    return v;
  };

  /* "Olho primeiro, corpo depois": mesmo alvo, atrasado e mais pesado. */
  M.atraso = (ks, seg) => ks.map(([ti, ...r]) => [ti + seg, ...r]);

  /* Chaves com curva por trecho: M.chaves(t, [[0, 0], [1, 10, 'out'], [2, 0, 'inOut']]) */
  M.chaves = (t, ks) => {
    if (t <= ks[0][0]) return ks[0][1];
    for (let i = 1; i < ks.length; i++) {
      const [a, va] = ks[i - 1], [b, vb, e = 'inOut'] = ks[i];
      if (t <= b) return M.lerp(va, vb, M.ease[e]((t - a) / (b - a)));
    }
    return ks[ks.length - 1][1];
  };

  /* Impacto (amassa e volta oscilando): 0 antes de t1. Use em escala: sy = 1 - M.impacto(...) */
  M.impacto = (t, t1, a = 0.25, hz = 4, z = 0.32) => {
    const s = t - t1;
    if (s < 0) return 0;
    const w = PI2 * hz;
    return a * Math.exp(-z * w * s) * Math.cos(w * Math.sqrt(1 - z * z) * s);
  };

  /* Preparação: pequeno movimento contrário ANTES de t0 (agachar antes de pular). */
  M.preparo = (t, t0, a = 0.15, dur = 0.14) => (t > t0 - dur && t < t0 ? a * Math.sin(Math.PI * (t - (t0 - dur)) / dur) : 0);

  /* Pulo em arco de t0 a t1: {x, y, sq}. Altura h (rem). Amassa antes, estica no ar, amassa no pouso. */
  M.pulo = (t, t0, t1, x0, x1, h, { prep = 0.16, pouso = 0.28 } = {}) => {
    const u = clamp((t - t0) / (t1 - t0));
    const x = M.lerp(x0, x1, M.ease.inOut(u));
    const y = t > t0 && t < t1 ? -4 * h * u * (1 - u) : 0;
    const voo = t > t0 && t < t1 ? -0.12 * Math.sin(Math.PI * u) : 0;   // estica no ar (sq negativo)
    return { x, y, sq: M.preparo(t, t0, prep) + voo + M.impacto(t, t1, pouso) };
  };

  /* Nunca parado: deriva suave (soma de senos). */
  M.deriva = (t, amp = 1, hz = 0.25, seed = 0) =>
    amp * (0.6 * Math.sin(t * hz * PI2 + seed * 1.7) + 0.4 * Math.sin(t * hz * 2.37 * PI2 + seed * 4.1));

  /* Grade de batida: tudo importante cai no tempo da música. G.t(8) = 8ª batida. */
  M.Grade = (bpm, inicio = 0) => {
    const b = 60 / bpm;
    return { bpm, b, t: n => inicio + n * b, n: t => Math.round((t - inicio) / b),
             snap: t => inicio + Math.round((t - inicio) / b) * b };
  };

  /* -------------------------------------------------------------- texto */
  M.letras = el => {
    const txt = el.textContent; el.textContent = ''; const out = [];
    for (const w of txt.split(/(\s+)/)) {
      if (!w) continue;
      if (/^\s+$/.test(w)) { el.append(document.createTextNode(' ')); continue; }
      const ws = document.createElement('span'); ws.className = 'kt-p';
      for (const c of w) { const s = document.createElement('span'); s.className = 'kt-l'; s.textContent = c; ws.append(s); out.push(s); }
      el.append(ws);
    }
    return out;
  };
  M.palavras = el => {
    const txt = el.textContent; el.textContent = ''; const out = [];
    txt.split(/\s+/).filter(Boolean).forEach((w, i) => {
      if (i) el.append(document.createTextNode(' '));
      const s = document.createElement('span'); s.className = 'kt-p'; s.textContent = w; el.append(s); out.push(s);
    });
    return out;
  };

  /* -------------------------------------------------------------- aplicar */
  const ZERO = { x: 0, y: 0, z: 0, s: 1, sx: 1, sy: 1, r: 0, rx: 0, ry: 0, skx: 0, o: 1, blur: 0 };
  /* Junta efeitos: posições somam, escalas e opacidade multiplicam. */
  M.junta = (...fs) => {
    const o = { ...ZERO };
    for (const f of fs) for (const k in f) {
      if (['s', 'sx', 'sy', 'o'].includes(k)) o[k] *= f[k]; else if (k === 'blur') o.blur = Math.max(o.blur, f.blur); else o[k] += f[k];
    }
    return o;
  };
  M.pos = (el, p = {}, unit = 'rem') => {
    const q = { ...ZERO, ...p };
    el.style.transform = `translate3d(${q.x}${unit},${q.y}${unit},${q.z}${unit}) rotateX(${q.rx}deg) rotateY(${q.ry}deg) ` +
      `rotate(${q.r}deg) skewX(${q.skx}deg) scale(${q.s * q.sx},${q.s * q.sy})`;
    el.style.opacity = clamp(q.o);
    el.style.filter = q.blur > 0.05 ? `blur(${q.blur}rem)` : '';
    el.style.visibility = q.o <= 0.001 ? 'hidden' : 'visible';
  };

  /* -------------------------------------------------------------- efeitos prontos (retornam propriedades) */
  M.fx = {
    /* aparece crescendo com mola (palavra a palavra) */
    pop: (t, t0, { hz = 3.4, z = 0.42, y = 3 } = {}) => {
      const m = M.mola(t, t0, hz, z);
      return { s: Math.max(0, m), y: (1 - m) * y, o: clamp((t - t0) / 0.05) };
    },
    /* cai de cima e quica, estica na queda e amassa no pouso (letra a letra) */
    cair: (t, t0, { h = 30, hz = 2.6, z = 0.34 } = {}) => {
      const m = M.mola(t, t0, hz, z), dt = 1 / 240;
      const v = (M.mola(t, t0, hz, z) - M.mola(t - dt, t0, hz, z)) / dt;       // velocidade (0..1 por s)
      const y = -h * (1 - m);
      const passo = Math.max(0, m - 1);                                          // passou do ponto = amassado
      const sy = Math.max(0.78, 1 + clamp(Math.abs(v) * 0.04, 0, 0.22) * (m < 1 ? 1 : 0) - passo * 0.7);
      return { y, sy, sx: 1 / Math.max(0.5, sy), o: clamp((t - t0) / 0.04) };
    },
    /* sobe de baixo (como se viesse de trás de uma linha) */
    subir: (t, t0, o = {}) => M.fx.cair(t, t0, { ...o, h: -(o.h ?? 20) }),
    /* letra que tomba em perspectiva (vem deitada e levanta) */
    perspectiva: (t, t0, { hz = 2.8, z = 0.45, ang = -95 } = {}) => {
      const m = M.mola(t, t0, hz, z);
      return { rx: ang * (1 - m), y: (1 - m) * 6, z: (1 - m) * -20, o: clamp((t - t0) / 0.08) };
    },
    /* saída em chicote: acelera para fora (o borrão vem dos subquadros) */
    chicote: (t, t0, { dx = -160, dy = 0, dur = 0.26, sk = 18 } = {}) => {
      const u = clamp((t - t0) / dur), e = M.ease.in(u);
      return { x: dx * e, y: dy * e, skx: (dx > 0 ? -1 : 1) * sk * Math.sin(Math.PI * u) };
    },
    /* entrada em chicote: chega rápido e assenta com mola */
    chega: (t, t0, { dx = 160, dy = 0, hz = 3, z = 0.6 } = {}) => {
      const m = M.mola(t, t0, hz, z);
      return { x: dx * (1 - m), y: dy * (1 - m) };
    },
    /* some crescendo (zoom de saída) */
    explode: (t, t0, { dur = 0.25, s = 3 } = {}) => {
      const u = clamp((t - t0) / dur);
      return { s: 1 + (s - 1) * M.ease.in(u), o: 1 - M.ease.in(u) };
    },
  };

  /* Cascata: aplica um efeito em cada elemento, com atraso `passo` entre eles. */
  M.cascata = (els, t, t0, passo, fx, opts, extra) =>
    els.forEach((el, i) => M.pos(el, extra ? M.junta(fx(t, t0 + i * passo, opts), extra(i)) : fx(t, t0 + i * passo, opts)));

  /* Visível só entre t0 e t1 (cenas). */
  M.janela = (el, t, t0, t1) => { el.style.display = t >= t0 && t < t1 ? '' : 'none'; return t >= t0 && t < t1; };

  window.M = M;
})();
