#!/usr/bin/env python3
"""Magnetic card tests: write and read program and data cards in the browser.  xvfb-run -a python3 tests/card_test.py"""
import json, os, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
res = []
def check(n, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(info)), flush=True)
def lcd(p): return p.evaluate('window.__VOYAGER.lcd')
def keys(p, ks):
    for k in ks: p.evaluate('window.__VOYAGER.send({cmd:"tap", keys:[%d]})' % k); p.wait_for_timeout(60)
    p.wait_for_timeout(500)
PROG = {'11c': '001-42,21,11\n002- 43 11\n003- 43 32', '15c': '001-42,21,11\n002- 43 11\n003- 43 32', '12c': '01- 20\n02- 43,33 00'}
RUN = {'11c': ([28, 32, 11], '25.0000'), '15c': ([28, 32, 11], '25.0000'), '12c': ([29, 36, 17, 31], '42.00')}
cards = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    for m in ['11c', '12c', '15c']:
        ctx = b.new_context(viewport={'width': 900, 'height': 700}, accept_downloads=True); p = ctx.new_page()
        errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
        p.goto('file://%s/dist/%s/%s.html' % (ROOT, m, NAMES[m])); p.wait_for_function('window.__VOYAGER && window.__VOYAGER.lcd.length>0'); p.wait_for_timeout(400)
        t = m + ' cards: '
        p.click('#bProgs'); p.fill('#progText', PROG[m]); p.check('#cbReplace'); p.click('#bKeyIn'); p.wait_for_timeout(2500)
        p.click('#progs [data-close]')
        keys(p, [37, 48, 28, 44, 39])                     # 1.5 STO 3
        p.click('#bProgs'); p.fill('#cardName', 'Square it')
        with p.expect_download() as d: p.click('#bWriteProg')
        prog_card = '/tmp/card_prog_%s.card' % m; d.value.save_as(prog_card); pc = json.load(open(prog_card))
        check(t + 'program card written with its label', pc['kind'] == 'program' and pc['label'] == 'Square it' and len(pc['program']) >= 1 and d.value.suggested_filename.endswith('.card'), (pc.get('label'), d.value.suggested_filename))
        p.fill('#cardName', 'Constants')
        with p.expect_download() as d: p.click('#bWriteData')
        data_card = '/tmp/card_data_%s.card' % m; d.value.save_as(data_card); dc = json.load(open(data_card))
        check(t + 'data card holds R3 = 1.5', dc['kind'] == 'data' and dc['registers']['3']['value'] == '1.5', dc.get('registers', {}).get('3'))
        p.screenshot(path='/tmp/cards_%s.png' % m)
        p.click('#progs [data-close]')
        p.click('#bMenu'); p.click('#bReset'); p.click('#bResetYes'); p.wait_for_timeout(1500)
        p.click('#bProgs'); p.set_input_files('#pfile', prog_card); p.wait_for_timeout(3500)
        p.set_input_files('#pfile', data_card); p.wait_for_timeout(2500)
        p.click('#progs [data-close]')
        keys(p, RUN[m][0])
        check(t + 'program card read back: program runs', lcd(p) == RUN[m][1], lcd(p))
        keys(p, [45, 39])
        check(t + 'data card read back: RCL 3 = 1.5', lcd(p).startswith('1.5'), lcd(p))
        cards[m] = prog_card
        # a card from another model is refused
        other = [x for x in cards if x != m]
        if other:
            p.click('#bProgs'); p.set_input_files('#pfile', cards[other[0]]); p.wait_for_timeout(600)
            check(t + 'card from another calculator is refused clearly', 'cannot read it' in p.inner_text('#progErr'), p.inner_text('#progErr'))
            p.click('#progs [data-close]')
        # drag and drop a card file onto the calculator
        dt = p.evaluate_handle('''(txt) => { const dt = new DataTransfer(); dt.items.add(new File([txt], 'x.card', {type:'application/json'})); return dt; }''', open(data_card).read())
        p.dispatch_event('#calc', 'drop', {'dataTransfer': dt}); p.wait_for_timeout(2500)
        check(t + 'dropping a card on the calculator reads it', p.is_visible('#progs'))
        check(t + 'no page errors', not errs, errs)
        ctx.close()
    b.close()
print('\n%d/%d passed' % (sum(res), len(res))); sys.exit(0 if all(res) else 1)
