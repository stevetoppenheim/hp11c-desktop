#!/usr/bin/env python3
"""Programming, the way a person does it: every program is keyed in by clicking the faceplate
in program mode, read back with the Cards panel's listing, edited, run, and stopped.

    xvfb-run -a python3 tests/programming_test.py [11c 12c 15c]
"""
import os, re, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
D = {'0': 47, '1': 37, '2': 38, '3': 39, '4': 27, '5': 28, '6': 29, '7': 17, '8': 18, '9': 19, '.': 48}
res = []


def K(s):
    out = []
    for t in s.split():
        if t.startswith('#'): out += [D[c] for c in t[1:]]
        else: out.append(int(t))
    return out


def check(n, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '   ' + repr(info)), flush=True)


# (name, program keys, run keys, expected display, expected listing as compact key codes or None)
SCI = lambda dse: [
    ('loop with ' + ('DSE' if not dse else 'DSE I') + ' counts to 5',
     '42 21 12 #0 44 #0 #5 44 25 42 21 #2 #1 44 40 #0 42 28 ' + dse + ' 22 #2 45 #0 43 32', '32 12', '5.0000', None),
    ('subroutine: GSB D twice from C',
     '42 21 13 32 14 32 14 43 32 42 21 14 #1 40 43 32', '#10 32 13', '12.0000', None),
    ('flag test in a program: SF 1, F? 1 chooses the path',
     '42 21 15 43 27 #1 43 29 #1 22 #3 #7 43 32 42 21 #3 #9 43 32', '32 15', '9.0000', None),
    ('indirect: GTO I jumps to label 4',
     '42 21 #5 #4 44 25 22 25 42 21 #4 #8 43 32', '32 #5', '8.0000', None),
]
TESTS = {
    '11c': SCI(''), '15c': SCI('25'),
    '12c': [
        ('loop: add 1 while x ≤ 4 (x≤y and GTO)', '#1 40 #4 34 43 34 43 33 #0 #1 43 33 #0 #0', '#0 31', '5.00', None),
        ('financial program: payment from n, i, PV', '#360 11 #.5 12 33 13 #0 15 14', '#100000 31', '-599.55', None),
    ],
}
PRGM = {'11c': [43, 31], '15c': [43, 31], '12c': [42, 31]}
ZERO = {'11c': '0.0000', '15c': '0.0000', '12c': '0.00'}


def run(b, m):
    p = b.new_page(viewport={'width': 1000, 'height': 700}); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto('file://%s/dist/%s/%s.html' % (ROOT, m, NAMES[m])); p.wait_for_timeout(1500)
    p.click('#bMenu'); p.click('#speed button[data-v="0"]'); p.click('#menu [data-close]')
    lcd = lambda: p.evaluate("(document.querySelector('#lcd').getAttribute('aria-label')||'').trim()")
    ann = lambda: p.evaluate("Array.from(document.querySelectorAll('#ann span.on')).map(s=>s.textContent)")
    boxes = {}

    def press(k, hold=70):
        if k not in boxes:
            bb = p.locator('.key[data-k="%d"]' % k).bounding_box(); boxes[k] = (bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] * 0.45)
        p.mouse.move(*boxes[k]); p.mouse.down(); p.wait_for_timeout(hold); p.mouse.up(); p.wait_for_timeout(110)

    def settle(ms=800):
        last, same = None, 0
        for _ in range(1200):
            p.wait_for_timeout(50); cur = (lcd(), tuple(ann())); same = same + 1 if cur == last else 0; last = cur
            if same >= ms // 50 and cur[0] not in ('off', 'blank'): return

    def keys(s):
        for k in K(s) if isinstance(s, str) else s: press(k)
        settle()

    def listing():
        p.click('#bProgs'); p.fill('#progText', ''); p.click('#bReadProg')
        for _ in range(200):
            p.wait_for_timeout(100)
            if p.input_value('#progText') or 'empty' in p.inner_text('#toast'): break
        t = p.input_value('#progText'); p.click('#progs [data-close]'); settle(); return t

    t = m + ' programming: '
    keys('35' if m == '12c' else '43 35')
    for name, prog, run_keys, want, _ in TESTS[m]:
        keys(PRGM[m]); keys('42 33')                                   # program mode, CLEAR PRGM
        check(t + name + ': in program mode', 'PRGM' in ann(), ann())
        keys(prog); keys(PRGM[m])
        check(t + name + ': back in run mode', 'PRGM' not in ann(), ann())
        keys('35' if m == '12c' else '43 35')
        keys(run_keys); settle(1200)
        check(t + name + ': result ' + want, lcd() == want, lcd())
    # listing shows what was keyed, line by line
    lst = listing()
    check(t + 'listing reads the last program back', len([l for l in lst.splitlines() if l.strip()]) >= 3, lst[:200])
    # editing in program mode: go to a line, delete it, insert a new one
    if m == '12c':
        keys(PRGM[m]); keys('42 33 #1 40 #2 20')                   # 01 1, 02 +, 03 2, 04 ×
        keys('43 33 48 #0 #2')                                        # GTO .02 (in program mode: go to line 02)
        check(t + 'GTO . 02 goes to line 02', lcd().replace(' ', '').startswith('02-'), lcd())
        keys('#3')        # the HP-12C has no insert: keying after line 02 replaces line 03 (owner's handbook, editing)
        keys(PRGM[m]); lst = listing()
        lines = [re.sub(r'\s+', '', l) for l in lst.splitlines() if l.strip()]
        check(t + 'keying after line 02 replaces line 03, as on the 12C', lines[:4] == ['01-1', '02-40', '03-3', '04-20'], lines[:6])
        keys('#4 31'); check(t + 'edited program runs: (4 + 1) … ', lcd() not in ('', 'off'), lcd())
    else:
        keys(PRGM[m]); keys('42 33 42 21 11 #1 40 #2 20 43 32')     # LBL A, 1, +, 2, ×, RTN
        keys('22 16 #0 #0 #3' if m == '15c' else '22 48 #0 #0 #3')   # go to line 003
        check(t + 'GTO to line 003', lcd().replace(' ', '').startswith('003-'), lcd())
        keys('35')                                                    # ← deletes line 003 (+)
        check(t + '← deletes a line in program mode', lcd().replace(' ', '').startswith('002-'), lcd())
        keys('30')                                                    # insert − after line 002
        check(t + 'a new line is inserted', lcd().replace(' ', '') == '003-30', lcd())
        keys('43 21'); check(t + 'BST steps back', lcd().replace(' ', '').startswith('002-'), lcd())
        keys(PRGM[m]); keys('#10 32 11')
        check(t + 'edited program runs: (10 − 1) × 2 = 18', lcd() == '18.0000', lcd())
    # a program that never ends is stopped with R/S
    p.click('#bMenu'); p.click('#speed button[data-v="1"]'); p.click('#menu [data-close]')
    if m == '12c':
        keys(PRGM[m]); keys('42 33 #1 40 43 33 #0 #1'); keys(PRGM[m]); keys('#0 31')
    else:
        keys(PRGM[m]); keys('42 33 42 21 15 22 15'); keys(PRGM[m]); keys('32 15')
    p.wait_for_timeout(1500)
    running = lcd()
    press(31); settle(1200)
    check(t + 'R/S stops a running program (display: %s while running)' % running, lcd() not in ('off', 'blank', '') and 'running' not in lcd().lower(), lcd())
    check(t + 'no page errors', not errs, errs)
    p.close()


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    for m in sys.argv[1:] or ['11c', '12c', '15c']:
        run(b, m)
    b.close()
print('\n%d/%d passed' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
