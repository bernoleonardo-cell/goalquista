"""After an answer the Continue button is scrolled into view, on phone and desktop sizes (Leonardo, 24 December 2026)."""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8771), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
HELP = "window.__C = () => { const el = document.querySelector('.rk-felt'); if (!el) return null; const k = Object.keys(el).find(k => k.startsWith('__reactFiber')); let f = el[k]; while (f && !(f.stateNode && f.stateNode.logic && f.stateNode.logic.mpVals)) f = f.return; return f && f.stateNode.logic; };"
VIS = """(() => { const el = document.querySelector('.rk-continue'); if (!el) return 'none'; const r = el.getBoundingClientRect();
  if (r.bottom > innerHeight || r.top < 0) return 'off ' + Math.round(r.top) + '/' + innerHeight;
  for (let p = el.parentElement; p; p = p.parentElement) { const cs = getComputedStyle(p); if (/(auto|scroll)/.test(cs.overflowY) && p.scrollHeight > p.clientHeight) { const pr = p.getBoundingClientRect(); if (r.bottom > pr.bottom + 1 || r.top < pr.top - 1) return 'clipped'; } }
  return 'ok'; })()"""
fails = []
def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra and not cond else ''))
    if not cond: fails.append(name)
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for label, vp in [('phone', {'width': 390, 'height': 640}), ('small phone', {'width': 360, 'height': 560}), ('laptop', {'width': 1280, 'height': 650})]:
        ctx = br.new_context(viewport=vp, service_workers='block')
        for h in ['**/static.cloudflareinsights.com/**', '**/gc.zgo.at/**']: ctx.route(h, lambda r: r.fulfill(body='', content_type='text/javascript'))
        ctx.add_init_script("localStorage.setItem('fr-tutorial-done','1'); localStorage.setItem('fr-tips-done','1'); localStorage.setItem('fr-lang','it');" + HELP)
        A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
        A.goto('http://127.0.0.1:8771/'); A.wait_for_timeout(1500)
        ev = lambda js: A.evaluate(js); w = lambda ms=400: A.wait_for_timeout(ms)
        ev("__C().startRisk(null)"); w(1500); ev("__C().rPickMission(0)"); w(100); ev("__C().rMissionOk()"); w(300)
        ev("__C().rStartAt('ESP', 2)"); w(500)
        ev("__C().rPick(__C().state.rk.q.a)"); w(1400)
        st = ev(VIS)
        check(f'{label}: Continue in view after the first right answer', st == 'ok', st)
        A.screenshot(path=f'/tmp/cont-{label.replace(" ", "")}.png')
        ev("__C().rContinue()"); w(800)
        tgt = ev("(() => { const c = __C(), G = c.state.rk.G; return Object.keys(G.own).find(id => G.own[id] === null && c.renderVals().targetChips.some(t => t)); })()")
        ev("(() => { const c = __C(), rk = c.state.rk; const id = Object.keys(rk.G.own).find(k => rk.G.own[k] === null); c.setState({ rk: { ...rk, phase: 'map', G: { ...rk.G, own: Object.fromEntries(Object.keys(rk.G.own).map(k => [k, k === id ? null : 'me'])) } } }); c.rAttack(id, 3); })()"); w(500)
        ev("__C().rPick((__C().state.rk.q.a + 1) % 4)"); w(1400)
        st = ev(VIS)
        check(f'{label}: Continue in view after a wrong answer too', st == 'ok', st)
        check(f'{label}: no page errors', not errs, errs[:2])
        ctx.close()
    br.close()
srv.shutdown()
print('FAILS:', fails)
