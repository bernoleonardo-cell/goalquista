"""A new question scrolls so its answers are on screen (Leonardo, 25/12/2026): 25 per territory loaded and served, placement questions rarer.
Old docstring: New question formats (Leonardo, 24 December 2026): 160 questions loaded, "put in order" played by taps, helps that need four options kept off it, formats picked about 1 time in 4."""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8785), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
HELP = "window.__C = () => { const el = document.querySelector('.rk-felt'); if (!el) return null; const k = Object.keys(el).find(k => k.startsWith('__reactFiber')); let f = el[k]; while (f && !(f.stateNode && f.stateNode.logic && f.stateNode.logic.mpVals)) f = f.return; return f && f.stateNode.logic; };"
fails = []
def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra and not cond else ''))
    if not cond: fails.append(name)

def vis(A):
    return A.evaluate("""(() => { const o = [...document.querySelectorAll('.rk-optbtn')], last = o[o.length - 1], q = document.querySelector('.rk-qcard');
      let box = null; for (let p = last.parentElement; p; p = p.parentElement) { const cs = getComputedStyle(p); if (/(auto|scroll)/.test(cs.overflowY) && p.scrollHeight > p.clientHeight) { box = p; break; } }
      const b = box ? box.getBoundingClientRect() : { top: 0, bottom: innerHeight };
      return { last: last.getBoundingClientRect().bottom <= b.bottom + 1, qtop: q.getBoundingClientRect().top >= b.top - 1 }; })()""")
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for name, vp in [('phone', {'width': 390, 'height': 700}), ('small phone', {'width': 360, 'height': 640}), ('desktop', {'width': 1400, 'height': 800})]:
        ctx = br.new_context(viewport=vp, service_workers='block')
        for h in ['**/static.cloudflareinsights.com/**', '**/gc.zgo.at/**']: ctx.route(h, lambda r: r.fulfill(body='', content_type='text/javascript'))
        ctx.add_init_script("localStorage.setItem('fr-tutorial-done','1'); localStorage.setItem('fr-tips-done','1'); localStorage.setItem('fr-lang','it');" + HELP)
        A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
        A.goto('http://127.0.0.1:8785/'); A.wait_for_timeout(1500)
        ev = lambda js: A.evaluate(js)
        ev("__C().startRisk(null)"); A.wait_for_timeout(1500); ev("__C().rPickMission(0)"); A.wait_for_timeout(100); ev("__C().rMissionOk()"); A.wait_for_timeout(300)
        ev("__C().rStartAt('ESP', 2)"); A.wait_for_timeout(1000)
        v1 = vis(A); print(name, 'first question', v1)
        check(f'{name}: first question shows its last answer and the question', v1 == {'last': True, 'qtop': True}, v1)
        ev("__C().rPick(__C().state.rk.q.a)"); A.wait_for_timeout(300); ev("__C().rContinue()"); A.wait_for_timeout(500)
        # attack a neighbour from the map
        ev("(() => { const c = __C(), rk = c.state.rk; const t = Object.keys(rk.G.own).find(x => rk.G.own[x] !== 'me' && (typeof ADJ === 'undefined' || true)); })()")
        ok = ev("(() => { const c = __C(), rk0 = c.state.rk; const own = {}; Object.keys(rk0.G.own).forEach(t => { own[t] = t === 'FRA' ? null : 'me'; }); c.setState({ rk: { ...rk0, phase: 'map', G: { ...rk0.G, own } } }); c.rAttack('FRA', 3); return c.state.rk.phase; })()")
        A.wait_for_timeout(1000)
        v2 = vis(A); print(name, 'attack question', ok, v2)
        check(f'{name}: attack question shows its last answer and the question', v2 == {'last': True, 'qtop': True}, v2)
        A.screenshot(path=f"/tmp/qscroll-{name.replace(' ', '-')}.png")
        check(f'{name}: no page errors', not errs, errs[:3])
        ctx.close()
    br.close()
srv.shutdown()
print('FAILS:', fails)
