"""Build the standalone web version of Goalquista from the Claude Design page.

The page in Claude Design (project/Football Quiz.dc.html) stays the single source: this script
removes the iPhone mock-up frame, makes the game full-screen, loads React from local files,
and adds what a website needs (installable app manifest, offline cache, share preview,
privacy and credits page). Run it after every change, then publish the repository.
"""
import json, os, re, shutil, sys

# Usage: python3 tools/build_web.py "Football Quiz.dc.html" [questions-extra.json]
# Writes index.html, sw.js, manifest.webmanifest (and questions-extra.json if given) at the repository root.
import datetime
SRC = sys.argv[1]
EXTRA = sys.argv[2] if len(sys.argv) > 2 else None
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
VERSION = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d%H%M')
cname = os.path.join(OUT, 'CNAME')
SITE_URL = ('https://' + open(cname).read().strip() + '/') if os.path.exists(cname) else 'https://bernoleonardo-cell.github.io/goalquista/'

s = open(SRC, encoding='utf-8').read()

def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:80])
    s = s.replace(a, b)

# 1. Full-screen game instead of the phone mock-up.
rep('<div style="min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:24px;padding:40px 20px;box-sizing:border-box;background:#cdbf9f">',
    '<div class="gq-shell" style="min-height:100dvh;display:flex;justify-content:center;background:#0f2a1f">')
rep('<x-import component-from-global-scope="IOSDevice" from="./ios-frame.jsx" dark="{{ true }}" hint-size="402px,874px">\n', '')
rep('</div>\n</x-import>\n<span style="font:500 12px Rubik,sans-serif;color:#6b5a3e">Goalquista prototype</span>\n</div>\n</x-dc>',
    '</div>\n</div>\n</x-dc>')
rep('<div class="rk-felt" style="position:relative;height:874px;color:#f3ead2;overflow:hidden">',
    '<div class="rk-felt" style="position:relative;height:100dvh;width:100%;max-width:480px;color:#f3ead2;overflow:hidden">')
rep('body{margin:0;background:#cdbf9f;', 'body{margin:0;background:#0f2a1f;overscroll-behavior:none;')

# On a computer (wide window) the game screen uses the whole width: the map on the left, filling the height,
# and the scoreboard, questions and panels in a column on the right. Same query as WIDE_Q in the game.
WIDE_CSS = ('@media (min-width: 900px) and (min-aspect-ratio: 5/4){'
            '.rk-felt{max-width:none!important}'
            '.rk-felt>.rk-screen:not(.rk-risk):not(.rk-homepg){max-width:620px;margin:0 auto;width:100%}'
            '.rk-homepg{display:grid!important;grid-template-columns:minmax(0,480px) minmax(0,560px);justify-content:center;align-content:safe center;column-gap:72px;padding:32px 40px!important}'
            '.rk-homepg>*:not(.rk-homeA):not(.rk-homeB){grid-column:1/-1}'
            '.rk-homeA{padding-top:24px!important}.rk-homeB{align-self:center;background:rgba(10,30,20,.35);border-radius:18px;padding:22px 24px}.rk-howdown{display:none}'
            '.rk-risk{display:grid!important;grid-template-columns:minmax(0,1fr) clamp(420px,32vw,540px);grid-template-rows:auto 1fr;column-gap:24px;row-gap:12px!important;align-items:start;padding:20px 24px 28px!important}'
            '.rk-colA,.rk-colB{display:flex!important;flex-direction:column;gap:12px;grid-column:2;min-width:0}'
            '.rk-colA{grid-row:1}.rk-colB{grid-row:2}'
            '.rk-mapcol{grid-column:1;grid-row:1/3;position:sticky;top:0;min-width:0}'
            '.rk-mapcol>.rk-tip{position:absolute!important;top:14px;left:14px;right:66px;z-index:3}'
            '.rk-qtext{font-size:28px!important}.rk-otext{font-size:18px!important}'
            '.rk-coslot{top:46px!important;left:0!important;right:clamp(444px,calc(32vw + 24px),564px)!important}}')

