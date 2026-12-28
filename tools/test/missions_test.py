"""Secret missions in the online challenge (Leonardo, 28/12/2026): 3 cards from your own half, stored once and private; the pick cannot change after a reload; missions are not in the board; both are shown at the end; the phone that ends the game says who won (both missions done: the player who moved wins; a mission completed by the other player's move is spotted on receipt)."""
import functools, http.server, json, os, sys, threading, time
from playwright.sync_api import sync_playwright

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the built site in this repo
SHOTS = '/tmp/missionshots'
FAKE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fakefb.js')).read()
os.makedirs(SHOTS, exist_ok=True)

srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8768), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:8768/'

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

    HALF = [['wc', 'euros', 'under', 'heart', 'chain', 'fort', 'ko', 'adriatic', 'atlantic', 'army'], ['ucl', 'isles', 'med', 'north', 'east', 'total', 'corners', 'danube', 'twelve', 'iron']]
    db = lambda: ev(A, "JSON.parse(localStorage.getItem('FAKEFB') || '{}')")
    B = ctx.new_page(); B.on('pageerror', lambda e: errs.append('B ' + str(e)))
    def new_game():
        A.goto(URL); A.wait_for_timeout(900)
        A.get_by_text('Gioca con un amico').first.click(); A.wait_for_timeout(300)
        A.get_by_text('Sfida un amico').first.click(); A.wait_for_timeout(300)
        A.locator('input').first.fill('Leo'); A.get_by_role('button', name='Crea la sfida').click(); A.wait_for_timeout(900)
        code = ev(A, "__C().state.mpM.code")
        B.goto(URL + '?sfida=' + code); B.wait_for_timeout(900)
        B.locator('input').first.fill('Marco'); B.get_by_role('button', name='Entra').click(); B.wait_for_timeout(1800)
        return code
    def rejoin(pg, code):
        pg.reload(); pg.wait_for_timeout(900)
        ev(pg, "__C().mpOpen()"); pg.wait_for_timeout(200)
        pg.locator('input').nth(1).fill(code); pg.get_by_role('button', name='Entra').click(); pg.wait_for_timeout(1800)
    R = "(() => { const r = __C().state.rk; return { phase: r.phase, offers: r.mOffer, open: !!r.mOpen, mine: r.G.missions && r.G.missions.me, theirs: r.G.missions && r.G.missions.cpu, win: r.mpWin || null }; })()"
    def pick(pg):   # a card that is not Knockout (the tests below complete missions by filling the map)
        o = ev(pg, R)['offers']; i = next(k for k, x in enumerate(o) if x != 'ko')
        ev(pg, f"__C().rPickMission({i})"); pg.wait_for_timeout(300); return o[i]
    def bases():
        ev(A, "__C().rMissionOk()"); A.wait_for_timeout(200)
        ev(A, "__C().rStartAt('ESP', 2)"); A.wait_for_timeout(200); a = ev(A, "__C().state.rk.q.a")
        ev(A, f"__C().rPick({a})"); A.wait_for_timeout(200); ev(A, "__C().rContinue()"); A.wait_for_timeout(1200)
        ev(B, "__C().rMissionOk()"); B.wait_for_timeout(200)
        ev(B, "__C().rStartAt('POL', 2)"); B.wait_for_timeout(200); b = ev(B, "__C().state.rk.q.a")
        ev(B, f"__C().rPick({b})"); B.wait_for_timeout(200); ev(B, "__C().rContinue()"); B.wait_for_timeout(1500)
    # Test set-up helpers: change this phone's board (it travels to the other phone with the next move).
    FILL = """(side, keep, tanks) => { const c = __C(), r = c.state.rk, own = { ...r.G.own }, troops = { ...r.G.troops };
        Object.keys(own).forEach(k => { if (own[k] !== keep) { own[k] = side; troops[k] = tanks; } });
        c.setState({ rk: { ...r, G: { ...r.G, own, troops } } }); }"""

    # --- Game 1: offers, privacy, no change after a reload, the end shows both missions.
    code = new_game()
    room = db()['rooms'][code]; half = room.get('half')
    check('room has a half (0 or 1) and no public offers', half in (0, 1) and 'offers' not in room, room.keys())
    oa, ob = ev(A, R)['offers'], ev(B, R)['offers']
    ha, hb = HALF[1 if half == 1 else 0], HALF[0 if half == 1 else 1]
    check('host cards come from the host half, guest cards from the other half', len(set(oa)) == 3 and set(oa) <= set(ha) and len(set(ob)) == 3 and set(ob) <= set(hb), (half, oa, ob))
    # (The fake database is one JSON object in localStorage shared by the two pages: when both write at the same moment
    # one page can briefly miss the other's write. Each player's entry is therefore read from that player's own page.
    # Real Firebase writes each path separately.)
    A.wait_for_timeout(800)
    sa_ = ev(A, f"JSON.parse(localStorage.getItem('FAKEFB') || '{{}}').missions['{code}'].a")
    sb_ = ev(B, f"JSON.parse(localStorage.getItem('FAKEFB') || '{{}}').missions['{code}'].b")
    check('cards stored apart, one entry per player', sa_.get('offers') == oa and sb_.get('offers') == ob, (sa_, sb_))
    rejoin(B, code)
    check('guest reloads before picking: same 3 cards, not drawn again', ev(B, R)['offers'] == ob and not ev(B, R)['open'], ev(B, R))
    pa, pb = pick(A), pick(B)
    sec = db()['missions'][code]
    check('pick stored once for each player', sec['a'].get('pick') == pa and sec['b'].get('pick') == pb, sec)
    rejoin(B, code); rb = ev(B, R)
    check('guest reloads after picking: same mission, card already turned', rb['mine'] == pb and rb['open'] and rb['phase'] == 'mission', rb)
    ev(B, "__C().rPickMission(0); __C().rPickMission(1); __C().rPickMission(2)"); B.wait_for_timeout(300)
    check('the pick cannot be changed', ev(B, R)['mine'] == pb and db()['missions'][code]['b']['pick'] == pb)
    bases()
    st = db()['rooms'][code]['state']
    check('the board sent between phones has no missions', 'missions' not in st['G'], st['G'].keys())
    check('each phone knows only its own mission during the game', ev(A, R)['mine'] == pa and not ev(A, R)['theirs'] and ev(B, R)['mine'] == pb and not ev(B, R)['theirs'])
    check('host turn', ev(A, R)['phase'] == 'map', ev(A, R))
    # (test set-up: the host's mission is set to Grand army on its phone, so filling the map completes it whatever was drawn)
    ev(A, "(() => { const c = __C(), r = c.state.rk; c.setState({ rk: { ...r, G: { ...r.G, missions: { ...r.G.missions, me: 'army' } } } }); })()")
    ev(A, f"({FILL})('me', 'cpu', 9)"); A.wait_for_timeout(200)
    ev(A, "__C().rSkip()"); A.wait_for_timeout(2500)
    ra, rb = ev(A, R), ev(B, R)
    check('host completes the mission: host wins on both phones', ra['phase'] == 'over' and ra['win'] == 'me' and rb['phase'] == 'over' and rb['win'] == 'cpu', (ra, rb))
    check('at the end each phone shows the other mission', ra['theirs'] == pb and rb['theirs'] == pa, (ra, rb))
    A.screenshot(path='/tmp/missionshots/end-host.png')
    check('final screen names the rival mission', 'missione' in B.inner_text('body').lower() or 'mission' in B.inner_text('body').lower())
    B.screenshot(path='/tmp/missionshots/end-guest.png')

    # --- Game 2: one move completes both missions: the player who moved wins.
    code = new_game(); pick(A); pick(B); bases()
    for pg in (A, B): ev(pg, "(() => { const c = __C(), r = c.state.rk; c.setState({ rk: { ...r, G: { ...r.G, missions: { ...r.G.missions, me: 'army' } } } }); })()")
    A.wait_for_timeout(200)
    ev(A, """(() => { const c = __C(), r = c.state.rk, own = {}, troops = {}; Object.keys(r.G.own).forEach((k, i) => { own[k] = i % 2 ? 'me' : 'cpu'; troops[k] = 5; }); c.setState({ rk: { ...r, G: { ...r.G, own, troops } } }); })()""")
    A.wait_for_timeout(200); ev(A, "__C().rSkip()"); A.wait_for_timeout(2500)
    ra, rb = ev(A, R), ev(B, R)
    check('both missions done by the host move: the host wins on both phones', ra['phase'] == 'over' and ra['win'] == 'me' and rb['phase'] == 'over' and rb['win'] == 'cpu', (ra, rb))

    # --- Game 3: the host move completes only the guest mission: the guest phone spots it and wins.
    code = new_game(); pick(A); pick(B); bases()
    ev(B, "(() => { const c = __C(), r = c.state.rk; c.setState({ rk: { ...r, G: { ...r.G, missions: { ...r.G.missions, me: 'army' } } } }); })()")
    ev(A, f"({FILL})('cpu', 'me', 9)"); A.wait_for_timeout(200)
    check('host phone does not see the guest mission done', ev(A, R)['phase'] == 'map')
    ev(A, "__C().rSkip()"); A.wait_for_timeout(3000)
    ra, rb = ev(A, R), ev(B, R)
    check('guest wins on both phones', rb['phase'] == 'over' and rb['win'] == 'me' and ra['phase'] == 'over' and ra['win'] == 'cpu', (ra, rb))
    check('no page errors', not errs, errs[:3])
    br.close()
print('ALL PASS' if not fails else f'{len(fails)} FAIL: {fails}')
sys.exit(1 if fails else 0)
