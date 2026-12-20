"""On top: the calculator floats in its own always-on-top window (Document Picture-in-Picture), as a user uses it
beside Excel: the whole calculator in the floating window, keys by mouse and by the PC keyboard working there, the
page saying it is floating, closing the floating window bringing it back, and nothing left behind after ten times.
For each model, in the single file and on the Try page (where the frame asks the page around it for the window).
    VOY_TRY=http://localhost:8743 xvfb-run -a python3 tests/pin_test.py [11c 12c 15c]"""
import os, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
MODELS = sys.argv[1:] or ['11c', '12c', '15c']
TRY = os.environ.get('VOY_TRY')
fails, total = [], [0]
# key codes (row/column): 5 = 28, 6 = 29, 1 = 37, ENTER = 36, x = 20, + = 40
FIVE, SIX, ONE, ENTER, PLUS = 28, 29, 37, 36, 40


def check(what, ok, detail=''):
    total[0] += 1
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else '  -> %r' % (detail,)), flush=True)
    if not ok: fails.append(what)


def num(t):
    try: return float(t.replace(',', ''))
    except ValueError: return None


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=False)
    for m in MODELS:
        urls = ['file://' + os.path.join(ROOT, 'dist', m, NAMES[m] + '.html')] + (['%s/wp%s.html' % (TRY, m)] if TRY else [])
        for url in urls:
            ctx = b.new_context(viewport={'width': 1300, 'height': 1000}, permissions=['clipboard-read', 'clipboard-write']); p = ctx.new_page(); errs = []
            p.on('pageerror', lambda e: errs.append(str(e)))
            p.goto(url); time.sleep(2)
            r = p
            for _ in range(50):
                fr = [f for f in p.frames if f != p.main_frame]
                if fr and fr[0].evaluate("!!document.querySelector('#lcd')"): r = fr[0]; break
                if p.evaluate("!!document.querySelector('#lcd')"): break
                time.sleep(0.2)
            tag = NAMES[m] + (' Try page' if r is not p else ' single file') + ': '
            if r is not p: p.evaluate("document.querySelector('iframe').scrollIntoView({ block: 'center' })"); time.sleep(0.5)
            time.sleep(1.5)
            if not r.evaluate("document.querySelector('#fit').classList.contains('with-stack')"): r.locator('#bStack').click(); time.sleep(0.3)
            X = lambda doc: num(doc.evaluate("(document.querySelector('#rX') || {}).textContent || ''").strip())
            check(tag + 'On top button offered', r.evaluate("!document.querySelector('#bPin').hidden"))
            for round_ in range(10):
                with ctx.expect_page(timeout=10000) as pi: r.locator('#bPin').click()
                pip = pi.value; time.sleep(1)
                if round_ == 0:
                    check(tag + 'On top opens the floating window with the whole calculator', pip.evaluate("document.querySelectorAll('.key[data-k]').length") >= 39)
                    size = pip.evaluate("[innerWidth, innerHeight]")
                    box = pip.evaluate("(() => { const b = document.querySelector('#calc').getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; })()")
                    check(tag + 'the whole calculator fits the floating window', box[0] >= -1 and box[1] >= -1 and box[2] <= size[0] + 1 and box[3] <= size[1] + 1, [box, size])
                    for k in (FIVE, ENTER):                                   # 5 ENTER by mouse in the floating window
                        pip.locator('.key[data-k="%d"]' % k).click(); time.sleep(0.4)
                    time.sleep(1); check(tag + 'keys work in the floating window (5 ENTER)', X(pip) == 5, X(pip))
                    pip.locator('#lcd').click(); pip.keyboard.type('6'); pip.keyboard.press('*'); time.sleep(1.5)
                    check(tag + 'the PC keyboard works in the floating window (6 *)', X(pip) == 30, X(pip))
                    check(tag + 'the page says the calculator is floating', r.evaluate("!document.querySelector('#pinned').hidden"))
                    # beside Excel: Ctrl+C in the floating window copies X; the copy button on the stack copies too;
                    # Ctrl+V there pastes what Excel copied as a new number
                    pip.evaluate("navigator.clipboard.writeText('')"); pip.locator('#lcd').click(); pip.keyboard.press('Control+c'); time.sleep(0.8)
                    got = pip.evaluate("navigator.clipboard.readText()")
                    check(tag + 'Ctrl+C in the floating window copies X (30)', got.strip() in ('30', '30.0000', '30.00'), got)
                    pip.evaluate("navigator.clipboard.writeText('')"); pip.locator('#regs .cp[data-r="Y"]').click(); time.sleep(0.8)
                    got = pip.evaluate("navigator.clipboard.readText()")
                    check(tag + 'the stack copy button in the floating window copies Y', got.strip() != '', got)
                    pip.evaluate("navigator.clipboard.writeText('$1,234.50')"); pip.locator('#lcd').click(); pip.keyboard.press('Control+v'); time.sleep(1.5)
                    check(tag + 'Ctrl+V in the floating window pastes Excel\'s $1,234.50', X(pip) == 1234.5, X(pip))
                    for k in (PLUS,): pip.locator('.key[data-k="%d"]' % k).click(); time.sleep(0.8)   # 30 + 1234.5 = 1264.5, then back to 30 below
                    pip.evaluate("navigator.clipboard.writeText('-1234.5')"); pip.keyboard.press('Control+v'); time.sleep(1.2)
                    pip.locator('.key[data-k="%d"]' % PLUS).click(); time.sleep(1)
                    check(tag + 'arithmetic on pasted numbers in the floating window (back to 30)', X(pip) is not None and abs(X(pip) - 30) < 1e-9, X(pip))
                pip.close(); time.sleep(0.8)
            check(tag + 'closing it brings the calculator back', r.evaluate("!!document.querySelector('#stage #calc') && document.querySelector('#pinned').hidden"))
            r.locator('.key[data-k="%d"]' % ONE).click(); time.sleep(0.4); r.locator('.key[data-k="%d"]' % PLUS).click(); time.sleep(1.2)
            check(tag + 'keys work again on the page after floating ten times (1 + gives 31)', X(r) == 31, X(r))
            check(tag + 'one calculator on the page after floating ten times', r.evaluate("document.querySelectorAll('#calc').length") == 1)
            check(tag + 'no page errors', not errs, errs[:2])
            ctx.close()
    print('RESULT', 'FAIL' if fails else 'PASS', '%d checks, %d failures' % (total[0], len(fails)), flush=True)
    os._exit(1 if fails else 0)
