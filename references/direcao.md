# Direção: do contexto para as escolhas

Antes de qualquer código, preencha a **ficha** (em 6 linhas). Ela decide tudo; o repertório só executa.

```
negócio / público:   (quem compra, por que entra no site)
sensação em 3 palavras:
momento de rolagem:  (uma frase: o que o visitante vê acontecer)
personalidade de movimento: calma | equilibrada | brincalhona | urgente
peças (2–4):         (do repertorio.md, checadas no registro)
tipo + cor:          (display + texto + 1 acento; ver fontes.md)
```

## Eixos para ler o contexto
- **Energia:** quieta ↔ agitada → personalidade de movimento.
- **Temperatura:** acolhedora ↔ técnica → material 3D, fonte arredondada ou geométrica, chão quente ou frio.
- **Época:** retrô ↔ atual ↔ futurista → VHS/grão/slab ↔ grotesca limpa ↔ shader/mono.
- **Tato:** artesanal ↔ industrial → tinta, papel, argila ↔ metal, vidro, HUD.
- **Prova:** o que convence esse público? Produto bonito (filme), processo (caminho), variedade (anel/reel), números (HUD/UI), gente (depoimentos).

## Exemplos de leitura (pontos de partida, não receitas)

**Pet shop.** Acolhedora, brincalhona, tátil. Momento: um pet de pelúcia 3D chega sujo e sai do banho
fofo enquanto a página rola (filme com holds: chegada → espuma → secador → laço). Apoio: anel com
raças/serviços, caminho que se desenha como "passeio" até o endereço, sons de interface. Fonte
arredondada (Chubbo, Roundo, Pally) + texto simples. Evite: HUD, shader frio, preto profundo.

**Clínica / saúde.** Calma, confiável. Momento curto ou nenhum: vídeo em loop suave e títulos que
resolvem. Apoio: cartões que empilham para etapas do atendimento, seções de FAQ e agendamento.
Serifa contemporânea + sans neutra. Evite: som, cursor com rótulo, VHS, mola que passa do ponto.

**Advocacia / finanças.** Calma, séria. Linha que cabe com o nome, manifesto que acende, números
ao vivo só se forem fatos. Metal/vidro se houver 3D. Evite: brincadeira, tinta, cores vivas.

**Restaurante / café / padaria.** Acolhedora, artesanal. Rolo lateral do cardápio, grão de papel,
mancha de tinta, filme curto do prato montando. Serifa com personalidade (Gambarino, Recia, Bonny).

**Academia / esporte.** Urgente. Vídeo em loop, letreiro guiado pela velocidade, HUD com séries e
tempos, cortes secos. Condensadas pesadas (Tanker, Khand, Bebas Neue). Evite: lentidão, serifa.

**Locadora, loja de discos, bar temático, produtora.** Nostálgica. Prateleira VHS que abre, grão,
ruído de fita, sons. Fontes retrô (Striper, Segment, Boxing, VT323). Fora desse contexto, não use VHS.

**SaaS / IA / tech.** Equilibrada a futurista. Fundo em shader, telas de produto (ST-ui), componentes
físicos, título que resolve. Grotesca + mono. Evite: tinta, papel, mascote fofo (salvo se a marca tem).

**Portfólio / estúdio.** O trabalho é o herói: reel, cursor com rótulo, FLIP para cada projeto.
A personalidade vem do dono: pergunte, não assuma.

**Imobiliária / arquitetura.** Calma, espacial. Filme de câmera atravessando o imóvel (render
Blender), camadas, caminho na planta. Serifa elegante + sans.

## Regras contra a mesmice
1. Leia o registro (`registro.py ver`). Não repita a mesma peça de destaque, a mesma display ou o
   mesmo acento dos **3 últimos** sites, a menos que o pedido peça.
2. Mude o **esqueleto** também: herói à esquerda/centro/dividido, nav em pílula/linha/lateral,
   rodapé grande/mínimo. Nenhum site começa copiando o anterior.
3. O piloto da Bolota é **material de estudo**, não template.
4. Se o pedido disser "usa a skill X", use a peça pedida, mas o resto continua vindo do contexto.
5. No fim, registre o que usou (`registro.py add`).
