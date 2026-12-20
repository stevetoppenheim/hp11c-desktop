#!/usr/bin/env python3
"""Loads the unpacked extension in Chrome and checks it end to end.   xvfb-run -a python3 tests/ext_test.py 11c"""
import os, sys, tempfile, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZERO = {'11c': '0.0000', '12c': '0.00', '15c': '0.0000'}
res = []
def check(n, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(info)), flush=True)
for model in sys.argv[1:] or ['11c', '12c', '15c']:
    EXT = os.path.join(ROOT, 'dist', model, 'extension')
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', headless=False,
            args=['--disable-extensions-except=' + EXT, '--load-extension=' + EXT, '--disable-features=DisableLoadExtensionCommandLineSwitch'])
        sw = (ctx.service_workers or [ctx.wait_for_event('serviceworker', timeout=60000)])[0] if ctx.service_workers else ctx.wait_for_event('serviceworker', timeout=20000)
        t = model + ' extension: '
        check(t + 'loads (service worker running)', sw is not None)
        time.sleep(1)
        r = sw.evaluate("openCalculator().then(()=>'ok').catch(e=>'ERR '+e.message)")
        pages = []
        for _ in range(60):
            pages = [p for p in ctx.pages if 'calc.html' in p.url]
            if pages: break
            sw.evaluate('0'); time.sleep(0.25)   # lets Playwright process its events
        if not pages: print('  openCalculator:', r, [p.url for p in ctx.pages])
        check(t + 'icon/shortcut opens the calculator window', len(pages) == 1)
        p = pages[0]; errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
        sw.evaluate('openCalculator()'); time.sleep(1)
        check(t + 'second press focuses the same window', len([x for x in ctx.pages if 'calc.html' in x.url]) == 1)
        win = [w for w in sw.evaluate("chrome.windows.getAll({populate:true}).then(ws=>ws.map(w=>({type:w.type,width:w.width,tabs:w.tabs.map(t=>t.url)})))") if any('calc.html' in (u or '') for u in w['tabs'])][0]
        check(t + 'opens as its own compact window', win['type'] == 'popup', win)
        cmds = sw.evaluate('chrome.commands.getAll()')
        check(t + 'keyboard shortcut registered', any(c['name'] == 'open-calculator' and c.get('shortcut') for c in cmds), cmds)
        lcd = lambda: p.evaluate('window.__VOYAGER ? window.__VOYAGER.lcd : ""')
        t0 = time.time()
        while time.time() - t0 < 15 and lcd() != ZERO[model]: time.sleep(0.1)
        check(t + 'ROM built in: starts at ' + ZERO[model], lcd() == ZERO[model], lcd())
        p.keyboard.type('6'); p.keyboard.press('Enter'); p.keyboard.type('7*'); time.sleep(1)
        check(t + '6 ENTER 7 × = 42', lcd().startswith('42'), lcd())
        p.click('#bStack'); time.sleep(1)
        w2 = [w for w in sw.evaluate("chrome.windows.getAll({populate:true}).then(ws=>ws.map(w=>({width:w.width,tabs:w.tabs.map(t=>t.url)})))") if any('calc.html' in (u or '') for u in w['tabs'])][0]
        check(t + 'Stack button widens the window', w2['width'] > win['width'], (win['width'], w2['width']))
        time.sleep(1.5); p.close(); time.sleep(1)
        sw.evaluate('openCalculator()')
        for _ in range(60):
            ps = [x for x in ctx.pages if 'calc.html' in x.url]
            if ps: break
            sw.evaluate('0'); time.sleep(0.25)
        p = ps[0]
        t0 = time.time()
        while time.time() - t0 < 10 and not lcd().startswith('42'): time.sleep(0.1)
        check(t + 'closing and reopening keeps the result', lcd().startswith('42'), lcd())
        check(t + 'no page errors', not errs, errs)
        ctx.close()
print('\n%d/%d passed' % (sum(res), len(res))); sys.exit(0 if all(res) else 1)
