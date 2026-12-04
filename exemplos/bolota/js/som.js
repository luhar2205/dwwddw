// som.js — sons de interface DESLIGADOS por padrão; um botão liga. Web Audio (sem atraso), volume baixo.
let ctx = null, ligado = false;
const buffers = {}, ultimos = {};

export function sons(base, nomes, botao) {
  const carregar = async () => {
    ctx ??= new AudioContext();
    await Promise.all(nomes.map(async (n) => {
      if (buffers[n]) return;
      const r = await fetch(`${base}/${n}.mp3`);
      buffers[n] = await ctx.decodeAudioData(await r.arrayBuffer());
    }));
  };
  botao?.addEventListener('click', async () => {
    ligado = !ligado;
    botao.setAttribute('aria-pressed', String(ligado));
    botao.querySelector('[data-estado]')?.replaceChildren(ligado ? 'Som ligado' : 'Som desligado');
    if (ligado) { await carregar(); await ctx.resume(); tocar('click', { vol: 0.5 }); }
  });
}

/** tocar('pop', {vol, tom, pan}) — tom em semitons; ignora se repetido em menos de 40 ms */
export function tocar(nome, { vol = 0.35, tom = 0, pan = 0 } = {}) {
  if (!ligado || !ctx || !buffers[nome]) return;
  const agora = ctx.currentTime;
  if (agora - (ultimos[nome] || 0) < 0.04) return;
  ultimos[nome] = agora;
  const s = ctx.createBufferSource(); s.buffer = buffers[nome];
  s.playbackRate.value = 2 ** ((tom + (Math.random() - 0.5) * 1.2) / 12);  // variação: nunca igual
  const g = ctx.createGain(); g.gain.value = vol;
  const p = ctx.createStereoPanner(); p.pan.value = pan;
  s.connect(g).connect(p).connect(ctx.destination);
  s.start();
}
