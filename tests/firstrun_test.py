"""Each extension on a fresh Chrome profile, as after installing: open the calculator window the
first time and fail on any error or warning in the window or the background script, or anything
shown as an error.
    xvfb-run -a python3 tests/firstrun_test.py"""
import os, sys, tempfile, time
ROOT = os.environ.get('VOY_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = []
from playwright.sync_api import sync_playwright
N={'11c':'HP-11C','12c':'HP-12C','15c':'HP-15C'}
with sync_playwright() as pw:
    for m in N:
        EXT=os.path.join(ROOT, 'dist', m, 'extension')
        ctx=pw.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', headless=False,
            args=['--disable-extensions-except='+EXT,'--load-extension='+EXT,'--disable-features=DisableLoadExtensionCommandLineSwitch'])
        errs=[]
        sw=(ctx.service_workers or [ctx.wait_for_event('serviceworker', timeout=60000)])[0] if ctx.service_workers else ctx.wait_for_event('serviceworker', timeout=20000)
        sw.on('console', lambda msg: errs.append('sw '+msg.type+': '+msg.text) if msg.type in ('error','warning') else None)
        ctx.on('page', lambda pg: (pg.on('console', lambda msg: errs.append('page '+msg.type+': '+msg.text) if msg.type in ('error','warning') else None), pg.on('pageerror', lambda e: errs.append('pageerror: '+str(e)))))
        time.sleep(1); sw.evaluate('openCalculator()'); p=None
        for _ in range(80):
            ps=[x for x in ctx.pages if 'calc.html' in x.url]
            if ps: p=ps[0]; break
            sw.evaluate('0'); time.sleep(.25)
        p.wait_for_timeout(4000)
        lcd=p.evaluate("(document.querySelector('#lcd').getAttribute('aria-label')||'').trim()")
        vis=p.evaluate("[...document.querySelectorAll('.sheet.open,[role=alert],.err,#toast.show')].map(e=>e.textContent.trim().slice(0,200))")
        ok = lcd in ('0.0000', '0.00') and not errs and not any(v for v in vis)
        res.append(ok); print(('PASS ' if ok else 'FAIL ') + m + ' first run on a fresh profile: display ' + repr(lcd) + ('' if ok else ' | errors %r | shown %r' % (errs, vis)), flush=True)
        ctx.close()
print('%d/%d passed' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
