# -*- coding: utf-8 -*-
"""Gera a pasta app/ (PWA) e a versao Artifact a partir de 06_Final.html."""
import io, os, re
from PIL import Image, ImageDraw, ImageFont

os.chdir(r'D:\HD_Bk1\Calc\Calc_2026')
SRC = '06_Final.html'
html = io.open(SRC, encoding='utf-8').read()
os.makedirs('app/icons', exist_ok=True)

# ---------- ICONES ----------
def font(size):
    for p in [r'C:\Windows\Fonts\segoeuib.ttf', r'C:\Windows\Fonts\arialbd.ttf']:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def gradient(size):
    img = Image.new('RGB', (size, size))
    px = img.load()
    c1 = (37, 99, 235); c2 = (124, 58, 237)
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * size - 2)
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return img

def icon(size, maskable=False, radius_ratio=0.22):
    big = size * 2
    img = gradient(big).convert('RGBA')
    if not maskable and radius_ratio > 0:
        mask = Image.new('L', (big, big), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, big - 1, big - 1], radius=int(big * radius_ratio), fill=255)
        img.putalpha(mask)
    d = ImageDraw.Draw(img)
    scale = 0.72 if maskable else 0.82
    f1 = font(int(big * 0.40 * scale)); f2 = font(int(big * 0.15 * scale))
    t1 = 'R$'; t2 = '2026'
    b1 = d.textbbox((0, 0), t1, font=f1); b2 = d.textbbox((0, 0), t2, font=f2)
    w1, h1 = b1[2] - b1[0], b1[3] - b1[1]; w2, h2 = b2[2] - b2[0], b2[3] - b2[1]
    gap = int(big * 0.03)
    y0 = (big - (h1 + gap + h2)) // 2
    d.text(((big - w1) // 2 - b1[0], y0 - b1[1]), t1, font=f1, fill=(255, 255, 255, 255))
    d.text(((big - w2) // 2 - b2[0], y0 + h1 + gap - b2[1]), t2, font=f2, fill=(255, 255, 255, 230))
    return img.resize((size, size), Image.LANCZOS)

icon(192).save('app/icons/icon-192.png')
icon(512).save('app/icons/icon-512.png')
icon(512, maskable=True).convert('RGB').save('app/icons/icon-maskable-512.png')
icon(180, radius_ratio=0.0).convert('RGB').save('app/icons/apple-touch-icon.png')
icon(64).save('app/icons/favicon-64.png')

# ---------- MANIFEST ----------
MANIFEST = """{
  "id": "calc-irrf-2026",
  "name": "Calculadora IRRF 2026",
  "short_name": "IRRF 2026",
  "description": "Salario liquido, INSS e IRRF 2026 com a reducao da Lei 15.270/2025. Funciona offline.",
  "lang": "pt-BR",
  "start_url": "./",
  "scope": "./",
  "display": "standalone",
  "orientation": "any",
  "background_color": "#f1f5f9",
  "theme_color": "#2563eb",
  "categories": ["finance", "utilities"],
  "icons": [
    { "src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png" },
    { "src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png" },
    { "src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" }
  ]
}
"""
io.open('app/manifest.webmanifest', 'w', encoding='utf-8', newline='\n').write(MANIFEST)

# ---------- SERVICE WORKER ----------
SW = """/* Calculadora IRRF 2026 - service worker (app shell offline) */
var CACHE = 'irrf2026-v1';
var ASSETS = [
  './', './index.html', './manifest.webmanifest',
  './icons/icon-192.png', './icons/icon-512.png',
  './icons/icon-maskable-512.png', './icons/apple-touch-icon.png', './icons/favicon-64.png'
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
io.open('app/sw.js', 'w', encoding='utf-8', newline='\n').write(SW)

# ---------- INDEX.HTML (PWA) ----------
pwa = html

HEAD_META = """<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="description" content="Salario liquido, INSS e IRRF 2026 com a reducao da Lei 15.270/2025. Funciona offline.">
<meta name="theme-color" content="#2563eb" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f172a" media="(prefers-color-scheme: dark)">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="IRRF 2026">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="64x64" href="icons/favicon-64.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">"""
old = '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
assert old in pwa
pwa = pwa.replace(old, HEAD_META)

old = '      <button class="hd-btn" onclick="window.print()" title="Imprimir">&#128424;</button>'
assert old in pwa
pwa = pwa.replace(old, old + '\n      <button class="hd-btn" id="btn-inst" title="Instalar app" style="display:none">&#11015;</button>')

TOAST_CSS = """.toast{position:fixed;left:50%;bottom:18px;transform:translateX(-50%) translateY(20px);background:var(--text);color:var(--card);padding:9px 14px;border-radius:999px;font-size:.8rem;font-weight:600;box-shadow:var(--s2);opacity:0;pointer-events:none;transition:opacity .25s,transform .25s;z-index:60;white-space:nowrap}
.toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
@media(prefers-reduced-motion:reduce){.toast{transition:none}.painel{animation:none}}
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
    navigator.serviceWorker.register('sw.js').then(function (reg) {
      if (!navigator.serviceWorker.controller) {
        reg.addEventListener('updatefound', function () {
          var w = reg.installing;
          if (w) w.addEventListener('statechange', function () { if (w.state === 'activated') toast('Pronto para usar offline'); });
        });
      }
    }).catch(function () {});
  });
}
window.addEventListener('offline', function () { toast('Sem conexao: o app continua funcionando'); });
</script>
<div class="toast" id="toast" role="status"></div>
</body>"""
old = '</script>\n</body>'
assert old in pwa
pwa = pwa.replace(old, PWA_JS)
io.open('app/index.html', 'w', encoding='utf-8', newline='\n').write(pwa)

# ---------- VERSAO ARTIFACT (sem doctype/html/head/body) ----------
head = html[html.index('<head>') + 6: html.index('</head>')]
body = html[html.index('<body>') + 6: html.rindex('</body>')]
keep = re.findall(r'<title>.*?</title>|<link[^>]*fonts\.googleapis[^>]*>|<style>[\s\S]*?</style>', head)
art = '\n'.join(keep) + '\n' + body
sp = r'C:\Users\FABYANNA\AppData\Local\Temp\claude\D--HD-Bk1-Calc-Calc-2026\b259f69f-4085-4d7c-9d04-9bbeb5f8adec\scratchpad'
io.open(os.path.join(sp, 'calculadora-irrf-2026.html'), 'w', encoding='utf-8', newline='\n').write(art)

# ---------- LEIA-ME ----------
LEIAME = """# Calculadora IRRF 2026 - app (PWA)

Pasta pronta para publicar em qualquer hospedagem estatica (GitHub Pages, Netlify, Vercel,
servidor do orgao). Depois de publicada, abre no celular ou no PC e pode ser instalada
como app (botao de seta no cabecalho, ou "Adicionar a Tela de Inicio" no iPhone).
Funciona offline apos a primeira visita.

Arquivos:
- index.html            calculadora (gerada a partir de ../06_Final.html + camada PWA)
- manifest.webmanifest  nome, icones e cores do app
- sw.js                 service worker (cache do app para uso offline)
- icons/                icones 192, 512, maskable e apple-touch

Testar localmente (precisa de servidor http; service worker nao roda em file://):

    python -m http.server 8765 --directory app

e abrir http://localhost:8765/

Ao alterar a calculadora, regerar index.html a partir de 06_Final.html (script build_app.py)
e trocar a constante CACHE em sw.js (v1 -> v2) para que os usuarios recebam a versao nova.
"""
io.open('app/LEIA-ME.md', 'w', encoding='utf-8', newline='\n').write(LEIAME)

print('gerado:', sorted(os.listdir('app')), sorted(os.listdir('app/icons')))
print('artifact bytes:', len(art))
