#!/usr/bin/env python3
"""opey.org pages for each Voyager model: the product page and the Try page.

Built from the HP-41CX page system (same scoped CSS, palette and section patterns),
with the content written for each calculator.   python3 scripts/pages.py [11c 12c 15c]
"""
import sys as _sys; _sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import ascii
import base64, html, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, 'web', 'page-template.html')    # the shared CryptSecure product-page template
UP = 'https://www.opey.org/opeyit/wp-content/uploads/2026/12/'
SITE = 'https://www.opey.org/opeyit/'
GH = 'https://github.com/stevetoppenheim/'

M = {
 '11c': dict(n='HP-11C', s='11C', slug='hp11c', key='1', zero='0.0000', years='1981&ndash;1989', kind='scientific programmable',
   tag='The pocket scientific that engineers never put down.',
   sub='The original HP-11C system software, running on a faithful emulation of the Voyager&rsquo;s own processor. <strong>Every key, function, program step and error message works exactly as it does on your calculator.</strong> Tap it on your iPhone, iPad or Android phone, run it in any browser, or install the desktop app that opens with one keystroke from Excel. Continuous Memory keeps everything, and magnetic cards save your programs.',
   her_h='The scientific Voyager.', her_lead='In 1981 HP folded a full scientific keyboard, statistics and 203 lines of keystroke programming into a case slim enough for a shirt pocket. The HP-11C was made until 1989 and is still prized for how it feels in the hand.',
   tape=[('1981', 'Voyager arrives', 'The HP-11C and HP-12C open HP&rsquo;s Voyager series: landscape, slim, low-power CMOS, months on three small cells.'),
         ('1981', 'HP-11C', 'Scientific functions, hyperbolics, statistics, random numbers, indirect addressing and up to 203 program lines.'),
         ('1982', 'The family grows', 'The 10C, 15C and 16C join, all on the same Voyager design and Nut processor.'),
         ('1989', 'End of production', 'After eight years the 11C was retired. Its keyboard layout lives on in calculators people still buy today.')],
   now='It runs again, on its own software.', nowp='This is not a look-alike. The calculator executes the original HP-11C ROM on an emulation of the Voyager&rsquo;s Nut processor, instruction by instruction, so it behaves the way yours did.',
   srcs=[('https://www.hpmuseum.org/hp11c.htm', 'Museum of HP Calculators'), ('https://www.si.edu/object/nmah_1692041', 'Smithsonian National Museum of American History')],
   stack=[('T', '0'), ('Z', '9.81'), ('Y', '2.718281828'), ('X', '3.141592654'), ('LSTx', '2')], fin=None,
   library=[
     ('HP', 'HP heritage', 'History and the museums', '', [
       ('https://www.hpmuseum.org/hp11c.htm', 'The Museum of HP Calculators: HP-11C', 'hpmuseum.org', 'The collector&rsquo;s history of the 11C: its functions, its programming and its place in the Voyager family.'),
       ('https://www.si.edu/object/nmah_1692041', 'HP-11C at the Smithsonian', 'si.edu', 'The National Museum of American History&rsquo;s HP-11C, in its case.')]),
     ('DOC', 'Manuals', 'HP&rsquo;s original handbooks', ' x41-gold', [
       (UP + 'hp11c-oh-en.pdf', 'HP-11C Owner&rsquo;s Handbook (on this site)', 'opey.org', 'HP&rsquo;s own handbook, included with this calculator: every keystroke and example applies as printed (PDF).'),
       ('https://literature.hpcalc.org/items/550', 'HP-11C Owner&rsquo;s Handbook and Problem-Solving Guide', 'HP Literature', 'HP part 00011-90001, Revision F, June 1985: the full colour scan, 264 pages.'),
       ('https://literature.hpcalc.org/', 'HP Calculator Literature', 'literature.hpcalc.org', 'The archive of HP calculator manuals, solutions books and training guides.')]),
   ]),
 '12c': dict(n='HP-12C', s='12C', slug='hp12c', key='2', zero='0.00', years='1981&ndash;today', kind='financial programmable',
   tag='The calculator of Wall Street, on every screen you own.',
   sub='The original HP-12C system software, running on a faithful emulation of the Voyager&rsquo;s own processor. <strong>Every TVM key, cash flow, bond, depreciation and date calculation gives exactly the answer your 12C gives</strong>, to the cent. Tap it on your iPhone, iPad or Android phone, run it in any browser, or install the desktop app that sits beside Excel.',
   her_h='The longest-running calculator HP ever made.', her_lead='Introduced in 1981 and never out of production, the HP-12C became the standard tool of bankers, brokers, real-estate agents and business students. Its top row, n, i, PV, PMT, FV, is the language of finance.',
   tape=[('1981', 'HP-12C', 'Launched with the 11C as the first Voyagers: time value of money, cash flows, bonds, depreciation and calendar arithmetic, all programmable.'),
         ('1980s', 'The standard', 'Business schools and financial firms adopt it. RPN and the gold-and-black case become a badge of the trade.'),
         ('2000s', 'Still in production', 'New editions keep the same keyboard and the same answers; HP calls it its longest-selling calculator.'),
         ('Today', 'Permitted in the exams', 'The 12C is still sold and still allowed in professional finance exams such as the CFA and CFP.')],
   now='Every 12C answer, to the cent.', nowp='This is not a look-alike. The calculator executes the original HP-12C ROM on an emulation of the Voyager&rsquo;s Nut processor. The mortgage, savings, NPV, IRR and day-count examples from the owner&rsquo;s handbook give identical results.',
   srcs=[('https://www.hpmuseum.org/hp12c.htm', 'Museum of HP Calculators'), ('https://www.hpe.com/us/en/about/history/innovation-gallery/042-product.html', 'HP Innovation Gallery')],
   stack=[('T', '0'), ('Z', '0'), ('Y', '100000'), ('X', '-599.5505251'), ('LSTx', '0')],
   fin=[('n', '360'), ('i', '0.5'), ('PV', '100000'), ('PMT', '-599.5505251'), ('FV', '0')],
   library=[
     ('HP', 'HP heritage', 'History, the museums and HP today', '', [
       ('https://www.hpmuseum.org/hp12c.htm', 'The Museum of HP Calculators: HP-12C', 'hpmuseum.org', 'Why the 12C has outlived every calculator around it.'),
       ('https://www.hpe.com/us/en/about/history/innovation-gallery/042-product.html', 'HP Innovation Gallery: the HP-12C', 'hpe.com', 'HP&rsquo;s own history page: the standard business calculator and HP&rsquo;s longest-selling calculator.'),
       ('https://www.hp.com/us-en/shop/pdp/hp-12c-english-calculator', 'Buy a real HP 12C', 'hp.com', 'The 12C is still made. Keep one on your desk too.')]),
     ('DOC', 'Manuals', 'HP&rsquo;s original handbooks', ' x41-gold', [
       (UP + 'hp12c-ug-en.pdf', 'HP 12c User&rsquo;s Guide (on this site)', 'opey.org', 'HP&rsquo;s own user&rsquo;s guide (Edition 5), included with this calculator: every keystroke and example applies as printed (PDF).'),
       ('https://literature.hpcalc.org/items/560', 'HP-12C Owner&rsquo;s Handbook and Problem-Solving Guide', 'HP Literature', 'HP part 00012-90001, Edition 2, January 1992: the full colour scan, 252 pages.'),
       ('https://literature.hpcalc.org/community/hp12c-sh-en.pdf', 'HP-12C Solutions Handbook', 'HP Literature', 'HP&rsquo;s book of worked applications: lending, forecasting, investment analysis and more (PDF).'),
       ('https://literature.hpcalc.org/community/hp12c-tg-en.pdf', 'HP-12C Training Guide', 'HP Literature', 'HP&rsquo;s step-by-step course, from amortization schedules to IRR (PDF).')]),
   ]),
 '15c': dict(n='HP-15C', s='15C', slug='hp15c', key='5', zero='0.0000', years='1982&ndash;1989', kind='advanced scientific programmable',
   tag='Complex numbers, matrices, SOLVE and &int;, in your pocket.',
   sub='The original HP-15C system software, running on a faithful emulation of the Voyager&rsquo;s own processor. <strong>SOLVE, &int;, complex numbers and matrices work exactly as they do on your calculator</strong>, with the full 448 lines of program memory. Tap it on your iPhone, iPad or Android phone, run it in any browser, or install the desktop app that opens with one keystroke from Excel.',
   her_h='The flagship Voyager.', her_lead='The HP-15C of 1982 put a root finder, numerical integration, complex arithmetic and matrix operations into a pocket calculator. Engineers and scientists loved it so much that HP brought it back twice.',
   tape=[('1982', 'HP-15C', 'The advanced scientific Voyager: SOLVE, &int;, complex numbers and matrices, programmable from the keyboard.'),
         ('1982', 'Advanced Functions Handbook', 'HP publishes a whole book on how the 15C finds roots, integrates and inverts matrices.'),
         ('1989', 'End of production', 'The 15C is retired, and prices for used calculators start to climb.'),
         ('2011 &middot; 2023', 'Back by demand', 'HP reissues it as the 15C Limited Edition, then the 15C Collector&rsquo;s Edition.')],
   now='It runs again, on its own software.', nowp='This is not a look-alike. The calculator executes the original HP-15C ROM on an emulation of the Voyager&rsquo;s Nut processor. SOLVE, &int;, matrices and complex numbers give the same results as the handbook.',
   srcs=[('https://hpmuseum.net/display_item.php?hw=639', 'HP Computer Museum'), ('https://www.computerhistory.org/collections/catalog/X1428.97', 'Computer History Museum')],
   stack=[('T', '0'), ('Z', '0'), ('Y', '2'), ('X', '1.414213562'), ('LSTx', '1.414213562')], fin=None,
   library=[
     ('HP', 'HP heritage', 'History and the museums', '', [
       ('https://hpmuseum.net/display_item.php?hw=639', 'HP-15C in the HP Computer Museum', 'hpmuseum.net', 'Introduced 1982 by HP&rsquo;s Corvallis Division at $135.'),
       ('https://www.computerhistory.org/collections/catalog/X1428.97', 'HP-15C at the Computer History Museum', 'computerhistory.org', 'The museum&rsquo;s HP-15C, with its case and original box.')]),
     ('DOC', 'Manuals', 'HP&rsquo;s original handbooks', ' x41-gold', [
       (UP + 'hp15c-ce-oh-en.pdf', 'HP 15c Owner&rsquo;s Handbook (on this site)', 'opey.org', 'HP&rsquo;s own handbook, the one HP publishes today (Collector&rsquo;s Edition, 2023), included with this calculator; its keystrokes are the HP-15C&rsquo;s (PDF).'),
       ('https://literature.hpcalc.org/community/hp15c-oh-en.pdf', 'HP-15C Owner&rsquo;s Handbook', 'HP Literature', 'HP part 00015-90001, Revision G, November 1985 (PDF).'),
       ('https://literature.hpcalc.org/items/577', 'HP-15C Advanced Functions Handbook', 'HP Literature', 'How SOLVE, &int;, complex numbers and matrices work: HP part 00015-90011, August 1982, 228 pages.'),
       ('https://literature.hpcalc.org/official/hp15c-ce-oh-en.pdf', 'HP 15c Collector&rsquo;s Edition Owner&rsquo;s Handbook', 'HP Literature', 'The 2023 handbook for the reissued 15C (PDF).')]),
   ]),
}
COMMON_LIB = [
  ('ROM', 'The software', 'Where it comes from', ' x41-key', [
    ('https://github.com/brouhaha/nonpareil', 'Nonpareil, by Eric Smith', 'GitHub', 'The open-source simulator this calculator is ported from; it also preserves the Voyager ROM images.'),
    ('https://www.hpcalc.org/', 'HP Calculator Archive', 'hpcalc.org', 'Eric Rechlin&rsquo;s archive of software and documentation for HP calculators since 1997.')]),
  ('USER', 'Community', 'The people who keep it going', ' x41-grn', [
    ('https://www.hpmuseum.org/forum/', 'HP Forum', 'hpmuseum.org', 'A very active HP calculator community, with decades of Voyager knowledge in its archives.'),
    ('https://hpcc.org/', 'HP Calculator Club', 'hpcc.org', 'The HP Calculator Club and its journal, Datafile.')]),
]


