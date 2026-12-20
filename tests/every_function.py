#!/usr/bin/env python3
"""Every function of every key, pressed with the real mouse, display read back and checked.

    xvfb-run -a python3 tests/every_function.py [11c 12c 15c]

Each line is: (what it tests, keys in key codes, expected display or a regular expression,
optional annunciators that must be lit). Key codes are row and column as printed in the
handbooks (36 = ENTER, 42 = f, 43 = g); digits are written as d0..d9, '.' is 48.
Before every test the calculator is put back to a known state the way a person would:
CLx and FIX 4 (FIX 2 on the 12C), degrees.
"""
import os, re, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
D = {'0': 47, '1': 37, '2': 38, '3': 39, '4': 27, '5': 28, '6': 29, '7': 17, '8': 18, '9': 19, '.': 48}
NUM = r'-?[\d,]+\.?\d*( -?\d\d)?'


def K(s):
    out = []
    for t in s.split():
        if t.startswith('#'): out += [D[c] for c in t[1:]]      # a number typed digit by digit
        elif t.startswith('HOLD'): out.append(-int(t[4:]))      # hold this key down while the display is read
        else: out.append(int(t))                                # a key code (row, column)
    return out


# ---------- HP-11C ----------
SCI = [  # shared by 11C and 15C (same keys); #n = a number typed digit by digit
    ('√x', '#2 11', '1.4142'), ('g x²', '#3 43 11', '9.0000'),
    ('eˣ', '#1 12', '2.7183'), ('g LN', '#10 43 12', '2.3026'),
    ('10ˣ', '#2 13', '100.0000'), ('g LOG', '#1000 43 13', '3.0000'),
    ('yˣ', '#2 36 #10 14', '1,024.0000'), ('g %', '#200 36 #15 43 14', '30.0000'),
    ('1/x', '#4 15', '0.2500'), ('g Δ%', '#50 36 #60 43 15', '20.0000'),
    ('CHS', '#5 36 16', '-5.0000'), ('g ABS', '#5 16 36 43 16', '5.0000'),
    ('7 8 9 digits', '#789 36', '789.0000'),
    ('f FIX 2', '42 17 #2 #1 36 #3 10', '0.33'), ('f SCI 2', '42 18 #2 #12345 36', r'1\.23\s+04'), ('f ENG 2', '42 19 #2 #12345 36', r'12\.3\s+03'),
    ('g RAD', '43 18', None, ['RAD']), ('g GRD', '43 19', None, ['G', 'RAD']), ('g DEG', '43 17', None, [], ['RAD']),
    ('÷', '#8 36 #2 10', '4.0000'), ('×', '#6 36 #7 20', '42.0000'), ('−', '#9 36 #4 30', '5.0000'), ('+', '#9 36 #4 40', '13.0000'),
    ('SIN', '#30 23', '0.5000'), ('g SIN⁻¹', '#.5 43 23', '30.0000'),
    ('COS', '#60 24', '0.5000'), ('g COS⁻¹', '#.5 43 24', '60.0000'),
    ('TAN', '#45 25', '1.0000'), ('g TAN⁻¹', '#1 43 25', '45.0000'),
    ('f HYP SIN', '#1 42 22 23', '1.1752'), ('g HYP⁻¹ SIN', '#1.1752011936 43 22 23', '1.0000'),
    ('EEX', '#1 26 #3 36', '1,000.0000'), ('4 5 6 digits', '#456 36', '456.0000'),
    ('STO / RCL', '#7 44 #1 #0 45 #1', '7.0000'), ('STO + (register arithmetic)', '#7 44 #2 #3 44 40 #2 45 #2', '10.0000'),
    ('R↓', '#1 36 #2 36 #3 33', '2.0000'), ('g R↑', '#1 36 #2 36 #3 36 #4 43 33', '1.0000'),
    ('x≷y', '#1 36 #2 34', '1.0000'), ('g RND', '42 17 #2 #1.234 43 34 42 17 #4', '1.2300'),
    ('←', '#123 35', '12'), ('g CLx', '#5 43 35', '0.0000'),
    ('ENTER', '#5 36', '5.0000'), ('g LSTx', '#2 36 #3 40 43 36', '3.0000'), ('f RAN #', '42 36', r'0\.\d{4}'),
    ('1 2 3 digits', '#123 36', '123.0000'),
    ('0 digit', '#0 36', '0.0000'), ('f x!', '#5 42 47', '120.0000'),
    ('• decimal point', '#1.5 36', '1.5000'),
    ('Σ+ (count)', '42 32 #1 49 #2 49 #3 49', '3.0000'), ('g x̄', '42 32 #1 49 #2 49 #3 49 43 47', '2.0000'), ('g s', '42 32 #1 49 #2 49 #3 49 43 48', '1.0000'),
    ('g Σ−', '42 32 #1 49 #2 49 #3 49 43 49', '2.0000'),
    ('f FRAC', '#3.25 42 44', '0.2500'), ('g INT', '#3.75 43 44', '3.0000'),
    ('f CLEAR Σ', '#1 49 42 32 #2 49', '1.0000'), ('f CLEAR REG', '#5 44 #1 42 34 45 #1', '0.0000'),
    ('f CLEAR PREFIX', '42 35', '0.0000'),
    ('g MEM', '43 45', r'.+'),
    ('ON (display off and on)', '41 41', '0.0000'),
]
T11 = SCI + [
    ('f π', '42 16', '3.1416'),
    ('f →R (polar to rectangular)', '#30 36 #2 42 26', '1.7321'), ('g →P', '#3 36 #4 43 26', '5.0000'),
    ('f →H.MS', '#1.5 42 38', '1.3000'), ('g →H', '#1.3 43 38', '1.5000'),
    ('f →RAD', '#180 42 39', '3.1416'), ('g →DEG', '#3.14159265 43 39', '180.0000'),
    ('f Py,x', '#5 36 #2 42 37', '20.0000'), ('g Cy,x', '#5 36 #2 43 37', '10.0000'),
    ('f L.R. (intercept)', '42 32 #1 36 #1 49 #2 36 #2 49 42 49', '0.0000'), ('f ŷ,r', '42 32 #1 36 #1 49 #2 36 #2 49 #3 42 48', '3.0000'),
    ('f x≷I then RCL I', '#5 42 27 45 25', '5.0000'), ('g SF 1, g F? 1', '43 27 #1 43 29 #1', '0.0000'), ('g CF 1', '43 28 #1', '0.0000'),
    ('f USER on', '42 45', None, ['USER']), ('f USER off', '42 45', None, [], ['USER']),
    ('f DSE (index register)', '#3 44 25 42 28 45 25', '2.0000'), ('f ISG', '#3 44 25 42 29 45 25', '4.0000'),
    ('f (i) and f x≷(i)', '#2 44 25 #9 44 #2 #0 42 23 45 #2', '0.0000'),
    ('program keys: P/R LBL GTO SST BST GSB RTN', '43 31 42 33 42 21 11 43 11 43 32 43 31 22 11 21 21 43 21 #3 32 11', '9.0000'),
    ('a test in a program (x≤y true: 2 ≤ 3)', '43 31 42 33 42 21 12 #2 42 10 #5 43 32 43 31 #3 32 12', '5.0000'), ('a test in a program (x≤y false: 2 ≤ 1)', '43 31 42 33 42 21 12 #2 42 10 #5 43 32 43 31 #1 32 12', '2.0000'),
    ('f PSE in a program', '43 31 42 33 42 21 13 42 31 43 32 43 31 #7 32 13', '7.0000'),
]
T15 = SCI + [
    ('g π', '43 26', '3.1416'),
    ('f →R', '#30 36 #2 42 37', '1.7321'), ('g →P', '#3 36 #4 43 37', '5.0000'),
    ('f →H.MS', '#1.5 42 38', '1.3000'), ('g →H', '#1.3 43 38', '1.5000'),
    ('f →RAD', '#180 42 39', '3.1416'), ('g →DEG', '#3.14159265 43 39', '180.0000'),
    ('f Py,x', '#5 36 #2 42 40', '20.0000'), ('g Cy,x', '#5 36 #2 43 40', '10.0000'),
    ('f L.R.', '42 32 #1 36 #1 49 #2 36 #2 49 42 49', '0.0000'), ('f ŷ,r', '42 32 #1 36 #1 49 #2 36 #2 49 #3 42 48', '3.0000'),
    ('g SF 1, g F? 1', '43 27 #1 43 29 #1', '0.0000'), ('g CF 1', '43 28 #1', '0.0000'),
    ('f USER on', '42 45', None, ['USER']), ('f USER off', '42 45', None, [], ['USER']),
    ('f DSE I', '#3 44 25 42 28 25 45 25', '2.0000'), ('f ISG I', '#3 44 25 42 29 25 45 25', '4.0000'),
    ('f x≷ (exchange with a register)', '#5 44 #1 #9 42 27 #1 45 #1', '9.0000'),
    ('f I and f Re≷Im (complex)', '#3 36 #4 42 25 42 30', '4.0000', ['C']), ('g ABS in complex mode', '#3 36 #4 42 25 43 16', '5.0000', ['C']),
    ('g CF 8 (leave complex mode)', '43 28 #8', None, [], ['C']),
    ('f DIM, f MATRIX, STO A, RCL A', '#2 36 42 23 11 42 16 #1 #5 44 11 42 16 #1 45 11', '5.0000'),
    ('f MATRIX 0 (clear matrices)', '42 16 #0', None),
    ('f SOLVE', '43 31 42 33 42 21 #1 43 11 #2 30 43 32 43 31 #1 36 #2 42 10 #1', '1.4142'),
    ('f ∫', '43 31 42 33 42 21 #2 43 11 43 32 43 31 #0 36 #3 42 20 #2', '9.0000'),
    ('f RESULT', '42 26', r'.+'),
    ('g TEST in a program (x≠0)', '43 31 42 33 42 21 11 #1 43 30 #0 #5 43 32 43 31 32 11', '5.0000'),
    ('program keys: P/R LBL GTO SST BST GSB RTN', '43 31 42 33 42 21 11 43 11 43 32 43 31 22 11 21 21 43 21 #3 32 11', '9.0000'),
    ('f PSE in a program', '43 31 42 33 42 21 12 42 31 43 32 43 31 #7 32 12', '7.0000'),
]
T12 = [
    ('n', '#360 11', '360.00'), ('i', '#.5 12', '0.50'), ('PV', '#100000 13', '100,000.00'),
    ('PMT (solve)', '#360 11 #.5 12 #100000 13 #0 15 14', '-599.55'),
    ('FV (solve)', '#12 11 #1 12 #0 13 #100 16 14 15', '1,268.25'),
    ('i (solve)', '#360 11 #100000 13 #599.55 16 14 #0 15 12', '0.50'),
    ('n (solve)', '#.5 12 #100000 13 #599.55 16 14 #0 15 11', '360.00'),
    ('PV (solve)', '#360 11 #.5 12 #599.55 16 14 #0 15 13', r'99,999\.\d\d|100,000\.00'),
    ('g 12×', '#30 43 11', '360.00'), ('g 12÷', '#6 43 12', '0.50'),
    ('f AMORT', '42 34 #360 11 #.5 12 #100000 13 #0 15 14 42 14 #12 42 11', r'-5,9\d\d\.\d\d'),
    ('f INT', '42 34 #60 11 #7 12 #450 16 13 42 12', r'-?5\.25'),
    ('g CF0, g CFj, g Nj, f NPV', '#10 12 #1000 16 43 13 #600 43 14 #600 43 14 42 13', '41.32'),
    ('f IRR', '#1000 16 43 13 #600 43 14 #2 43 15 42 15', '13.07'),
    ('f RND', '#1.23456 42 14 42 #4', r'1\.2300'),
    ('CHS', '#5 36 16', '-5.00'), ('g DATE (3 June 2026 + 30 days = 3 July, a Friday)', '43 28 #6.032026 36 #30 43 16', r'7[.,]03[.,]2026\s+5'),
    ('7 8 9 digits', '#789 36', '789.00'),
    ('g BEG', '43 17', None, ['BEGIN']), ('g END', '43 18', None, [], ['BEGIN']),
    ('g MEM (shown while the key is held)', '43 HOLD19', r'P-\s*\d+\s*r-\s*\d+'),
    ('÷', '#8 36 #2 10', '4.00'),
    ('yˣ', '#2 36 #10 21', '1,024.00'), ('g √x', '#2 43 21', '1.41'),
    ('f PRICE (bond: 8.25% yield, 6.75% coupon)', '43 28 #8.25 12 #6.75 14 #4.282026 36 #6.042032 42 21', r'\d\d\.\d\d'),
    ('f YTM (bond: price 88.375, 6.75% coupon)', '43 28 #88.375 13 #6.75 14 #4.282026 36 #6.042032 42 22', r'\d+\.\d\d'),
    ('1/x', '#4 22', '0.25'), ('g eˣ', '#1 43 22', '2.72'),
    ('%T', '#200 36 #50 23', '25.00'), ('g LN', '#10 43 23', '2.30'),
    ('f SL (depreciation)', '#1000 13 #0 15 #5 11 #1 42 23', '200.00'),
    ('Δ%', '#50 36 #60 24', '20.00'), ('g FRAC', '#3.25 43 24', '0.25'),
    ('f SOYD', '#1000 13 #0 15 #5 11 #1 42 24', '333.33'),
    ('%', '#200 36 #15 25', '30.00'), ('g INTG', '#3.75 43 25', '3.00'),
    ('f DB', '#1000 13 #0 15 #5 11 #200 12 #1 42 25', '400.00'),
    ('EEX', '#1 26 #3 36', '1,000.00'), ('g ΔDYS', '43 28 #6.032026 36 #12.252026 43 26', '205.00'),
    ('4 5 6 digits', '#456 36', '456.00'), ('g D.MY', '43 27', None, ['D.MY']), ('g M.DY', '43 28', None, [], ['D.MY']),
    ('g x̄w (weighted mean)', '42 32 #10 36 #2 49 #20 36 #1 49 43 29', '13.33'),
    ('×', '#6 36 #7 20', '42.00'), ('−', '#9 36 #4 30', '5.00'), ('+', '#9 36 #4 40', '13.00'),
    ('R/S and f P/R (program)', '42 31 42 33 20 42 31 #6 36 #7 31', '42.00'),
    ('g PSE in a program', '42 31 42 33 43 31 20 42 31 #6 36 #7 31', '42.00'),
    ('SST / g BST in program mode', '42 31 42 33 20 40 32 32 43 32 42 31', '0.00'),
    ('R↓', '#1 36 #2 36 #3 33', '2.00'), ('g GTO 00', '43 33 48 #00', '0.00'),
    ('x≷y', '#1 36 #2 34', '1.00'), ('g x≤y in a program', '42 31 42 33 43 34 #5 42 31 #2 36 #1 31', r'.+'),
    ('CLx', '#5 35', '0.00'), ('g x=0 in a program', '42 31 42 33 43 35 #7 42 31 #0 31', r'.+'),
    ('ENTER', '#5 36', '5.00'), ('g LSTx', '#2 36 #3 40 43 36', '3.00'),
    ('1 2 3 digits', '#123 36', '123.00'),
    ('g x̂,r', '42 32 #1 36 #1 49 #2 36 #2 49 #3 43 37', '3.00'), ('g ŷ,r', '42 32 #1 36 #1 49 #2 36 #2 49 #3 43 38', '3.00'),
    ('g n!', '#5 43 39', '120.00'),
    ('STO / RCL', '#7 44 #1 #0 45 #1', '7.00'), ('STO + (register arithmetic)', '#7 44 #2 #3 44 40 #2 45 #2', '10.00'),
    ('0 digit', '#0 36', '0.00'), ('g x̄', '42 32 #1 49 #2 49 #3 49 43 47', '2.00'),
    ('• decimal point', '#1.5 36', '1.50'), ('g s', '42 32 #1 49 #2 49 #3 49 43 48', '1.00'),
    ('Σ+', '42 32 #1 49 #2 49 #3 49', '3.00'), ('g Σ−', '42 32 #1 49 #2 49 #3 49 43 49', '2.00'),
    ('f CLEAR Σ', '#1 49 42 32 #2 49', '1.00'), ('f CLEAR FIN', '#360 11 42 34 45 11', '0.00'),
    ('f CLEAR REG', '#5 44 #1 42 35 45 #1', '0.00'), ('f CLEAR PREFIX', '42 36', '0.00'),
    ('f 4 (four decimal places)', '42 #4 #1 36 #3 10 42 #2', '0.33'),
    ('ON (display off and on)', '41 41', '0.00'),
]
TABLES = {'11c': T11, '12c': T12, '15c': T15}
RESET = {'11c': '43 35 42 17 #4 43 17 43 28 #1', '15c': '43 35 42 17 #4 43 17 43 28 #8', '12c': '35 42 #2'}


