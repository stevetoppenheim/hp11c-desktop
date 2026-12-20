#!/usr/bin/env python3
"""Browser tests for the Voyager calculators (single-file page and extension page).

    xvfb-run -a python3 tests/browser_test.py [11c 12c 15c]
"""
import json, os, random, sys, time
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
ZERO = {'11c': '0.0000', '12c': '0.00', '15c': '0.0000'}
P42 = {'11c': '42.0000', '12c': '42.00', '15c': '42.0000'}
DIG = {'0': 47, '1': 37, '2': 38, '3': 39, '4': 27, '5': 28, '6': 29, '7': 17, '8': 18, '9': 19}
results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '   ' + str(detail)))


def lcd(p):
    return p.evaluate('window.__VOYAGER ? window.__VOYAGER.lcd : ""')


def wait_lcd(p, want, ms=8000):
    t0 = time.time()
    while time.time() - t0 < ms / 1000:
        if lcd(p) == want:
            return True
        p.wait_for_timeout(40)
    return False


def click(p, k):
    p.click('.key[data-k="%d"]' % k)
    p.wait_for_timeout(70)


def run(model, browser, ctx_args=None, label='desktop'):
    name = NAMES[model]
    url = 'file://%s/dist/%s/%s.html' % (ROOT, model, name)
    ctx = browser.new_context(**(ctx_args or {'viewport': {'width': 900, 'height': 560}}))
    ctx.grant_permissions(['clipboard-read', 'clipboard-write']) if not ctx_args else None
    p = ctx.new_page()
    errs, reqs = [], []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    p.on('request', lambda r: reqs.append(r.url) if not r.url.startswith(('file:', 'data:', 'blob:')) else None)
    p.goto(url)
    tag = model + ' ' + label + ': '
    check(tag + 'starts ready at ' + ZERO[model], wait_lcd(p, ZERO[model]), lcd(p))
    if ctx_args and ctx_args.get('has_touch'):
        for k in (29, 36, 17, 20):
            p.tap('.key[data-k="%d"]' % k); p.wait_for_timeout(90)
        check(tag + 'touch 6 ENTER 7 × = 42', wait_lcd(p, P42[model]), lcd(p))
        box = p.locator('#calc').bounding_box()
        vw = p.viewport_size['width']
        check(tag + 'calculator fits the screen width', box['x'] >= -1 and box['x'] + box['width'] <= vw + 1, box)
        check(tag + 'no errors, no network requests', not errs and not reqs, (errs, reqs))
        ctx.close(); return
    # mouse
    for k in (29, 36, 17, 20):
        click(p, k)
    check(tag + 'mouse 6 ENTER 7 × = 42', wait_lcd(p, P42[model]), lcd(p))
    # PC keyboard: 2 Enter 3 ^ -> 8 (12C: y^x is its own key too)
    p.keyboard.type('2'); p.keyboard.press('Enter'); p.keyboard.type('3^')
    check(tag + 'keyboard 2 Enter 3 ^ = 8', wait_lcd(p, '8.' + ZERO[model].split('.')[1]), lcd(p))
    # stack panel
    p.click('#bStack'); p.wait_for_timeout(300)
    regs = p.evaluate('window.__VOYAGER.regs')
    check(tag + 'stack view shows X = 8 and Y = 42', regs and regs['X'] == '8' and regs['Y'] == '42', regs)
    check(tag + 'stack panel visible', p.is_visible('#stack'))
    # clipboard: copy X, paste a number
    p.keyboard.press('Control+c'); p.wait_for_timeout(200)
    clip = p.evaluate('navigator.clipboard.readText()')
    check(tag + 'Ctrl+C copies X', clip == '8', clip)
    p.evaluate("navigator.clipboard.writeText('1234.5')")
    p.keyboard.press('Control+v'); p.wait_for_timeout(600)
    regs = p.evaluate('window.__VOYAGER.regs')
    check(tag + 'Ctrl+V types 1234.5 into X', regs['X'] == '1234.5', regs)
    # persistence across reload
    p.keyboard.press('Enter'); p.wait_for_timeout(1500)
    p.reload()
    ok = wait_lcd(p, '1,234.5' + ZERO[model].split('.')[1][1:]) or (p.wait_for_timeout(800) or True) and p.evaluate('window.__VOYAGER.regs') and p.evaluate('window.__VOYAGER.regs')['X'] == '1234.5'
    check(tag + 'memory kept after closing and reopening', ok, lcd(p))
    # programs: key in a listing, read it back
    prog = {'11c': '001-42,21,11\n002- 43 11\n003- 43 32', '15c': '001-42,21,11\n002- 43 11\n003- 43 32', '12c': '01- 20\n02- 43,33 00'}[model]
    p.click('#bProgs'); p.fill('#progText', prog); p.check('#cbReplace'); p.click('#bKeyIn')
    p.wait_for_timeout(2500)
    p.fill('#progText', ''); p.click('#bReadProg'); p.wait_for_timeout(3000)
    got = p.input_value('#progText')
    want = prog.replace('02- 43,33 00', '').strip() if model == '12c' else prog
    check(tag + 'program keyed in and read back', [l.replace(' ', '') for l in got.split('\n')][:len(want.split('\n'))] == [l.replace(' ', '') for l in want.split('\n')], got)
    with p.expect_download() as d:
        p.click('#bSaveProg')
    check(tag + 'listing saved as .txt', d.value.suggested_filename.endswith('.txt'), d.value.suggested_filename)
    p.click('#progs [data-close]')
    p.keyboard.press('Escape')
    if model == '12c':
        for k in (29, 36, 17, 31): click(p, k)
    else:
        for k in (28, 32, 11): click(p, k)
    check(tag + 'program runs', wait_lcd(p, P42[model] if model == '12c' else '25.0000'), lcd(p))
    # backup and restore
    p.click('#bProgs')
    with p.expect_download() as d:
        p.click('#bSaveMem')
    path = d.value.path()
    backup = json.load(open(path))
    check(tag + 'backup file holds the ' + NAMES[model] + ' memory', backup.get('model') == model and backup.get('state'), list(backup))
    p.click('#progs [data-close]')
    p.click('#bMenu'); p.click('#bReset'); p.click('#bResetYes')
    check(tag + 'clear memory', wait_lcd(p, ZERO[model]), lcd(p))
    p.click('#bProgs')
    p.set_input_files('#mfile', path); p.wait_for_timeout(1200)
    p.click('#progs [data-close]')
    check(tag + 'restore brings the last result back', lcd(p) == ('42.00' if model == '12c' else '25.0000'), lcd(p))
    # stress: 600 random keys without ON, then the calculator still computes
    random.seed(41)
    pool = [k for k in (10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 23, 24, 25, 27, 28, 29, 30, 34, 36, 37, 38, 39, 40, 47, 48, 49, 33)]
    for _ in range(600):
        p.evaluate('window.__VOYAGER.send({cmd:"tap", keys:[%d]})' % random.choice(pool))
    p.wait_for_timeout(2500)
    p.evaluate('window.__VOYAGER.send({cmd:"tap", keys:[35,35,35]})'); p.wait_for_timeout(400)
    p.evaluate('window.__VOYAGER.send({cmd:"tap", keys:[43,%d]})' % (35 if model != '12c' else 35)); p.wait_for_timeout(300)
    for k in (35, 29, 36, 17, 20):
        p.evaluate('window.__VOYAGER.send({cmd:"tap", keys:[%d]})' % k); p.wait_for_timeout(120)
    check(tag + 'after 600 random keys it still computes 6×7', wait_lcd(p, P42[model], 15000), lcd(p))
    # background: switch to another page and come back
    other = ctx.new_page(); other.goto('about:blank'); other.bring_to_front(); other.wait_for_timeout(1500)
    p.bring_to_front()
    check(tag + 'still correct after another window had focus', lcd(p) == P42[model], lcd(p))
    check(tag + 'no errors, no network requests', not errs and not reqs, (errs, reqs))
    p.screenshot(path='/tmp/v_%s_final.png' % model)
    ctx.close()


def main():
    models = sys.argv[1:] or ['11c', '12c', '15c']
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        for m in models:
            run(m, b)
            for dev in ('iPhone 13', 'iPhone SE', 'iPad Pro 11', 'iPad Mini', 'Pixel 7', 'Galaxy S9+', 'Galaxy Tab S4'):
                d = dict(pw.devices[dev]); d.pop('default_browser_type', None)
                run(m, b, d, dev)
                d2 = dict(d); d2['viewport'] = {'width': d['viewport']['height'], 'height': d['viewport']['width']}
                run(m, b, d2, dev + ' landscape')
        b.close()
    n = sum(1 for _, ok in results if ok)
    print('\n%d/%d passed' % (n, len(results)))
    sys.exit(0 if n == len(results) else 1)


if __name__ == '__main__':
    main()