def svg(t, i):
    return re.findall(r'<svg.*?</svg>', t, flags=re.S)[i]


def section(t, name):
    a = t.index('<!-- ================= ' + name)
    b = t.index('<!-- =================', a + 10)
    return a, b


def product(model):
    i = M[model]; t = open(TEMPLATE, encoding='utf-8').read()
    n, s = i['n'], i['s']
    PLAY, DL = svg(t, 0), svg(t, 1)
    zipn, pdfn = '%s-Desktop-Calculator-v1.0.4.zip' % n, '%s-User-Guide.pdf' % n
    try_url, page_url, gh = SITE + i['slug'] + '-try-page/', SITE + i['slug'] + '/', GH + i['slug'] + '-desktop'
    img = base64.b64encode(open(os.path.join(ROOT, 'docs', 'img', model + '-calculator.webp'), 'rb').read()).decode()

    def rep(a, b):
        nonlocal t
        t = t.replace(a, b)
    # header
    # the template's own header is the first comment after the <!-- wp:html --> block marker, which stays
    h0 = t.index('<!--\n====='); h1 = t.index('-->', h0) + 3
    t = t[:h0] + '''<!--
=====================================================
%s DESKTOP CALCULATOR PAGE  (opey.org/opeyit/%s/)
Page rev 1.4  |  2026-12-19  |  calculator 1.0.4 (%s built in)
Built on the CryptSecure page system: same navy and gold palette, type, buttons and sections.
Self-contained: scoped CSS under #h41, no JavaScript (FAQ uses native <details>).
Paste into ONE Custom HTML block on a page with the slug  %s
Before publishing, upload to Media (December 2026, so the files land in /2026/12/):
  %s
  %s
=====================================================
-->''' % (n.upper(), i['slug'], n, i['slug'], zipn, pdfn) + t[h1:]
    # hero
    a, b = section(t, 'HERO')
    hero = '''<!-- ================= HERO ================= -->
<header class="x41-hero">
  <div class="x41-wrap">
    <div class="x41-hero-g" style="grid-template-columns:1fr !important">
      <div class="x41-hero-t">
        <div class="x41-badges">
          <span class="x41-bdg x41-bdg-gold">Version 1.0.4</span>
          <span class="x41-bdg x41-bdg-new">Free &amp; open source</span>
          <span class="x41-bdg x41-bdg-line">Desktop &middot; Phone &middot; Tablet</span>
        </div>
        <h1>%(n)s Desktop Calculator</h1>
        <p class="x41-tag">%(tag)s</p>
        <p class="x41-sub">%(sub)s</p>
        <div class="x41-ctas">
          <a href="%(try)s" class="x41-btn x41-btn-gold">%(PLAY)sOpen it now, on any device</a>
          <a href="%(zip)s" class="x41-btn x41-btn-ghost" download>%(DL)sDownload for desktop</a>
        </div>
        <p class="x41-hnote">iPhone &middot; iPad &middot; Android &middot; Windows &middot; Mac &middot; Linux &middot; Chromebook &middot; Free, no account</p>
        <div class="x41-tlinks">
          <a class="x41-tlink" href="#heritage">%(years)s</a>
          <a class="x41-tlink" href="#faithful">What&rsquo;s faithful</a>
          <a class="x41-tlink" href="#programs">Magnetic cards</a>
          <a class="x41-tlink" href="#install">Install</a>
          <a class="x41-tlink" href="#library">%(s)s library</a>
        </div>
      </div>
      <div class="x41-hero-pic" style="max-width:640px !important;margin:6px auto 0 !important">
        <img src="data:image/webp;base64,%(img)s" alt="The %(n)s Desktop Calculator: the landscape Voyager keyboard with gold f and blue g functions and the ten-digit display" width="1296" height="800" loading="eager" decoding="async" style="width:100%% !important;max-width:100%% !important;height:auto !important;border-radius:14px !important;transform:none !important">
      </div>
    </div>
  </div>
</header>
<div class="x41-trim" aria-hidden="true"></div>

''' % dict(i, PLAY=PLAY, DL=DL, try_=try_url, zip=UP + zipn, img=img, **{'try': try_url})
    t = t[:a] + hero + t[b:]
    # trust bar labels
    rep('Original 41CX ROM', 'Original %s ROM' % s)
    rep('Programs to disk', 'Magnetic cards')
    # download section
    rep('The 41 was built to go wherever its owner went: the lab, the cockpit, the field, orbit. This one does too.', 'The Voyagers were built to go everywhere in a pocket. This one does too.')
    rep('Either way it comes up as a genuine HP-41CX, ready to use.', 'Either way it comes up as a genuine %s, ready to use.' % n)
    rep('Made for touch: tap the keys like the real 41', 'Made for touch: tap the keys like the real %s' % s)
    rep('Save and load programs and backups', 'Programs on magnetic cards, and backups')
    rep('<span class="x41-lcd">41CX</span>', '<span class="x41-lcd">%s</span>' % s)
    import pypdf   # the guide's real page count and the download's real size (stated on the page)
    pages = len(pypdf.PdfReader(os.path.join(ROOT, 'dist', m, n + '-User-Guide.pdf')).pages)
    import glob
    zs = glob.glob(os.path.join(ROOT, 'dist', m, 'release', '%s-Desktop-Calculator-v*.zip' % n))
    assert len(zs) == 1, ('run scripts/package.py before pages.py: the page states the download size', zs)
    zp = zs[0]
    size = '%.1f MB' % (os.path.getsize(zp) / 1e6)
    rep('Free &middot; PDF &middot; 10 pages', 'Free &middot; PDF &middot; %d pages' % pages)
    rep('Install, first start, keyboard shortcuts, the stack view, saving and loading programs, memory backups, plug-in modules and troubleshooting, with real screenshots.',
        'The %s&rsquo;s story, install on every device, the keyboard, worked examples from the handbook, the stack view, programs, magnetic cards, backups and troubleshooting, with real screenshots.' % n)
    rep('<span>Programs</span><span>Backups</span><span>Modules</span>', '<span>Worked examples</span><span>Programs</span><span>Magnetic cards</span>')
    rep('1.4 MB &middot; Chrome or Edge 116+', size + ' &middot; Chrome or Edge 116+')
    # heritage
    a, b = section(t, 'HERITAGE')
    tape = ''.join('<div class="x41-yr%s"><div class="x41-yr-n">%s</div><h4>%s</h4><p>%s</p></div>\n' % (' x41-key' if k == 1 else '', y, h, p) for k, (y, h, p) in enumerate(i['tape']))
    her = '''<!-- ================= HERITAGE ================= -->
<section class="x41-sec x41-her" id="heritage">
  <div class="x41-wrap">
    <div class="x41-head">
      <span class="x41-kicker"><span class="x41-kc">LBL</span>A Hewlett-Packard classic</span>
      <h2 class="x41-h2">%s</h2>
      <p class="x41-lead">%s</p>
    </div>
    <div class="x41-tape">
%s    </div>
    <div class="x41-her-now">
      <div class="x41-yr-n">2026</div>
      <div><h3>%s</h3><p>%s</p></div>
    </div>
    <p class="x41-her-fine">Sources: %s</p>
  </div>
</section>

''' % (i['her_h'], i['her_lead'], tape, i['now'], i['nowp'], ' &middot; '.join('<a href="%s" target="_blank" rel="noopener">%s</a>' % x for x in i['srcs']))
    t = t[:a] + her + t[b:]
    # faithful
    a, b = section(t, 'FAITHFUL')
    cards = [
        ('ON', 'The genuine %s' % s, 'HP&rsquo;s own %s system software runs unchanged on an emulation of the Voyager&rsquo;s Nut processor: every function, every message, every rounding.' % n),
        ('f', 'Three functions per key', 'White on the key, gold <b>f</b> above it, blue <b>g</b> on its front, exactly as HP printed them. The display shows f or g while a shift is pending.'),
        ('R/S', 'Real Voyager speed', 'Programs run at the original pace. For long jobs, switch to 2&times;, 10&times; or full speed.'),
        ('STO', 'Continuous Memory', 'Close the window or restart the computer: registers, programs and modes are all still there, as they are in a Voyager with the power off.'),
        ('P/R', 'Key codes, like the original', 'Program mode shows each step as its key codes, so listings from the owner&rsquo;s handbook and the forums can be keyed straight in.'),
        ('ENTER', 'Your PC keyboard too', 'Digits, <kbd>Enter</kbd> and the arithmetic keys work as expected; <kbd>F</kbd> and <kbd>G</kbd> are the shifts, <kbd>S</kbd> is STO and <kbd>R</kbd> is RCL.'),
    ]
    fa = '''<!-- ================= FAITHFUL ================= -->
<section class="x41-sec" id="faithful">
  <div class="x41-wrap">
    <div class="x41-head">
      <span class="x41-kicker"><span class="x41-kc">USER</span>Faithful to the original</span>
      <h2 class="x41-h2">It feels like your %s, because it is your %s&rsquo;s software.</h2>
      <p class="x41-lead">The faceplate follows the real %s: the landscape Voyager keyboard, the ten-digit liquid-crystal display and every annunciator.</p>
    </div>
    <div class="x41-fgrid">
%s    </div>
  </div>
</section>

''' % (s, s, n, ''.join('      <div class="x41-fc"><span class="x41-kc">%s</span><h4>%s</h4><p>%s</p></div>\n' % c for c in cards))
    t = t[:a] + fa + t[b:]
    # desk: stack panel
    a, b = section(t, 'DESK')
    regs = ''.join('        <div class="x41-reg%s"><b>%s</b><span>%s</span></div>\n' % (' x41-x' if k == 'X' else '', k, v) for k, v in i['stack'])
    if i['fin']:
        regs += ''.join('        <div class="x41-reg"><b>%s</b><span>%s</span></div>\n' % (k, v) for k, v in i['fin'])
    desk = t[a:b]
    desk = re.sub(r'(<div class="x41-stk-h">.*?</div>\n)(.*?)(        <p class="x41-stk-n">)', lambda m_: m_.group(1) + regs + m_.group(3), desk, flags=re.S)
    desk = desk.replace('A 41 that works alongside Excel.', 'A %s that works alongside Excel.' % s).replace('See <b>T, Z, Y, X, LASTx and ALPHA</b> at full precision',
        'See <b>T, Z, Y, X and LASTx</b>%s at full precision' % (' and <b>n, i, PV, PMT, FV</b>' if i['fin'] else ''))
    desk = desk.replace('<li><kbd>Ctrl</kbd>+<kbd>C</kbd> copies X into a spreadsheet cell</li>',
        '<li><kbd>Ctrl</kbd>+<kbd>C</kbd> copies X into a spreadsheet cell, in your computer&rsquo;s own format (1234,5 in Germany)</li>')
    desk = desk.replace('<li><kbd>Ctrl</kbd>+<kbd>V</kbd> keys a number in, separators and exponents included</li>',
        '<li><kbd>Ctrl</kbd>+<kbd>V</kbd> keys a number in: currency, separators, accounting negatives; a block of cells fills R0, R1&hellip;</li>\n'
        '          <li>A <b>paper tape</b> lists every number, function and result, to print, copy or save</li>\n'
        '          <li>HP&rsquo;s own <b>self-test</b> (ON + &times;) and <b>keyboard test</b> (ON + &divide;), from Settings, as on the calculator</li>')
    assert 'paper tape' in desk, 'desk list changed'
    t = t[:a] + desk + t[b:]
    # programs: magnetic cards
    a, b = section(t, 'PROGRAMS')
    ex = {'11c': '001-42,21,11\n002-    43 11\n003-    43 32', '15c': '001-42,21,11\n002-    43 11\n003-    43 32', '12c': '01-    45  1\n02-    45  2\n03-       20\n04-43,33 00'}[model]
    prog = '''<!-- ================= PROGRAMS ================= -->
<section class="x41-sec" id="programs">
  <div class="x41-wrap">
    <div class="x41-prog">
      <div class="x41-prog-vis" aria-hidden="true">
        <div class="x41-ptape"><pre>%s</pre><small>program listing &middot; key codes</small></div>
        <div class="x41-mcard"><div class="x41-tr">&#9654;<i>1</i></div><div class="x41-nm"><b>%s</b><span>program card</span></div><div class="x41-tr">&#9664;<i>2</i></div></div>
        <p class="x41-mcap">The card reader, reborn for the %s.</p>
      </div>
      <div>
        <span class="x41-kicker"><span class="x41-kc">P/R</span>Magnetic cards</span>
        <h3 style="font-size:24px !important;font-weight:800 !important;color:#1a2a3a !important;margin:0 0 10px !important">Write it on a card. Read it back any time.</h3>
        <p style="font-size:15px !important;color:#5a6573 !important;margin:0 0 6px !important">HP&rsquo;s programmable calculators of the 1970s kept programs on little magnetic cards. This edition gives the %s a card reader of its own: write your program or your registers to a labelled card, keep it, share it, and read it back with a click or by dropping it on the calculator.</p>
        <div class="x41-fmt">
          <div><b>Program cards</b><span>The whole program, read back exactly as you keyed it.</span></div>
          <div><b>Data cards</b><span>The storage registers, read back without disturbing the stack.</span></div>
          <div><b>Listings</b><span>Readable <code>.txt</code> in key codes, as the %s shows them.</span></div>
          <div><b>Memory backups</b><span>One file restores the whole calculator, exactly.</span></div>
        </div>
      </div>
    </div>
  </div>
</section>

''' % (ex, 'PAYMENT' if model == '12c' else 'SQUARE', s, s, s)
    t = t[:a] + prog + t[b:]
    # library
    a = t.index('<!-- ================= HP-41 LIBRARY'); b = t.index('<!-- =================', a + 10)
    blocks = ''
    for kc, h3, sub, cls, links in i['library'][:1] + COMMON_LIB[:1] + i['library'][1:] + COMMON_LIB[1:]:
        lis = ''.join('          <li><a href="%s" target="_blank" rel="noopener"><b>%s</b><i>%s</i><span>%s</span></a></li>\n' % l for l in links)
        blocks += '      <div class="x41-lc%s">\n        <div class="x41-lc-h"><span class="x41-kc">%s</span><div><h3>%s</h3><span class="x41-lc-s">%s</span></div></div>\n        <ul class="x41-ll">\n%s        </ul>\n      </div>\n' % (cls, kc, h3, sub, lis)
    lib = '''<!-- ================= %s LIBRARY (links checked 14 December 2026) ================= -->
<section class="x41-sec x41-gray" id="library">
  <div class="x41-wrap">
    <div class="x41-head">
      <span class="x41-kicker"><span class="x41-kc">CAT</span>The %s library</span>
      <h2 class="x41-h2">Where the %s still lives.</h2>
      <p class="x41-lead">The museums that keep its story, HP&rsquo;s original handbooks, the software&rsquo;s source and the community that never put the Voyagers down.</p>
    </div>
    <div class="x41-lib">
%s    </div>
  </div>
</section>

''' % (n, s, s, blocks)
    t = t[:a] + lib + t[b:]
    # FAQ
    a, b = section(t, 'FAQ')
    faq = [
        ('Is it really the %s, or a look-alike?' % n, 'It is the real software. The emulator recreates the Voyager&rsquo;s Nut processor and display, and runs HP&rsquo;s original %s ROM on it. Results, messages and even the quirks match the calculator.' % n),
        ('Does it need an internet connection?', 'No. The desktop app and the <code>%s.html</code> file run entirely offline, with everything built in. The web app needs a connection only to open the page. Your calculations never leave your device.' % n),
        ('How do I keep my programs?', 'Everything is saved automatically. Write a <strong>program card</strong> or a <strong>data card</strong> to keep a copy you can label and share, or use <strong>Save backup</strong> for the whole calculator in one file.'),
        ('Can I key in programs from the handbook or a forum?', 'Yes. Paste a listing in key codes, such as <code>%s</code>, and the calculator keys it in itself, line by line.' % ('001-42,21,11' if model != '12c' else '01-     20')),
        ('Which devices and browsers does it work on?', 'Practically all of them. The <strong>web app</strong> runs in Safari, Chrome, Edge, Firefox and Samsung Internet on iPhone, iPad, Android, Mac, Windows, Linux and Chromebook. The <strong>desktop app</strong> adds a global hotkey and an always-on-top window, and installs in Chrome or Edge.'),
        ('Is there an iPhone or Android app?', 'No app store needed. Open <a href="%s">the web app</a> and choose <strong>Add to Home Screen</strong>. It gets its own icon and opens full screen like an app. Turn the phone sideways for the biggest keys, just like the real %s.' % (try_url, s)),
        ('Is it really free?', 'Yes, and open source under the GPL-3.0. No ads, no tracking, nothing collected. <a href="%s" target="_blank" rel="noopener">The user guide</a> covers everything else.' % (UP + pdfn)),
    ]
    if model == '12c':
        faq.insert(1, ('Are the financial answers exactly the same as my 12C?', 'Yes: it runs HP&rsquo;s original 12C ROM. The owner&rsquo;s handbook examples for loans, savings, NPV, IRR and day counts give identical results, to the cent.'))
    fq = '''<!-- ================= FAQ ================= -->
<section class="x41-sec">
  <div class="x41-wrap">
    <div class="x41-head">
      <span class="x41-kicker"><span class="x41-kc">?</span>Questions</span>
      <h2 class="x41-h2">Frequently Asked Questions</h2>
    </div>
    <div class="x41-faq">
%s    </div>
  </div>
</section>

''' % ''.join('      <details%s><summary>%s</summary><div class="x41-ans">%s</div></details>\n' % (' open' if k == 0 else '', q, a_) for k, (q, a_) in enumerate(faq))
    t = t[:a] + fq + t[b:]
    # tribute, final, footer and the rest: names, links, hotkey
    rep('The HP-41 was one of the great machines of its era: programmable, expandable and built to last. I worked at HP, and this project is my thank-you to the people who designed it and to everyone who still keeps one within reach.',
        'The Voyagers were some of the finest calculators ever built: slim, tough, frugal with power and a pleasure to use. I worked at HP, and this project is my thank-you to the people in Corvallis who designed them and to everyone who still keeps one within reach.')
    rep('Put a 41 back on your desk, and in your pocket.', 'Put an %s back on your desk, and in your pocket.' % s if s[0] in '1' and s.startswith('1') and s in ('11C',) else 'Put a %s back on your desk, and in your pocket.' % s)
    rep('The original HP-41CX software, on every screen you own.', 'The original %s software, on every screen you own.' % n)
    rep('HP, HP-41 and HP-41CX are trademarks of HP Inc.', 'HP and %s are trademarks of HP Inc.' % n)
    rep('HP-41CX ROM image from the Nonpareil project.', '%s ROM image from the Nonpareil project.' % n)
    rep('Processor emulation ported from Nonpareil by Eric Smith (GPL-3.0);', 'Processor emulation ported from Nonpareil by Eric Smith (GPL-3.0);')
    rep('HP41CX-Desktop-Calculator-v1.0.0.zip', zipn)
    rep('HP41CX-User-Guide.pdf', pdfn)
    rep(SITE + 'hp41cx-try-page/', try_url)
    rep('opey.org/opeyit/hp41cx-try-page', 'opey.org/opeyit/' + i['slug'] + '-try-page')
    rep(SITE + 'hp41cx/', page_url)
    rep('https://github.com/stevetoppenheim/hp41cx-desktop', gh)
    rep('Ctrl+Shift+4', 'Ctrl+Shift+' + i['key']); rep('Control+Shift+4', 'Control+Shift+' + i['key'])
    rep('HP41CX-extension', n + '-extension'); rep('HP41CX.html', n + '.html')
    rep('Documents\\HP41CX', 'Documents\\' + n); rep('Documents/HP41CX', 'Documents/' + n)
    rep('<b>0.0000</b>', '<b>%s</b>' % i['zero'])
    rep('Your 41 is ready.', 'Your %s is ready.' % s)
    rep('HP-41CX', n); rep('HP-41 links', n + ' links')
    rep('Get it &middot; version 1.0.0', 'Get it &middot; version 1.0.4'); rep('Desktop Calculator 1.0.0 &middot;', 'Desktop Calculator 1.0.4 &middot;')
    t = t.replace('aria-label="%s links"' % n, 'aria-label="%s links"' % n)
    t = t.replace('/* keycap: the HP-41 key, used as the section marker */', '/* keycap: a calculator key, used as the section marker */')
    leftovers = [w for w in ('41CX', 'HP-41', 'hp41', '.h41', 'ALPHA', 'plug-in module', 'Plug-in module') if w in t.replace(GH, '')]
    return t, leftovers


