# Publicar grátis

O site é estático (HTML, CSS, JS, webp). Qualquer hospedagem estática serve.

- **GitHub Pages:** suba a pasta num repositório, Settings → Pages → branch `main`, pasta `/`.
- **Netlify:** arraste a pasta em app.netlify.com/drop.
- **Cloudflare Pages:** conecte o repositório; sem comando de build; pasta de saída = raiz.

Antes de publicar: rode o `scrollshot`, confira o peso (`du -sh media`; filme acima de ~25 MB → `--passo 2`
ou `--q 70`), e teste no celular de verdade. Ver local: `python3 -m http.server 8080` na pasta.
