#!/usr/bin/env python3
"""User-level audit: everything is done the way a person does it, with the real mouse
(move, press, hold, release) or a finger tap, and by reading the screen. No engine shortcuts.

    xvfb-run -a python3 tests/human_audit.py [11c 12c 15c]

For each model and each way of using it (web app file, the opey.org Try page frame, a phone held
sideways, the desktop extension window):
  1. enter program mode with the shift key and P/R, and see PRGM
  2. key a program in key by key, watching each line appear
  3. leave program mode, run the program, check the answer
  4. step through the program with SST in program mode
  5. Cards: write a program card, clear memory, read the card back, run it again
  6. Cards: save a backup, clear memory, restore it
"""
import json, os, re, sys, tempfile, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
SLUG = {'11c': 'hp11c', '12c': 'hp12c', '15c': 'hp15c'}
# program: square a number.  key list, expected listing lines, run keys, expected result
PROG = {
    '11c': dict(prgm=[43, 31], keys=[[42, 21, 11], [43, 11], [43, 32]], lines=['001-42,21,11', '002-43 11', '003-43 32'],
                run=[19, 32, 11], result='81.0000', zero='0.0000', top='000-', sst=21),
    '15c': dict(prgm=[43, 31], keys=[[42, 21, 11], [43, 11], [43, 32]], lines=['001-42,21,11', '002-43 11', '003-43 32'],
                run=[19, 32, 11], result='81.0000', zero='0.0000', top='000-', sst=21),
    '12c': dict(prgm=[42, 31], keys=[[36], [20]], lines=['01-36', '02-20'],
                run=[19, 31], result='81.00', zero='0.00', top='00-', sst=32),
}
res = []


def check(name, ok, info=''):
    res.append((name, ok)); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '   ' + str(info)), flush=True)


class User:
    def __init__(self, page, frame=None, touch=False):
        self.p, self.f, self.touch = page, frame or page, touch

    def lcd(self):
        return self.f.evaluate("(document.querySelector('#lcd').getAttribute('aria-label')||'').trim()")

    def ann(self):
        return self.f.evaluate("Array.from(document.querySelectorAll('#ann span.on')).map(s=>s.textContent).join(' ')")

    def key(self, k):
        el = self.f.locator('.key[data-k="%d"]' % k)
        if self.touch:
            el.tap()
        else:
            box = el.bounding_box()
            x, y = box['x'] + box['width'] * 0.5, box['y'] + box['height'] * 0.45
            self.p.mouse.move(x, y, steps=3); self.p.mouse.down(); self.p.wait_for_timeout(85); self.p.mouse.up()
        self.p.wait_for_timeout(260)

    def keys(self, ks):
        for k in ks: self.key(k)

    def wait(self, want, ms=6000):
        t0 = time.time()
        while time.time() - t0 < ms / 1000:
            if self.lcd() == want: return True
            self.p.wait_for_timeout(60)
        return False

    def click(self, sel):
        if self.touch: self.f.locator(sel).tap()
        else: self.f.locator(sel).click()
        self.p.wait_for_timeout(300)


def norm(t):
    return re.sub(r'\s+', '', t)


def audit(u, m, tag, files=True):
    P = PROG[m]
    check(tag + 'starts ready at ' + P['zero'], u.wait(P['zero']), u.lcd())
    # 1 program mode
    u.key(P['prgm'][0])
    check(tag + 'shift key shows its annunciator', ('g' if P['prgm'][0] == 43 else 'f') in u.ann().split(), u.ann())
    u.key(P['prgm'][1])
    check(tag + 'P/R enters program mode (PRGM, line ' + P['top'] + ')', 'PRGM' in u.ann() and norm(u.lcd()).startswith(P['top'].rstrip('-')), (u.lcd(), u.ann()))
    # clear any old program the way a user would
    u.keys([42, 33]); u.p.wait_for_timeout(300)
    # 2 key the program in
    for ks, want in zip(P['keys'], P['lines']):
        u.keys(ks)
        check(tag + 'keyed line shows ' + want, norm(u.lcd()) == norm(want), u.lcd())
    # 3 leave and run
    u.keys(P['prgm'])
    check(tag + 'P/R leaves program mode', 'PRGM' not in u.ann() and u.wait(P['zero']), (u.lcd(), u.ann()))
    u.keys(P['run'])
    check(tag + 'program runs: 9 squared = 81', u.wait(P['result'], 8000), u.lcd())
    # 4 SST through it
    u.keys(P['prgm'])
    seen = []
    for _ in P['lines']:
        u.key(P['sst']); seen.append(norm(u.lcd()))
    check(tag + 'SST steps through every line', seen == [norm(x) for x in P['lines']], seen)
    u.keys(P['prgm']); u.wait(P['result'])
    if not files: return
    # 5 cards: write a program card, clear, read it back
    u.click('#bProgs'); u.f.fill('#cardName', 'Square it')
    with u.p.expect_download() as d: u.click('#bWriteProg')
    card = os.path.join(tempfile.gettempdir(), 'ha_%s.card' % m); d.value.save_as(card)
    c = json.load(open(card))
    check(tag + 'program card written with the program in it', [norm(x) for x in c.get('program', [])] == [norm(x) for x in P['lines']], c.get('program'))
    with u.p.expect_download() as d: u.click('#bSaveMem')
    bak = os.path.join(tempfile.gettempdir(), 'ha_%s.json' % m); d.value.save_as(bak)
    u.click('#progs [data-close]')
    u.click('#bMenu'); u.click('#bReset'); u.click('#bResetYes')
    check(tag + 'Clear memory', u.wait(P['zero']), u.lcd())
    u.click('#bProgs'); u.f.set_input_files('#pfile', card); u.p.wait_for_timeout(3500); u.click('#progs [data-close]')
    u.keys(P['run'])
    check(tag + 'program card read back: the program runs again', u.wait(P['result'], 8000), u.lcd())
    # 6 backup and restore
    u.click('#bMenu'); u.click('#bReset'); u.click('#bResetYes'); u.wait(P['zero'])
    u.click('#bProgs'); u.f.set_input_files('#mfile', bak); u.p.wait_for_timeout(1500); u.click('#progs [data-close]')
    check(tag + 'backup restored: display back to 81', u.wait(P['result']), u.lcd())
    # the backup brings back the program pointer where it was, so step round the whole program
    u.keys(P['prgm']); seen = {norm(u.lcd())}
    for _ in range(len(P['lines']) + 1):
        u.key(P['sst']); seen.add(norm(u.lcd()))
    check(tag + 'backup restored: every program line is there', all(norm(x) in seen for x in P['lines']), sorted(seen))
    u.keys(P['prgm'])


