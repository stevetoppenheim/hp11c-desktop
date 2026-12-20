#!/usr/bin/env python3
"""Every way of saving and restoring, end to end, through the page as a person uses it.

    xvfb-run -a python3 tests/save_restore_test.py [11c 12c 15c]

For each model: a program and registers are keyed in by clicking the faceplate, a display mode is set,
then each save path is written, memory is cleared, and the save is read back and checked:
  1. program listing saved as .txt, then opened again and keyed in
  2. program card (.card), read back with the Read a card button
  3. data card (.card): storage registers back, stack untouched
  4. full memory backup (.json): program, registers, stack and display mode all back
  5. a backup or card dropped on the calculator
  6. Continuous Memory: close the page, open it again, everything is still there
  7. a backup from another model is refused with a clear message
"""
import json, os, re, sys, tempfile
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
D = {'0': 47, '1': 37, '2': 38, '3': 39, '4': 27, '5': 28, '6': 29, '7': 17, '8': 18, '9': 19, '.': 48}
res = []
TMP = tempfile.mkdtemp()


def K(s):
    out = []
    for t in s.split():
        out += [D[c] for c in t[1:]] if t.startswith('#') else [int(t)]
    return out


def check(n, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '   ' + repr(info)), flush=True)


M = {  # program keys (in program mode), run keys, result; registers: 2.5 in R1, -7 in R.2
    '11c': dict(prgm='43 31', prog='42 21 11 43 11 43 32', run='#9 32 11', result='81.0000', clear='43 35', fix='42 17 #2', fixed='81.00',
                regs='#2.5 44 #1 #7 16 44 48 #2', rcl1='45 #1', rcl2='45 48 #2', v1='2.50', v2='-7.00', lines=3),
    '15c': dict(prgm='43 31', prog='42 21 11 43 11 43 32', run='#9 32 11', result='81.0000', clear='43 35', fix='42 17 #2', fixed='81.00',
                regs='#2.5 44 #1 #7 16 44 48 #2', rcl1='45 #1', rcl2='45 48 #2', v1='2.50', v2='-7.00', lines=3),
    '12c': dict(prgm='42 31', prog='36 20', run='#9 31', result='81.00', clear='35', fix='42 #4', fixed='81.0000',
                regs='#2.5 44 #1 #7 16 44 48 #2', rcl1='45 #1', rcl2='45 48 #2', v1='2.5000', v2='-7.0000', lines=2),
}


def session(b, m, ctx=None):
    ctx = ctx or b.new_context(viewport={'width': 1000, 'height': 700}, accept_downloads=True)
    p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto('file://%s/dist/%s/%s.html' % (ROOT, m, NAMES[m])); p.wait_for_timeout(1500)
    return ctx, p, errs


def tools(p):
    lcd = lambda: p.evaluate("(document.querySelector('#lcd').getAttribute('aria-label')||'').trim()")
    ann = lambda: p.evaluate("Array.from(document.querySelectorAll('#ann span.on')).map(s=>s.textContent)")
    boxes = {}

    def press(k):
        if k not in boxes:
            bb = p.locator('.key[data-k="%d"]' % k).bounding_box(); boxes[k] = (bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] * 0.45)
        p.mouse.move(*boxes[k]); p.mouse.down(); p.wait_for_timeout(80); p.mouse.up(); p.wait_for_timeout(140)

    def settle():
        last, same = None, 0
        for _ in range(600):
            p.wait_for_timeout(50); cur = (lcd(), tuple(ann())); same = same + 1 if cur == last else 0; last = cur
            if same >= 14 and cur[0] not in ('off', 'blank'): return

    def keys(s):
        for k in K(s): press(k)
        settle()
    return lcd, ann, keys, settle


def save(p, button, name):
    with p.expect_download() as d:
        p.click(button)
    path = os.path.join(TMP, name); d.value.save_as(path); return path, d.value.suggested_filename


def clear_all(p, settle):
    p.click('#bMenu'); p.click('#bReset'); p.click('#bResetYes'); p.wait_for_timeout(1200); settle()


def open_file(p, sel, path):
    p.click('#bProgs'); p.set_input_files(sel, path); p.wait_for_timeout(3500); p.click('#progs [data-close]')


def program_lines(p):
    p.click('#bProgs'); p.fill('#progText', ''); p.click('#bReadProg')
    for _ in range(200):
        p.wait_for_timeout(100)
        if p.input_value('#progText'): break
    t = p.input_value('#progText'); p.click('#progs [data-close]')
    return [l for l in t.splitlines() if l.strip()]


