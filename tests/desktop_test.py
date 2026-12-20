#!/usr/bin/env python3
"""Working with Excel and Word on the HP-11C, HP-12C and HP-15C, as a US computer and as a German one (1.0.2):
what Excel and Word put on the clipboard pastes as the right number (currency, separators, accounting negatives,
the Unicode minus, a trailing minus); Ctrl+C gives the computer's own format; a block of Excel cells goes into the
data registers R0, R1...; a paste is a new number; the paper tape prints numbers, functions and results and copies
as text; the Settings switch gives plain numbers.
    xvfb-run -a python3 tests/desktop_test.py [11c 12c 15c]"""
import os, sys, tempfile, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = sys.argv[1:] or ['11c', '12c', '15c']
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
fails, total = [], [0]


def check(what, ok, detail=''):
    total[0] += 1
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else '  -> %r' % (detail,)), flush=True)
    if not ok: fails.append(what)


CASES = {
    'en-US': [('$1,234.50', '1234.5'), ('(12.5)', '-12.5'), ('(1,234.50)', '-1234.5'), ('\u221212.5', '-12.5'), ('12.50-', '-12.5'), ('1,234,567.25', '1234567.25'),
              (' 42 ', '42'), ('1.5E-3', '0.0015'), ('\u00a0\u20ac\u00a07\u00a0', '7')],
    'de-DE': [('1.234,56', '1234.56'), ('\u20ac 1.234,50', '1234.5'), ('1.234,50 \u20ac', '1234.5'), ('-0,25', '-0.25'), ('(12,5)', '-12.5'), ('1,5', '1.5'), ('1.234.567', '1234567')],
}
COPY = {'en-US': '1234.5', 'de-DE': '1234,5'}

with sync_playwright() as pw:
  for m in MODELS:
    URL = 'file://%s/dist/%s/%s.html' % (ROOT, m, NAMES[m])
    for loc in ('en-US', 'de-DE'):
        ctx = pw.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', headless=False, locale=loc,
                                                    accept_downloads=True, viewport={'width': 1400, 'height': 900})
        ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
        p = ctx.pages[0]; errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
        p.goto(URL); time.sleep(2.5)
        X = lambda: p.evaluate("(document.querySelector('#rX') || {}).textContent || ''").strip()
        def wait(fn, s=8):
            t0 = time.time()
            while time.time() - t0 < s:
                if fn(): return True
                time.sleep(0.15)
            return fn()
        p.locator('#bStack').click(); time.sleep(0.5)
        def paste(text):
            p.evaluate("t => navigator.clipboard.writeText(t)", text); p.locator('#lcd').click(); p.keyboard.press('Control+v'); time.sleep(1.4)
        def copy():
            p.evaluate("navigator.clipboard.writeText('')"); p.locator('#lcd').click(); p.keyboard.press('Control+c'); time.sleep(0.6)
            return p.evaluate("navigator.clipboard.readText()")
        tag = NAMES[m] + ' ' + loc + ': '
        for text, want in CASES[loc]:
            paste(text); check(tag + 'paste %r gives %s, a new number each time' % (text, want), wait(lambda: X() == want, 5), X())
        p.locator('#lcd').click(); p.keyboard.press('Enter'); p.keyboard.press('Escape'); time.sleep(0.3); p.keyboard.type('12'); paste('5')
        check(tag + 'a paste after typing 12 is a new number: X = 5', wait(lambda: X() == '5', 5), X())
        p.locator('#lcd').click(); p.keyboard.press('x'); time.sleep(0.6)
        check(tag + '... and the 12 typed went up to Y', wait(lambda: X() == '12', 5), X())
        paste('1234.5' if loc == 'en-US' else '1234,5')
        check(tag + 'Ctrl+C copies X as Excel here writes it (%s)' % COPY[loc], copy() == COPY[loc], copy())
        p.evaluate("navigator.clipboard.writeText('')"); p.locator('#stack .cp[data-r="X"]').click(); time.sleep(0.6)
        check(tag + 'the stack panel copy button copies X the same way', p.evaluate("navigator.clipboard.readText()") == COPY[loc], p.evaluate("navigator.clipboard.readText()"))
        p.locator('#bMenu').click(); p.locator('#swLocal').click(); p.locator('#menu [data-close]').first.click(); time.sleep(0.3)
        check(tag + "with the format switch off, Ctrl+C gives the calculator's own 1234.5", copy() == '1234.5', copy())
        p.locator('#bMenu').click(); p.locator('#swLocal').click(); p.locator('#menu [data-close]').first.click(); time.sleep(0.3)
        paste(('1.5\t2\r\n3\t-4.25\r\n') if loc == 'en-US' else ('1,5\t2\r\n3\t-4,25\r\n')); time.sleep(3)
        got = []
        for r in '0123':
            p.locator('#lcd').click(); p.keyboard.press('r'); p.keyboard.press(r); time.sleep(0.8); got.append(X())
        check(tag + 'a block of 4 Excel cells went into R0 to R3', got == ['1.5', '2', '3', '-4.25'], got)
        # the paper tape
        p.locator('#bTape').click(); time.sleep(0.3); p.locator('#bPrClear').click()
        p.locator('#lcd').click()
        for k in ['1', '2', 'Enter', '3', '+']: p.keyboard.press(k); time.sleep(0.4)
        time.sleep(1.5)
        tape = p.evaluate("document.querySelector('#paper').textContent")
        res = '15.00' if m == '12c' else '15.0000'
        check(tag + 'the tape prints 12 ENTER, 3 +, and the result %s ***' % res, 'ENTER' in tape and '+' in tape and res + '  ***' in tape, tape)
        p.locator('#bPrCopy').click(); time.sleep(0.5)
        check(tag + 'the tape copies as text', res + '  ***' in p.evaluate("navigator.clipboard.readText()"), p.evaluate("navigator.clipboard.readText()"))
        check(tag + 'no page errors', not errs, errs[:3])
        ctx.close()
  print('RESULT', 'FAIL' if fails else 'PASS', '%d checks, %d failures' % (total[0], len(fails)), flush=True)
  os._exit(1 if fails else 0)