# Fonts served from the site itself (no requests to Google: simpler for privacy).
FONTS = "".join(f"@font-face{{font-family:'Saira Stencil One';font-weight:400;font-display:swap;src:url(fonts/saira-stencil-one-{sub}-400-normal.woff2) format('woff2');{rng}}}" for sub, rng in [('latin', ''), ('latin-ext', 'unicode-range:U+0100-02AF,U+1E00-1EFF;')])
FONTS += "".join(f"@font-face{{font-family:Rubik;font-weight:{w};font-display:swap;src:url(fonts/rubik-{sub}-{w}-normal.woff2) format('woff2');{rng}}}" for w in (400, 500, 600, 700) for sub, rng in [('latin', ''), ('latin-ext', 'unicode-range:U+0100-02AF,U+1E00-1EFF;')])
rep('<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Saira+Stencil+One&amp;family=Rubik:wght@400;500;600;700&amp;display=swap" rel="stylesheet"><style>\n',
    '<style>\n' + FONTS + '\n' + WIDE_CSS + '\n')
# A link to the privacy and credits page, under the home screen.
rep('<span style="font:500 12px/1.4 Rubik,sans-serif;color:#cfe0cc;opacity:.85">{{ t.updated }}</span>',
    '<span style="font:500 12px/1.4 Rubik,sans-serif;color:#cfe0cc;opacity:.85">{{ t.updated }}</span>\n    <a href="privacy.html" style="font:500 12px/1.4 Rubik,sans-serif;color:#e3b341">Privacy · Credits</a>')

# The daily-challenge share message links to the website, not to the Claude prototype.
rep(' https://goalquista.com`;', ' ' + SITE_URL + '`;')

# Online challenge ("Sfida un amico"): the Firebase project that carries the moves between two phones.
# These values are public by design (they identify the project); access is limited by the database rules.
FIREBASE = {
    'apiKey': 'AIzaSyBVR0WimG-zXXZfTDm-X0hJc5ALGxo8RnA',
    'authDomain': 'goalquista.firebaseapp.com',
    'databaseURL': 'https://goalquista-default-rtdb.europe-west1.firebasedatabase.app',
    'projectId': 'goalquista',
    'storageBucket': 'goalquista.firebasestorage.app',
    'messagingSenderId': '193103757780',
    'appId': '1:193103757780:web:8c2d193ed117374fcd5641',
}

# 2. Head: React from local files (no CDN at start-up), app manifest, share preview.
desc_it = 'Conquista l’Europa una domanda di calcio alla volta: un gioco di strategia e quiz sul calcio europeo, in italiano e in inglese.'
TITLE = 'Goalquista – quiz di calcio e conquista dell’Europa'
LD = {
    '@context': 'https://schema.org', '@type': 'VideoGame', 'name': 'Goalquista', 'url': SITE_URL,
    'description': desc_it, 'inLanguage': ['it', 'en'], 'genre': ['Quiz', 'Strategia', 'Calcio'],
    'gamePlatform': 'Web browser', 'applicationCategory': 'Game', 'operatingSystem': 'Qualsiasi browser',
    'playMode': ['SinglePlayer', 'MultiPlayer'], 'isAccessibleForFree': True,
    'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'},
    'author': {'@type': 'Person', 'name': 'Leonardo Berno'}, 'image': SITE_URL + 'icons/og.jpg',
}
head = f'''<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{TITLE}</title>
<meta name="description" content="{desc_it}">
<link rel="canonical" href="{SITE_URL}">
<script type="application/ld+json">{json.dumps(LD, ensure_ascii=False)}</script>
<meta name="theme-color" content="#0f2a1f">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="icons/icon-180.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta property="og:type" content="website">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{desc_it}">
<meta property="og:image" content="{SITE_URL}icons/og.jpg">
<meta property="og:url" content="{SITE_URL}">
<meta name="twitter:card" content="summary_large_image">
<script src="vendor/react.production.min.js"></script>
<script src="vendor/react-dom.production.min.js"></script>
<script>window.GQ_WEB = true; window.GQ_FB = {json.dumps(FIREBASE)}; window.GQ_FB_SDK = ['vendor/firebase-app-compat.js', 'vendor/firebase-auth-compat.js', 'vendor/firebase-database-compat.js'];</script>
<script src="./support.js"></script>'''
rep('''<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Goalquista</title>
<script src="./support.js"></script>''', head)

