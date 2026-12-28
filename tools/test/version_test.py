"""Version of the online challenge (Leonardo, 28/12/2026): rooms and moves carry MP_V; a room from an older or newer
version is refused with a clear message; a move refused by the server shows a reload banner."""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FAKE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fakefb.js')).read()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8769), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:8769/'
HELP = "window.__C = () => { const el = document.querySelector('.rk-felt'); if (!el) return null; const k = Object.keys(el).find(k => k.startsWith('__reactFiber')); let f = el[k]; while (f && !(f.stateNode && f.stateNode.logic && f.stateNode.logic.mpVals)) f = f.return; return f && f.stateNode.logic; };"
fails = []
def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra and not cond else ''))
    if not cond: fails.append(name)
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 400, 'height': 860}, service_workers='block')
    ctx.route('**/vendor/firebase-app-compat.js', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    for h in ['**/vendor/firebase-auth-compat.js', '**/vendor/firebase-database-compat.js', '**/static.cloudflareinsights.com/**', '**/gc.zgo.at/**']: ctx.route(h, lambda r: r.fulfill(body='', content_type='text/javascript'))
    ctx.add_init_script("localStorage.setItem('fr-tutorial-done','1'); localStorage.setItem('fr-tips-done','1'); localStorage.setItem('fr-lang','it');" + HELP)
    errs = []
    A = ctx.new_page(); A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto(URL); A.evaluate("localStorage.removeItem('FAKEFB')"); A.wait_for_timeout(800)
    ev = lambda pg, js: pg.evaluate(js)
    A.get_by_text('Gioca con un amico').first.click(); A.wait_for_timeout(300)
    A.get_by_text('Sfida un amico').first.click(); A.wait_for_timeout(300)
    A.locator('input').first.fill('Leo'); A.get_by_role('button', name='Crea la sfida').click(); A.wait_for_timeout(900)
    code = ev(A, "__C().state.mpM.code")
    db = ev(A, "JSON.parse(localStorage.getItem('FAKEFB'))")
    check('new room carries the version', db['rooms'][code].get('v') == 2, db['rooms'][code])
    # Rooms written by another version (set by the test straight into the fake database).
    B = ctx.new_page(); B.on('pageerror', lambda e: errs.append(str(e)))
    B.goto(URL); B.wait_for_timeout(800)
    for c, v, msg in (('OLDR', None, 'versione precedente'), ('NEWR', 3, 'versione nuova')):
        room = {'created': 1e15, 'host': {'uid': 'someone', 'name': 'Old'}}
        if v: room['v'] = v
        ev(A, f"firebase.database().ref('rooms/{c}').set({json.dumps(room)})"); A.wait_for_timeout(400)
        ev(B, "__C().mpOpen()"); B.wait_for_timeout(200)
        B.locator('input').first.fill('Marco'); B.locator('input').nth(1).fill(c); B.get_by_role('button', name='Entra').click(); B.wait_for_timeout(900)
        check(f'room of version {v or 1} refused with a clear message', msg in B.inner_text('body'), B.inner_text('body')[:300])
    # Real join, then the server refuses a move.
    ev(B, "__C().mpOpen()"); B.wait_for_timeout(200)
    B.locator('input').first.fill('Marco'); B.locator('input').nth(1).fill(code); B.get_by_role('button', name='Entra').click(); B.wait_for_timeout(1800)
    for pg in (A, B): ev(pg, "__C().rPickMission(0)"); pg.wait_for_timeout(100); ev(pg, "__C().rMissionOk()")
    A.wait_for_timeout(300)
    ev(A, "__C().rStartAt('ESP', 2)"); A.wait_for_timeout(300)
    live = ev(A, f"JSON.parse(localStorage.getItem('FAKEFB')).rooms['{code}'].live")
    check('the live question carries the turn number', live and live.get('s') == 0 and live.get('by') == 'a', live)
    a = ev(A, "__C().state.rk.q.a"); ev(A, f"__C().rPick({a})"); A.wait_for_timeout(200)
    ev(A, "(() => { const c = __C(), r0 = c.mpRef.bind(c); c.mpRef = p => p === 'state' ? { set: () => Promise.reject({ code: 'PERMISSION_DENIED' }) } : r0(p); })()")
    ev(A, "__C().rContinue()"); A.wait_for_timeout(600)
    check('a refused move shows the reload banner', A.locator('.rk-mpblocked').count() == 1 and 'Ricarica la pagina' in A.inner_text('body'))
    A.screenshot(path='/tmp/blocked.png')
    check('no page errors', not errs, errs[:3])
    br.close()
print('ALL PASS' if not fails else f'{len(fails)} FAIL: {fails}')
sys.exit(1 if fails else 0)