def main():
    models = sys.argv[1:] or ['11c', '12c', '15c']
    total = fails = 0
    report = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        for m in models:
            p = b.new_page(viewport={'width': 1000, 'height': 640})
            errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
            p.goto('file://%s/dist/%s/%s.html' % (ROOT, m, NAMES[m])); p.wait_for_timeout(1500)
            lcd = lambda: p.evaluate("(document.querySelector('#lcd').getAttribute('aria-label')||'').trim()")
            ann = lambda: p.evaluate("Array.from(document.querySelectorAll('#ann span.on')).map(s=>s.textContent)")
            # Settings > Speed > Max, as a person would set it, so long functions finish quickly
            p.click('#bMenu'); p.click('#speed button[data-v="0"]'); p.click('#menu [data-close]'); p.wait_for_timeout(300)
            boxes = {}
            def press(k):
                if k not in boxes:
                    bb = p.locator('.key[data-k="%d"]' % k).bounding_box(); boxes[k] = (bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] * 0.45)
                x, y = boxes[k]
                p.mouse.move(x, y); p.mouse.down(); p.wait_for_timeout(70); p.mouse.up(); p.wait_for_timeout(110)
            def settle():
                # wait until the display has been steady for 0.8 s and is not blanked by a running calculation
                last, same = None, 0
                for _ in range(600):
                    p.wait_for_timeout(50)
                    cur = (lcd(), tuple(ann()))
                    same = same + 1 if cur == last else 0
                    last = cur
                    if same >= 16 and cur[0] not in ('off', 'blank'): return
            for row in TABLES[m]:
                name, keys, want = row[0], row[1], row[2]
                on = row[3] if len(row) > 3 else []; off = row[4] if len(row) > 4 else []
                for k in K(RESET[m]): press(k)
                settle()
                held = None
                for k in K(keys):
                    if k < 0:
                        held = -k; bb = p.locator('.key[data-k="%d"]' % held).bounding_box()
                        p.mouse.move(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] * 0.45); p.mouse.down(); p.wait_for_timeout(900)
                    else: press(k)
                if not held: settle()
                got, a = lcd(), ann()
                if held: p.mouse.up(); settle()
                ok = True
                if want is not None:
                    ok = (got == want) if not any(c in want for c in '\\|()[]+*?') else bool(re.fullmatch(want, got))
                ok = ok and all(x in a for x in on) and not any(x in a for x in off) and 'Error' not in got
                total += 1; fails += 0 if ok else 1
                line = '%s %s  %-46s -> %-18s %s' % ('PASS' if ok else 'FAIL', m, name, repr(got), ' '.join(a))
                print(line + ('' if ok else '   expected %s %s  raw %s' % (want, on, p.evaluate('window.__VOYAGER.raw'))), flush=True)
                report.append(line)
            print('%s page errors: %s' % (m, errs or 'none'))
            p.close()
        b.close()
    open('/tmp/every_function_report.txt', 'w').write('\n'.join(report))
    print('\n%d/%d passed' % (total - fails, total))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
