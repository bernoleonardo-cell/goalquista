"""Fixes from the test tour (Leonardo, 21 December 2026): no legend card on the winning answer, mission progress capped at the target, shared-phone ending names the winner."""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8768), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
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
    A.goto('http://127.0.0.1:8768/'); A.wait_for_timeout(1500)
    ev = lambda js: A.evaluate(js); w = lambda ms=400: A.wait_for_timeout(ms)
    # A campaign with the "count" mission set so that one more territory wins it, and two right answers in a row already.
    ev("__C().startRisk(null)"); w(1500)
    ev("__C().rPickMission(0)"); w(100); ev("__C().rMissionOk()"); w(200)
    ev("__C().rStartAt('ESP', 2)"); w(300); ev("__C().rPick(__C().state.rk.q.a)"); w(200); ev("__C().rContinue()"); w(500)
    setup = ev("""(() => { const c = __C(), rk = c.state.rk, G = rk.G;
      const own = { ...G.own }, troops = { ...G.troops };
      // the player holds every territory but Turkey, which the rival holds with 1 tank: taking it wins the game
      Object.keys(own).forEach(k => { own[k] = 'me'; troops[k] = 9; }); own.TUR = 'cpu'; troops.TUR = 1;
      c.setState({ rk: { ...rk, G: { ...G, own, troops, streak: 2 } } });
      return 'TUR'; })()""")
    w(300); import re
    over0 = [m for m in re.findall(r'(\d+) di (\d+)', A.inner_text('body')) if int(m[0]) > int(m[1])]
    check('mission line during the game never above its target', not over0, over0)
    ev(f"__C().rAttack('{setup}', 1)"); w(300); ev("__C().rPick(__C().state.rk.q.a)"); w(300)
    rk = ev("(() => { const rk = __C().state.rk; return { deal: !!rk.G.deal, card: rk.out && rk.out.card, over: rk.phase }; })()")
    check('the winning answer, a hat-trick, deals no legend card', not rk['deal'] and not rk['card'], rk)
    ev("__C().rContinue()"); w(800)
    check('it goes straight to full time', ev("__C().state.rk.phase") == 'over')
    body = A.inner_text('body')
    check('no "Tripletta" prompt on the end screen', 'Scegli una leggenda' not in body)
    import re
    over = [m for m in re.findall(r'(\d+) di (\d+)', body) if int(m[0]) > int(m[1])]
    check('mission progress never above its target', not over, over)
    A.screenshot(path='/tmp/fix8-over.png')
    # A hat-trick that does not end the game still deals the cards.
    ev("__C().setState({ screen: 'home', rk: null })"); ev("__C().startRisk(null)"); w(1200)
    ev("__C().rPickMission(0)"); w(100); ev("__C().rMissionOk()"); w(200)
    ev("__C().rStartAt('ESP', 2)"); w(300); ev("__C().rPick(__C().state.rk.q.a)"); w(200); ev("__C().rContinue()"); w(500)
    ev("(() => { const c = __C(), rk = c.state.rk; c.setState({ rk: { ...rk, G: { ...rk.G, streak: 2 } } }); })()")
    ev("(() => { const c = __C(), G = c.state.rk.G; for (const id of Object.keys(G.own)) { if (G.own[id] !== null) continue; c.rAttack(id, 1); if (c.state.rk.phase === 'ask') return id; } })()"); w(300)
    ev("__C().rPick(__C().state.rk.q.a)"); w(300)
    check('a hat-trick mid-game still deals the legend cards', ev("!!__C().state.rk.G.deal"))
    # Shared phone ending.
    ev("__C().setState({ screen: 'home', rk: null })"); ev("__C().hsOpen()"); w(300)
    A.locator('input').nth(0).fill('Leo'); A.locator('input').nth(1).fill('Marco')
    A.get_by_role('button', name='Inizia la partita').click(); w(1200); ev("__C().hsGo()"); w(300)
    gold0 = ev("__C().album().size")
    ev("(() => { const c = __C(), rk = c.state.rk; const own = { ...rk.G.own, ITA: 'me', ESP: 'me', TUR: 'cpu' }; c.rOver({ ...rk.G, own, round: 6 }, { mpWin: 'me' }); })()"); w(600)
    body = A.inner_text('body')
    check('shared phone: the end names the winner', 'Vince Leo!' in body, body[:600])
    check('shared phone: the score line names both players', 'Leo 2 territori, Marco 1' in body, body[:900])
    check('shared phone: scoreboard shows both names', 'Leo 2' in body and 'Marco 1' in body and 'Tu 2' not in body, body[:300])
    check('shared phone: no gold sticker for the phone', ev("__C().album().size") == gold0 and 'Figurina d’oro vinta' not in body)
    A.screenshot(path='/tmp/fix8-hs-over.png')
    check('no page errors', not errs, errs[:3])
    br.close()
srv.shutdown()
print('FAILS:', fails)
