#!/usr/bin/env python3
"""Usage audit: each calculator used the way its owners use it, with examples of the kind in its Owner's Handbook,
every key clicked with the real mouse on the faceplate, every answer checked against an independent calculation.

  HP-12C: a mortgage payment (12x, 12/, PV, PMT); the first year's amortization (AMORT: interest, principal,
          balance); NPV and IRR from cash flows (CF0, CFj); straight-line depreciation (SL); dates (DATE, days
          between, in M.DY and D.MY); %T and delta %; statistics (mean, s); a bond's price, accrued interest and yield (PRICE,
          YTM); SOYD and declining-balance depreciation; a program with a counted loop (STO +, x=0, GTO).
  HP-11C: a program with labels A and B run from their keys, an ISG loop on I, x-squared and INT, register
          arithmetic; hyperbolics, factorial, permutations and combinations, H.MS; statistics, L.R., y-hat and r.
  HP-15C: SOLVE and integrate on a program; a 2x2 matrix keyed into A, its determinant, and a linear system
          A x = B solved by matrix division; complex numbers (ABS);
          an ISG loop on I in a program.
    xvfb-run -a python3 tests/usage_test.py [11c 12c 15c]"""
import os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
D = {'0': 47, '1': 37, '2': 38, '3': 39, '4': 27, '5': 28, '6': 29, '7': 17, '8': 18, '9': 19, '.': 48}
res, fails = [], []


def K(s):
    out = []
    for t in s.split():
        if t.startswith('#'): out += [D[c] for c in t[1:]]
        else: out.append(int(t))
    return out


def check(n, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '   ' + repr(info)), flush=True)
    if not ok: fails.append(n)


def close(a, b, tol):
    try: return abs(float(a) - b) <= tol
    except Exception: return False


