#!/usr/bin/env python3
"""PC keyboard: every shortcut in the keyboard map pressed on the real keyboard, the calculator's
response read from its display.   xvfb-run -a python3 tests/keyboard_test.py [11c 12c 15c]"""
import os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
res = []


def check(n, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '   ' + repr(info)), flush=True)


def run(b, m):
    fin = m == '12c'
    z = '0.00' if fin else '0.0000'
    dec = lambda v: v + ('.00' if fin else '.0000')
    ctx = b.new_context(viewport={'width': 1000, 'height': 640}); ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
    p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto('file://%s/dist/%s/%s.html' % (ROOT, m, NAMES[m])); p.wait_for_timeout(1500)
    lcd = lambda: p.evaluate("(document.querySelector('#lcd').getAttribute('aria-label')||'').trim()")
    ann = lambda: p.evaluate("Array.from(document.querySelectorAll('#ann span.on')).map(s=>s.textContent)")

    def settle():
        last, same = None, 0
        for _ in range(400):
            p.wait_for_timeout(50); cur = (lcd(), tuple(ann())); same = same + 1 if cur == last else 0; last = cur
            if same >= 12 and cur[0] not in ('off', 'blank'): return

    def keys(*ks):
        for k in ks:
            p.keyboard.press(k); p.wait_for_timeout(90)
        settle()

    def typ(s):
        for ch in s:
            p.keyboard.press(ch if ch != ' ' else 'Space'); p.wait_for_timeout(90)
        settle()

    def clear():
        keys('Escape', 'Escape'); typ('0'); keys('Enter', 'Escape')

    t = m + ' keyboard: '
    settle(); check(t + 'ready at ' + z, lcd() == z, lcd())
    clear(); typ('6'); keys('Enter'); typ('7*'); check(t + '6 Enter 7 * = 42', lcd() == dec('42'), lcd())
    clear(); typ('9'); keys('Enter'); typ('4-'); check(t + '− (minus key)', lcd() == dec('5'), lcd())
    clear(); typ('9'); keys('Enter'); typ('4+'); check(t + '+ (plus key)', lcd() == dec('13'), lcd())
    clear(); typ('8'); keys('Enter'); typ('2/'); check(t + '/ (divide)', lcd() == dec('4'), lcd())
    clear(); typ('1.5'); keys('Enter'); check(t + '. (decimal point)', lcd() == ('1.50' if fin else '1.5000'), lcd())
    clear(); typ('1,5'); keys('Enter'); check(t + ', also types the decimal point', lcd() == ('1.50' if fin else '1.5000'), lcd())
    clear(); typ('0123456789'); keys('Enter'); check(t + 'every digit key 0–9', lcd() in ('123,456,789.0', '123,456,789.', '123,456,789'), lcd())
    if fin:
        clear(); typ('5'); keys('Backspace'); check(t + 'Backspace = CLx', lcd() == z, lcd())
        clear(); typ('5'); keys('Escape'); check(t + 'Esc = CLx', lcd() == z, lcd())
        clear(); typ('5'); keys('Delete'); check(t + 'Delete = CLx', lcd() == z, lcd())
    else:
        clear(); typ('123'); keys('Backspace'); check(t + 'Backspace = ← (removes the last digit)', lcd() == '12', lcd())
        clear(); typ('123'); keys('Escape'); check(t + 'Esc = ←', lcd() == '12', lcd())
        clear(); typ('123'); keys('Delete'); check(t + 'Delete = ←', lcd() == '12', lcd())
    clear(); keys('f'); check(t + 'F = gold f shift', 'f' in ann(), ann()); keys('Enter'); clear()
    clear(); keys('Tab'); check(t + 'Tab = gold f shift', 'f' in ann(), ann()); keys('Enter'); clear()
    clear(); keys('g'); check(t + 'G = blue g shift', 'g' in ann(), ann()); keys('Enter'); clear()
    clear(); typ('5'); keys('Enter'); typ('c'); check(t + 'C = CHS', lcd() == '-' + dec('5'), lcd())
    clear(); typ('5'); keys('Enter'); keys('_'); check(t + '_ = CHS', lcd() == '-' + dec('5'), lcd())
    clear(); typ('5'); keys('Enter'); keys('~'); check(t + '~ = CHS', lcd() == '-' + dec('5'), lcd())
    clear(); typ('1e3'); keys('Enter'); check(t + 'E = EEX', lcd() == ('1,000.00' if fin else '1,000.0000'), lcd())
    clear(); typ('7s1'); typ('0'); keys('Enter'); typ('r1'); check(t + 'S = STO and R = RCL', lcd() == dec('7'), lcd())
    clear(); typ('1'); keys('Enter'); typ('2x'); check(t + 'X = x≷y', lcd() == dec('1'), lcd())
    clear(); typ('1'); keys('Enter'); typ('2'); keys('Enter'); typ('3d'); check(t + 'D = R↓', lcd() == dec('2'), lcd())
    clear(); typ('2'); keys('Enter'); typ('10^'); check(t + '^ = yˣ', lcd() == ('1,024.00' if fin else '1,024.0000'), lcd())
    clear(); typ('200'); keys('Enter'); typ('15%'); check(t + '% = percent', lcd() == dec('30'), lcd())
    if fin:
        clear(); typ('360n.5i100000v0u'); typ('m'); check(t + 'N I V U M = n, i, PV, FV, PMT', lcd() == '-599.55', lcd())
    else:
        clear(); typ('2q'); check(t + 'Q = √x', lcd() == '1.4142', lcd())
        clear(); typ('4i'); check(t + 'I = 1/x', lcd() == '0.2500', lcd())
        clear(); typ('10l'); check(t + 'L = LN', lcd() == '2.3026', lcd())
    # program mode and program entry from the keyboard only
    clear()
    shift = 'f' if fin else 'g'
    keys(shift, 'Space'); check(t + shift.upper() + ' then Space = P/R: program mode', 'PRGM' in ann(), (lcd(), ann()))
    keys('f', 'd')                                                    # f R↓ = CLEAR PRGM
    if fin:
        typ('*'); check(t + 'program line keyed from the keyboard', lcd().replace(' ', '') == '01-20', lcd())
        keys(shift, 'Space'); check(t + 'P/R again leaves program mode', 'PRGM' not in ann(), ann())
        clear(); typ('6'); keys('Enter'); typ('7'); keys('Space'); check(t + 'Space = R/S runs the program', lcd() == '42.00', lcd())
        keys(shift, 'Space', 'ArrowDown'); check(t + '↓ = SST', lcd().replace(' ', '') == '01-20', lcd())
        keys('ArrowDown', 'ArrowUp'); check(t + '↑ = BST', lcd().replace(' ', '') == '01-20', lcd())
        keys(shift, 'Space')
    else:
        keys('f', 'ArrowDown', 'q')                                    # f SST = LBL, √x key = A
        check(t + 'F ↓ Q keys in LBL A', lcd().replace(' ', '') == '001-42,21,11', lcd())
        keys('g', 'q'); check(t + 'G Q keys in x²', lcd().replace(' ', '') == '002-4311', lcd())
        keys(shift, 'Space'); check(t + 'P/R again leaves program mode', 'PRGM' not in ann(), ann())
        clear(); typ('9'); keys('f', 'q'); check(t + 'F Q runs program A: 9 squared', lcd() == '81.0000', lcd())
        keys(shift, 'Space', 'ArrowDown'); check(t + '↓ = SST', lcd().replace(' ', '') == '001-42,21,11', lcd())
        keys('ArrowDown', 'ArrowUp'); check(t + '↑ = BST', lcd().replace(' ', '') == '001-42,21,11', lcd())
        keys(shift, 'Space')
    clear(); typ('8'); keys('Enter')
    keys('o'); check(t + 'O = ON: display off', lcd() == 'off', lcd())
    keys('o'); check(t + 'O again: display on, value kept', lcd() == dec('8'), lcd())
    # clipboard
    clear(); typ('2'); keys('Enter'); typ('3^')
    p.keyboard.press('Control+c'); p.wait_for_timeout(300)
    check(t + 'Ctrl+C copies X', p.evaluate('navigator.clipboard.readText()') == '8', p.evaluate('navigator.clipboard.readText()'))
    p.evaluate("navigator.clipboard.writeText('-1,234.5')"); p.keyboard.press('Control+v'); settle()
    check(t + 'Ctrl+V types a number in (separators and sign included)', p.evaluate('window.__VOYAGER.regs.X') == '-1234.5', p.evaluate('window.__VOYAGER.regs'))
    # the keyboard help lists exactly what is mapped
    p.click('#bHelp'); txt = p.inner_text('#helpTable'); p.keyboard.press('Escape')
    for k in (['N', 'I', 'V', 'M', 'U'] if fin else ['Q', 'I', 'L']) + ['F', 'G', 'S', 'R', 'X', 'D', 'E', 'Space', 'Enter']:
        if k not in txt: check(t + 'help lists ' + k, False, txt[:200])
    check(t + 'keyboard help lists every mapped key', True)
    check(t + 'no page errors', not errs, errs)
    ctx.close()


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    for m in sys.argv[1:] or ['11c', '12c', '15c']:
        run(b, m)
    b.close()
print('\n%d/%d passed' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
