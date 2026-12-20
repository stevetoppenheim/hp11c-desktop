#!/usr/bin/env python3
"""The calculators in WebKit, the engine of Safari on iPhone, iPad and Mac (WebKitGTK here, driven
by tests/webkit_run.py). Every model, the single-file calculator and the Try page, as Safari on
iPhone (sideways), iPad and Mac would get them: opened from disk with the default character set set
to Windows-1252 and to the engine default, and served as Windows-1252, ISO-8859-1 and Shift-JIS.
Checks: no garbled text, the key legends, a calculation, f and g, program mode with the model's
keys, and the P/R label tap.      xvfb-run -a python3 tests/webkit_test.py [11c 12c 15c]"""
import http.server, json, os, re, socketserver, subprocess, sys, threading
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
SLUG = {'11c': 'hp11c', '12c': 'hp12c', '15c': 'hp15c'}
MOJI = re.compile('[ÂÃâÎÏÅ][\u0080-ÿ‐-›€™ŒœŠšŸŽžƒˆ˜]|�')
PROFILES = [('iPhone sideways', 'iphone', 844, 390), ('iPad', 'ipad', 1180, 820), ('Mac Safari', 'mac', 1280, 800)]
res = []


def check(n, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '   ' + repr(info)[:240]), flush=True)


def serve(directory, charset):
    class H(http.server.SimpleHTTPRequestHandler):
        def guess_type(self, path):
            t = super().guess_type(path)
            return t + '; charset=' + charset if t.startswith('text/') or 'javascript' in t else t
        def log_message(self, *a): pass
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', 0), lambda *a, **k: H(*a, directory=directory, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def run(url, charset, ua, w, h, m):
    p = subprocess.run(['xvfb-run', '-a', '/usr/bin/python3.12', os.path.join(ROOT, 'tests', 'webkit_run.py'), url, charset, ua, str(w), str(h), m],
                       capture_output=True, text=True, timeout=240)
    for line in reversed(p.stdout.splitlines()):
        if line.startswith('{'): return json.loads(line)
    return {'error': (p.stdout + p.stderr)[-300:]}


for m in sys.argv[1:] or ['11c', '12c', '15c']:
    d = os.path.join(ROOT, 'dist', m)
    servers = {cs: serve(d, cs) for cs in ('windows-1252', 'iso-8859-1', 'shift_jis')}
    for f in (NAMES[m] + '.html', SLUG[m] + '-try-page.html'):
        targets = [('from disk, default Windows-1252', 'file://' + os.path.join(d, f), 'windows-1252'),
                   ('from disk', 'file://' + os.path.join(d, f), '')]
        targets += [('served as ' + cs, 'http://127.0.0.1:%d/%s' % (s.server_address[1], f), '') for cs, s in servers.items()]
        for i, (how, url, cs) in enumerate(targets):
            prof = PROFILES[i % len(PROFILES)]           # every profile meets every kind of file
            for pname, ua, w, h in ([prof] if i else PROFILES):
                tag = '%s %s, %s, %s: ' % (m, f, pname, how)
                r = run(url, cs, ua, w, h, m)
                if 'error' in r or r.get('fatal'):
                    check(tag + 'page runs', False, r); continue
                check(tag + 'no script errors', not r['errors'], r['errors'][:2])
                bad = MOJI.findall(r['text'] + r['legends'])
                check(tag + 'no garbled characters', not bad, sorted(set(bad))[:8])
                check(tag + 'legends show the divide, multiply and root signs', all(c in r['legends'] for c in '÷×√'), r['legends'][:160])
                check(tag + '1 ENTER 2 + = 3', r['sum'].replace(' ', '').startswith('3.'), r['sum'])
                check(tag + 'f and g light their annunciators', 'f' in r['fAnn'] and 'g' in r['gAnn'], (r['fAnn'], r['gAnn']))
                check(tag + 'program mode with %s P/R, and out again' % ('f' if m == '12c' else 'g'), 'PRGM' in r['prgmAnn'] and 'PRGM' not in r['afterAnn'], (r['prgmAnn'], r['prgmLcd'], r['afterAnn']))
                check(tag + 'tapping the P/R label enters program mode, and again leaves it', 'PRGM' in r['labelAnn'] and 'PRGM' not in r['labelAfter'], (r['labelAnn'], r['labelLcd'], r['labelAfter']))
    for s in servers.values(): s.shutdown()
print('\n%d/%d passed' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
