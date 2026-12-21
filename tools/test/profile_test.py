"""Player profile: counts checked against a scripted game (Leonardo, 21 December 2026)."""
import functools, http.server, os, sys, threading, json
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8767), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
HELP = "window.__C = () => { const el = document.querySelector('.rk-felt'); if (!el) return null; const k = Object.keys(el).find(k => k.startsWith('__reactFiber')); let f = el[k]; while (f && !(f.stateNode && f.stateNode.logic && f.stateNode.logic.mpVals)) f = f.return; return f && f.stateNode.logic; };"
fails = []
def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra and not cond else ''))
    if not cond: fails.append(name)
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 400, 'height': 860}, service_workers='block')
    for h in ['**/static.cloudflareinsights.com/**', '**/gc.zgo.at/**']: ctx.route(h, lambda r: r.fulfill(body='', content_type='text/javascript'))
    ctx.add_init_script("localStorage.setItem('fr-tutorial-done','1'); localStorage.setItem('fr-tips-done','1'); localStorage.setItem('fr-lang','it');" + HELP)
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto('http://127.0.0.1:8767/'); A.wait_for_timeout(1500)
    ev = lambda js: A.evaluate(js); w = lambda ms=400: A.wait_for_timeout(ms)
    prof = lambda: ev("__C().prof()")
    check('a new profile starts empty, from today', prof()['games'] == 0 and prof()['since'] == ev("__C().today()"))
    A.get_by_text('Profilo', exact=False).first.click(); w()
    check('empty profile says what will appear', A.get_by_text('Gioca una partita').count() == 1)
    A.screenshot(path='/tmp/prof-empty.png')
    ev("__C().setState({ screen: 'home' })"); w()
    # Game 1: base in Spain right (1), then two attacks: one right, one wrong.
    ev("__C().startRisk(null)"); w(1500)
    ev("__C().rPickMission(0)"); w(100); ev("__C().rMissionOk()"); w(300)
    ev("__C().rStartAt('ESP', 2)"); w(300); ev("__C().rPick(__C().state.rk.q.a)"); w(200); ev("__C().rContinue()"); w(600)
    def attack(right):
        t = ev("(() => { const c = __C(), G = c.state.rk.G; for (const id of Object.keys(G.own)) { if (G.own[id] !== null) continue; c.rAttack(id, 1); if (c.state.rk.phase === 'ask') return id; } return null; })()")
        w(200); ev(f"__C().rPick({'__C().state.rk.q.a' if right else '(__C().state.rk.q.a + 1) % 4'})"); w(200)
        return t
    a1 = attack(True)
    ev("(() => { const c = __C(), rk = c.state.rk; c.setState({ rk: { ...rk, phase: 'map', picked: null, q: null, target: null, out: null } }); })()"); w(200)
    a2 = attack(False)
    G = ev("__C().state.rk.G")
    ev("(() => { const c = __C(), rk = c.state.rk; const own = { ...rk.G.own }; own.ITA = 'me'; c.rOver({ ...rk.G, own, round: 4, myPts: 3210 }, { mpWin: 'me' }); })()"); w(500)
    pr = prof()
    check('3 answers counted, 2 right', pr['answers'] == 3 and pr['right'] == 2, pr)
    check('Spain: 1 of 1', pr['terr'].get('ESP') == {'n': 1, 'ok': 1}, pr['terr'])
    check('first attack territory: 1 of 1, second: 0 of 1', pr['terr'].get(a1) == {'n': 1, 'ok': 1} and pr['terr'].get(a2) == {'n': 1, 'ok': 0}, (a1, a2, pr['terr']))
    check('one campaign game, won', pr['games'] == 1 and pr['wins'] == 1 and pr['modes'] == {'campaign': 1}, pr)
    check('records: 3,210 points, win in round 4, best answer run 2', pr['bestPts'] == 3210 and pr['fastestWin'] == 4 and pr['bestAnsRun'] == 2 and pr['winRun'] == 1, pr)
    mine = ev("(() => { const G = __C().state.rk.G; return Object.values(G.own).filter(v => v === 'me').length; })()")
    check('most territories = territories held at full time', pr['mostTerr'] == mine, (pr['mostTerr'], mine))
    # Game 2: lost, the win run resets; ending twice counts once.
    ev("__C().setState({ screen: 'home', rk: null })"); ev("__C().startRisk(null)"); w(1500)
    ev("(() => { const c = __C(), rk = c.state.rk; c.rOver({ ...rk.G, round: 9, myPts: 100 }, { mpWin: 'cpu' }); })()"); w(300)
    ev("(() => { const c = __C(), rk = c.state.rk; c.rOver(rk.G, { mpWin: 'cpu' }); })()"); w(300)
    pr = prof()
    check('second game counted once, as lost', pr['games'] == 2 and pr['losses'] == 1, pr)
    check('win run back to 0, best stays 1; best points stay 3,210', pr['winRun'] == 0 and pr['bestWinRun'] == 1 and pr['bestPts'] == 3210, pr)
    # Survives a reload.
    A.reload(); w(1500)
    check('profile kept after reload', ev("__C().prof().games") == 2)
    A.get_by_text('Profilo', exact=False).first.click(); w()
    body = A.inner_text('body')
    for k in ['Partite giocate', 'Spagna', '67%', '3210', 'al round 4']: check('screen shows ' + k, k in body, body[:1500])
    A.screenshot(path='/tmp/prof-full.png', full_page=True)
    A.set_viewport_size({'width': 1280, 'height': 800}); w(); A.screenshot(path='/tmp/prof-desktop.png')
    check('no page errors', not errs, errs[:3])
    br.close()
srv.shutdown()
print('FAILS:', fails)
