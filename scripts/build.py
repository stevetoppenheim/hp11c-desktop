#!/usr/bin/env python3
"""Build the Voyager calculators (HP-11C, HP-12C, HP-15C).

    python3 scripts/build.py [11c 12c 15c]

For each model, dist/<model>/ gets:
  HP-11C.html          single-file calculator (works offline, any browser, Add to Home Screen)
  extension/           unpacked Chrome/Edge extension
The ROM is built in: roms/<model>.bin (16-bit little-endian words).
"""
import sys as _sys; _sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import ascii
import base64, json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP, EXT, DIST = (os.path.join(ROOT, d) for d in ('app', 'ext', 'dist'))
VERSION = '1.0.4'
ENGINE = ['nut.js', 'voyager.js', 'voyager-maps.js', 'models.js', 'worker.js']
INFO = {
    '11c': dict(name='HP-11C', short='11C', sub='Scientific Programmable', top='silver', key='1', listex='001-42,21,11', theme='#c4c6c1'),
    '12c': dict(name='HP-12C', short='12C', sub='Financial Programmable', top='gold', key='2', listex='01-   44  1', theme='#cdb176'),
    '15c': dict(name='HP-15C', short='15C', sub='Advanced Scientific Programmable', top='silver', key='5', listex='001-42,21,11', theme='#c4c6c1'),
}


def read(p):
    # the engine files live at the top of the repository; everything else in app/
    if os.path.basename(p) in ('nut.js', 'voyager.js') and not os.path.exists(p):
        p = os.path.join(ROOT, os.path.basename(p))
    with open(p, encoding='utf-8') as f:
        return f.read()


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    s = ascii.for_file(p, s)                       # pure ASCII: reads right under any character set
    with open(p, 'w', encoding='ascii' if p.endswith(('.html', '.js', '.css', '.json')) else 'utf-8') as f:
        f.write(s)


def page(model, css, scripts, icon):
    i = INFO[model]
    h = read(os.path.join(APP, 'index.html'))
    for k, v in (('%TITLE%', i['name'] + ' calculator'), ('%NAME%', i['name']), ('%SUBTITLE%', i['sub']), ('%SHORT%', i['short']),
                 ('%TOP%', i['top']), ('%LISTEX%', i['listex']), ('%MEMEXT%', '.json')):
        h = h.replace(k, v)
    return h.replace('<!--CSS-->', css).replace('<!--SCRIPTS-->', scripts).replace('<!--ICON-->', icon)


def build(model):
    i = INFO[model]
    out = os.path.join(DIST, model)
    shutil.rmtree(out, ignore_errors=True)
    rom = open(os.path.join(ROOT, 'roms', model + '.bin'), 'rb').read()
    rom64 = base64.b64encode(rom).decode()
    icons = os.path.join(out, 'icons')
    subprocess.check_call([sys.executable, os.path.join(ROOT, 'scripts', 'icons.py'), i['short'], icons])
    for f in ENGINE + ['app.js']:
        assert '</script' not in read(os.path.join(APP, f)).lower(), f

    # 1) single file: everything inline, the engine runs from a Blob worker
    ic = base64.b64encode(open(os.path.join(icons, '180.png'), 'rb').read()).decode()
    ic32 = base64.b64encode(open(os.path.join(icons, '32.png'), 'rb').read()).decode()
    icon_tags = ('<link rel="icon" type="image/png" href="data:image/png;base64,%s">\n'
                 '<link rel="apple-touch-icon" href="data:image/png;base64,%s">' % (ic32, ic))
    ids = {'nut.js': 'nut-src', 'voyager.js': 'voyager-src', 'voyager-maps.js': 'maps-src', 'models.js': 'models-src', 'worker.js': 'worker-src'}
    scripts = ''.join('<script id="%s" type="text/plain">\n%s\n</script>\n' % (ids[f], read(os.path.join(APP, f))) for f in ENGINE)
    scripts += '<script id="rom-src" type="application/octet-stream">%s</script>\n' % rom64
    scripts += '<script>\n%s\n%s\nwindow.VOYAGER_MODEL = %s;\n</script>\n' % (read(os.path.join(APP, 'voyager-maps.js')), read(os.path.join(APP, 'models.js')), json.dumps(model))
    scripts += '<script>\n%s\n</script>' % read(os.path.join(APP, 'app.js'))
    single = page(model, '<style>\n' + read(os.path.join(APP, 'style.css')) + '\n</style>', scripts, icon_tags)
    write(os.path.join(out, i['name'] + '.html'), single)

    # 2) extension (no inline scripts allowed)
    ed = os.path.join(out, 'extension')
    os.makedirs(ed)
    shutil.copytree(icons, os.path.join(ed, 'icons'))
    for f in ENGINE + ['app.js', 'style.css']:
        write(os.path.join(ed, f), read(os.path.join(APP, f)))
    shutil.move(os.path.join(ed, 'worker.js'), os.path.join(ed, 'worker-main.js'))
    write(os.path.join(ed, 'worker.js'), "importScripts('nut.js', 'voyager.js', 'voyager-maps.js', 'models.js', 'worker-main.js');\n")
    write(os.path.join(ed, 'rom.js'), 'self.VOYAGER_ROM_B64 = %s;\n' % json.dumps(rom64))
    write(os.path.join(ed, 'ext.js'), "self.VOYAGER_WORKER_URL = 'worker.js';\nself.VOYAGER_MODEL = %s;\n" % json.dumps(model))
    shutil.copy(os.path.join(EXT, 'background.js'), ed)
    ext_page = page(model, '<link rel="stylesheet" href="style.css">',
                    '\n'.join('<script src="%s"></script>' % s for s in ['ext.js', 'rom.js', 'voyager-maps.js', 'models.js', 'app.js']),
                    '<link rel="icon" href="icons/32.png">')
    write(os.path.join(ed, 'calc.html'), ext_page)
    manifest = {
        'manifest_version': 3,
        'name': i['name'] + ' Desktop Calculator',
        'short_name': i['name'],
        'version': VERSION,
        'description': 'The %s %s with its original ROM built in: own window, stack view, programs, copy and paste.' % (i['name'], i['sub'].lower()),
        'action': {'default_title': 'Open the %s calculator (Ctrl+Shift+%s)' % (i['name'], i['key']), 'default_icon': {s: 'icons/%s.png' % s for s in ('16', '32', '48')}},
        'icons': {s: 'icons/%s.png' % s for s in ('16', '32', '48', '128')},
        'background': {'service_worker': 'background.js'},
        'permissions': ['storage'],
        'commands': {'open-calculator': {'suggested_key': {'default': 'Ctrl+Shift+' + i['key'], 'mac': 'MacCtrl+Shift+' + i['key']},
                                         'description': 'Open or bring forward the calculator', 'global': True}},
    }
    write(os.path.join(ed, 'manifest.json'), json.dumps(manifest, indent=2, ensure_ascii=False))
    print('built', model, len(single), 'bytes')


if __name__ == '__main__':
    for m in (sys.argv[1:] or list(INFO)):
        build(m)