# The game is Italian first (English is a choice in the menu).
rep('<html lang="en">', '<html lang="it">')

# 1c. A few lines readable without JavaScript, under the game: what Goalquista is, with links (Leonardo, 21 December 2026).
rep('</x-dc>', '''</x-dc>
<section class="gq-about" style="max-width:640px;margin:0 auto;padding:28px 20px 40px;color:#d3dfd0;font:400 15px/1.55 Rubik,system-ui,sans-serif">
<h1 style="font:400 24px/1.15 'Saira Stencil One',sans-serif;color:#f3ead2;margin:0 0 8px">Goalquista: il quiz di calcio per conquistare l’Europa</h1>
<p style="margin:0 0 10px">Goalquista è un gioco gratuito di quiz e strategia sul calcio europeo, in italiano e in inglese. Scegli una base sulla mappa dell’Europa, attacca i territori vicini rispondendo a domande di calcio a tre livelli di difficoltà e completa la tua missione segreta prima del rivale. Puoi giocare contro il computer, fare la sfida del giorno o sfidare un amico online con un codice. Non serve un account.</p>
<p style="margin:0 0 10px" lang="en">Goalquista is a free football quiz and strategy game: conquer Europe one football question at a time, in Italian or English.</p>
<p style="margin:0"><a href="come-si-gioca.html" style="color:#e3b341;font-weight:600">Come si gioca e domande frequenti</a> · <a href="come-si-gioca.html#en" style="color:#e3b341">How to play</a> · <a href="privacy.html" style="color:#e3b341">Privacy</a></p>
</section>''')

# 3. Offline cache (service worker) and a link to privacy and credits.
rep('</body>\n</html>', f'''<script>
if ('serviceWorker' in navigator) window.addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {{}}));
</script>
<!-- GoatCounter: anonymous counts of game events (games started, finished, left), no cookies (see privacy.html) -->
<script data-goatcounter="https://goalquista.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
<!-- Cloudflare Web Analytics: visit counts without cookies (see privacy.html) -->
<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "f704fbe82f1346299469dd652ee0eb7c"}}'></script>
</body>
</html>''')

os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(s)

