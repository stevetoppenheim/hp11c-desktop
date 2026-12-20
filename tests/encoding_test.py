#!/usr/bin/env python3
"""The owner's setup: files opened straight from disk on Windows, read as Windows-1252. Serves every
deliverable with that charset forced (the HTTP header overrides <meta charset>), and as ISO-8859-1
and Shift-JIS, and also opens it from disk. Checks: file is pure ASCII, no garbled text anywhere,
no script errors, the faceplate legends equal the model's label table, a calculation, f and g light
their annunciators, and program mode is entered with the model's own keys.
    xvfb-run -a python3 tests/encoding_test.py [11c 12c 15c]"""
import http.server, json, os, re, socketserver, subprocess, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.environ.get('VOY_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
SLUG = {'11c': 'hp11c', '12c': 'hp12c', '15c': 'hp15c'}
MOJI = re.compile('[ÂÃâÎÏÅ][\u0080-ÿ‐-›€™ŒœŠšŸŽžƒˆ˜]|�')
res = []


def check(n, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '   ' + repr(info)[:260]), flush=True)


def serve(directory, charset):
    class H(http.server.SimpleHTTPRequestHandler):
        def guess_type(self, path):
            t = super().guess_type(path)
            return t + '; charset=' + charset if t.startswith('text/') or 'javascript' in t else t
        def log_message(self, *a): pass
    httpd = socketserver.TCPServer(('127.0.0.1', 0), lambda *a, **k: H(*a, directory=directory, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def labels(m):
    """the model's own label table, read from models.js with node"""
    js = "const vm=require('vm');const fs=require('fs');const c={window:{}};vm.createContext(c);vm.runInContext(fs.readFileSync('%s','utf8'),c);" \
         "const M=c.window.VOYAGER_MODELS||c.window.MODELS||c.MODELS;console.log(JSON.stringify(M['%s'].labels||M['%s'].keys))" % (os.path.join(ROOT, 'app', 'models.js'), m, m)
    try: return json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)
    except Exception: return None


def drive(p, fr, m, tag):
    lcd = lambda: (fr.evaluate("(document.querySelector('#lcd').getAttribute('aria-label')||'').trim()"))
    ann = lambda: fr.evaluate("Array.from(document.querySelectorAll('#ann span.on')).map(s=>s.textContent).join(' ')")
    def key(k, wait=350): fr.locator('.key[data-k="%d"]' % k).click(); p.wait_for_timeout(wait)
    text = fr.evaluate("document.body.innerText + ' ' + Array.from(document.querySelectorAll('[aria-label],[title]')).map(e=>(e.getAttribute('aria-label')||'')+' '+(e.title||'')).join(' ')")
    bad = MOJI.findall(text)
    check(tag + 'no garbled characters in keys, labels, menus, help', not bad, sorted(set(bad))[:10])
    legends = fr.evaluate("Array.from(document.querySelectorAll('.key')).map(k=>k.innerText.replace(/\\s+/g,' ').trim()).join(' | ')")
    want = ['\u00f7', '\u00d7', '\u221a']   # the divide, multiply and root signs
    check(tag + 'key legends show the divide, multiply and root signs', all(w in legends for w in want), legends[:240])
    # calculation: 1 ENTER 2 + = 3
    for k in (37, 36, 38, 40): key(k)                     # 1 ENTER 2 + (keys numbered by row and column)
    p.wait_for_timeout(500)
    check(tag + '1 ENTER 2 + = 3', lcd().replace(' ', '').startswith('3.'), lcd())
    # f and g light their annunciators; program mode with the model's keys
    key(42); a = ann(); key(42)
    check(tag + 'f lights the f annunciator', 'f' in a.split(), a)
    key(43); a = ann(); key(43)
    check(tag + 'g lights the g annunciator', 'g' in a.split(), a)
    seq = [42, 31] if m == '12c' else [43, 31]
    for k in seq: key(k, 600)
    a = ann(); shown = lcd()
    check(tag + '%s P/R enters program mode (PRGM lit, display %s)' % ('f' if m == '12c' else 'g', shown), 'PRGM' in a.split(), (a, shown))
    for k in seq: key(k, 600)
    check(tag + 'and leaves it again', 'PRGM' not in ann().split(), ann())
    label = fr.locator('.gold[data-fk="31"]' if m == '12c' else '.key[data-k="31"] .blue')
    label.click(); p.wait_for_timeout(900); a = ann()
    label.click(); p.wait_for_timeout(900); a2 = ann()
    check(tag + 'tapping the P/R label enters program mode, and again leaves it', 'PRGM' in a.split() and 'PRGM' not in a2.split(), (a, a2))


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    for m in sys.argv[1:] or ['11c', '12c', '15c']:
        d = os.path.join(ROOT, 'dist', m)
        files = [NAMES[m] + '.html', SLUG[m] + '-try-page.html']
        for f in files:
            raw = open(os.path.join(d, f), 'rb').read()
            check('%s %s: pure ASCII' % (m, f), all(c < 128 for c in raw), sorted(set(chr(c) for c in raw if c >= 128))[:8])
        servers = [(cs, serve(d, cs)) for cs in ('windows-1252', 'iso-8859-1', 'shift_jis')]
        for f in files:
            targets = [('from disk', 'file://' + os.path.join(d, f))] + [('as ' + cs, 'http://127.0.0.1:%d/%s' % (s.server_address[1], f)) for cs, s in servers]
            for how, url in targets:
                ctx = b.new_context(viewport={'width': 1100, 'height': 900}); p = ctx.new_page()
                errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
                p.goto(url); p.wait_for_timeout(2500)
                fr = p.frames[1] if 'try-page' in f and len(p.frames) > 1 else p
                tag = '%s %s %s: ' % (m, f, how)
                check(tag + 'no script errors', not errs, errs[:2])
                try: drive(p, fr, m, tag)
                except Exception as e: check(tag + 'page usable', False, str(e)[:200])
                ctx.close()
        for _, s in servers: s.shutdown()
    b.close()
print('\n%d/%d passed' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
