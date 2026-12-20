#!/usr/bin/env python3
"""Program mode, every way a person tries it, in every edition: the extension window, the
single-file browser edition and the Try page, for each model. Each way must light PRGM and show
the line-number display, and the same way again must leave program mode:
  1. the shift key then R/S (11C/15C: g; 12C: f)
  2. a tap on the P/R label (blue on the 11C/15C, gold on the 12C)
  3. the shift key, then a tap on the P/R label
  4. the PC keys (G or F, then Space)
  5. tapping by touch (phone profile) on the browser edition
    xvfb-run -a python3 tests/prgm_everywhere.py [11c 12c 15c]"""
import os, sys, tempfile, time
from playwright.sync_api import sync_playwright
ROOT = os.environ.get('VOY_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
SLUG = {'11c': 'hp11c', '12c': 'hp12c', '15c': 'hp15c'}
res = []


def check(n, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '   ' + repr(info)[:220]), flush=True)


def ways(p, fr, m, tag, touch=False):
    shift = 42 if m == '12c' else 43
    label = '.gold[data-fk="31"]' if m == '12c' else '.key[data-k="31"] .blue'
    ann = lambda: fr.evaluate("Array.from(document.querySelectorAll('#ann span.on')).map(s=>s.textContent)")
    lcd = lambda: fr.evaluate("(document.querySelector('#lcd').getAttribute('aria-label')||'').trim()")
    def hit(sel):
        el = fr.locator(sel)
        el.tap() if touch else el.click()
        p.wait_for_timeout(450)
    key = lambda k: hit('.key[data-k="%d"]' % k)
    seqs = [('%s then R/S' % ('f' if m == '12c' else 'g'), lambda: (key(shift), key(31))),
            ('tap the P/R label', lambda: hit(label)),
            ('%s, then tap the P/R label' % ('f' if m == '12c' else 'g'), lambda: (key(shift), hit(label)))]
    if not touch:
        pc = 'F' if m == '12c' else 'G'
        seqs.append(('PC keys %s then Space' % pc, lambda: (fr.locator('#lcd').click(), p.keyboard.press(pc), p.wait_for_timeout(250), p.keyboard.press('Space'), p.wait_for_timeout(450))))
    for name, do in seqs:
        do(); p.wait_for_timeout(500); a, shown = ann(), lcd()
        want = '00-' if m == '12c' else '000-'
        check(tag + name + ': program mode (PRGM, display %s)' % shown, 'PRGM' in a and shown.replace(' ', '').startswith(want[:-1]), (a, shown))
        do(); p.wait_for_timeout(500); a = ann()
        check(tag + name + ' again: back out of program mode', 'PRGM' not in a, (a, lcd()))
    toast = lambda: fr.evaluate("document.querySelector('#toast').classList.contains('show') ? document.querySelector('#toast').textContent : ''")
    if m != '12c':
        # 11C and 15C: outside program mode f then R/S (or a tap on the gold PSE label) enters program
        # mode too, with a message saying how to leave; inside program mode f then R/S keys in PSE
        p.wait_for_timeout(5500)
        key(42); key(31); p.wait_for_timeout(900)
        check(tag + 'f then R/S: program mode, with the message', 'PRGM' in ann() and 'g, then R/S' in toast(), (ann(), lcd(), toast()))
        key(42); key(31); p.wait_for_timeout(900)
        check(tag + 'in program mode f then R/S keys in PSE (step 001 is 42 31)', 'PRGM' in ann() and '42 31' in lcd().replace(',', ' '), (ann(), lcd()))
        key(43); key(31); p.wait_for_timeout(700)
        check(tag + 'g then R/S leaves program mode', 'PRGM' not in ann(), (ann(), lcd()))
        p.wait_for_timeout(5500); hit('.gold[data-fk="31"]'); p.wait_for_timeout(900)
        check(tag + 'tap on the gold PSE label: program mode', 'PRGM' in ann() and 'g, then R/S' in toast(), (ann(), toast()))
        key(42); key(33); p.wait_for_timeout(600)              # CLEAR PRGM (f R-down): removes the PSE step keyed above
        check(tag + 'CLEAR PRGM in program mode: back to an empty program', lcd().replace(' ', '').startswith('000-'), lcd())
        key(43); key(31); p.wait_for_timeout(600)
        p.wait_for_timeout(5500); key(43); key(31); p.wait_for_timeout(900)
        check(tag + 'g then R/S: program mode, no message', 'PRGM' in ann() and not toast(), (ann(), toast()))
        key(43); key(31); p.wait_for_timeout(600)
    else:
        p.wait_for_timeout(500); key(42); key(31); p.wait_for_timeout(900)
        check(tag + 'no program-mode hint on the 12C', 'PRGM' in ann() and not toast(), (ann(), toast()))
        key(42); key(31); p.wait_for_timeout(600)


