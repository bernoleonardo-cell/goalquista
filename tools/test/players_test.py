"""Player questions in the 14 smaller territories (Leonardo, 25/12/2026): 25 per territory loaded and served, placement questions rarer.
Old docstring: New question formats (Leonardo, 24 December 2026): 160 questions loaded, "put in order" played by taps, helps that need four options kept off it, formats picked about 1 time in 4."""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8775), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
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
    A.goto('http://127.0.0.1:8775/'); A.wait_for_timeout(1500)
    ev = lambda js: A.evaluate(js); w = lambda ms=400: A.wait_for_timeout(ms)
    ev("__C().startRisk(null)"); w(1500); ev("__C().rPickMission(0)"); w(100); ev("__C().rMissionOk()"); w(200)
    ev("__C().rStartAt('ESP', 2)"); w(300); ev("__C().rPick(__C().state.rk.q.a)"); w(200); ev("__C().rContinue()"); w(500)
    X = ev("fetch('questions-extra.json').then(r => r.json()).then(X => X.PLAYERS_Q)")
    n = {t: len(v) for t, v in X.items()}
    check('25 player questions in each of the 14 smaller territories', len(n) == 14 and set(n.values()) == {25}, n)
    PL = set(q['id'] for v in X.values() for q in v)
    PLACE = r"\b(how far did|best (world cup |european championship )?(finish|result)|where did .+ finish|finished (second|third|fourth)|semi-final|quarter-final|third-place|round of (16|32)|knocked .+ out|who beat|who did .+ (play|beat) in the)\b"
    for terr in ['AUT', 'CRO', 'SCA']:
        d = ev(f"""(() => {{ const c = __C(), rk0 = c.state.rk, out = [];
          const own = {{}}; Object.keys(rk0.G.own).forEach(t => {{ own[t] = t === '{terr}' ? null : 'me'; }});
          for (let k = 0; k < 900; k++) {{
            c.setState({{ rk: {{ ...rk0, phase: 'map', G: {{ ...rk0.G, own, used: {{}}, lastKind: '' }} }} }});
            c.rAttack('{terr}', 2 + k % 2); const q = c.state.rk.q; out.push([q.id || '', q.text || '', !!q.fmt]);
          }}
          c.setState({{ rk: rk0 }}); return out; }})()""")
        import re
        pl = sum(1 for i, t, f in d if i in PL) / len(d)
        place = sum(1 for i, t, f in d if not f and re.search(PLACE, t, re.I)) / len(d)
        print(terr, 'player share', round(pl, 3), 'placement share', round(place, 3))
        check(f'{terr}: player questions come up regularly (over 8%)', pl > 0.08, pl)
        check(f'{terr}: placement questions are rare (under 8%)', place < 0.08, place)
    # One served in Italian on screen and answered.
    qid = 'PL-CEU-01'
    ok = ev(f"""(() => {{ const c = __C(), rk0 = c.state.rk;
      const own = {{}}; Object.keys(rk0.G.own).forEach(t => {{ own[t] = t === 'CEU' ? null : 'me'; }});
      for (let k = 0; k < 4000; k++) {{ c.setState({{ rk: {{ ...rk0, phase: 'map', G: {{ ...rk0.G, own, used: {{}} }} }} }}); c.rAttack('CEU', {[q for v in X.values() for q in v if q['id']==qid][0]['lvl']}); if (c.state.rk.q.id === '{qid}') return true; }}
      return false; }})()""")
    check('the game serves a player question', ok is True, ok)
    w(300)
    it = [q for v in X.values() for q in v if q['id'] == qid][0]['it']['text']
    check('it is shown in Italian', it[:25] in A.inner_text('body'), it)
    A.screenshot(path='/tmp/pl-q.png')
    ev("__C().rPick(__C().state.rk.q.a)"); w(400)
    check('the right option counts', ev("__C().state.rk.ok") is True)
    A.screenshot(path='/tmp/pl-done.png')
    check('no page errors', not errs, errs[:3])
    br.close()
srv.shutdown()
print('FAILS:', fails)
