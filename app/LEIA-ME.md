# Calculadora IRRF 2026 - app (PWA)

Pasta pronta para publicar em qualquer hospedagem estatica (GitHub Pages, Netlify, Vercel,
servidor do orgao). Depois de publicada, abre no celular ou no PC e pode ser instalada
como app (botao de seta no cabecalho, ou "Adicionar a Tela de Inicio" no iPhone).
Funciona offline apos a primeira visita.

Arquivos:
- index.html            calculadora (gerada a partir de ../Calc_INSS_IRRF.html + camada PWA)
- manifest.webmanifest  nome, icones e cores do app
- sw.js                 service worker (cache do app para uso offline)
- icons/                icones 192, 512, maskable e apple-touch
- fonts/                IBM Plex Sans e JetBrains Mono locais (sem conexao com o Google Fonts)

Testar localmente (precisa de servidor http; service worker nao roda em file://):

    python -m http.server 8765 --directory app

e abrir http://localhost:8765/

Ao alterar a calculadora, rode "python app/build_app.py" e envie para a branch main.
O build gera sozinho um numero de versao novo (data + numero do commit), grava no rodape do
app e no nome do cache do service worker; os apps instalados detectam e recarregam sozinhos.
