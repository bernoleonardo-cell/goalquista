"""New question formats (Leonardo, 24 December 2026): 160 questions loaded, "put in order" played by taps, helps that need four options kept off it, formats picked about 1 time in 4."""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8769), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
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
    A.goto('http://127.0.0.1:8769/'); A.wait_for_timeout(1500)
    ev = lambda js: A.evaluate(js); w = lambda ms=400: A.wait_for_timeout(ms)
    ev("__C().startRisk(null)"); w(1500)
    ev("__C().rPickMission(0)"); w(100); ev("__C().rMissionOk()"); w(200)
    ev("__C().rStartAt('ESP', 2)"); w(300); ev("__C().rPick(__C().state.rk.q.a)"); w(200); ev("__C().rContinue()"); w(500)
    # The bank: 40 per format, in the extra file the game loads.
    X = ev("fetch('questions-extra.json').then(r => r.json()).then(X => X.FORMATS_Q)")
    n = {}
    for qs in X.values():
        for q in qs: n[q['fmt']] = n.get(q['fmt'], 0) + 1
    check('40 questions per format in the extra file', n == {'PM': 40, 'OR': 40, 'XI': 40, 'RS': 40}, n)
    check('the formats reach all 21 territories', len(X) == 21, len(X))
    ALL = {q['id']: q for qs in X.values() for q in qs}
    # Attack questions drawn by the game itself: about 1 in 4 is a new format, and every format turns up.
    draw = ev("""(() => { const c = __C(), rk0 = c.state.rk, out = [];
      const ts = ['ITA', 'ENG', 'GER', 'FRA', 'POR', 'NED', 'GRE', 'SCA'], own = {};
      Object.keys(rk0.G.own).forEach(t => { own[t] = ts.includes(t) ? null : 'me'; });
      for (let k = 0; k < 1500; k++) {
        c.setState({ rk: { ...rk0, phase: 'map', G: { ...rk0.G, own, used: {} } } });
        c.rAttack(ts[k % ts.length], 1 + k % 3); out.push(c.state.rk.q.id || '');
      }
      c.setState({ rk: rk0 }); return out; })()""")
    fm = [i for i in draw if i[:3] in ('PM-', 'OR-', 'XI-', 'RS-')]
    share = len(fm) / len(draw)
    check('format questions come up about 1 time in 4 where a territory has them', 0.12 <= share <= 0.35, share); print('share', round(share, 3))
    check('all four formats turn up', {i[:2] for i in fm} == {'PM', 'OR', 'XI', 'RS'}, {i[:2] for i in fm})
    def set_q(qid, spoon=False):
        # Draw until the game itself serves this question (the attack path runs as in play).
        q = ALL[qid]
        terr = qid.split('-')[1]
        ok = ev(f"""(() => {{ const c = __C(), rk0 = c.state.rk;
          const own = {{}}; Object.keys(rk0.G.own).forEach(t => {{ own[t] = t === '{terr}' ? null : 'me'; }});
          for (let k = 0; k < 4000; k++) {{
            c.setState({{ rk: {{ ...rk0, phase: 'map', G: {{ ...rk0.G, own, used: {{}}, spoon: {str(spoon).lower()}, myPts: 99999 }} }} }});
            c.rAttack('{terr}', {q['lvl']}); if (c.state.rk.q.id === '{qid}') return true;
          }} return false; }})()""")
        w(300); return ok
    oid = 'OR-ESP-01'
    r = set_q(oid, spoon=True); check('the game serves a put-in-order question', r is True, r)
    st = ev("(() => { const rk = __C().state.rk; return { seq: rk.q.seq, hide: rk.hide, spoon: rk.G.spoon, time: rk.time }; })()")
    check('a put-in-order question shows all four items', st['hide'] == [], st)
    check('Il Cucchiaio waits for the next question', st['spoon'] is True, st)
    check('put in order gets 10 more seconds', st['time'] in (24, 25), st)  # 25 s; one tick may pass while the test searches the larger ESP pool
    body = A.inner_text('body')
    check('the 50:50 is off for put in order', 'non per le domande da ordinare' in body)
    A.screenshot(path='/tmp/fmt-order-0.png')
    seq = st['seq']
    ev(f"__C().rSeqTap({seq[0]})"); ev(f"__C().rSeqTap({seq[1]})"); w(200)
    ev(f"__C().rSeqTap({seq[1]})"); w(200)
    check('a second tap takes the item back', ev("__C().seqList(__C().state.rk)") == [seq[0]], ev("__C().seqList(__C().state.rk)"))
    ev(f"__C().rSeqTap({seq[1]})"); w(150)
    A.screenshot(path='/tmp/fmt-order-1.png')
    ev(f"__C().rSeqTap({seq[2]})"); ev(f"__C().rSeqTap({seq[3]})"); w(300)
    check('the right order counts as a right answer', ev("__C().state.rk.ok") is True)
    ev("window.__OQ = __C().state.rk.q")
    A.screenshot(path='/tmp/fmt-order-2.png')
    ev("__C().rContinue()"); w(500)
    ev("(() => { const c = __C(), rk = c.state.rk; c.setState({ rk: { ...rk, phase: 'ask', q: window.__OQ, picked: null, ok: false, out: null, target: 'ESP', lvl: window.__OQ.lvl, time: 25, preG: rk.G } }); })()"); w(300)
    for x in (seq[1], seq[0], seq[2], seq[3]):
        ev(f"__C().rSeqTap({x})"); print('tap', x, ev("(() => { const rk = __C().state.rk; return [rk.picked, rk.seqPick && rk.seqPick.list]; })()"))
    w(300)
    print('dbg', ev("(() => { const rk = __C().state.rk; return [rk.phase, rk.q && rk.q.id, rk.picked, rk.seqPick, rk.cpu ? 'cpu' : '']; })()"))
    check('a wrong order counts as a wrong answer', ev("__C().state.rk.ok") is False and ev("__C().state.rk.picked") is not None)
    marks = ev("__C().renderVals().rOpts.map(o => o.letter + o.mark)")
    check('after answering each item shows its right position', sorted(m[0] for m in marks) == ['1', '2', '3', '4'] and marks.count('✓') + sum(1 for m in marks if '✓' in m) >= 2, marks)
    A.screenshot(path='/tmp/fmt-order-wrong.png')
    if ev("__C().canVar()"): ev("__C().rVar()"); w(300)
    else: ev("__C().rContinue()"); w(500)
    # The other three formats play like normal questions; screenshots of each in Italian.
    for f in ['PM', 'XI', 'RS']:
        if ev("__C().state.rk.phase") != 'map': ev("__C().rContinue()"); w(500)
        qid = next(i for i, q in ALL.items() if q['fmt'] == f and q['lvl'] >= 2 and i.split('-')[1] == 'ESP')
        r = set_q(qid); check(f'{f}: the game serves it', r is True, r)
        q = ev("(() => { const rk = __C().state.rk; return { a: rk.q.a, it: rk.q.it.text, time: rk.time }; })()")
        body = A.inner_text('body')
        check(f'{f}: the Italian text is on screen', q['it'][:30] in body, q['it'])
        A.screenshot(path=f'/tmp/fmt-{f}.png')
        ev("__C().rPick(__C().state.rk.q.a)"); w(300)
        check(f'{f}: the right option counts as right', ev("__C().state.rk.ok") is True)
        A.screenshot(path=f'/tmp/fmt-{f}-done.png')
        ev("__C().rContinue()"); w(500)
    check('no page errors', not errs, errs[:3])
    br.close()
srv.shutdown()
print('FAILS:', fails)
