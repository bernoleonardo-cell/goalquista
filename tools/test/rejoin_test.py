"""Back into an online challenge after a reload (Leonardo, 28/12/2026): same question, clock gone on meanwhile, same answer if already given; kick-off, attack and save; 120 seconds before losing by forfeit; the frozen question is hidden while the other player is away."""
import functools, http.server, json, os, sys, threading, time
from playwright.sync_api import sync_playwright

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the built site in this repo
SHOTS = '/tmp/rejoinshots'
FAKE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fakefb.js')).read()
os.makedirs(SHOTS, exist_ok=True)

srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8767), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:8767/'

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
    def rejoin(pg):
        pg.reload(); pg.wait_for_timeout(900)
        ev(pg, "__C().mpOpen()"); pg.wait_for_timeout(200)
        pg.locator('input').nth(1).fill(code); pg.get_by_role('button', name='Entra').click(); pg.wait_for_timeout(1800)
    Q = "(() => { const r = __C().state.rk; return { phase: r.phase, key: r.q ? (r.q.id || r.q.text) : '', a: r.q ? r.q.a : null, time: r.time, picked: r.picked, ok: r.ok, kick: !!r.kick, defend: r.defend ? r.defend.id : '', target: r.target, out: r.out && r.out.kind, turn: r.mp.turn, side: r.mp.side }; })()"
    for pg in (A, B): ev(pg, "__C().rPickMission(0)"); pg.wait_for_timeout(100); ev(pg, "__C().rMissionOk()")
    A.wait_for_timeout(400)

    # 1. Kick-off question, page closed while the clock runs.
    ev(A, "__C().rStartAt('ESP', 2)"); A.wait_for_timeout(100)
    ev(A, "(() => { const c = __C(); c.setState({ rk: { ...c.state.rk, time: 25 } }); })()"); A.wait_for_timeout(1200)   # (test: a long clock, whatever the question)
    q0 = ev(A, Q); Tq0 = time.time(); m0 = ev(A, "__C().state.rk.G.missions.me"); A.wait_for_timeout(3000)
    rejoin(A)
    check('kick-off: the mission card comes back first, already turned, same mission', ev(A, Q)['phase'] == 'mission' and ev(A, "__C().state.rk.mOpen") and ev(A, "__C().state.rk.G.missions.me") == m0, ev(A, "__C().state.rk.G.missions"))
    ev(A, "__C().rPickMission(0)"); A.wait_for_timeout(100); ev(A, "__C().rMissionOk()"); A.wait_for_timeout(300)
    q1 = ev(A, Q); Tq1 = time.time()
    check('kick-off: same question after the reload', q1['phase'] == 'ask' and q1['kick'] and q1['key'] == q0['key'] and q1['target'] == 'ESP', (q0, q1))
    el = Tq1 - Tq0; check('kick-off: the clock went on meanwhile', abs(q1['time'] - (q0['time'] - el)) <= 1.6, (q0['time'], q1['time'], round(el, 1)))
    # 2. Answered, page closed before Continue: the answer stands.
    ev(A, f"__C().rPick({q1['a']})"); A.wait_for_timeout(1300)
    rejoin(A); ev(A, "__C().rPickMission(0)"); A.wait_for_timeout(100); ev(A, "__C().rMissionOk()"); A.wait_for_timeout(500); q2 = ev(A, Q)
    check('kick-off answered: same answer, still right, after the reload', q2['key'] == q1['key'] and q2['picked'] == q1['a'] and q2['ok'] and q2['out'] == 'kick', q2)
    ev(A, "__C().rContinue()"); A.wait_for_timeout(1200)
    check('host base sent, guest picks', ev(B, Q)['phase'] == 'setup', ev(B, Q))
    ev(B, "__C().rStartAt('POL', 3)"); B.wait_for_timeout(300); qb = ev(B, Q)
    ev(B, f"__C().rPick({qb['a']})"); B.wait_for_timeout(300); ev(B, "__C().rContinue()"); B.wait_for_timeout(1500)
    check('host turn on the map', ev(A, Q)['phase'] == 'map', ev(A, Q))

    # 3. Attack question: same question, clock gone on; wrong answer kept after a reload.
    ev(A, "__atk(1, true)"); A.wait_for_timeout(1300)
    free = ev(A, Q)['target']
    a0 = ev(A, Q); Ta0 = time.time(); A.wait_for_timeout(3000)
    rejoin(A); a1 = ev(A, Q); Ta1 = time.time()
    check('attack: same question after the reload', a1['phase'] == 'ask' and a1['key'] == a0['key'] and a1['target'] == free and not a1['kick'], (a0, a1))
    el = Ta1 - Ta0; check('attack: the clock went on meanwhile', abs(a1['time'] - (a0['time'] - el)) <= 1.6, (a0['time'], a1['time'], round(el, 1)))
    wrong = (a1['a'] + 1) % 4
    ev(A, f"__C().rPick({wrong})"); A.wait_for_timeout(1300)
    rejoin(A); a2 = ev(A, Q)
    check('attack answered wrong: no second try after the reload', a2['key'] == a1['key'] and a2['picked'] == wrong and not a2['ok'], a2)
    ev(A, "__C().rContinue()"); A.wait_for_timeout(1500)
    check('host turn sent, guest plays', ev(B, Q)['phase'] in ('cpu', 'map'), ev(B, Q))
    if ev(B, Q)['phase'] == 'cpu': ev(B, "__C().rCpuGo()"); B.wait_for_timeout(300)

    # 4. Save: the guest shoots at Spain, the host closes the page during the save question.
    # (test set-up: the guest is given France, next to Spain, so it can shoot at the host's base)
    ev(B, "(() => { const c = __C(), r = c.state.rk; c.setState({ rk: { ...r, G: { ...r.G, own: { ...r.G.own, FRA: 'me' }, troops: { ...r.G.troops, FRA: 3 } } } }); })()"); B.wait_for_timeout(200)
    ev(B, "__C().rAttack('ESP', 3)"); B.wait_for_timeout(300); qs = ev(B, Q)
    ev(B, f"__C().rPick({qs['a']})"); B.wait_for_timeout(300); ev(B, "__C().rContinue()"); B.wait_for_timeout(1500)
    d0 = ev(A, Q); Td0 = time.time()
    check('host gets the save question', d0['phase'] == 'ask' and d0['defend'] == 'ESP', d0)
    A.wait_for_timeout(2500)
    ev(B, "__C().mpGoneAt = Date.now() - 4000"); B.wait_for_timeout(300)
    check('the watcher does not show a frozen question while the other player is away', ev(B, "__C().mpVals().hasQ") is not True)
    ev(B, "__C().mpGoneAt = null")
    rejoin(A); d1 = ev(A, Q); Td1 = time.time()
    check('save: same question after the reload', d1['phase'] == 'ask' and d1['defend'] == 'ESP' and d1['key'] == d0['key'], (d0, d1))
    el = Td1 - Td0; check('save: the clock went on meanwhile', abs(d1['time'] - (d0['time'] - el)) <= 1.6, (d0['time'], d1['time'], round(el, 1)))
    ev(A, f"__C().rPick({d1['a']})"); A.wait_for_timeout(300); ev(A, "__C().rContinue()"); A.wait_for_timeout(1500)
    check('after the save the host plays on', ev(A, Q)['phase'] == 'map', ev(A, Q))

    # 5. 120 seconds before the forfeit.
    ev(A, "__C().mpGoneAt = Date.now()"); A.wait_for_timeout(400)
    check('countdown starts at 120 seconds', '120' in ev(A, "__C().mpVals().goneText") or '119' in ev(A, "__C().mpVals().goneText"), ev(A, "__C().mpVals().goneText"))
    ev(A, "__C().mpGoneAt = Date.now() - 118000"); A.wait_for_timeout(1300)
    check('no forfeit before 120 seconds', ev(A, Q)['phase'] != 'over')
    ev(A, "__C().mpGoneAt = Date.now() - 121000"); A.wait_for_timeout(1300)
    check('forfeit after 120 seconds', ev(A, Q)['phase'] == 'over' and ev(A, "__C().state.rk.mpWin") == 'me', ev(A, Q))
    check('no page errors', not errs, errs[:3])
    br.close()
print('ALL PASS' if not fails else f'{len(fails)} FAIL: {fails}')
sys.exit(1 if fails else 0)