with sync_playwright() as pw:
    models = sys.argv[1:] or ['11c', '12c', '15c']
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    for m in models:
        url = 'file://%s/dist/%s/%s.html' % (ROOT, m, NAMES[m])
        ctx = b.new_context(viewport={'width': 1100, 'height': 760}); p = ctx.new_page(); p.goto(url); p.wait_for_timeout(2500)
        ways(p, p, m, '%s browser edition, mouse: ' % m); ctx.close()
        d = dict(pw.devices['iPhone 13']); d.pop('default_browser_type', None); d['viewport'] = {'width': 844, 'height': 390}
        ctx = b.new_context(**d); p = ctx.new_page(); p.goto(url); p.wait_for_timeout(2500)
        ways(p, p, m, '%s browser edition, iPhone touch: ' % m, touch=True); ctx.close()
        tp = open('%s/dist/%s/%s-try-page.html' % (ROOT, m, SLUG[m]), encoding='utf-8').read()
        f = '/tmp/prgm_try_%s.html' % m; open(f, 'w', encoding='utf-8').write('<!doctype html><meta charset=utf-8><div style="width:693px;margin:auto">%s</div>' % tp)
        ctx = b.new_context(viewport={'width': 1100, 'height': 900}); p = ctx.new_page(); p.goto('file://' + f); p.wait_for_timeout(3000)
        ways(p, p.frames[1], m, '%s Try page, mouse: ' % m); ctx.close()
        # the Try page inside the WordPress theme mock-up, as published: desktop mouse, Pixel and iPhone touch
        TRY = os.environ.get('VOY_TRY')
        if TRY:
            for dev, page, touch in (('desktop', 'wp', False), ('Pixel 7', 'wpphone', True), ('iPhone 13', 'wpphone', True)):
                if dev == 'desktop': ctx = b.new_context(viewport={'width': 1376, 'height': 1000})
                else: d = dict(pw.devices[dev]); d.pop('default_browser_type', None); ctx = b.new_context(**d)
                p = ctx.new_page(); p.goto('%s/%s%s.html' % (TRY, page, m)); p.wait_for_timeout(1500)
                p.locator('#h41t iframe').scroll_into_view_if_needed()
                t0 = time.time()
                while len(p.frames) < 2 and time.time() - t0 < 15: time.sleep(0.2)
                p.wait_for_timeout(2500)
                ways(p, p.frames[1], m, '%s Try page in the theme, %s%s: ' % (m, dev, ' touch' if touch else ', mouse'), touch=touch); ctx.close()
    b.close()
    for m in models:
        EXT = os.path.join(ROOT, 'dist', m, 'extension')
        ctx = pw.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', headless=False,
            args=['--disable-extensions-except=' + EXT, '--load-extension=' + EXT, '--disable-features=DisableLoadExtensionCommandLineSwitch'])
        sw = (ctx.service_workers or [ctx.wait_for_event('serviceworker', timeout=60000)])[0] if ctx.service_workers else ctx.wait_for_event('serviceworker', timeout=20000)
        time.sleep(1); sw.evaluate('openCalculator()'); p = None
        for _ in range(80):
            ps = [x for x in ctx.pages if 'calc.html' in x.url]
            if ps: p = ps[0]; break
            sw.evaluate('0'); time.sleep(0.25)
        p.wait_for_timeout(2500)
        ways(p, p, m, '%s extension window, mouse: ' % m); ctx.close()
print('\n%d/%d passed' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
