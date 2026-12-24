"""Sticker backs (Leonardo, 24 December 2026): a found sticker opens and turns over to show the player's numbers; missing ones stay shut; active players show no caps."""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8770), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
HELP = "window.__C = () => { const el = document.querySelector('.rk-screen') || document.querySelector('.rk-felt'); if (!el) return null; const k = Object.keys(el).find(k => k.startsWith('__reactFiber')); let f = el[k]; while (f && !(f.stateNode && f.stateNode.logic && f.stateNode.logic.mpVals)) f = f.return; return f && f.stateNode.logic; };"
fails = []
def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra and not cond else ''))
    if not cond: fails.append(name)
have = ['Roberto Baggio', 'Kylian Mbappé', 'Lev Yashin', 'Gary Lineker']
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for lang, vp in [('it', {'width': 400, 'height': 860}), ('en', {'width': 1280, 'height': 860})]:
        ctx = br.new_context(viewport=vp, service_workers='block')
        for h in ['**/static.cloudflareinsights.com/**', '**/gc.zgo.at/**']: ctx.route(h, lambda r: r.fulfill(body='', content_type='text/javascript'))
        ctx.add_init_script(f"localStorage.setItem('fr-tutorial-done','1'); localStorage.setItem('fr-tips-done','1'); localStorage.setItem('fr-lang','{lang}'); localStorage.setItem('fr-album', JSON.stringify({json.dumps(have)}));" + HELP)
        A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
        A.goto('http://127.0.0.1:8770/'); A.wait_for_timeout(1500)
        w = lambda ms=400: A.wait_for_timeout(ms)
        A.get_by_role('button', name='Album').first.click(); w(600)
        tip = 'tocca per le statistiche' if lang == 'it' else 'tap for the numbers'
        btn = A.get_by_role('button', name=f'Roberto Baggio: {tip}')
        check(f'{lang}: a found sticker is a button', btn.count() == 1)
        missing = A.locator('button[disabled]').count()
        check(f'{lang}: missing stickers are disabled (133 - 4)', missing == 129, missing)
        btn.click(); w(150)
        A.screenshot(path=f'/tmp/stk-{lang}-front.png')
        w(900)
        body = A.inner_text('[role=dialog]')
        exp = ['56 presenze · 27 gol (1988–2004)', "Pallone d'Oro: 1993", 'Fiorentina · Juventus · Brescia'] if lang == 'it' else ['56 caps · 27 goals (1988–2004)', "Ballon d'Or: 1993", 'Fiorentina · Juventus · Brescia']
        check(f'{lang}: the back shows the numbers', all(e in body for e in exp), body[:400])
        deg = A.evaluate("getComputedStyle(document.querySelector('.rk-stkturn')).transform")
        check(f'{lang}: the card has turned over', deg not in ('none', 'matrix(1, 0, 0, 1, 0, 0)'), deg)
        A.screenshot(path=f'/tmp/stk-{lang}-back.png')
        A.locator('.rk-stkcard').click(); w(800)
        check(f'{lang}: a tap turns it back', A.evaluate("getComputedStyle(document.querySelector('.rk-stkturn')).transform") in ('none', 'matrix(1, 0, 0, 1, 0, 0)', 'matrix3d(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)'))
        A.get_by_role('button', name='Chiudi' if lang == 'it' else 'Close').click(); w(300)
        check(f'{lang}: close shuts the card', A.locator('[role=dialog]').count() == 0)
        A.get_by_role('button', name=f'Kylian Mbappé: {tip}').click(); w(1200)
        body = A.inner_text('[role=dialog]')
        check(f'{lang}: an active player shows no caps', ('presenze' not in body and 'ancora in attività' in body) if lang == 'it' else ('caps' not in body and 'still playing' in body), body[:300])
        A.screenshot(path=f'/tmp/stk-{lang}-active.png')
        A.get_by_role('button', name='Chiudi' if lang == 'it' else 'Close').click(); w(300)
        A.get_by_role('button', name=f'Gary Lineker: {tip}').click(); w(1200)
        body = A.inner_text('[role=dialog]')
        check(f'{lang}: no trophies says so', ('Nessuno dei trofei maggiori' if lang == 'it' else 'None of the major trophies') in body, body[:300])
        check(f'{lang}: no page errors', not errs, errs[:3])
        ctx.close()
    br.close()
srv.shutdown()
print('FAILS:', fails)
