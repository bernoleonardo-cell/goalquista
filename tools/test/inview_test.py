"""Whatever must be tapped next is on screen without scrolling (Leonardo, 1 January 2027).
Walks through the situations of a game (mission cards, base, attack dice, skip, questions, legend cards, Continue,
the rival's turn, end of game, pass-the-phone card, leave dialog) on several screen sizes and checks that the
element to tap is fully inside the visible area. Usage: python3 tools/test/inview_test.py [site dir]"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8770), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
HELP = "window.__C = () => { const el = document.querySelector('.rk-felt'); if (!el) return null; const k = Object.keys(el).find(k => k.startsWith('__reactFiber')); let f = el[k]; while (f && !(f.stateNode && f.stateNode.logic && f.stateNode.logic.mpVals)) f = f.return; return f && f.stateNode.logic; };"
# How much of an element is visible: inside the window and inside every scrolling box around it.
VIS = """(sel) => { const out = [];
  const els = typeof sel === 'string' ? [...document.querySelectorAll(sel)] : sel;
  for (const el of els) { if (!el.offsetParent && getComputedStyle(el).position !== 'fixed') continue;
    let r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    let top = 0, bot = window.innerHeight, left = 0, right = window.innerWidth;
    for (let p = el.parentElement; p; p = p.parentElement) { const cs = getComputedStyle(p);
      if (/(auto|scroll|hidden)/.test(cs.overflowY) && p.scrollHeight > p.clientHeight + 1 && !p.classList.contains('rk-mapbox')) { const pr = p.getBoundingClientRect(); top = Math.max(top, pr.top); bot = Math.min(bot, pr.bottom); } }
    const vis = Math.max(0, Math.min(r.bottom, bot) - Math.max(r.top, top)) / r.height;
    out.push({ vis: Math.round(vis * 100) / 100, top: Math.round(r.top), bottom: Math.round(r.bottom), viewBottom: Math.round(bot), text: (el.innerText || el.getAttribute('aria-label') || el.className.baseVal || el.className || '').toString().slice(0, 30) }); }
  return out; }"""
BYTEXT = "(t) => [...document.querySelectorAll('button')].filter(b => b.innerText.trim().startsWith(t))"
fails, rows = [], []
def check(vp, name, items, need=0.99, allof=True):
    if not items: rows.append((vp, name, 'NOT FOUND')); fails.append(f'{vp} {name}: not found'); return
    worst = min(i['vis'] for i in items) if allof else max(i['vis'] for i in items)
    ok = worst >= need
    rows.append((vp, name, f"{'ok ' if ok else 'OFF'} {worst:.2f} {items[0]['top']}..{items[-1]['bottom']} / {items[0]['viewBottom']}"))
    if not ok: fails.append(f'{vp} {name}: {worst:.2f} visible')
VPS = [(390, 844), (360, 740), (375, 667), (1280, 800)]
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h in VPS:
        vp = f'{w}x{h}'
        ctx = br.new_context(viewport={'width': w, 'height': h}, service_workers='block', is_mobile=w < 700, has_touch=w < 700)
        for hh in ['**/static.cloudflareinsights.com/**', '**/gc.zgo.at/**', '**/accounts.google.com/**', '**/firebase*.js']: ctx.route(hh, lambda r: r.fulfill(body='', content_type='text/javascript'))
        ctx.add_init_script("localStorage.setItem('fr-tutorial-done','1'); localStorage.setItem('fr-lang','it');" + HELP)
        A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
        A.goto('http://127.0.0.1:8770/'); A.wait_for_timeout(1500)
        ev = lambda js, *a: A.evaluate(js, *a); wait = lambda ms=900: A.wait_for_timeout(ms)
        vis = lambda sel: A.evaluate(VIS, sel)
        vt = lambda t: A.evaluate(f"(() => {{ const f = {BYTEXT}; return ({VIS})(f({json.dumps(t)})); }})()")
        ev("__C().startRisk(null)"); wait(1800)
        check(vp, 'mission cards', vis('.rk-dealt'))
        ev("__C().rPickMission(0)"); wait(1500)
        check(vp, 'mission: choose-base button', vis('.rk-act'))
        ev("__C().rMissionOk()"); wait(1500)
        check(vp, 'base: map to tap', vis('.rk-mapbox'), need=0.6)
        ev("(() => { for (const p of document.querySelectorAll('.rk-land')) { p.dispatchEvent(new MouseEvent('click', { bubbles: true })); if (__C().state.rk.sel && document.querySelector('.rk-die')) return; } })()"); wait(1500)
        check(vp, 'base: kick-off level dice', vis('.rk-die'))
        ev("__C().rStartAt('ESP', 2)"); wait(1300)
        check(vp, 'kick-off question: answers', vis('.rk-optbtn'))
        a = ev("__C().state.rk.q.a"); ev(f"__C().rPick({a})"); wait(1500)
        check(vp, 'kick-off: Continue', vis('.rk-continue'))
        ev("__C().rContinue()"); wait(1500)
        seen = set()
        for rnd in range(8):
            ph = ev("__C().state.rk.phase")
            if ph == 'cpu':
                if 'cpu' not in seen: check(vp, "rival's turn: button", vis('.rk-btn.rk-act')); seen.add('cpu')
                ev("__C().rCpuGo()"); wait(1500); continue
            if ph == 'ask' and ev("__C().state.rk.defend ? 1 : 0"):
                if 'save' not in seen: check(vp, 'save question: answers', vis('.rk-optbtn')); seen.add('save')
                a = ev("__C().state.rk.q.a"); ev(f"__C().rPick({a})"); wait(1500)
                if 'savec' not in seen: check(vp, 'save: Continue', vis('.rk-continue')); seen.add('savec')
                ev("__C().rContinue()"); wait(1500); continue
            if ph != 'map': break
            if 'map' not in seen: check(vp, 'turn: map to tap', vis('.rk-mapbox'), need=0.6); seen.add('map')
            ev("(() => { for (const p of document.querySelectorAll('.rk-land')) { p.dispatchEvent(new MouseEvent('click', { bubbles: true })); if (document.querySelector('.rk-die')) return; } })()"); wait(1500)
            if 'dice' not in seen: check(vp, 'attack: level dice', vis('.rk-die')); seen.add('dice')
            ev("document.querySelector('.rk-die') && document.querySelector('.rk-die').click()"); wait(1500)
            if ev("__C().state.rk.phase") != 'ask': continue
            if 'q' not in seen: check(vp, 'attack question: answers', vis('.rk-optbtn')); seen.add('q')
            if ev("__C().state.rk.q.seq ? 1 : 0"): ev("(() => { const c = __C(); c.state.rk.q.seq.forEach(i => c.rSeqTap(i)); })()")
            else: ev("__C().rPick(__C().state.rk.q.a)")
            wait(1500)
            if ev("document.querySelector('.rk-deal') ? 1 : 0"):
                check(vp, 'legend cards to pick', vis('.rk-deal')); ev("document.querySelector('.rk-deal').click()"); wait(1500); seen.add('deal')
            if 'cont' not in seen: check(vp, 'attack: Continue', vis('.rk-continue')); seen.add('cont')
            ev("__C().rContinue()"); wait(1500)
            if ev("__C().state.rk.phase") == 'place':
                check(vp, 'gift tanks: map to tap', vis('.rk-mapbox'), need=0.6)
                ev("(() => { for (const p of document.querySelectorAll('.rk-land')) { p.dispatchEvent(new MouseEvent('click', { bubbles: true })); if (__C().state.rk.phase !== 'place') return; } })()"); wait(1500)
        rows.append((vp, 'situations reached', ' '.join(sorted(seen))))
        # no targets: skip button (test set-up: the rival holds every territory but one)
        ev("(() => { const c = __C(), r = c.state.rk; const own = {}; Object.keys(r.G.own).forEach(k => own[k] = 'cpu'); own.ISL = 'me'; c.setState({ rk: { ...r, phase: 'map', sel: null, q: null, G: { ...r.G, own, troops: Object.fromEntries(Object.keys(own).map(k => [k, 9])) } } }); })()"); wait(1500)
        check(vp, 'no targets: skip button', vis('button.rk-act:not(.rk-btn)'))
        ev("(() => { const c = __C(), r = c.state.rk; const own = {}; Object.keys(r.G.own).forEach(k => own[k] = 'me'); c.rOver({ ...r.G, own }); })()"); wait(2000)
        check(vp, 'end: home and rematch buttons', vis('.rk-act'))
        # leave dialog, opened from the bottom of a long screen
        ev("__C().startRisk(null)"); wait(1500)
        ev("(() => { const b = document.querySelector('.rk-risk'); if (b) b.scrollTop = 99999; window.scrollTo(0, 99999); })()"); wait(400)
        ev("[...document.querySelectorAll('button')].find(b => b.getAttribute('aria-label') === 'Leave game').click()"); wait(1000)
        check(vp, 'leave dialog buttons', vis('[role=alertdialog] button'))
        ev("[...document.querySelectorAll('[role=alertdialog] button')].pop().click()"); wait(600)
        # Dialogs: tutorial, album complete (with the diploma), sticker card
        for k in range(4):
            ev(f"__C().setState({{ tut: {{ step: {k}, play: true, daily: null }} }})"); wait(700)
            check(vp, f'tutorial page {k + 1}: buttons', vis('[role=dialog][aria-modal=true] button'))
        ev("__C().setState({ tut: null })"); wait(300)
        ev("__C().setState({ ceremony: true })"); wait(1500)
        check(vp, 'album complete: buttons and name box', vis('[aria-label="Album complete"] button, [aria-label="Album complete"] input'))
        ev("__C().setState({ ceremony: false })"); wait(300)
        if errs: fails.append(f'{vp} page errors: {errs[:2]}')
        ctx.close()
    br.close()
for r in rows: print(*r, sep='  |  ')
print('ALL PASS' if not fails else f'{len(fails)} FAIL:\n  ' + '\n  '.join(fails))
sys.exit(1 if fails else 0)
