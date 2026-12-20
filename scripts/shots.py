#!/usr/bin/env python3
"""Screenshots for the user guides and web pages, taken from the built calculators."""
import os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
IMG = os.path.join(ROOT, 'docs', 'img'); os.makedirs(IMG, exist_ok=True)
DEMO = {'11c': [29, 36, 17, 20], '12c': [39, 29, 47, 11, 48, 28, 12, 37, 47, 47, 47, 47, 47, 13, 14], '15c': [29, 36, 17, 20]}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    for m in sys.argv[1:] or list(NAMES):
        url = 'file://%s/dist/%s/%s.html' % (ROOT, m, NAMES[m])
        ctx = b.new_context(viewport={'width': 700, 'height': 460}, device_scale_factor=2); p = ctx.new_page(); p.goto(url)
        p.wait_for_function('window.__VOYAGER && window.__VOYAGER.lcd.length>0'); p.wait_for_timeout(300)
        for k in DEMO[m]: p.evaluate('window.__VOYAGER.send({cmd:"tap",keys:[%d]})' % k); p.wait_for_timeout(80)
        p.wait_for_timeout(1500)
        p.locator('#calc').screenshot(path=os.path.join(IMG, m + '-calculator.png'))
        p.set_viewport_size({'width': 960, 'height': 470}); p.click('#bStack'); p.wait_for_timeout(700)
        p.locator('#fit').screenshot(path=os.path.join(IMG, m + '-stack.png'))
        p.click('#bStack'); p.wait_for_timeout(300)
        # the paper tape, after a short calculation keyed in with the mouse: 2 ENTER 3 + 4 x
        p.click('#bTape'); p.wait_for_timeout(500)
        for k in (38, 36, 39, 40, 27, 20): p.click('.key[data-k="%d"]' % k); p.wait_for_timeout(350)
        p.wait_for_timeout(800)
        p.locator('#fit').screenshot(path=os.path.join(IMG, m + '-tape.png'))
        p.click('#bTape'); p.wait_for_timeout(300)
        p.click('#bProgs'); p.fill('#cardName', 'Loan payment' if m == '12c' else 'Square it'); p.wait_for_timeout(1300)
        p.locator('#progs .card').screenshot(path=os.path.join(IMG, m + '-cards-full.png'))
        p.locator('#reader').screenshot(path=os.path.join(IMG, m + '-cards.png'))
        ctx.close()
        d = dict(pw.devices['iPhone 13']); d.pop('default_browser_type', None); d['viewport'] = {'width': 844, 'height': 390}
        ctx = b.new_context(**d); p = ctx.new_page(); p.goto(url); p.wait_for_timeout(2500)
        p.screenshot(path=os.path.join(IMG, m + '-phone.png')); ctx.close()
        print('shots', m)
    b.close()
