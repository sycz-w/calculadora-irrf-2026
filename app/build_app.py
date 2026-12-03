# -*- coding: utf-8 -*-
"""Gera a pasta app/ (PWA) e a versao Artifact a partir de Calc_INSS_IRRF.html."""
import io, os, re
from PIL import Image, ImageDraw, ImageFont

# Trabalha sempre na pasta do projeto (a pasta acima de app/), onde quer que ela esteja.
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = 'Calc_INSS_IRRF.html'

# Versao do app: data de hoje + numero do proximo commit (o build roda antes do commit).
import datetime, subprocess
try:
    _n = int(subprocess.check_output(['git', 'rev-list', '--count', 'HEAD']).decode().strip()) + 1
except Exception:
    _n = 0
VERSAO = datetime.date.today().strftime('%Y.%m.%d') + '.' + str(_n)
print('versao do app:', VERSAO)
html = io.open(SRC, encoding='utf-8').read()
os.makedirs('app/icons', exist_ok=True)

# ---------- ICONES ----------
def font(size):
    for p in [r'C:\Windows\Fonts\segoeuib.ttf', r'C:\Windows\Fonts\arialbd.ttf']:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

GREEN = (0, 154, 0)

def squircle_mask(big, fill_ratio, n=4.2):
    """Mascara de superelipse (quadrado bem arredondado) ocupando fill_ratio do canvas."""
    from PIL import Image
    m = Image.new('L', (big, big), 0)
    px = m.load()
    a = big * fill_ratio / 2.0
    cx = cy = (big - 1) / 2.0
    for y in range(big):
        for x in range(big):
            if (abs(x - cx) / a) ** n + (abs(y - cy) / a) ** n <= 1.0:
                px[x, y] = 255
    return m

def _line(d, p1, p2, w, fill):
    d.line([p1, p2], fill=fill, width=w)
    r = w / 2.0
    for (x, y) in (p1, p2):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

def _dot(d, c, r, fill):
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=fill)

def icon(size, maskable=False, radius_ratio=0.22):
    """Icone: fundo verde em superelipse (ou cheio, se maskable) e os operadores + - x / em branco."""
    ss = 4                      # supersampling para antialias
    big = size * ss
    img = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    if maskable or radius_ratio == 0:
        img.paste(GREEN + (255,), [0, 0, big, big])
        scale = 0.80 if maskable else 0.92
    else:
        green = Image.new('RGBA', (big, big), GREEN + (255,))
        img.paste(green, (0, 0), squircle_mask(big, 0.94))
        scale = 0.92
    d = ImageDraw.Draw(img)
    W = (255, 255, 255, 255)
    u = big * scale / 100.0     # unidade: 1% da area util
    o = (big - big * scale) / 2.0
    P = lambda x, y: (o + x * u, o + y * u)
    w = int(9 * u)              # espessura do traco
    h = 11                      # meia largura dos tracos
    # + (esq. cima)
    _line(d, P(32 - h, 32), P(32 + h, 32), w, W); _line(d, P(32, 32 - h), P(32, 32 + h), w, W)
    # - (dir. cima)
    _line(d, P(68 - h, 32), P(68 + h, 32), w, W)
    # x (esq. baixo)
    k = 8.5
    _line(d, P(32 - k, 68 - k), P(32 + k, 68 + k), w, W); _line(d, P(32 + k, 68 - k), P(32 - k, 68 + k), w, W)
    # / (dir. baixo): traco e dois pontos
    _line(d, P(68 - h, 68), P(68 + h, 68), w, W)
    _dot(d, P(68, 68 - 10), 5.2 * u, W); _dot(d, P(68, 68 + 10), 5.2 * u, W)
    return img.resize((size, size), Image.LANCZOS)

icon(192).save('app/icons/icon-192.png')
icon(512).save('app/icons/icon-512.png')
icon(512, maskable=True).convert('RGB').save('app/icons/icon-maskable-512.png')
icon(180, radius_ratio=0.0).convert('RGB').save('app/icons/apple-touch-icon.png')
icon(64).save('app/icons/favicon-64.png')