# 1b. "Come si gioca": a page readable without JavaScript for people, search engines and AI assistants
# (Leonardo, 21 December 2026). The rules are taken word for word from the game's own "How to play" texts,
# so the page cannot drift from the game; the questions and answers below say only what the game does.
import html as _h
_i = s.index('const T_UI = ') + len('const T_UI = ')
T_UI, _ = json.JSONDecoder().raw_decode(s[_i:])
FAQ = {
    'it': [
        ('Goalquista è gratis?', 'Sì. Si gioca nel browser, senza account, senza pubblicità e senza cookie.'),
        ('In che lingue si gioca?', 'In italiano e in inglese: la lingua si cambia dal menu del gioco.'),
        ('Che domande ci sono?', 'Più di 2.500 domande sul calcio europeo, divise per paese e su tre livelli di difficoltà: storia, record, trofei, giocatori, trasferimenti e carte “Chi sono?” con indizi. Le domande su risultati e classifiche partono dal 2000.'),
        ('Contro chi si gioca?', 'Contro il computer, con tre livelli di rivale (Dilettante, Pro, Leggenda), oppure contro un amico online con “Sfida un amico”.'),
        ('Come funziona la sfida con un amico?', 'Crei una sfida e mandi il codice o il link a un amico: ognuno gioca dal suo telefono, connesso a internet. Un codice a cui nessuno si unisce entro un’ora scade.'),
        ('Cos’è la sfida del giorno?', 'Ogni giorno tutti giocano con le stesse basi e la stessa missione contro un rivale Pro, e possono condividere il risultato. Giocandola più giorni di fila si allunga la serie.'),
        ('Si può giocare dal computer?', 'Sì: su telefono, tablet e computer, da qualsiasi browser recente. Sul telefono si può anche aggiungere alla schermata Home.'),
        ('Chi ha creato Goalquista?', 'Leonardo Berno.'),
    ],
    'en': [
        ('Is Goalquista free?', 'Yes. You play in the browser, with no account, no ads and no cookies.'),
        ('Which languages?', 'Italian and English: switch language from the game menu.'),
        ('What questions are there?', 'More than 2,500 questions on European football, by country and on three difficulty levels: history, records, trophies, players, transfers and “Who am I?” clue cards. Questions on results and league tables start from 2000.'),
        ('Who do I play against?', 'The computer, at three rival levels (Amateur, Pro, Legend), or a friend online with “Challenge a friend”.'),
        ('How does a challenge with a friend work?', 'Create a challenge and send the code or link to a friend: each plays on their own phone, online. A code nobody joins within an hour expires.'),
        ('What is the daily challenge?', 'Every day everyone plays with the same bases and mission against a Pro rival, and can share the result. Playing on consecutive days builds a streak.'),
        ('Can I play on a computer?', 'Yes: on phones, tablets and computers, in any recent browser. On a phone you can also add it to the Home Screen.'),
        ('Who made Goalquista?', 'Leonardo Berno.'),
    ],
}
def _sec(l):
    t = T_UI[l]; e = _h.escape
    steps = ''.join(f'<li>{e(t["how" + str(k)])}</li>' for k in range(1, 6))
    faq = ''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q, a in FAQ[l])
    head2 = ('Le regole', 'Domande frequenti', 'Gioca ora') if l == 'it' else ('The rules', 'Questions and answers', 'Play now')
    return f'<h2>{head2[0]}</h2><ol>{steps}</ol><h2>{head2[1]}</h2>{faq}<p><a class="play" href="./">{head2[2]} ▶</a></p>'
