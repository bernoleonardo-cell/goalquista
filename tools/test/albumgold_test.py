"""Full album: cinematic, gold map and tanks, golden campaign, diploma (Leonardo, 25/12/2026): 25 per territory loaded and served, placement questions rarer.
Old docstring: New question formats (Leonardo, 24 December 2026): 160 questions loaded, "put in order" played by taps, helps that need four options kept off it, formats picked about 1 time in 4."""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8787), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
HELP = "window.__C = () => { const el = document.querySelector('.rk-felt'); if (!el) return null; const k = Object.keys(el).find(k => k.startsWith('__reactFiber')); let f = el[k]; while (f && !(f.stateNode && f.stateNode.logic && f.stateNode.logic.mpVals)) f = f.return; return f && f.stateNode.logic; };"
fails = []
def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra and not cond else ''))
    if not cond: fails.append(name)
import json, re
g = open('../game.dc.html', encoding='utf-8').read()
st = re.search(r"const STICKERS = (\{[\s\S]*?\n\});", g).group(1)
names = [n.lstrip('*') for _, body in re.findall(r"(\w{3}): \[(.*?)\]", st) for n in re.findall(r"'([^']*)'", body)]
check('133 stickers', len(names) == 133, len(names))
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 400, 'height': 860}, service_workers='block', accept_downloads=True)
    for h in ['**/static.cloudflareinsights.com/**', '**/gc.zgo.at/**']: ctx.route(h, lambda r: r.fulfill(body='', content_type='text/javascript'))
    ctx.add_init_script("localStorage.setItem('fr-tutorial-done','1'); localStorage.setItem('fr-tips-done','1'); localStorage.setItem('fr-lang','it'); localStorage.setItem('fr-name','Leonardo');"
                        + "if (!localStorage.getItem('fr-album')) localStorage.setItem('fr-album', JSON.stringify(%s));" % json.dumps(names[:-1], ensure_ascii=False) + HELP)
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto('http://127.0.0.1:8787/'); A.wait_for_timeout(1500)
    ev = lambda js: A.evaluate(js)
    check('no golden campaign before the album is full', A.locator('.rk-goldbtn').count() == 0)
    ev("(() => { const c = __C(); c.addSticker(%s); c.checkAlbumDone(); })()" % json.dumps(names[-1], ensure_ascii=False))
    A.wait_for_timeout(1300); A.screenshot(path='/tmp/cine-1.png')
    check('the cinematic starts', A.locator('.rk-cine').count() == 1)
    A.wait_for_timeout(2700); A.screenshot(path='/tmp/cine-2.png')
    A.wait_for_timeout(1200); A.screenshot(path='/tmp/cine-3.png')
    A.wait_for_timeout(1600)
    check('then the album card with the diploma', A.locator('.rk-cine').count() == 0 and A.locator('.rk-diplo').count() == 1)
    A.screenshot(path='/tmp/cine-card.png')
    with A.expect_download() as dl:
        A.locator('.rk-diplo button').click()
    path = '/tmp/diploma.png'; dl.value.save_as(path)
    import os
    check('the diploma downloads as an image', os.path.getsize(path) > 50000, os.path.getsize(path))
    ev("__C().closeCeremony()"); A.wait_for_timeout(400)
    A.goto('http://127.0.0.1:8787/'); A.wait_for_timeout(1500)
    check('golden campaign on the home page', A.locator('.rk-goldbtn').count() == 1)
    check('no second ceremony', A.locator('.rk-cine').count() == 0)
    A.locator('.rk-goldbtn').scroll_into_view_if_needed(); A.screenshot(path='/tmp/gold-home.png')
    A.locator('.rk-goldbtn').click(); A.wait_for_timeout(1500)
    G = ev("(() => { const G = __C().state.rk.G; return { diff: G.diff, gold: !!G.gold, goldOK: !!G.goldOK }; })()")
    check('golden campaign: Legend rival, gold flag', G == {'diff': 'legend', 'gold': True, 'goldOK': True}, G)
    ev("__C().rPickMission(0)"); A.wait_for_timeout(100); ev("__C().rMissionOk()"); A.wait_for_timeout(300)
    lv = ev("(() => { const c = __C(), out = []; for (let k = 0; k < 40; k++) { const rk0 = c.state.rk; c.rStartAt(['ESP','ITA','WAL','SUI'][k % 4], 1); out.push(c.state.rk.q.lvl); c.setState({ rk: { ...c.state.rk, phase: 'setup' } }); } return out; })()")
    check('golden campaign: every question is level 3, even a level-1 pick', set(lv) == {3}, sorted(set(lv)))
    ev("__C().setState({ rk: { ...__C().state.rk, phase: 'setup' } })"); ev("__C().rStartAt('ITA', 1)"); A.wait_for_timeout(300); ev("__C().rPick(__C().state.rk.q.a)"); A.wait_for_timeout(200); ev("__C().rContinue()"); A.wait_for_timeout(800)
    fills = A.eval_on_selector_all('svg [style*="rk-pawn-gold"], svg [fill*="rk-pawn-gold"]', 'els => els.length')
    check('my tanks are gold', fills > 0, fills)
    A.screenshot(path='/tmp/gold-map.png')
    check('no page errors', not errs, errs[:3])
    br.close()
srv.shutdown()
print('FAILS:', fails)
