"""More "put in order" (big leagues, Italy first) and "who opened the scoring" questions; Juventus 2011-12 question no longer asks for defeats (Leonardo, 26/12/2026)."""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8781), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
HELP = "window.__C = () => { const el = document.querySelector('.rk-felt'); if (!el) return null; const k = Object.keys(el).find(k => k.startsWith('__reactFiber')); let f = el[k]; while (f && !(f.stateNode && f.stateNode.logic && f.stateNode.logic.mpVals)) f = f.return; return f && f.stateNode.logic; };"
fails = []
def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra and not cond else ''))
    if not cond: fails.append(name)
X = json.load(open('../questions-extra.json'))
OR2, OP = X['OR2_Q'], X['OPENER_Q']
o2 = [q for v in OR2.values() for q in v]
check('47 new order questions, Italy the most', len(o2) == 47 and len(OR2['ITA']) == max(len(v) for v in OR2.values()) and len(OR2['ITA']) >= 20)
check('order questions: seq is a permutation, a = seq[0], 4 options each', all(sorted(q['seq']) == [0, 1, 2, 3] and q['a'] == q['seq'][0] and len(q['o']) == 4 and len(q['it']['o']) == 4 for q in o2))
op = [q for v in OP.values() for q in v]
check('21 opener questions, 13 of them Serie A', len(op) == 21 and len(OP['ITA']) == 13)
check('opener options: 4 distinct, right one at a, same in Italian', all(len(set(q['o'])) == 4 and q['it']['o'] == q['o'] and 0 <= q['a'] < 4 for q in op))
ids = [q['id'] for v in X.values() if isinstance(v, dict) for l in v.values() if isinstance(l, list) for q in l if isinstance(q, dict) and 'id' in q]
check('no duplicate ids across sections', len(ids) == len(set(ids)), [i for i in set(ids) if ids.count(i) > 1][:5])
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 400, 'height': 860}, service_workers='block')
    for h in ['**/static.cloudflareinsights.com/**', '**/gc.zgo.at/**']: ctx.route(h, lambda r: r.fulfill(body='', content_type='text/javascript'))
    ctx.add_init_script("localStorage.setItem('fr-tutorial-done','1'); localStorage.setItem('fr-tips-done','1'); localStorage.setItem('fr-lang','it');" + HELP)
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto('http://127.0.0.1:8781/'); A.wait_for_timeout(1500)
    ev = lambda js: A.evaluate(js); w = lambda ms=400: A.wait_for_timeout(ms)
    ev("__C().startRisk(null)"); w(1500); ev("__C().rPickMission(0)"); w(100); ev("__C().rMissionOk()"); w(200)
    ev("__C().rStartAt('ESP', 2)"); w(300); ev("__C().rPick(__C().state.rk.q.a)"); w(200); ev("__C().rContinue()"); w(500)
    serve = lambda terr, lvl, n=600: ev(f"""(() => {{ const c = __C(), rk0 = c.state.rk, out = [];
      const own = {{}}; Object.keys(rk0.G.own).forEach(t => {{ own[t] = t === '{terr}' ? null : 'me'; }});
      for (let k = 0; k < {n}; k++) {{ c.setState({{ rk: {{ ...rk0, phase: 'map', G: {{ ...rk0.G, own, used: {{}}, lastKind: '', myPts: 99999, helps: {{}}, justCard: false, spoon: false, hand: false }} }} }});
        c.rAttack('{terr}', {lvl}); out.push(String(c.state.rk.q.id || '')); }}
      c.setState({{ rk: rk0 }}); return out; }})()""")
    s2, s3 = serve('ITA', 2), serve('ITA', 3)
    seen = set(s2 + s3)
    check('Italian opener questions are served', sum(i.startswith('OP-ITA') for i in seen) >= 5, sorted(i for i in seen if i.startswith('OP-'))[:5])
    check('new Italian order questions are served', any(i.startswith('OR-ITA-') and int(i.split('-')[-1]) >= 21 for i in seen))
    eng = set(serve('ENG', 2))
    check('English opener questions are served', any(i.startswith('OP-ENG') for i in eng))
    check('no page errors', not errs, errs[:2])
    br.close()
j48 = None
for v in X.values():
    if isinstance(v, dict):
        for l in v.values():
            if isinstance(l, list):
                for q in l:
                    if isinstance(q, dict) and q.get('id') == 'ITA-48': j48 = q
src = open('../game.dc.html', encoding='utf-8').read()
txt = (j48['text'] + j48['it']['text']) if j48 else ''
check('Juventus 2011-12 question asks for draws, not defeats (answer 15)', j48 is not None and 'draw' in j48['text'] and j48['o'][j48['a']] == '15' and 'lost' not in txt.lower() and 'pers' not in j48['it']['text'].lower(), txt)
print('ALL PASS' if not fails else f'{len(fails)} FAIL')
sys.exit(1 if fails else 0)
