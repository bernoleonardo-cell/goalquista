"""True or false: 10 per territory, no cards or helps, never right after a legend card (Leonardo, 25/12/2026): 25 per territory loaded and served, placement questions rarer.
Old docstring: New question formats (Leonardo, 24 December 2026): 160 questions loaded, "put in order" played by taps, helps that need four options kept off it, formats picked about 1 time in 4."""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8779), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
HELP = "window.__C = () => { const el = document.querySelector('.rk-felt'); if (!el) return null; const k = Object.keys(el).find(k => k.startsWith('__reactFiber')); let f = el[k]; while (f && !(f.stateNode && f.stateNode.logic && f.stateNode.logic.mpVals)) f = f.return; return f && f.stateNode.logic; };"
fails = []
def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra and not cond else ''))
    if not cond: fails.append(name)
import json
X = json.load(open('../questions-extra.json'))['TF_Q']
check('10 true-or-false questions in each of 21 territories', len(X) == 21 and all(len(v) == 10 for v in X.values()))
allq = [q for v in X.values() for q in v]
check('two options, Vero / Falso, half true', all(q['it']['o'] == ['Vero', 'Falso'] and len(q['o']) == 2 for q in allq) and sum(q['a'] == 0 for q in allq) == 105)
check('mostly easy (level 1)', sum(q['lvl'] == 1 for q in allq) >= 140)
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 400, 'height': 860}, service_workers='block')
    for h in ['**/static.cloudflareinsights.com/**', '**/gc.zgo.at/**']: ctx.route(h, lambda r: r.fulfill(body='', content_type='text/javascript'))
    ctx.add_init_script("localStorage.setItem('fr-tutorial-done','1'); localStorage.setItem('fr-tips-done','1'); localStorage.setItem('fr-lang','it');" + HELP)
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto('http://127.0.0.1:8779/'); A.wait_for_timeout(1500)
    ev = lambda js: A.evaluate(js); w = lambda ms=400: A.wait_for_timeout(ms)
    ev("__C().startRisk(null)"); w(1500); ev("__C().rPickMission(0)"); w(100); ev("__C().rMissionOk()"); w(200)
    ev("__C().rStartAt('ESP', 2)"); w(300); ev("__C().rPick(__C().state.rk.q.a)"); w(200); ev("__C().rContinue()"); w(500)
    serve = lambda extra, terr='WAL', lvl=1, n=400: ev(f"""(() => {{ const c = __C(), rk0 = c.state.rk, out = [];
      const own = {{}}; Object.keys(rk0.G.own).forEach(t => {{ own[t] = t === '{terr}' ? null : 'me'; }});
      for (let k = 0; k < {n}; k++) {{ c.setState({{ rk: {{ ...rk0, phase: 'map', G: {{ ...rk0.G, own, used: {{}}, lastKind: '', myPts: 99999, helps: {{}}, {extra} }} }} }});
        c.rAttack('{terr}', {lvl}); out.push(!!c.state.rk.q.tf); }}
      c.setState({{ rk: rk0 }}); return out; }})()""")
    base = serve('justCard: false, spoon: false, hand: false')
    share = sum(base) / len(base); print('TF share at level 1 in WAL', round(share, 3))
    check('true or false comes up often at level 1, but not too often', 0.15 < share < 0.4, share)
    check('never right after a legend card', not any(serve('justCard: true, spoon: false, hand: false')))
    check('never while Il Cucchiaio waits', not any(serve('justCard: false, spoon: true, hand: false')))
    check('never while the Hand of God waits', not any(serve('justCard: false, spoon: false, hand: true')))
    # Serve one and check helps, time, card kept.
    got = ev("""(() => { const c = __C(), rk0 = c.state.rk;
      const own = {}; Object.keys(rk0.G.own).forEach(t => { own[t] = t === 'WAL' ? null : 'me'; });
      for (let k = 0; k < 3000; k++) { c.setState({ rk: { ...rk0, phase: 'map', G: { ...rk0.G, own, used: {}, myPts: 99999, helps: {} } } }); c.rAttack('WAL', 1); if (c.state.rk.q.tf) return c.state.rk.q.id; }
      return null; })()""")
    check('a true or false is served', bool(got), got)
    w(400)
    st = ev("(() => { const rk = __C().state.rk; return { time: rk.time, n: rk.q.o.length } })()")
    check('10 seconds to answer, two options', st == {'time': 10, 'n': 2}, st)
    subs = A.eval_on_selector_all('.rk-help', 'els => els.map(e => e.textContent)')
    check('both helps say they are not for true or false', len(subs) == 2 and all('non per il vero o falso' in x for x in subs), subs)
    ev("__C().buyHelp('time')"); ev("__C().buyHelp('half')"); w(200)
    st2 = ev("(() => { const rk = __C().state.rk; return { time: rk.time <= 10, used: !!rk.helpUsed, hide: (rk.hide || []).length } })()")
    check('helps do nothing on true or false', st2 == {'time': True, 'used': False, 'hide': 0}, st2)
    A.screenshot(path='/tmp/tf-q.png')
    wrong = ev("1 - __C().state.rk.q.a"); ev(f"__C().rPick({wrong})"); w(500)
    check('no VAR after a wrong true or false', ev("__C().canVar()") is False)
    A.screenshot(path='/tmp/tf-done.png')
    check('no page errors', not errs, errs[:3])
    br.close()
srv.shutdown()
print('FAILS:', fails)
