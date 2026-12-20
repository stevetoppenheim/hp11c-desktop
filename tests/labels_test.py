#!/usr/bin/env python3
"""Every shifted function on every model, reached three ways from the same starting state:
tapping its gold or blue label, pressing f or g and then the key, and (for f and g) the PC keys
F/Tab and G followed by the key's own shortcut where it has one. All must give the same display
and annunciators.
    xvfb-run -a python3 tests/labels_test.py [11c 12c 15c]
VOY_EDITIONS (default "web") picks where: web (single-file web app, mouse), try-desktop (the Try
page in the WordPress theme mock-up, mouse), try-pixel and try-iphone (the same by touch on phone
profiles). The Try editions need VOY_TRY, the address serving wp<model>.html and wpphone<model>.html."""
import os, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
res = []


def check(n, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '   ' + repr(info)[:220]), flush=True)


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    TRY = os.environ.get('VOY_TRY', '')
    for ed in os.environ.get('VOY_EDITIONS', 'web').split():
     for m in sys.argv[1:] or ['11c', '12c', '15c']:
        touch = ed in ('try-pixel', 'try-iphone')
        if ed == 'web' or ed == 'try-desktop': ctx = b.new_context(viewport={'width': 1376 if ed == 'try-desktop' else 1100, 'height': 1000 if ed == 'try-desktop' else 760})
        else: d = dict(pw.devices['Pixel 7' if ed == 'try-pixel' else 'iPhone 13']); d.pop('default_browser_type', None); ctx = b.new_context(**d)
        p = ctx.new_page()
        if ed == 'web':
            p.goto('file://%s/dist/%s/%s.html' % (ROOT, m, NAMES[m])); p.wait_for_timeout(2500); F = p
        else:
            p.goto('%s/%s%s.html' % (TRY, 'wp' if ed == 'try-desktop' else 'wpphone', m)); p.wait_for_timeout(1500)
            p.locator('#h41t iframe').scroll_into_view_if_needed()
            t0 = time.time()
            while len(p.frames) < 2 and time.time() - t0 < 15: time.sleep(0.2)
            p.wait_for_timeout(2500); F = p.frames[1]
        tag = '' if ed == 'web' else '[%s] ' % ed
        lcd = lambda: F.evaluate("(document.querySelector('#lcd').getAttribute('aria-label')||'').trim()")
        ann = lambda: F.evaluate("Array.from(document.querySelectorAll('#ann span.on')).map(s=>s.textContent).join(' ')")

        def hit(sel):
            el = F.locator(sel)
            el.tap() if touch else el.click()

        def key(k, wait=300): hit('.key[data-k="%d"]' % k); p.wait_for_timeout(wait)

        def fresh():
            """memory cleared, then the same start: 1 ENTER 2 ENTER 0.5 (stack 1 2 0.5)"""
            F.evaluate("window.__VOYAGER.send({cmd:'reset'})"); p.wait_for_timeout(900)
            for k in (37, 36, 38, 36, 48, 47, 28): key(k, 200)      # 1 ENTER 2 ENTER . 0 5
            p.wait_for_timeout(500)

        def settle():
            """wait until the display has stopped changing for 0.75 s; a blank display while the
            calculator is busy (as on the real Voyagers) only counts once it has lasted 4 s"""
            hist = []
            for _ in range(80):
                now = (lcd(), ann()); hist.append(now)
                busy = (not now[0]) or 'running' in now[0] or now[0] == 'off'
                if len(hist) >= 4 and len(set(hist[-4:])) == 1 and (not busy or len(hist) >= 16):
                    return now
                p.wait_for_timeout(250)
            return hist[-1]

        golds = F.evaluate("Array.from(document.querySelectorAll('.gold[data-fk]')).map(g=>[+g.dataset.fk, g.textContent.trim()])")
        blues = F.evaluate("Array.from(document.querySelectorAll('.key')).filter(k=>k.querySelector('.blue')&&k.querySelector('.blue').textContent.trim()).map(k=>[+k.dataset.k, k.querySelector('.blue').textContent.trim()])")
        print('%s: %d gold labels, %d blue labels' % (m, len(golds), len(blues)), flush=True)
        for shift, items, sel in ((42, golds, '.gold[data-fk="%d"]'), (43, blues, '.key[data-k="%d"] .blue')):
            for k, name in items:
                fresh(); hit(sel % k); p.wait_for_timeout(600); a = settle()
                p.keyboard.press('Escape') if F.locator('.sheet.open').count() else None
                fresh(); key(shift, 250); key(k, 600); bb = settle()
                fresh(); key(shift, 250); hit(sel % k); p.wait_for_timeout(600); c = settle()
                which = 'f' if shift == 42 else 'g'
                check(tag + '%s %s %s: label tap = %s then key %s' % (m, which, name, which, bb), a == bb, (a, bb))
                check(tag + '%s %s %s: %s, then label tap = the same (no double shift)' % (m, which, name, which), c == bb, (c, bb))
        if touch: ctx.close(); continue
        F.locator('#lcd').click()
        # PC keys: F/Tab and G light the shifts, as the faceplate does
        fresh(); p.keyboard.press('F'); p.wait_for_timeout(300); a = ann(); p.keyboard.press('F'); p.wait_for_timeout(300)
        check('%s PC key F lights f' % m, 'f' in a.split(), a)
        fresh(); p.keyboard.press('Tab'); p.wait_for_timeout(300); a = ann(); p.keyboard.press('Tab'); p.wait_for_timeout(300)
        check('%s PC key Tab lights f' % m, 'f' in a.split(), a)
        fresh(); p.keyboard.press('G'); p.wait_for_timeout(300); a = ann(); p.keyboard.press('G'); p.wait_for_timeout(300)
        check('%s PC key G lights g' % m, 'g' in a.split(), a)
        fresh()
        for k in (['F', 'Space'] if m == '12c' else ['G', 'Space']): p.keyboard.press(k); p.wait_for_timeout(500)
        a = ann(); check('%s PC keys %s then Space (R/S) enter program mode' % (m, 'F' if m == '12c' else 'G'), 'PRGM' in a.split(), (a, lcd()))
        ctx.close()
    b.close()
print('\n%d/%d passed' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
