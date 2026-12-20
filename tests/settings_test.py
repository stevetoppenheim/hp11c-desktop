#!/usr/bin/env python3
"""The settings a person changes on the HP-11C, 12C and 15C, as the collection standard requires of every
calculator: Key click (mouse, touch, PC keyboard; off; kept after a reload) and Theme (Dark, kept, Light, System),
plus Escape closing Settings.        xvfb-run -a python3 tests/settings_test.py [11c 12c 15c]"""
import os, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
fails, total = [], 0


def check(what, ok, detail=''):
    global total
    total += 1
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else '  -> %r' % (detail,)), flush=True)
    if not ok: fails.append(what)


COUNT_CLICKS = """window.__clicks = 0; const _AC = window.AudioContext || window.webkitAudioContext;
  const _co = _AC.prototype.createOscillator;
  _AC.prototype.createOscillator = function () { const o = _co.call(this); const _st = o.start.bind(o);
    o.start = (t) => { if (o.frequency.value === 2200) window.__clicks++; return _st(t); }; return o; };"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    for m in sys.argv[1:] or ['11c', '12c', '15c']:
        url = 'file://%s/dist/%s/%s.html' % (ROOT, m, NAMES[m])
        ctx = b.new_context(viewport={'width': 1000, 'height': 700}); ctx.add_init_script(COUNT_CLICKS)
        p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
        p.goto(url); p.wait_for_timeout(1500)
        clicks = lambda: p.evaluate('window.__clicks')
        sw = lambda: p.evaluate("document.querySelector('#swSound').getAttribute('aria-checked')")
        c0 = clicks(); p.locator('.key[data-k="17"]').click(); p.wait_for_timeout(300)
        check(m + ' Key click: a mouse click on a key clicks', clicks() - c0 == 1, clicks() - c0)
        el = p.locator('.key[data-k="18"]'); c0 = clicks()
        el.dispatch_event('pointerdown', {'pointerId': 2, 'pointerType': 'touch', 'isPrimary': True, 'bubbles': True})
        el.dispatch_event('pointerup', {'pointerId': 2, 'pointerType': 'touch', 'isPrimary': True, 'bubbles': True}); p.wait_for_timeout(300)
        check(m + ' Key click: a touch on a key clicks', clicks() - c0 == 1, clicks() - c0)
        c0 = clicks(); p.keyboard.press('9'); p.wait_for_timeout(300)
        check(m + ' Key click: a PC keypress clicks', clicks() - c0 == 1, clicks() - c0)
        p.locator('#bMenu').click(); p.wait_for_timeout(300)
        check(m + ' Key click is on by default and shown on in Settings', sw() == 'true', sw())
        p.locator('#swSound').click(); p.keyboard.press('Escape'); p.wait_for_timeout(300)
        check(m + ' Escape closes Settings', p.evaluate("!document.querySelector('.sheet.open')"))
        c0 = clicks(); p.locator('.key[data-k="17"]').click(); p.keyboard.press('2'); p.wait_for_timeout(300)
        check(m + ' Key click off: no click from the mouse or the PC keyboard', clicks() == c0, clicks() - c0)
        p.reload(); p.wait_for_timeout(1500); p.locator('#bMenu').click(); p.wait_for_timeout(300)
        check(m + ' Key click off is kept after a reload', sw() == 'false', sw())
        p.locator('#swSound').click(); p.wait_for_timeout(200)
        p.locator('#theme button[data-v="dark"]').click(); p.wait_for_timeout(300)
        theme = lambda: p.evaluate('document.documentElement.dataset.theme')
        check(m + ' Theme: Dark', theme() == 'dark', theme())
        p.reload(); p.wait_for_timeout(1500)
        check(m + ' Theme: Dark is kept after a reload', theme() == 'dark', theme())
        p.locator('#bMenu').click(); p.wait_for_timeout(300); p.locator('#theme button[data-v="light"]').click(); p.wait_for_timeout(300)
        check(m + ' Theme: Light', theme() == 'light', theme())
        p.locator('#theme button[data-v=""]').click(); p.wait_for_timeout(300)
        check(m + ' Theme: System follows the computer again', theme() in (None, ''), theme())
        check(m + ' no page errors', not errs, errs)
        ctx.close()
    b.close()
print('RESULT', 'FAIL' if fails else 'PASS', total, 'checks,', len(fails), 'failures')
sys.exit(1 if fails else 0)
