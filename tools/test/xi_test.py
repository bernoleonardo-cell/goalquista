""""Complete the XI" with two gaps on a pitch (Leonardo, 25/12/2026): 25 per territory loaded and served, placement questions rarer.
Old docstring: New question formats (Leonardo, 24 December 2026): 160 questions loaded, "put in order" played by taps, helps that need four options kept off it, formats picked about 1 time in 4."""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8777), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
HELP = "window.__C = () => { const el = document.querySelector('.rk-felt'); if (!el) return null; const k = Object.keys(el).find(k => k.startsWith('__reactFiber')); let f = el[k]; while (f && !(f.stateNode && f.stateNode.logic && f.stateNode.logic.mpVals)) f = f.return; return f && f.stateNode.logic; };"
fails = []
def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra and not cond else ''))
    if not cond: fails.append(name)
import json, re
X = json.load(open('../questions-extra.json'))['FORMATS_Q']
XI = [q for v in X.values() for q in v if q['id'].startswith('XI-')]
check('40 XI questions, each with a board', len(XI) == 40 and all('xi' in q for q in XI))
LINE = {'difensore': 'DF', 'centrocampista': 'MF', 'attaccante': 'FW'}
bad = []
for q in XI:
    b = q['xi']; shown = [n for r in b['rows'].values() for n in r]
    if len(shown) != 11 or len(b['gaps']) != 2 or len(set(b['lines'])) != 2 or 'GK' in b['lines']: bad.append((q['id'], 'shape'))
    for i, o in enumerate(q['it']['o']):
        parts = re.findall(r'(.+?) \((\w+)\)(?: · |$)', o)
        if [LINE[l] for _, l in parts] != b['lines']: bad.append((q['id'], 'lines', o))
        if (i == q['a']) != ([n for n, _ in parts] == b['gaps']): bad.append((q['id'], 'answer', o))
    if len(set(q['it']['o'])) != 4: bad.append((q['id'], 'dupes'))
check('every option names one player per missing line; only the right one names both gaps', not bad, bad[:5])
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 400, 'height': 900}, service_workers='block')
    for h in ['**/static.cloudflareinsights.com/**', '**/gc.zgo.at/**']: ctx.route(h, lambda r: r.fulfill(body='', content_type='text/javascript'))
    ctx.add_init_script("localStorage.setItem('fr-tutorial-done','1'); localStorage.setItem('fr-tips-done','1'); localStorage.setItem('fr-lang','it');" + HELP)
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto('http://127.0.0.1:8777/'); A.wait_for_timeout(1500)
    ev = lambda js: A.evaluate(js); w = lambda ms=400: A.wait_for_timeout(ms)
    ev("__C().startRisk(null)"); w(1500); ev("__C().rPickMission(0)"); w(100); ev("__C().rMissionOk()"); w(200)
    ev("__C().rStartAt('ESP', 2)"); w(300); ev("__C().rPick(__C().state.rk.q.a)"); w(200); ev("__C().rContinue()"); w(500)
    q = [q for q in XI if q['id'] == 'XI-ITA-02'][0]
    ok = ev(f"""(() => {{ const c = __C(), rk0 = c.state.rk;
      const own = {{}}; Object.keys(rk0.G.own).forEach(t => {{ own[t] = t === 'ITA' ? null : 'me'; }});
      for (let k = 0; k < 6000; k++) {{ c.setState({{ rk: {{ ...rk0, phase: 'map', G: {{ ...rk0.G, own, used: {{}} }} }} }}); c.rAttack('ITA', {q['lvl']}); if (c.state.rk.q.id === '{q['id']}') return true; }}
      return false; }})()""")
    check('the game serves an XI question', ok is True)
    w(400)
    names = A.eval_on_selector_all('.rk-xi-name', 'els => els.map(e => e.textContent.trim())')
    roles = A.eval_on_selector_all('.rk-xi-gap .rk-xi-role', 'els => els.map(e => e.textContent.trim())')
    print(names, roles)
    check('pitch shows 9 names and 2 holes', len(names) == 11 and names.count('?') == 2, names)
    check('holes are labelled with the missing lines', roles == ['Centrocampista', 'Difensore'], roles)
    check('the missing players are not on the pitch before answering', not set(q['xi']['gaps']) & set(names))
    A.locator('.rk-xi').scroll_into_view_if_needed(); A.screenshot(path='/tmp/xi-q.png', full_page=False)
    ev("__C().rPick(__C().state.rk.q.a)"); w(500)
    names2 = A.eval_on_selector_all('.rk-xi-name', 'els => els.map(e => e.textContent.trim())')
    check('after answering the holes show the two players', set(q['xi']['gaps']) <= set(names2) and '?' not in names2, names2)
    A.locator('.rk-xi').scroll_into_view_if_needed(); A.screenshot(path='/tmp/xi-done.png')
    check('no page errors', not errs, errs[:3])
    br.close()
srv.shutdown()
print('FAILS:', fails)
