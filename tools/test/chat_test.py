"""Chat in the online challenge (Leonardo, 26/12/2026): free text, only the two players, links and swear words hidden, 2-second gap, popup and unread badge, mute."""
import functools, http.server, json, os, sys, threading, time
from playwright.sync_api import sync_playwright

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the built site in this repo
SHOTS = '/tmp/chatshots'
FAKE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fakefb.js')).read()
os.makedirs(SHOTS, exist_ok=True)

srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8766), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:8766/'

HELP = """window.__C = () => { const el = document.querySelector('.rk-felt'); if (!el) return null; const k = Object.keys(el).find(k => k.startsWith('__reactFiber')); let f = el[k]; while (f && !(f.stateNode && f.stateNode.logic && f.stateNode.logic.mpVals)) f = f.return; return f && f.stateNode.logic; };
window.__atk = (lvl, free) => { const c = __C(); for (const id of Object.keys(c.state.rk.G.own)) { if (free && c.state.rk.G.own[id] !== null) continue; c.rAttack(id, lvl); if (c.__host) {} } return null; };"""
fails = []
def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra and not cond else ''))
    if not cond: fails.append(name)

with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 400, 'height': 860}, service_workers='block')
    ctx.route('**/vendor/firebase-app-compat.js', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.route('**/static.cloudflareinsights.com/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
    # GoatCounter replaced by a stub that records the game events (Leonardo, 21 December 2026).
    ctx.route('**/gc.zgo.at/count.js', lambda r: r.fulfill(body="window.goatcounter = { count: x => { (window.__gc = window.__gc || []).push(x.path); } };", content_type='text/javascript'))
    ctx.route('**/vendor/firebase-auth-compat.js', lambda r: r.fulfill(body='', content_type='text/javascript'))
    ctx.route('**/vendor/firebase-database-compat.js', lambda r: r.fulfill(body='', content_type='text/javascript'))
    ctx.add_init_script("localStorage.setItem('fr-tutorial-done','1'); localStorage.setItem('fr-tips-done','1'); localStorage.setItem('fr-lang','it');" + HELP)
    errs = []; rerrs = []
    ctx.on('console', lambda m: rerrs.append(m.text) if m.type == 'error' and 'Expected' not in m.text and '404' not in m.text else None)
    A = ctx.new_page(); A.on('pageerror', lambda e: errs.append('A ' + str(e)))
    A.goto(URL); A.evaluate("localStorage.removeItem('FAKEFB')")
    A.wait_for_timeout(800)
    ev = lambda pg, js: pg.evaluate(js)
    st = lambda pg: pg.evaluate("(() => { const c = __C(), rk = c.state.rk; return { screen: c.state.screen, phase: rk && rk.phase, turn: rk && rk.mp && rk.mp.turn, seq: rk && rk.mp && rk.mp.seq, round: rk && rk.G.round, note: rk && rk.note, own: rk && Object.entries(rk.G.own).filter(([k,v]) => v).map(([k,v]) => k + ':' + v).join(' '), myPts: rk && rk.G.myPts, cpuPts: rk && rk.G.cpuPts, missions: rk && rk.G.missions }; })()")

    A.get_by_text('Gioca con un amico').first.click(); A.wait_for_timeout(300)
    A.get_by_text('Sfida un amico').first.click(); A.wait_for_timeout(300)
    A.locator('input').first.fill('Leo'); A.get_by_role('button', name='Crea la sfida').click(); A.wait_for_timeout(900)
    code = ev(A, "__C().state.mpM.code")
    B = ctx.new_page(); B.on('pageerror', lambda e: errs.append('B ' + str(e)))
    B.goto(URL + '?sfida=' + code); B.wait_for_timeout(800)
    B.locator('input').first.fill('Marco'); B.get_by_role('button', name='Entra').click(); B.wait_for_timeout(1500)
    check('both phones in the game', st(A)['screen'] == 'risk' and st(B)['screen'] == 'risk')
    check('chat button shown online', A.locator('.rk-chatbtn').count() == 1 and B.locator('.rk-chatbtn').count() == 1)
    A.locator('.rk-chatbtn').click(); A.wait_for_timeout(300)
    check('panel opens with an empty note', A.get_by_text('Ancora nessun messaggio').count() == 1)
    A.locator('.rk-chatin').fill('Ciao Marco, preparati! www.spam.com cazzo')
    A.locator('.rk-chatin').press('Enter'); A.wait_for_timeout(500)
    db = ev(A, "JSON.parse(localStorage.getItem('FAKEFB') || '{}')")
    msgs = list(((db.get('chats') or {}).get(code) or {}).values())
    check('message stored under chats/<code>, not in the room', len(msgs) == 1 and 'chat' not in (db.get('rooms') or {}).get(code, {}), db.get('chats'))
    check('link and swear word masked before sending', msgs and '[link]' in msgs[0]['t'] and 'cazzo' not in msgs[0]['t'] and 'c****' in msgs[0]['t'], msgs)
    check('stored message has by/t/at only', msgs and set(msgs[0]) == {'by', 't', 'at'} and msgs[0]['by'] == 'a')
    check('input cleared', A.locator('.rk-chatin').input_value() == '')
    B.wait_for_timeout(300)
    check('guest gets a popup and an unread badge', B.locator('.rk-chatpop').count() == 1 and ev(B, "__C().chatVals().unread") == 1, ev(B, "__C().chatVals().unread"))
    B.screenshot(path='/tmp/chatshots/pop.png')
    A.locator('.rk-chatin').fill('secondo subito'); A.locator('.rk-chatin').press('Enter'); A.wait_for_timeout(300)
    check('second message within 2 s is held back with a note', A.get_by_text('Aspetta un attimo').count() == 1 and A.locator('.rk-chatin').input_value() == 'secondo subito')
    A.wait_for_timeout(2000); A.locator('.rk-chatsend').click(); A.wait_for_timeout(500)
    B.wait_for_timeout(300)
    check('after the gap it goes', ev(B, "__C().chatVals().unread") == 2)
    B.locator('.rk-chatpop').click(); B.wait_for_timeout(300)
    check('tapping the popup opens the chat and clears the badge', B.locator('.rk-chatlist').count() == 1 and ev(B, "__C().chatVals().unread") == 0)
    check('guest sees both messages from Leo', B.locator('.rk-chatlist').inner_text().count('Leo') == 2, B.locator('.rk-chatlist').inner_text())
    B.locator('.rk-chatin').fill('Vedremo 😏'); B.locator('.rk-chatsend').click(); B.wait_for_timeout(500)
    A.wait_for_timeout(300)
    check('host, panel open, sees the reply without a popup', 'Vedremo' in A.locator('.rk-chatlist').inner_text() and A.locator('.rk-chatpop').count() == 0)
    A.screenshot(path='/tmp/chatshots/panel.png')
    A.get_by_text('Silenzia Marco').click(); A.wait_for_timeout(200)
    check('mute hides their messages', 'Vedremo' not in A.locator('.rk-chatlist').inner_text())
    A.get_by_role('button', name='Chiudi la chat').click(); A.wait_for_timeout(200)
    B.wait_for_timeout(2100); B.locator('.rk-chatin').fill('ci sei?'); B.locator('.rk-chatsend').click(); B.wait_for_timeout(600)
    check('muted: no popup, no badge', A.locator('.rk-chatpop').count() == 0 and ev(A, "__C().chatVals().unread") == 0)
    check('the game still plays (mission cards)', st(A)['phase'] == 'mission')
    check('no page errors', not errs, errs[:3])
    br.close()
print('ALL PASS' if not fails else f'{len(fails)} FAIL: {fails}')
sys.exit(1 if fails else 0)