FAQ_LD = {'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': 'it',
          'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ['it']]}
howto = f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Come si gioca a Goalquista – regole e domande frequenti</title>
<meta name="description" content="Regole di Goalquista, il quiz di calcio per conquistare l’Europa: base, attacchi a tre livelli, missione segreta, parate, carte leggenda, sfida del giorno e sfida online con un amico.">
<link rel="canonical" href="{SITE_URL}come-si-gioca.html">
<meta name="theme-color" content="#0f2a1f">
<link rel="icon" href="icons/icon.svg" type="image/svg+xml">
<meta property="og:type" content="article">
<meta property="og:title" content="Come si gioca a Goalquista">
<meta property="og:image" content="{SITE_URL}icons/og.jpg">
<meta property="og:url" content="{SITE_URL}come-si-gioca.html">
<script type="application/ld+json">{json.dumps(FAQ_LD, ensure_ascii=False)}</script>
<style>
@font-face{{font-family:Rubik;font-weight:400;src:url(fonts/rubik-latin-400-normal.woff2) format('woff2')}}
@font-face{{font-family:Rubik;font-weight:600;src:url(fonts/rubik-latin-600-normal.woff2) format('woff2')}}
@font-face{{font-family:'Saira Stencil One';src:url(fonts/saira-stencil-one-latin-400-normal.woff2) format('woff2')}}
body{{margin:0;background:#0f2a1f;color:#e7efe4;font:400 16px/1.6 Rubik,system-ui,sans-serif}}
main{{max-width:680px;margin:0 auto;padding:32px 20px 56px}}
h1{{font:400 32px/1.1 'Saira Stencil One',sans-serif;color:#f3ead2;margin:0 0 10px}}
h2{{font:600 20px/1.3 Rubik,sans-serif;color:#e3b341;margin:34px 0 10px}}
h3{{font:600 16px/1.35 Rubik,sans-serif;color:#f3ead2;margin:20px 0 4px}}
p,li{{color:#d3dfd0}} li{{margin:0 0 10px}} p{{margin:0 0 10px}}
a{{color:#e3b341}} .play{{display:inline-block;margin-top:8px;font-weight:600}}
hr{{border:0;border-top:1px solid rgba(243,234,210,.18);margin:44px 0}}
</style>
</head>
<body>
<main>
<p><a href="./">← Goalquista</a> · <a href="#en">English</a></p>
<h1>Come si gioca a Goalquista</h1>
<p>Goalquista è un gioco gratuito di quiz e strategia sul calcio europeo: conquisti l’Europa una domanda di calcio alla volta, su una vera mappa con 21 territori.</p>
{_sec('it')}
<hr>
<section id="en" lang="en">
<h1>How to play Goalquista</h1>
<p>Goalquista is a free football quiz and strategy game: conquer Europe one football question at a time, on a real map with 21 territories.</p>
{_sec('en')}
</section>
<hr>
<p><a href="privacy.html">Privacy · Credits</a></p>
</main>
</body>
</html>
'''
open(os.path.join(OUT, 'come-si-gioca.html'), 'w', encoding='utf-8').write(howto)
if EXTRA:
    data = json.load(open(EXTRA, encoding='utf-8'))  # must be valid JSON
    json.dump(data, open(os.path.join(OUT, 'questions-extra.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

json.dump({
    'name': 'Goalquista', 'short_name': 'Goalquista', 'lang': 'it',
    'description': desc_it, 'start_url': './', 'scope': './', 'display': 'standalone', 'orientation': 'portrait',
    'background_color': '#0f2a1f', 'theme_color': '#0f2a1f',
    'icons': [{'src': 'icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
              {'src': 'icons/icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
              {'src': 'icons/icon-512-maskable.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}],
}, open(os.path.join(OUT, 'manifest.webmanifest'), 'w'), indent=1)

files = ['./', 'index.html', 'support.js', 'vendor/react.production.min.js', 'vendor/react-dom.production.min.js',
         'questions-extra.json', 'audio/goal-cheer.mp3', 'audio/crowd-oooh.mp3', 'manifest.webmanifest', 'icons/icon.svg', 'icons/icon-192.png',
         'fonts/saira-stencil-one-latin-400-normal.woff2', 'fonts/rubik-latin-400-normal.woff2', 'fonts/rubik-latin-500-normal.woff2', 'fonts/rubik-latin-600-normal.woff2', 'privacy.html', 'come-si-gioca.html']
open(os.path.join(OUT, 'sw.js'), 'w').write(f'''// Offline cache for Goalquista. A new version name makes phones fetch the new files.
const CACHE = 'goalquista-{VERSION}';
const FILES = {json.dumps(files)};
self.addEventListener('install', e => {{ e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); }});
self.addEventListener('activate', e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); }});
// The game's own files: network first, so updates show at once; the cache when offline.
self.addEventListener('fetch', e => {{
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET') return;
  if (u.origin === location.origin) {{
    e.respondWith(fetch(e.request).then(r => {{ const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); return r; }}).catch(() => caches.match(e.request, {{ ignoreSearch: true }})));
  }}
}});
''')
assert f'<title>{TITLE}</title>' in s and 'support.js' in s and '<html lang="it">' in s
print('built', OUT, 'version', VERSION)