def main():
    models = sys.argv[1:] or ['11c', '12c', '15c']
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        for m in models:
            n = NAMES[m]
            # A. the web app file, mouse
            ctx = b.new_context(viewport={'width': 1000, 'height': 640}, accept_downloads=True); p = ctx.new_page()
            errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
            p.goto('file://%s/dist/%s/%s.html' % (ROOT, m, n)); p.wait_for_timeout(1200)
            audit(User(p), m, m + ' web app, mouse: ')
            check(m + ' web app, mouse: no page errors', not errs, errs); ctx.close()
            # B. the Try page as it sits on opey.org (calculator inside the page's frame)
            theme = open(os.path.join(ROOT, 'web', 'theme-mock.css')).read()   # a replica of the opey.org theme
            tp = open('%s/dist/%s/%s-try-page.html' % (ROOT, m, SLUG[m]), encoding='utf-8').read()
            f = '/tmp/ha_try_%s.html' % m
            open(f, 'w', encoding='utf-8').write('<!doctype html><html><head><meta charset=utf-8><style>%s</style></head><body><div style="width:693px;margin:20px auto">%s</div></body></html>' % (theme, tp))
            ctx = b.new_context(viewport={'width': 1100, 'height': 900}, accept_downloads=True); p = ctx.new_page(); p.goto('file://' + f); p.wait_for_timeout(2500)
            fr = p.frames[1]
            audit(User(p, fr), m, m + ' Try page frame, mouse: ', files=False); ctx.close()
            # C. phone held sideways, finger taps
            for dev in ('iPhone 13', 'Pixel 7'):
                d = dict(pw.devices[dev]); d.pop('default_browser_type', None)
                d['viewport'] = {'width': d['viewport']['height'], 'height': d['viewport']['width']}
                ctx = b.new_context(**d, accept_downloads=True); p = ctx.new_page(); p.goto('file://%s/dist/%s/%s.html' % (ROOT, m, n)); p.wait_for_timeout(1500)
                audit(User(p, touch=True), m, '%s %s sideways, touch: ' % (m, dev), files=(dev == 'iPhone 13')); ctx.close()
        b.close()
        # D. the desktop extension window
        for m in models:
            EXT = os.path.join(ROOT, 'dist', m, 'extension')
            ctx = pw.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', headless=False, accept_downloads=True,
                args=['--disable-extensions-except=' + EXT, '--load-extension=' + EXT, '--disable-features=DisableLoadExtensionCommandLineSwitch'])
            sw = (ctx.service_workers or [ctx.wait_for_event('serviceworker', timeout=60000)])[0] if ctx.service_workers else ctx.wait_for_event('serviceworker', timeout=20000)
            time.sleep(1); sw.evaluate('openCalculator()')
            p = None
            for _ in range(80):
                ps = [x for x in ctx.pages if 'calc.html' in x.url]
                if ps: p = ps[0]; break
                sw.evaluate('0'); time.sleep(0.25)
            p.wait_for_timeout(1500)
            audit(User(p), m, m + ' extension window, mouse: ')
            ctx.close()
    n = sum(1 for _, ok in res if ok)
    print('\n%d/%d passed' % (n, len(res)))
    sys.exit(0 if n == len(res) else 1)


if __name__ == '__main__':
    main()