# ---------- MANIFEST ----------
MANIFEST = """{
  "id": "https://sycz-w.github.io/calculadora-irrf-2026/",
  "name": "Calculadora IRRF 2026",
  "short_name": "IRRF 2026",
  "description": "Salário líquido, INSS e IRRF 2026 com a redução da Lei 15.270/2025. Funciona sem internet.",
  "lang": "pt-BR",
  "start_url": "./",
  "scope": "./",
  "display": "standalone",
  "display_override": ["standalone", "minimal-ui"],
  "orientation": "any",
  "prefer_related_applications": false,
  "background_color": "#f1f5f9",
  "theme_color": "#2563eb",
  "categories": ["finance", "utilities"],
  "icons": [
    { "src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any" },
    { "src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any" },
    { "src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" }
  ]
}
"""
io.open('app/manifest.webmanifest', 'w', encoding='utf-8', newline='\n').write(MANIFEST)

# ---------- SERVICE WORKER ----------
SW = """/* Calculadora IRRF 2026 - service worker (app shell offline) */
var CACHE = 'irrf2026-__VERSAO__';
var ASSETS = [
  './', './index.html', './manifest.webmanifest',
  './icons/icon-192.png', './icons/icon-512.png',
  './icons/icon-maskable-512.png', './icons/apple-touch-icon.png', './icons/favicon-64.png',
  './fonts/fonts.css', './fonts/IBMPlexSans.woff2', './fonts/JetBrainsMono.woff2'
];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(ASSETS); }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

// Cache primeiro; o que vier da rede (inclusive fontes do Google) entra no cache para a proxima vez.
self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    caches.match(e.request, { ignoreSearch: true }).then(function (hit) {
      if (hit) return hit;
      return fetch(e.request).then(function (res) {
        if (res && (res.ok || res.type === 'opaque')) {
          var copy = res.clone();
          caches.open(CACHE).then(function (c) { c.put(e.request, copy); });
        }
        return res;
      }).catch(function () {
        if (e.request.mode === 'navigate') return caches.match('./index.html');
      });
    })
  );
});
"""
io.open('app/sw.js', 'w', encoding='utf-8', newline='\n').write(SW.replace('__VERSAO__', VERSAO))

# ---------- INDEX.HTML (PWA) ----------
pwa = html

HEAD_META = """<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="description" content="Salário líquido, INSS e IRRF 2026 com a redução da Lei 15.270/2025. Funciona sem internet.">
<meta name="theme-color" content="#2563eb" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f172a" media="(prefers-color-scheme: dark)">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="IRRF 2026">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="64x64" href="icons/favicon-64.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="referrer" content="no-referrer">"""
old = '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
assert old in pwa
pwa = pwa.replace(old, HEAD_META)

old = '      <button class="hd-btn" id="btn-print" type="button" title="Imprimir" aria-label="Imprimir"><svg class="i" aria-hidden="true"><use href="#i-print"/></svg></button>'
assert old in pwa
pwa = pwa.replace(old, old + '\n      <button class="hd-btn" id="btn-inst" type="button" title="Instalar app" aria-label="Instalar app" style="display:none"><svg class="i" aria-hidden="true"><use href="#i-down"/></svg></button>')

TOAST_CSS = """.toast{position:fixed;left:50%;bottom:18px;transform:translateX(-50%) translateY(20px);background:var(--text);color:var(--card);padding:9px 14px;border-radius:999px;font-size:.8rem;font-weight:600;box-shadow:var(--s2);opacity:0;pointer-events:none;transition:opacity .2s var(--ease-out),transform .2s var(--ease-out);z-index:60;white-space:nowrap}
.toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
@media(prefers-reduced-motion:reduce){.toast{transition:opacity .2s ease}.toast,.toast.on{transform:translateX(-50%)}}
::-webkit-scrollbar{width:5px}"""
old = '::-webkit-scrollbar{width:5px}'
assert old in pwa
pwa = pwa.replace(old, TOAST_CSS, 1)