# (what, keys, register to read, expected value, tolerance)   keys: calculator key codes; #digits
USE = {
  '12c': [
    ('mortgage payment: 30 g 12x, 6.5 g 12/, 200000 PV, PMT = -1,264.14', 'f 34 #30 43 11 #6.5 43 12 #200000 13 14', 'X', -1264.136047, 0.000002),
    ('the first year amortized: 12 f AMORT = interest -12,934.18', '#12 42 11', 'X', -12934.18, 0.001),
    ('... x<>y: principal -2,235.50', '34', 'X', -2235.50, 0.001),
    ('... RCL PV: the balance left, 197,764.50', '45 13', 'X', 197764.50, 0.001),
    ('NPV: CF0 -1000, CFj 500 three times (Nj), i 10 = 243.43', 'f 34 #1000 16 43 13 #500 43 14 #3 43 15 #10 12 42 13', 'X', 243.425995, 0.00001),
    ('IRR of the same cash flows = 23.38 %', '42 15', 'X', 23.375193, 0.00001),
    ('straight-line depreciation: 10000 PV, 500 FV, 5 n, year 1 f SL = 1,900.00', 'f 34 #10000 13 #500 15 #5 11 #1 42 23', 'X', 1900.0, 0.0001),
    ('days between 18 Dec 2026 and 1 Jan 2027 (M.DY): 14', '43 28 #12.182026 36 #1.012027 43 26', 'X', 14.0, 0.0001),
    ('the date 30 days after 18 Dec 2026: 1.172027 (17 Jan 2027)', '#12.182026 36 #30 43 16', 'X', 1.172027, 0.0000001),
    ('the same in D.MY (as in Europe): g D.MY, 18.122026 ENTER 1.012027 g DYS = 14; g M.DY back', '43 27 #18.122026 36 #1.012027 43 26 43 28', 'X', 14.0, 0.0001),
    ('... and 30 days after 18.122026 in D.MY: 17.012027', '43 27 #18.122026 36 #30 43 16 43 28', 'X', 17.012027, 0.0000001),
    ('%T: 50 is 25 % of 200', '#200 36 #50 23', 'X', 25.0, 0.0001),
    ('delta %: from 50 to 60 is +20 %', '#50 36 #60 24', 'X', 20.0, 0.0001),
    ('statistics: f CLEAR Sigma, then 2, 4, 6 with Sigma+, mean = 4', '42 32 #2 49 #4 49 #6 49 43 47', 'X', 4.0, 0.0001),
    ('... standard deviation s = 2', '43 48', 'X', 2.0, 0.0001),
    ('a bond: yield 8.25 %, coupon 6.75 %, bought 28 Apr 2004, due 4 Jun 2018: f PRICE = 87.62', 'f 34 #8.25 12 #6.75 14 #4.282004 36 #6.042018 42 21', 'X', 87.622106, 0.00001),
    ('... x<>y: the interest accrued since the last coupon, 2.69', '34', 'X', 2.692623, 0.00001),
    ('... and back from that price: 87.622106 PV, f YTM = 8.25 %', '#87.622106 13 #4.282004 36 #6.042018 42 22', 'X', 8.25, 0.00001),
    ('sum-of-the-years-digits: 10000 PV, 500 FV, 5 n, year 3 f SOYD = 1,900.00', 'f 34 #10000 13 #500 15 #5 11 #3 42 24', 'X', 1900.0, 0.0001),
    ('... x<>y: left to depreciate after year 3, 1,900.00', '34', 'X', 1900.0, 0.0001),
    ('declining balance at 200 %: 10000 PV, 500 FV, 5 n, 200 i, year 1 f DB = 4,000.00', 'f 34 #10000 13 #500 15 #5 11 #200 12 #1 42 25', 'X', 4000.0, 0.0001),
    ('a program with a loop (f CLEAR PRGM, then STO, STO +, g x=0, g GTO): the squares of 1 to 10 add to 385',
     'P 42 33 44 #0 #0 44 #1 45 #0 36 20 44 40 #1 45 #0 #1 30 44 #0 43 35 43 33 #15 43 33 #04 45 #1 P 43 33 #00 #10 31', 'X', 385.0, 1e-9),
  ],
  '11c': [
    ('program SQ (labels A and B): A squares, B halves; 7 f A = 49', 'P 42 21 11 43 11 43 32 42 21 12 #2 10 43 32 P #7 42 11', 'X', 49.0, 1e-9),
    ('... 9 f B = 4.5', '#9 42 12', 'X', 4.5, 1e-9),
    ('program C: an ISG loop on I adds the squares of 1 to 10 = 385', 'P 42 21 13 #0 44 #0 #1.010 44 25 42 21 #1 45 25 43 44 43 11 44 40 #0 42 29 22 #1 45 #0 43 32 P 42 13', 'X', 385.0, 1e-9),
    ('hyperbolic sine: 1 f HYP SIN = 1.175201194', '#1 42 22 23', 'X', 1.175201194, 1e-9),
    ('factorial: 5 f x! = 120', '#5 42 47', 'X', 120.0, 1e-9),
    ('permutations: 5 ENTER 2 f Py,x = 20', '#5 36 #2 42 37', 'X', 20.0, 1e-9),
    ('combinations: 5 ENTER 2 g Cy,x = 10', '#5 36 #2 43 37', 'X', 10.0, 1e-9),
    ('hours to H.MS: 1.5 f ->H.MS = 1.3', '#1.5 42 38', 'X', 1.3, 1e-9),
    ('statistics: points (1,2), (2,4), (3,6) with Sigma+, mean of x = 2', 'f 34 #2 36 #1 49 #4 36 #2 49 #6 36 #3 49 43 47', 'X', 2.0, 1e-9),
    ('... linear regression (f L.R.): slope 2', '42 49 34', 'X', 2.0, 1e-9),
    ('... estimate y at x = 4 (f y-hat,r) = 8', '#4 42 48', 'X', 8.0, 1e-9),
    ('... x<>y: the correlation r = 1', '34', 'X', 1.0, 1e-9),
  ],
  '15c': [
    ('SOLVE on program A (x^2 - 2) from 1 and 2: the root 1.414213562', 'P 42 21 11 43 11 #2 30 43 32 P #1 36 #2 42 10 11', 'X', 1.414213562, 1e-8),
    ('integrate program B (x^2) from 0 to 3 = 9', 'P 42 21 12 43 11 43 32 P #0 36 #3 42 20 12', 'X', 9.0, 1e-6),
    ('a matrix: 2 ENTER 2 f DIM A, f MATRIX 1, USER, 1 2 3 4 STO A; RCL MATRIX A, f MATRIX 9 = determinant -2',
     '#2 36 #2 42 23 11 42 16 #1 42 45 #1 44 11 #2 44 11 #3 44 11 #4 44 11 42 45 45 16 11 42 16 #9', 'X', -2.0, 1e-9),
    ('a linear system A x = B, B = (5, 6): 2 ENTER 1 f DIM B, USER, 5 STO B, 6 STO B; f RESULT C, RCL MATRIX B, RCL MATRIX A, divide; RCL C = -4',
     '#2 36 #1 42 23 12 42 16 #1 42 45 #5 44 12 #6 44 12 42 26 13 45 16 12 45 16 11 10 42 16 #1 45 13', 'X', -4.0, 1e-8),
    ('... RCL C again: 4.5; USER off', '45 13 42 45', 'X', 4.5, 1e-8),
    ('complex numbers: 3 ENTER 4 f I, g ABS = 5', '42 16 #0 #3 36 #4 42 25 43 16', 'X', 5.0, 1e-9),
    ('program C: an ISG loop on I adds the squares of 1 to 10 = 385',
     'P 42 21 13 #0 44 #0 #1.010 44 25 42 21 #1 45 25 43 44 43 11 44 40 #0 42 29 25 22 #1 45 #0 43 32 P 42 13', 'X', 385.0, 1e-9),
  ],
}
PRGM = {'11c': [43, 31], '15c': [43, 31], '12c': [42, 31]}
CLEAR = {'11c': '42 34', '15c': '42 34', '12c': '42 34'}      # f REG on the 11C and 15C; f FIN on the 12C (34 is x<>y)

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=False)
    for m in (sys.argv[1:] or ['11c', '12c', '15c']):
        p = b.new_page(viewport={'width': 1100, 'height': 760}); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
        p.goto('file://%s/dist/%s/%s.html' % (ROOT, m, NAMES[m])); p.wait_for_timeout(1800)
        p.click('#bStack'); p.wait_for_timeout(300)
        reg = lambda r: p.evaluate("r => (document.querySelector('#r' + r) || {}).textContent || ''", r).strip()
        ann = lambda: p.evaluate("Array.from(document.querySelectorAll('#ann span.on')).map(s=>s.textContent)")
        boxes = {}

        def press(k, hold=70):
            if k not in boxes:
                bb = p.locator('.key[data-k="%d"]' % k).bounding_box(); boxes[k] = (bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] * 0.45)
            p.mouse.move(*boxes[k]); p.mouse.down(); p.wait_for_timeout(hold); p.mouse.up(); p.wait_for_timeout(120)

        lcd = lambda: p.evaluate("document.querySelector('#lcd').getAttribute('aria-label')||''")
        def settle(sec=30):                # until the display is back (the 12C blanks it while it computes) and still
            last, same = None, 0
            for _ in range(int(sec * 20)):
                p.wait_for_timeout(50); cur = (reg('X'), tuple(ann()), lcd()); same = same + 1 if cur == last else 0; last = cur
                if same >= 16 and cur[2] not in ('off', 'blank', '') and 'running' not in cur[2].lower(): return

        tag = NAMES[m] + ': '
        cases = USE[m] if not os.environ.get('ONLY') else [c for i, c in enumerate(USE[m]) if str(i) in os.environ['ONLY'].split(',')]
        for what, keys, r, want, tol in cases:
            for t in keys.split():
                if t == 'P': press(PRGM[m][0]); press(PRGM[m][1])
                elif t == 'f': [press(k) for k in K(CLEAR[m])]
                else: [press(k) for k in K(t)]
            settle()
            v = reg(r)
            check(tag + what, close(v, want, tol), (v, p.evaluate("document.querySelector('#lcd').getAttribute('aria-label')")))
        check(tag + 'no page errors', not errs, errs[:3])
        p.close()
    b.close()
print('RESULT', 'FAIL' if fails else 'PASS', '%d checks, %d failures' % (len(res), len(fails)), flush=True)
os._exit(1 if fails else 0)
