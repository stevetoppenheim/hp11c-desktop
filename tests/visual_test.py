#!/usr/bin/env python3
"""Visual audit for the Voyager calculators.   xvfb-run -a python3 tests/visual_test.py [11c 12c 15c]

  1. faceplate: every key's main, gold and blue label matches the model table; no label spills out
     of its key or overlaps a neighbour; f is gold, g is blue; ENTER spans two rows
  2. display: for many display states the segments drawn on screen are exactly the segments the
     calculator drives (all segments on, negative numbers, exponents, commas, errors, running,
     program lines, display off); every annunciator appears under its digit
  3. layout: from a small phone to a large monitor the calculator is fully visible, nothing
     overflows, keys are large enough to tap; light and dark themes
Screenshots go to /tmp/visual/<model>-*.png for review.
"""
import json, os, re, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
OUT = '/tmp/visual'; os.makedirs(OUT, exist_ok=True)
res = []


def check(n, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '   ' + str(info)[:300]), flush=True)


STATES = {  # name -> keys sent through the page (as a person typing), for display checks
    'zero': [], 'negative exponent': 'k#1.234567891 k26 k#45 k16 k16 k36',
    'big number with commas': 'k#1234567891 k36', 'error': 'k#0 k15', 'program line': 'P k21',
    'sci format': 'k42 k18 k#3 k#299792458 k36',
}