PWA_JS = """
/* ================================================================
   PWA: instalacao e uso offline
   ================================================================ */
function toast(msg, ms) {
  var t = $('toast'); if (!t) return;
  t.textContent = msg; t.classList.add('on');
  clearTimeout(toast._t); toast._t = setTimeout(function () { t.classList.remove('on'); }, ms || 2800);
}
var installEvt = null;
window.addEventListener('beforeinstallprompt', function (e) {
  e.preventDefault(); installEvt = e;
  var b = $('btn-inst'); if (b) b.style.display = '';
});
try {
  $('btn-inst').addEventListener('click', function () {
    if (!installEvt) return;
    installEvt.prompt();
    installEvt.userChoice.then(function () { installEvt = null; $('btn-inst').style.display = 'none'; });
  });
} catch (e) {}
window.addEventListener('appinstalled', function () { toast('App instalado'); });
if ('serviceWorker' in navigator) {
  window.addEventListener('load', function () {
    // Quando um service worker novo assume a pagina, recarrega uma vez para mostrar a versao nova.
    var recarregando = false;
    navigator.serviceWorker.addEventListener('controllerchange', function () {
      if (recarregando || !navigator.serviceWorker.controller) return;
      recarregando = true;
      toast('Atualizando para a versão nova…');
      setTimeout(function () { location.reload(); }, 700);
    });
    navigator.serviceWorker.register('sw.js').then(function (reg) {
      try { reg.update(); } catch (e) {}
      if (!navigator.serviceWorker.controller) {
        reg.addEventListener('updatefound', function () {
          var w = reg.installing;
          if (w) w.addEventListener('statechange', function () { if (w.state === 'activated') toast('Pronto para usar sem internet'); });
        });
      }
    }).catch(function () {});
  });
}
window.addEventListener('offline', function () { toast('Sem conexão. O app continua funcionando.'); });
</script>
<div class="toast" id="toast" role="status"></div>
</body>"""
old = '</script>\n</body>'
assert old in pwa
pwa = pwa.replace(old, PWA_JS)
import re as _re
_m = _re.search(r'<link href="https://fonts\.googleapis\.com[^>]*>', pwa)
assert _m, 'link do Google Fonts nao encontrado'
pwa = pwa.replace(_m.group(0), '<link rel="stylesheet" href="fonts/fonts.css">')

old = 'Teto INSS: R$ 988,07 &middot; INSS truncado por faixa, como no holerite</div>'
assert old in pwa
pwa = pwa.replace(old, 'Teto INSS: R$ 988,07 &middot; INSS truncado por faixa, como no holerite<br><span id="versao">Vers&atilde;o ' + VERSAO + '</span></div>')
import hashlib as _hl, base64 as _b64
_scripts = _re.findall(r'<script>([\s\S]*?)</script>', pwa)
assert len(_scripts) == 1, 'esperado um unico bloco de script inline'
_hash = 'sha256-' + _b64.b64encode(_hl.sha256(_scripts[0].encode('utf-8')).digest()).decode()
CSP = ("default-src 'none'; script-src 'self' '" + _hash + "'; style-src 'self' 'unsafe-inline'; "
       "img-src 'self' data:; font-src 'self'; manifest-src 'self'; worker-src 'self'; connect-src 'self'; "
       "base-uri 'none'; form-action 'none'; object-src 'none'")
pwa = pwa.replace('<meta name="referrer" content="no-referrer">',
                  '<meta http-equiv="Content-Security-Policy" content="' + CSP + '">\n<meta name="referrer" content="no-referrer">')
io.open('app/index.html', 'w', encoding='utf-8', newline='\n').write(pwa)

# ---------- VERSAO ARTIFACT (sem doctype/html/head/body) ----------
head = html[html.index('<head>') + 6: html.index('</head>')]
body = html[html.index('<body>') + 6: html.rindex('</body>')]
keep = re.findall(r'<title>.*?</title>|<link[^>]*fonts\.googleapis[^>]*>|<style>[\s\S]*?</style>', head)
art = '\n'.join(keep) + '\n' + body
# Fica fora do repositorio: na pasta temporaria do sistema.
import tempfile
art_path = os.path.join(tempfile.gettempdir(), 'calculadora-irrf-2026.html')
io.open(art_path, 'w', encoding='utf-8', newline='\n').write(art)
print('versao artifact:', art_path)

# ---------- LEIA-ME ----------
LEIAME = """# Calculadora IRRF 2026 - app (PWA)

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
"""
io.open('app/LEIA-ME.md', 'w', encoding='utf-8', newline='\n').write(LEIAME)

print('gerado:', sorted(os.listdir('app')), sorted(os.listdir('app/icons')))
print('artifact bytes:', len(art))
