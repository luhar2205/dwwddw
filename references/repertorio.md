# Repertório

Peças, não moldes. Cada site usa **2 a 4 peças de destaque** escolhidas pelo contexto; o resto da página
é simples. Antes de escolher, rode `python3 scripts/registro.py ver` para não repetir o que saiu nos
últimos sites.

Colunas: **sensação** (o que a peça comunica), **combina com**, **evite em**, **onde está**.
Caminhos: `motor/` = `assets/js/` desta skill · `ST-x` = skill `scrolltide-x` (padrão em `patterns/`) ·
`VID` = skill `video-3d-codigo`.

## Rolagem (o momento principal: escolha UM)

| peça | sensação | combina com | evite em | onde está |
|---|---|---|---|---|
| Filme por quadros (palco fixo, holds) | cinema, produto vivo | produto herói, mascote, lançamento, imóvel (tour) | site de muito texto, pouca mídia | motor/filme.js · ST-ai-studio film.md |
| Camadas que se separam (parallax de render) | profundidade, viagem | turismo, natureza, histórias em etapas | marca minimalista séria | ST-ai-studio layers.md |
| Caminho que se desenha | percurso, processo | logística, passeio de pet, mapa, linha do tempo, obra | quando não há "trajeto" real | ST-ai-studio drawn.md |
| Rolo lateral (reel) | catálogo, galeria | portfólio, cardápio, coleção | 1 só produto | ST-ai-studio reel.md |
| Vídeo em loop no herói | primeira impressão barata | SaaS, agência, evento, academia | quando o filme precisa responder à rolagem | ST-ai-studio video-hero.md · midia.py loop |
| Personagem que reage ao toque | brincadeira, afeto | mascote, pet, infantil, games | saúde séria, jurídico | ST-ai-studio library/otis.md (técnica) |
| Prateleira que abre (VHS/livros/discos) | nostalgia, colecionar | locadora, música, cinema, sebo, retrô | clínica, banco, tech "limpo" | tecnicas.md (fórmula da prateleira) |

## Peças de apoio

| peça | sensação | combina com | evite em | onde está |
|---|---|---|---|---|
| Título que sobe por máscara | editorial, preciso | quase tudo | — (só não use em todos os títulos) | motor/texto.js mascarar |
| Título que "resolve" (desfoque + espaçamento fechando) | foco, revelação | luxo, tech, lançamento | brincalhão | ST-ai-studio type.md |
| Texto que acende letra a letra | manifesto, leitura guiada | missão, manifesto, sobre | texto longo | motor/texto.js acender |
| Linha que cabe de borda a borda | marca forte | fecho, rodapé, nome | nomes muito longos | motor/texto.js caber |
| Números ao vivo (HUD) | instrumento, precisão | esporte, tech, ciência, logística | marca afetiva | ST-ai-studio type.md |
| Letreiro guiado pela velocidade | energia, rua | moda, música, evento, academia | calmo/luxo | tecnicas.md |
| Anel 3D com mola | coleção tátil | 5–8 variações (sabores, materiais, raças, planos) | mais de 10 itens | motor/anel.js |
| Abrir do cartão (FLIP) | continuidade | qualquer grade que tenha detalhe | — | motor/anel.js abrirDeCartao |
| Cartões que empilham | sequência, peso | recursos, etapas, serviços | menos de 3 itens | tecnicas.md |
| Mancha de tinta | orgânico, arte | tatuagem, café, arte, papelaria | tech frio | motor/tinta.js |
| Grão de papel | tátil, impresso | editorial, artesanal, padaria | neon, tech | tecnicas.md |
| Cursor com rótulo | estúdio, curadoria | portfólio, agência, galeria | e-commerce com muita compra | motor/cursor.js |
| Sons de interface | lúdico, físico | games, música, mascote, infantil | saúde, jurídico, banco | motor/som.js + VID sons |
| Nav que inverte no fundo | limpeza | páginas que alternam claro/escuro | — | ST-ai-studio type.md |
| Fundo em shader (gradiente vivo, aurora, halftone, voronoi, raymarch) | atmosfera, tecnologia | tech, música eletrônica, evento, IA | marca artesanal | ST-shaders |
| Componentes físicos (cartão que inclina, botão líquido, partículas, toggle com mola) | tato, qualidade | SaaS, produto digital, portfólio | quando pesa a página | ST-components |
| Rodapé de luz WebGL | fecho caloroso | estúdio, contato | página já pesada de WebGL | ST-ai-studio library/drop-a-line.md |
| Seções funcionais (preços, formulário, FAQ, depoimentos) | confiança | tudo que vende | — | ST-sections |
| Telas de produto (dashboard, tabela, gráfico) | prova de produto | SaaS, fintech | — | ST-ui |

## Mídia (o que gerar com a skill de vídeo)

| peça | quando | onde |
|---|---|---|
| Mascote 3D, material escolhido pela marca | marca com personagem | VID templates/mascote.py (pelúcia, vinil, argila, borracha, gelatina, vidro, metal) |
| Forma da marca em 3D (SVG extrudado) | logo como objeto | VID kit.forma_svg |
| Animação 2D de tipo cinético | herói em loop, fecho, redes | VID motor 2D (motion.js) |
| Sons reais CC0 | sites com som | VID sons.py → midia.py som |

O **material** já conta a marca: pelúcia = afeto (pet, infantil), argila = feito à mão, vidro =
transparência/tech, metal = sério/premium, gelatina = divertido/doce, borracha = brinquedo, vinil = colecionável.

## Comportamento (vale para qualquer peça)

Câmera, mola e ritmo são a "voz" do site. Escolha uma personalidade e mantenha em tudo:

| personalidade | Lenis lerp | mola (hz, z) / K | duração das entradas | curva | BPM se houver som |
|---|---|---|---|---|---|
| calma / luxo | 0.06 | 2, 0.9 / K 60 | 1.1–1.4 s | `.16,1,.3,1` lenta | 70–90 |
| equilibrada | 0.09 | 3, 0.6 / K 95 | 0.7–1.0 s | `.16,1,.3,1` | 100–110 |
| brincalhona | 0.1 | 4, 0.35 (passa do ponto) / K 140 | 0.5–0.8 s | `.34,1.56,.64,1` (volta) | 115–125 |
| urgente / esporte | 0.14 | 6, 0.7 / K 220 | 0.3–0.5 s | `.7,0,.2,1` (corte seco) | 128–140 |

Lições do vídeo que valem no site: preparo antes do movimento (pequeno recuo), pouso com amassada,
"olho primeiro, corpo depois" (o rótulo chega antes do título), e uma coisa se mexendo por vez.