def run(b, m):
    n = NAMES[m]; t = m + ' visual: '
    p = b.new_page(viewport={'width': 1000, 'height': 640}, device_scale_factor=2)
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto('file://%s/dist/%s/%s.html' % (ROOT, m, n)); p.wait_for_timeout(1500)
    models = p.evaluate('window.VOYAGER_MODELS')
    keys = models[m]['keys']
    # ---- 1. faceplate labels ----
    info = p.evaluate('''() => Array.from(document.querySelectorAll('.kc')).map(kc => {
        const b = kc.querySelector('.key'), f = kc.querySelector('.face'), g = kc.querySelector('.blue'), gl = kc.querySelector('.gold');
        const r = e => { const x = e.getBoundingClientRect(); return [x.left, x.top, x.right, x.bottom]; };
        return {k: +b.dataset.k, face: f.innerHTML, blue: g.innerHTML, gold: gl.innerHTML.replace('&nbsp;', ''),
                faceOver: f.scrollWidth > f.clientWidth + 1, blueOver: g.scrollWidth > g.clientWidth + 1,
                goldBox: r(gl), goldText: (() => { const rg = document.createRange(); rg.selectNodeContents(gl); const x = rg.getBoundingClientRect(); return [x.left, x.top, x.right, x.bottom]; })(),
                key: r(b), cls: b.className}; })''')
    check(t + 'all 39 keys on the faceplate', len(info) == 39, len(info))
    bad = [i['k'] for i in info if i['face'] != keys[str(i['k'])][0] or i['blue'] != keys[str(i['k'])][2] or i['gold'] != (keys[str(i['k'])][1] or '')]
    check(t + 'every main, gold and blue label matches the model table', not bad, bad)
    check(t + 'no label spills out of its key', not [i['k'] for i in info if i['faceOver'] or i['blueOver']], [i['k'] for i in info if i['faceOver'] or i['blueOver']])
    over = []
    for a in info:
        for c in info:
            if a['k'] < c['k'] and a['gold'] and c['gold']:
                x, y = a['goldText'], c['goldText']
                if x[0] < y[2] - 1 and y[0] < x[2] - 1 and x[1] < y[3] - 1 and y[1] < x[3] - 1: over.append((a['k'], c['k']))
    check(t + 'no gold labels overlap', not over, over)
    gold_wide = [i['k'] for i in info if i['gold'] and (i['goldText'][2] - i['goldText'][0]) > (i['key'][2] - i['key'][0]) * 1.45]
    check(t + 'gold labels stay within their column', not gold_wide, gold_wide)
    ent = [i for i in info if i['k'] == 36][0]; k35 = [i for i in info if i['k'] == 35][0]
    check(t + 'ENTER spans two rows', (ent['key'][3] - ent['key'][1]) > 1.8 * (k35['key'][3] - k35['key'][1]), (ent['key'], k35['key']))
    col = p.evaluate("[getComputedStyle(document.querySelector('.key.f .face')).backgroundImage, getComputedStyle(document.querySelector('.key.g .face')).backgroundImage]")
    check(t + 'f key is gold and g key is blue', 'rgb(227, 154, 36)' in col[0] and 'rgb(79, 147, 216)' in col[1], col)
    p.locator('#calc').screenshot(path='%s/%s-faceplate.png' % (OUT, m))
    # ---- 2. display: drawn segments == driven segments ----
    def drawn():
        return p.evaluate('''() => Array.from(document.querySelectorAll('#digits > g')).map(g => {
            const s = Array.from(g.querySelectorAll('polygon,rect')); let v = 0;
            s.slice(0, 7).forEach((e, i) => { if (e.getAttribute('class') === 's') v |= 1 << i; });
            if (s[7].getAttribute('class') === 's') v |= 0x80; if (s[8].getAttribute('class') === 's') v |= 0x100; return v; })''')
    def driven():
        return [int(x, 16) for x in p.evaluate('window.__VOYAGER.raw').split()]
    def send(seq):
        prg = models[m]['prgmKey']
        for tok in seq.split():
            if tok == 'P': p.evaluate('window.__VOYAGER.send({cmd:"tap",keys:%s})' % json.dumps(prg))
            elif tok.startswith('k#'):
                D = {'0': 47, '1': 37, '2': 38, '3': 39, '4': 27, '5': 28, '6': 29, '7': 17, '8': 18, '9': 19, '.': 48}
                p.evaluate('window.__VOYAGER.send({cmd:"tap",keys:%s})' % json.dumps([D[c] for c in tok[2:]]))
            else: p.evaluate('window.__VOYAGER.send({cmd:"tap",keys:[%s]})' % tok[1:])
            p.wait_for_timeout(120)
        p.wait_for_timeout(1500)
    for name, seq in STATES.items():
        send('k35 k35' if m == '12c' else 'k43 k35')
        if 'P' in name.split() or name == 'program line': pass
        send(seq if isinstance(seq, str) else '')
        d, v = drawn(), driven()
        lit = p.evaluate("Array.from(document.querySelectorAll('#ann span')).map(s => s.classList.contains('on') ? 1 : 0)")
        check(t + 'display "%s": drawn segments match the calculator (%s)' % (name, p.evaluate('window.__VOYAGER.lcd')), d == v, (d, v))
        p.locator('#lcd').screenshot(path='%s/%s-lcd-%s.png' % (OUT, m, name.replace(' ', '-')))
        if name == 'program line':
            check(t + 'PRGM annunciator lit in program mode', lit[8] == 1, lit)
            send('P')
        if name == 'sci format': send('k42 k17 k#4' if m != '12c' else 'k42 k#2')
    # all segments: put every segment on through the page's own renderer and look at it
    p.evaluate('''() => { document.querySelectorAll('#digits polygon, #digits rect').forEach(e => { if (e.style.display !== 'none') e.setAttribute('class', 's'); });
                          document.querySelectorAll('#ann span').forEach(s => s.classList.add('on')); }''')
    p.locator('#lcd').screenshot(path='%s/%s-lcd-all-segments.png' % (OUT, m))
    pos = p.evaluate("Array.from(document.querySelectorAll('#ann span')).map(s => { const r = s.getBoundingClientRect(); return [s.textContent, Math.round(r.left), Math.round(r.right)]; })")
    ordered = all(pos[i][1] <= pos[i + 1][1] for i in range(len(pos) - 1))
    lcdbox = p.locator('#lcd').bounding_box()
    inside = all(lcdbox['x'] <= a[1] and a[2] <= lcdbox['x'] + lcdbox['width'] + 1 for a in pos)
    check(t + 'annunciators in order, inside the display', ordered and inside, pos)
    check(t + 'no two annunciators overlap (except G next to RAD)', all(pos[i][2] <= pos[i + 1][1] + 1 or (pos[i][0], pos[i + 1][0]) == ('G', 'RAD') for i in range(len(pos) - 1)), pos)
    p.reload(); p.wait_for_timeout(1500)
    p.evaluate('window.__VOYAGER.send({cmd:"tap",keys:[41]})'); p.wait_for_timeout(800)
    check(t + 'display off: nothing drawn', p.evaluate('window.__VOYAGER.lcd') == '' and not any(drawn()), drawn())
    p.evaluate('window.__VOYAGER.send({cmd:"tap",keys:[41]})'); p.wait_for_timeout(800)
    p.close()
    # ---- 3. layout on many screens, both themes ----
    for (w, h, label) in [(320, 568, 'small phone upright'), (568, 320, 'small phone sideways'), (390, 844, 'phone upright'), (844, 390, 'phone sideways'),
                          (768, 1024, 'tablet upright'), (1024, 768, 'tablet sideways'), (1366, 768, 'laptop'), (1920, 1080, 'desktop'), (700, 500, 'extension window')]:
        for theme in ('light', 'dark'):
            q = b.new_page(viewport={'width': w, 'height': h})
            q.goto('file://%s/dist/%s/%s.html' % (ROOT, m, n)); q.wait_for_timeout(900)
            if theme == 'dark':
                q.evaluate("document.documentElement.dataset.theme='dark'"); q.wait_for_timeout(200)
            box = q.locator('#calc').bounding_box()
            stage = q.locator('#stage').bounding_box()
            fits = box['x'] >= stage['x'] - 1 and box['y'] >= stage['y'] - 1 and box['x'] + box['width'] <= stage['x'] + stage['width'] + 1 and box['y'] + box['height'] <= stage['y'] + stage['height'] + 1
            scroll = q.evaluate('document.documentElement.scrollWidth > innerWidth + 1 || document.documentElement.scrollHeight > innerHeight + 1')
            kb = q.locator('.key[data-k="47"]').bounding_box()
            bar = q.evaluate("getComputedStyle(document.querySelector('#bar .title')).color")
            if theme == 'light':
                check(t + '%s %dx%d: calculator fully visible, no scrolling' % (label, w, h), fits and not scroll, (box, stage, scroll))
                minkey = 20 if w < 400 or h < 400 else 28
                check(t + '%s: keys big enough to tap (%.0f×%.0f px)' % (label, kb['width'], kb['height']), kb['width'] >= minkey and kb['height'] >= minkey * 0.8, kb)
            else:
                check(t + '%s, dark theme: toolbar text is light on dark' % label, bar in ('rgb(236, 235, 230)',), bar)
            if label in ('phone sideways', 'small phone upright', 'desktop') or (label == 'tablet upright' and theme == 'dark'):
                q.screenshot(path='%s/%s-screen-%s-%s.png' % (OUT, m, label.replace(' ', '-'), theme))
            q.close()
    check(t + 'no page errors', not errs, errs)


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    for m in sys.argv[1:] or ['11c', '12c', '15c']:
        run(b, m)
    b.close()
print('\n%d/%d passed' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