def trypage(model):
    i = M[model]; n, s = i['n'], i['s']
    css = open(os.path.join(ROOT, 'web', 'try-page.css'), encoding='utf-8').read()   # the shared Try page styles
    css = css.replace('grid-template-columns:repeat(3,minmax(0,1fr))', 'grid-template-columns:repeat(2,minmax(0,1fr))')   # four quick-start cards, two by two
    css = css.replace('max-width:440px', 'max-width:760px').replace('height:860px', 'height:560px').replace('height:760px', 'height:330px')
    app = open(os.path.join(ROOT, 'dist', model, n + '.html'), encoding='utf-8').read()
    esc = (app.replace('&', '&amp;').replace('"', '&quot;').replace("'", '&#39;').replace('<', '&lt;').replace('>', '&gt;')
           .replace('[', '&#91;').replace(']', '&#93;').replace('\r', '').replace('\n', '&#10;'))
    tips = {'12c': ('Financial keys', 'Enter a value and press <kbd>n</kbd>, <kbd>i</kbd>, PV, PMT or FV; press the key alone to solve for it. On your keyboard: <kbd>N</kbd> <kbd>I</kbd> <kbd>V</kbd> <kbd>M</kbd> <kbd>U</kbd>.'),
            }.get(model, ('Shift keys', 'Press <kbd>F</kbd> or click the gold f key for the gold function above a key; <kbd>G</kbd> or the blue g key for the blue one on its front.'))
    # plain text: inside a quick-start card the Try page styles bold text as the card's title
    prg = ('Click the gold f key, then R/S (the gold P/R above it), or just tap the gold P/R label; on your keyboard, <kbd>F</kbd> then <kbd>Space</kbd>. The same again leaves program mode.'
           if model == '12c' else
           'Click f or g, then R/S, or tap the blue P/R label; on your keyboard, <kbd>G</kbd> then <kbd>Space</kbd>. To leave it, g then R/S again. Inside program mode, f then R/S keys in PSE, as on the real %s.' % n)
    page = '''<!-- wp:html -->
<!--
=====================================================
%(N)s DESKTOP CALCULATOR: TRY IT IN YOUR BROWSER  (opey.org/opeyit/%(slug)s-try-page/)
Page rev 1.4  |  2026-12-19  |  calculator 1.0.4 (%(n)s built in)
Paste this ENTIRE file into ONE Custom HTML block on a page with the slug  %(slug)s-try-page
The calculator runs in a sealed frame (iframe srcdoc), so the theme can't touch it.
The %(n)s is built into the page (ROM image from the Nonpareil project);
visitors' memory and programs are kept in their own browser.
Do not edit the long iframe line by hand. Regenerate it with scripts/pages.py.
=====================================================
-->
<div id="h41t">
<style>%(css)s</style>
<div class="t41-top">
  <span class="t41-kick"><span class="t41-kc">R/S</span>Try it in your browser</span>
  <h1>The %(n)s, right here.</h1>
  <p class="t41-lead">Tap or click the keys, or use your keyboard: it works on iPhone, iPad, Android, Mac, PC and Chromebook. It comes up as a genuine %(n)s showing %(zero)s. On a phone, turn it sideways and choose <b>Add to Home Screen</b> so it opens like an app. Nothing to install, and nothing you do leaves your device.</p>
</div>
<div class="t41-trim" aria-hidden="true"></div>
<div class="t41-stage"><div class="t41-frame"><iframe title="%(n)s Desktop Calculator" loading="eager" allow="clipboard-read; clipboard-write" srcdoc="%(esc)s"></iframe></div></div>
<div class="t41-tips">
  <h2>Quick start</h2>
  <ul class="t41-grid">
    <li class="t41-tip"><b>Keyboard</b><span>Digits, <kbd>+</kbd> <kbd>-</kbd> <kbd>*</kbd> <kbd>/</kbd> and <kbd>Enter</kbd> work as expected. <kbd>S</kbd> is STO, <kbd>R</kbd> is RCL, <kbd>C</kbd> is CHS.</span></li>
    <li class="t41-tip"><b>%(t1)s</b><span>%(t2)s</span></li>
    <li class="t41-tip"><b>Program mode</b><span>%(prg)s</span></li>
    <li class="t41-tip"><b>Stack and cards</b><span>The toolbar shows the stack and writes programs and registers to magnetic cards you can keep.</span></li>
  </ul>
</div>
<div class="t41-cta">
  <h2>Want it one keystroke away?</h2>
  <p>Install the free Chrome &amp; Edge extension for its own window, the Ctrl+Shift+%(key)s hotkey and &ldquo;On top&rdquo; over Excel.</p>
  <div class="t41-btns">
    <a class="t41-btn t41-navy" href="%(site)s%(slug)s/#download">Get the desktop version</a>
    <a class="t41-btn t41-line" href="%(site)s%(slug)s/">About the calculator</a>
  </div>
  <p class="t41-fine">HP and %(n)s are trademarks of HP Inc. Independent, non-commercial tribute; not affiliated with HP Inc. %(n)s ROM image from the Nonpareil project.</p>
</div>
</div>
<!-- /wp:html -->
''' % dict(N=n.upper(), n=n, slug=i['slug'], zero=i['zero'], css=css, esc=esc, key=i['key'], site=SITE, t1=tips[0], t2=tips[1], prg=prg)
    return page


if __name__ == '__main__':
    from PIL import Image
    for m in sys.argv[1:] or list(M):
        im = Image.open(os.path.join(ROOT, 'docs', 'img', m + '-calculator.png')).convert('RGB')
        im.save(os.path.join(ROOT, 'docs', 'img', m + '-calculator.webp'), 'WEBP', quality=82)
        t, left = product(m)
        out = os.path.join(ROOT, 'dist', m, M[m]['slug'] + '-product-page.html')
        open(out, 'w', encoding='ascii').write(ascii.esc_html(t))
        tp = trypage(m)
        open(os.path.join(ROOT, 'dist', m, M[m]['slug'] + '-try-page.html'), 'w', encoding='ascii').write(ascii.esc_html(tp))
        print(m, 'product', len(t), 'try', len(tp), 'leftovers:', left)
