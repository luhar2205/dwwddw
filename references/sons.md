# Sons reais, de graça e com licença

## Biblioteca (`assets/sons/`)
- **Freesound, só CC0** (domínio público: uso comercial livre, sem crédito obrigatório).
  `python3 scripts/sons.py baixar [--por 6] [--so pop,whoosh]` busca por categoria, ordena pelos mais
  baixados com nota ≥ 3,5, no máximo 2 sons por autor (variedade), tira o silêncio do começo e grava
  autor/licença/link em `index.json` e `CREDITOS.md`.
- **Chave**: grátis em freesound.org (conta → API → "apply for credentials"). Na nuvem do Claude Code,
  ela fica salva no ambiente e o proxy a injeta (não vai em código nem no chat). No seu computador:
  `FREESOUND_KEY=... python3 scripts/sons.py baixar`.
- **Sonniss GDC Bundle** (gratuito, uso comercial liberado, sem crédito; dezenas de GB de efeitos
  profissionais — sonniss.com/gameaudiogdc): baixe uma vez e importe só o que usar:
  `python3 scripts/sons.py importar pasta_whooshes/ whoosh`.
- Outras fontes livres para importar: Kenney (CC0), Mixkit e Pixabay (licença própria deles, permite uso
  comercial; leia os termos).
- Som ruim ou da categoria errada: `python3 scripts/sons.py remover fs12345` (não volta no próximo baixar).

Categorias (= nomes dos eventos): pop, pop_soft, click, tick, ding, whoosh, whip, whoosh_up, boom, impact,
land, hop, blink, breath, riser, typing, sparkle, stinger, trilha. Apelidos: whip_tail→whoosh,
chord→stinger, end_hit→impact, letra→tick, cartao→pop, notif→ding.

## Música
- O que faz a trilha "encaixar": o `audio.py` mede o BPM da faixa, estica até ±15% para o BPM da cena
  (sem mudar o tom) e alinha a batida mais forte ao `boom`, deslocando por compassos inteiros.
- **Áudios em alta do TikTok/Reels**: a licença vale só dentro do app. Embutidos num vídeo de marca, podem
  derrubar ou silenciar o post. Faça o vídeo com a trilha livre (ou sem trilha, só efeitos) e escolha o
  som do momento na hora de postar, pelo próprio app.
- Faixas livres para uso comercial: biblioteca (CC0 do Freesound), YouTube Audio Library, Pixabay Music,
  ou música que a marca já licenciou → `--music arquivo.mp3`.

## Mixagem
- Volume final -14 LUFS (redes sociais). A referência analisada estava em -15,4 LUFS, com som denso e
  constante e um efeito em cada batida (~a cada 0,5 s) do meio para o fim.
- Efeitos ficam um pouco abaixo da música no chicote/whoosh e acima no pop/impacto (ganhos em `GANHO`).