def run(b, m):
    c = M[m]; t = m + ' save and restore: '
    ctx, p, errs = session(b, m)
    lcd, ann, keys, settle = tools(p)
    zero = lcd()
    # set up: program, registers, display mode, a result in X
    keys(c['prgm']); keys('42 33'); keys(c['prog']); keys(c['prgm'])
    keys(c['regs']); keys(c['clear']); keys(c['run'])
    check(t + 'program keyed in by clicking runs', lcd() == c['result'], lcd())
    # 1. listing .txt
    p.click('#bProgs'); p.click('#bReadProg'); p.wait_for_timeout(2500)
    txt, fname = save(p, '#bSaveProg', m + '.txt'); p.click('#progs [data-close]')
    body = open(txt).read()
    check(t + 'listing saved as a .txt file', fname.endswith('.txt') and len([l for l in body.splitlines() if re.match(r'\s*\d+-', l)]) == c['lines'], body)
    # 2. program card, 3. data card, 4. backup
    p.click('#bProgs'); p.fill('#cardName', 'Square')
    card, _ = save(p, '#bWriteProg', m + '-prog.card'); data, _ = save(p, '#bWriteData', m + '-data.card')
    p.click('#progs [data-close]')
    keys(c['fix']); fixed_display = lcd()
    p.click('#bProgs'); backup, bname = save(p, '#bSaveMem', m + '-backup.json'); p.click('#progs [data-close]')
    check(t + 'backup saved as a .json file', bname.endswith('.json'), bname)
    # 1 back: clear, open the .txt (the Read a card button accepts listings), program runs
    clear_all(p, settle)
    check(t + 'clear memory empties program memory', program_lines(p) == [] or all('43,33' in l.replace(' ', ',') for l in program_lines(p)), program_lines(p))
    open_file(p, '#pfile', txt); keys(c['clear']); keys(c['run'])
    check(t + 'listing (.txt) restored: program runs', lcd() == c['result'], lcd())
    # 2 back
    clear_all(p, settle); open_file(p, '#pfile', card); keys(c['clear']); keys(c['run'])
    check(t + 'program card restored: program runs', lcd() == c['result'], lcd())
    # 3 back: registers return, stack is not touched
    clear_all(p, settle); keys('#4 36 #5'); keys(c['fix']); open_file(p, '#pfile', data)
    check(t + 'data card read: stack untouched (X still 5)', p.evaluate('window.__VOYAGER.regs.X') == '5' and p.evaluate('window.__VOYAGER.regs.Y') == '4', p.evaluate('window.__VOYAGER.regs'))
    keys(c['rcl1']); check(t + 'data card restored R1 = 2.5', lcd() == c['v1'], lcd())
    keys(c['rcl2']); check(t + 'data card restored R.2 = -7', lcd() == c['v2'], lcd())
    # 4 back: everything
    clear_all(p, settle); open_file(p, '#mfile', backup)
    check(t + 'backup restored: display and display mode back (%s)' % fixed_display, lcd() == fixed_display, lcd())
    keys(c['rcl1']); check(t + 'backup restored: registers back', lcd() == c['v1'], lcd())
    keys(c['clear']); keys(c['run']); check(t + 'backup restored: program back and runs', lcd() == c['fixed'], lcd())
    # 5. drop a backup on the calculator
    clear_all(p, settle)
    dt = p.evaluate_handle('(txt) => { const dt = new DataTransfer(); dt.items.add(new File([txt], "b.json", {type:"application/json"})); return dt; }', open(backup).read())
    p.dispatch_event('#calc', 'drop', {'dataTransfer': dt}); p.wait_for_timeout(1500); settle()
    check(t + 'backup dropped on the calculator is restored', lcd() == fixed_display, lcd())
    # 6. Continuous Memory across closing and reopening
    p.wait_for_timeout(1500); p.close()
    p = ctx.new_page(); p.goto('file://%s/dist/%s/%s.html' % (ROOT, m, NAMES[m])); p.wait_for_timeout(2000)
    lcd, ann, keys, settle = tools(p); settle()
    check(t + 'closed and reopened: display kept', lcd() == fixed_display, lcd())
    keys(c['clear']); keys(c['run']); check(t + 'closed and reopened: program kept', lcd() == c['fixed'], lcd())
    keys(c['rcl1']); check(t + 'closed and reopened: registers kept', lcd() == c['v1'], lcd())
    # 7. a backup from another model is refused
    other = {'11c': '12c', '12c': '15c', '15c': '11c'}[m]
    fake = os.path.join(TMP, 'other.json'); j = json.load(open(backup)); j['model'] = other; j['state']['model'] = other; json.dump(j, open(fake, 'w'))
    p.click('#bProgs'); p.set_input_files('#mfile', fake); p.wait_for_timeout(1200)
    check(t + 'backup from another model refused with a message', 'not from an' in p.inner_text('#progErr') or 'not an' in p.inner_text('#progErr'), p.inner_text('#progErr'))
    p.click('#progs [data-close]')
    check(t + 'calculator unchanged after the refusal', lcd() == c['v1'], lcd())
    check(t + 'no page errors', not errs, errs)
    ctx.close()


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    for m in sys.argv[1:] or ['11c', '12c', '15c']:
        run(b, m)
    b.close()
print('\n%d/%d passed' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
