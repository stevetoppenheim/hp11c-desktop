#!/usr/bin/env python3
"""HP's built-in self-test (ON + ×), run from Settings on every platform, then a check that memory
is exactly as it was.   xvfb-run -a python3 tests/selftest_platforms.py [11c 12c 15c]"""
import os, sys, tempfile, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
SLUG = {'11c': 'hp11c', '12c': 'hp12c', '15c': 'hp15c'}
res = []


def check(n, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '   ' + repr(info)), flush=True)


def audit(p, fr, m, tag, touch=False):
    lcd = lambda: fr.evaluate("(document.querySelector('#lcd').getAttribute('aria-label')||'').trim()")
    ann = lambda: fr.evaluate("Array.from(document.querySelectorAll('#ann span.on')).map(s=>s.textContent).join(' ')")
    def key(k):
        el = fr.locator('.key[data-k="%d"]' % k)
        el.tap() if touch else el.click()
        p.wait_for_timeout(250)
    def click(sel):
        fr.locator(sel).tap() if touch else fr.locator(sel).click()
        p.wait_for_timeout(300)
    # memory to protect: 7 in R1 and a number in X
    for k in (17, 44, 37, 29, 36): key(k)                 # 7 STO 1 6 ENTER
    p.wait_for_timeout(800); before = lcd()
    click('#bMenu'); click('#bSelfTest')
    for _ in range(300):
        p.wait_for_timeout(100)
        if fr.inner_text('#selfTestResult'): break
    msg = fr.inner_text('#selfTestResult'); shown = lcd().replace(' ', ''); a = ann()
    if True:
        check(tag + 'HP self-test passes: -8,8,8,8,8,8,8,8,8,8,', shown == '-8,8,8,8,8,8,8,8,8,8,', shown)
        check(tag + 'self-test lights every annunciator', all(x in a.split() for x in ['USER', 'f', 'g', 'BEGIN', 'G', 'RAD', 'D.MY', 'C', 'PRGM']), a)
    key(35); p.wait_for_timeout(900)
    check(tag + 'after the test: display back to ' + before, lcd() == before, lcd())
    key(45); key(37); p.wait_for_timeout(700)
    check(tag + 'after the test: memory intact (RCL 1 = 7)', lcd().startswith('7.'), lcd())
    # HP's keyboard test (ON + ÷): every key in order; the lit key is the one HP's test wants next
    ORDER = [11, 12, 13, 14, 15, 16, 17, 18, 19, 10, 21, 22, 23, 24, 25, 26, 27, 28, 29, 20,
             31, 32, 33, 34, 35, 36, 37, 38, 39, 30, 41, 42, 43, 44, 45, 36, 47, 48, 49, 40]
    for k in (17, 44, 37, 29, 36): key(k)
    p.wait_for_timeout(800); before = lcd()
    click('#bMenu'); click('#bKeyTest'); p.wait_for_timeout(600)
    lit = fr.evaluate("Array.from(document.querySelectorAll('.key.target')).map(b => +b.dataset.k)")
    check(tag + 'keyboard test: the first key to press is lit (√x / n)', lit == [11], lit)
    lit_ok = True
    for i, k in enumerate(ORDER):
        if i in (10, 25, 35):
            lit = fr.evaluate("Array.from(document.querySelectorAll('.key.target')).map(b => +b.dataset.k)")
            lit_ok = lit_ok and lit == [k]
        key(k)
    for _ in range(100):
        p.wait_for_timeout(100)
        if 'Keyboard test' in fr.inner_text('#selfTestResult'): break
    msg = fr.inner_text('#selfTestResult')
    check(tag + 'keyboard test: the lit key follows HP\'s order, ENTER in row 3 and row 4', lit_ok)
    check(tag + 'keyboard test passes: HP\'s ROM shows %s' % m[:2], lcd().strip() == m[:2] and 'passed' in msg, (lcd(), msg))
    check(tag + 'no key is left lit', fr.evaluate("document.querySelectorAll('.key.target').length") == 0)
    key(35); p.wait_for_timeout(900)
    check(tag + 'after the keyboard test: display back to ' + before, lcd() == before, lcd())
    # a key out of order: HP's ROM shows Error 9, and memory still comes back
    fr.inner_text('#selfTestResult')
    click('#bMenu'); click('#bKeyTest'); p.wait_for_timeout(600)
    for k in (11, 12, 14): key(k)
    for _ in range(100):
        p.wait_for_timeout(100)
        if 'out of order' in fr.inner_text('#selfTestResult'): break
    check(tag + 'keyboard test: a key out of order gives HP\'s Error 9', 'Error' in lcd() and '9' in lcd(), lcd())
    key(35); p.wait_for_timeout(900)
    key(45); key(37); p.wait_for_timeout(700)
    check(tag + 'after a failed keyboard test: memory intact (RCL 1 = 7)', lcd().startswith('7.'), lcd())


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    for m in sys.argv[1:] or ['11c', '12c', '15c']:
        url = 'file://%s/dist/%s/%s.html' % (ROOT, m, NAMES[m])
        ctx = b.new_context(viewport={'width': 1000, 'height': 640}); p = ctx.new_page(); p.goto(url); p.wait_for_timeout(1500)
        audit(p, p, m, m + ' desktop web app: '); ctx.close()
        for dev in ('iPhone 13', 'Pixel 7', 'iPad Mini'):
            d = dict(pw.devices[dev]); d.pop('default_browser_type', None); d['viewport'] = {'width': d['viewport']['height'], 'height': d['viewport']['width']}
            ctx = b.new_context(**d); p = ctx.new_page(); p.goto(url); p.wait_for_timeout(1500)
            audit(p, p, m, '%s %s (touch): ' % (m, dev), touch=True); ctx.close()
        tp = open('%s/dist/%s/%s-try-page.html' % (ROOT, m, SLUG[m]), encoding='utf-8').read()
        f = '/tmp/st_try_%s.html' % m; open(f, 'w', encoding='utf-8').write('<!doctype html><meta charset=utf-8><div style="width:693px;margin:auto">%s</div>' % tp)
        ctx = b.new_context(viewport={'width': 1100, 'height': 900}); p = ctx.new_page(); p.goto('file://' + f); p.wait_for_timeout(2500)
        audit(p, p.frames[1], m, m + ' Try page frame: '); ctx.close()
    b.close()
    for m in sys.argv[1:] or ['11c', '12c', '15c']:
        EXT = os.path.join(ROOT, 'dist', m, 'extension')
        ctx = pw.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', headless=False,
            args=['--disable-extensions-except=' + EXT, '--load-extension=' + EXT, '--disable-features=DisableLoadExtensionCommandLineSwitch'])
        sw = (ctx.service_workers or [ctx.wait_for_event('serviceworker', timeout=60000)])[0] if ctx.service_workers else ctx.wait_for_event('serviceworker', timeout=20000)
        time.sleep(1); sw.evaluate('openCalculator()'); p = None
        for _ in range(80):
            ps = [x for x in ctx.pages if 'calc.html' in x.url]
            if ps: p = ps[0]; break
            sw.evaluate('0'); time.sleep(0.25)
        p.wait_for_timeout(1800)
        audit(p, p, m, m + ' desktop extension: '); ctx.close()
print('\n%d/%d passed' % (sum(res), len(res)))
sys.exit(0 if all(res) and res else 1)
sys.exit(0 if all(res) else 1)
