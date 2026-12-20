#!/usr/bin/env python3
"""Renders each page inside a replica of the opey.org theme (693 px column and phone) and screenshots it."""
import os, re, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
theme = open(os.path.join(ROOT, 'web', 'theme-mock.css')).read()   # a replica of the opey.org theme
SL = {'11c': 'hp11c', '12c': 'hp12c', '15c': 'hp15c'}; N = {'11c': 'HP-11C', '12c': 'HP-12C', '15c': 'HP-15C'}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    for m in sys.argv[1:] or list(SL):
        for kind in ('product', 'try'):
            s = open(os.path.join(ROOT, 'dist', m, '%s-%s-page.html' % (SL[m], kind)), encoding='utf-8').read()
            desk = '<!doctype html><html><head><meta charset=utf-8><style>%s</style></head><body><div class=top></div><div class=ban></div><div class=wrapc><div class=side></div><div class="main"><h1 class=ttl>%s</h1><div class="entry-content">%s</div></div></div></body></html>' % (theme, N[m], s)
            phone = '<!doctype html><html><head><meta charset=utf-8><meta name=viewport content="width=device-width"><style>%s .m{padding:0 12px}</style></head><body><div class="m entry-content">%s</div></body></html>' % (theme, s)
            for nm, h, vp in (('desk', desk, {'width': 1100, 'height': 900}), ('phone', phone, {'width': 390, 'height': 844})):
                f = '/tmp/pc_%s_%s_%s.html' % (m, kind, nm); open(f, 'w', encoding='utf-8').write(h)
                p = b.new_page(viewport=vp, device_scale_factor=1); errs = []
                p.on('pageerror', lambda e: errs.append(str(e)))
                p.goto('file://' + f); p.wait_for_timeout(3500 if kind == 'try' else 800)
                over = p.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1')
                if kind == 'try':
                    fr = p.frame_locator('iframe')
                    lcd = p.frames[1].evaluate('window.__VOYAGER ? window.__VOYAGER.lcd : ""') if len(p.frames) > 1 else ''
                else: lcd = '-'
                p.screenshot(path='/tmp/pc_%s_%s_%s.png' % (m, kind, nm), full_page=True)
                print(m, kind, nm, 'overflow:', over, 'errors:', errs, 'lcd:', lcd)
                p.close()
    b.close()
