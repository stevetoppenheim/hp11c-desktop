#!/usr/bin/env python3
"""Packages each Voyager model for release.

    python3 scripts/package.py [11c 12c 15c]

dist/<model>/release/
  <NAME>-Desktop-Calculator-v1.0.4.zip     end-user download: extension, web app, guide, README, COPYING
  <NAME>-User-Guide.pdf                    the guide, named for the website
  hp11c-oh-en.pdf / hp12c-ug-en.pdf / hp15c-ce-oh-en.pdf   HP's own guide (beside the download, not in it)
  store/chrome-web-store-v1.0.4.zip        Chrome Web Store upload
  store/edge-addons-v1.0.4.zip             Microsoft Edge Add-ons upload
  <slug>-desktop-github-v1.0.4.zip         GitHub repository package (source, tests, docs and the model's ROM)
  <slug>-product-page.html / <slug>-try-page.html   opey.org pages
"""
import json, os, shutil, subprocess, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docs
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VER = '1.0.4'
# HP's own guide for each model (owner, 19 December 2026: every calculator ships with HP's original guide), bundled
# as the owner supplied it, unchanged (the 15C's is the handbook HP publishes today, for the HP 15c Collector's Edition).
HPGUIDE = {'11c': 'hp11c-oh-en.pdf', '12c': 'hp12c-ug-en.pdf', '15c': 'hp15c-ce-oh-en.pdf'}


def zipdir(zpath, items):
    os.makedirs(os.path.dirname(zpath), exist_ok=True)
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
        for disk, arc in items:
            if os.path.isdir(disk):
                for r, _, fs in os.walk(disk):
                    for f in sorted(fs):
                        p = os.path.join(r, f); z.write(p, os.path.join(arc, os.path.relpath(p, disk)))
            else:
                z.write(disk, arc)


def package(m):
    i = docs.I[m]; n = i['n']
    d = os.path.join(ROOT, 'dist', m); rel = os.path.join(d, 'release')
    shutil.rmtree(rel, ignore_errors=True); os.makedirs(rel)
    txt = os.path.join(d, 'docs-text'); docs.write_all(m, txt)
    ext = os.path.join(d, 'extension'); html = os.path.join(d, n + '.html'); pdf = os.path.join(d, n + '-User-Guide.pdf')
    hpg = os.path.join(ROOT, 'guides', HPGUIDE[m])
    for f in (ext, html, pdf, hpg):
        assert os.path.exists(f), f
    # end-user download
    pk = '%s-Desktop-Calculator' % n
    zipdir(os.path.join(rel, '%s-v%s.zip' % (pk, VER)), [
        (ext, pk + '/' + n + '-extension'), (html, pk + '/' + n + '.html'), (pdf, pk + '/' + n + '-User-Guide.pdf'),
        (os.path.join(txt, 'README.txt'), pk + '/README.txt'), (os.path.join(ROOT, 'LICENSE'), pk + '/COPYING.txt')])
    shutil.copy(pdf, os.path.join(rel, n + '-User-Guide.pdf')); shutil.copy(hpg, rel)
    # store uploads: neutral names (no HP trademark leading the listing)
    sd = os.path.join(d, 'store-build'); shutil.rmtree(sd, ignore_errors=True); shutil.copytree(ext, sd)
    man = json.load(open(os.path.join(sd, 'manifest.json')))
    man['name'] = i['s'] + ' Desktop Calculator'; man['short_name'] = i['s']
    man['description'] = 'Voyager-style %s RPN calculator with the original %s ROM built in: own window, stack view, magnetic cards, copy and paste.' % (i['kind'], i['s'])
    json.dump(man, open(os.path.join(sd, 'manifest.json'), 'w'), indent=2, ensure_ascii=False)
    for name in ('chrome-web-store', 'edge-addons'):
        zipdir(os.path.join(rel, 'store', '%s-v%s.zip' % (name, VER)), [(sd, '')])
    shutil.rmtree(sd)
    # GitHub repository package
    repo = os.path.join(d, 'github', i['slug'] + '-desktop'); shutil.rmtree(os.path.dirname(repo), ignore_errors=True); os.makedirs(repo)
    for f in ('nut.js', 'voyager.js', 'harness.js', 'wtest.js', 'ptest.js', 'ctest.js', 'LICENSE'):
        shutil.copy(os.path.join(ROOT, f), repo)
    for sub in ('app', 'ext', 'scripts', 'tests', 'web'):
        shutil.copytree(os.path.join(ROOT, sub), os.path.join(repo, sub), ignore=shutil.ignore_patterns('__pycache__', 'nut.js', 'voyager.js') if sub == 'app' else shutil.ignore_patterns('__pycache__'))
    os.makedirs(os.path.join(repo, 'docs', 'img'))
    shutil.copy(os.path.join(ROOT, 'docs', m + '-guide.html'), os.path.join(repo, 'docs', 'user-guide.html'))
    for f in os.listdir(os.path.join(ROOT, 'docs', 'img')):
        if f.startswith(m + '-'): shutil.copy(os.path.join(ROOT, 'docs', 'img', f), os.path.join(repo, 'docs', 'img'))
    for k in ('README.md', 'CREDITS.md', 'CHANGELOG.md', 'PRIVACY.md', 'SECURITY.md', 'docs/BUILDING-AND-TESTING.md', 'docs/USAGE-AUDIT.md'):
        shutil.copy(os.path.join(txt, k), os.path.join(repo, k))
    os.makedirs(os.path.join(repo, 'roms'))
    shutil.copy(os.path.join(ROOT, 'roms', m + '.bin'), os.path.join(repo, 'roms', m + '.bin'))   # owner: "always include the roms"
    open(os.path.join(repo, '.gitignore'), 'w').write('dist/\nroms/*\n!roms/%s.bin\nnode_modules/\n__pycache__/\n' % m)
    # the app keeps its own copies of the engine files at build time
    gh = os.path.join(rel, '%s-desktop-github-v%s.zip' % (i['slug'], VER))
    zipdir(gh, [(repo, i['slug'] + '-desktop')])
    for f in (i['slug'] + '-product-page.html', i['slug'] + '-try-page.html'):
        if os.path.exists(os.path.join(d, f)): shutil.copy(os.path.join(d, f), rel)   # first pass: the pages are written after it
    print(m, sorted(os.listdir(rel)))


if __name__ == '__main__':
    for m in sys.argv[1:] or list(docs.I):
        package(m)
