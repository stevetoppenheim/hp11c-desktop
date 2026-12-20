#!/usr/bin/env python3
"""Writes the user guide for each Voyager model (HTML, then PDF).

    python3 scripts/guide.py [11c 12c 15c]      (run scripts/shots.py first for the pictures)
"""
import os, sys, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VER = '1.0.4'

LOGO = ('<svg viewBox="0 0 36 36"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f7c35a"/>'
        '<stop offset="1" stop-color="#e08a12"/></linearGradient></defs><rect width="36" height="36" rx="8.6" fill="url(#g)"/>'
        '<path d="M12.6 16.9V12.9a5.4 5.7 0 0 1 10.8 0v4" fill="none" stroke="#1a2230" stroke-width="3.06" stroke-linecap="round"/>'
        '<rect x="9" y="16.2" width="18" height="12.96" rx="2.16" fill="#1a2230"/><circle cx="18" cy="21.6" r="1.62" fill="#f2a93b"/>'
        '<rect x="17.35" y="21.6" width="1.3" height="3.6" fill="#f2a93b"/></svg>')

M = {
 '11c': dict(name='HP-11C', short='11C', key='1', kind='scientific programmable', slug='hp11c',
   history=('The HP-11C arrived in 1981 as one of the first members of HP\'s Voyager series, the slim landscape '
            'calculators that went on to include the 10C, 12C, 15C and 16C. It put a full scientific keyboard, '
            'statistics, hyperbolic functions and a keystroke-programmable memory of up to 203 lines into a case that '
            'fitted a shirt pocket and ran for months on three small batteries. HP made it until 1989; engineers and '
            'students still reach for it today.'),
   facts=[('Introduced', '1981'), ('Series', 'Voyager (10C, 11C, 12C, 15C, 16C)'), ('Program memory', 'up to 203 lines'),
          ('Storage registers', 'R0–R9, R.0–R.9 and the index register I'), ('Entry', 'RPN with a four-level stack and LAST X')],
   examples=[('Multiply 6 by 7', '6 ENTER 7 ×', '42.0000'), ('Raise 2 to the power 3', '2 ENTER 3 yˣ', '8.0000'),
             ('Sine of 30°', '30 SIN', '0.5000'), ('5 factorial', '5 f x!', '120.0000'), ('π', 'f π', '3.1416'),
             ('Mean of 1, 2 and 3', '1 Σ+ 2 Σ+ 3 Σ+ g x̄', '2.0000'), ('Common logarithm of 100', '100 g LOG', '2.0000'),
             ('Linear regression of (1,2), (2,4), (3,6): the slope', 'f CLEAR Σ  2 ENTER 1 Σ+  4 ENTER 2 Σ+  6 ENTER 3 Σ+  f L.R.  x≷y', '2.0000'),
             ('... and the estimate of y at x = 4', '4 f ŷ,r', '8.0000')],
   prog=[('g P/R', 'switch to program mode (PRGM shows)'), ('f LBL A', '001-42,21,11'), ('g x²', '002- 43 11'), ('g RTN', '003- 43 32'),
         ('g P/R', 'back to run mode'), ('9 GSB A', 'runs the program: 81.0000')],
   listex='001-42,21,11', regs='R0–R9, R.0–R.9 and I', prgmkey='g P/R (the blue g, then R/S)', fnote=' Outside program mode, f then R/S also enters it; inside program mode, f then R/S keys in PSE, so leave with g, then R/S.', clear='←'),
 '12c': dict(name='HP-12C', short='12C', key='2', kind='financial programmable', slug='hp12c',
   history=('The HP-12C was introduced in 1981 and has never left production. It became the calculator of Wall Street, '
            'real-estate offices, banks and business schools: the time-value-of-money keys n, i, PV, PMT and FV across '
            'the top row solve loans, savings and investments in a few keystrokes, with NPV, IRR, bonds, depreciation and '
            'calendar functions close at hand. More than four decades on it is still one of the best-selling calculators '
            'HP has ever made, and the original gold-and-black Voyager design is instantly recognised.'),
   facts=[('Introduced', '1981, still in production'), ('Series', 'Voyager (10C, 11C, 12C, 15C, 16C)'), ('Program memory', 'up to 99 lines'),
          ('Financial registers', 'n, i, PV, PMT, FV and cash flows CF0, CFj, Nj'), ('Entry', 'RPN with a four-level stack and LAST X')],
   examples=[('Multiply 6 by 7', '6 ENTER 7 ×', '42.00'),
             ('Monthly payment on a 100,000 loan, 30 years at 6% a year', '360 n  .5 i  100000 PV  PMT', '-599.55'),
             ('Save 100 a month for 12 months at 1% a month: final value', '12 n  1 i  100 CHS PMT  FV', '1,268.25'),
             ('12% of 30', '30 ENTER 12 %', '3.60'), ('Percent change from 50 to 60', '50 ENTER 60 Δ%', '20.00'),
             ('NPV at 10% of −1000 now, then 600 and 600', '10 i  1000 CHS g CF0  600 g CFj  600 g CFj  f NPV', '41.32'),
             ('IRR of the same cash flows', 'f IRR (after entering the flows)', '13.07'),
             ('Days from 3 June to 25 December 2026', 'g M.DY  6.032026 ENTER 12.252026 g ΔDYS', '205.00'),
             ('A 200,000 mortgage, 30 years at 6.5%: the payment', '30 g 12×  6.5 g 12÷  200000 PV  PMT', '-1,264.14'),
             ('... the interest paid in the first year (amortization)', '12 f AMORT', '-12,934.18')],
   prog=[('f P/R', 'switch to program mode (PRGM shows)'), ('×', '01-     20'), ('f P/R', 'back to run mode'),
         ('6 ENTER 7 R/S', 'runs the program: 42.00')],
   listex='01-     20', regs='R0–R9 and R.0–R.9', prgmkey='f P/R (the gold f, then R/S)', fnote='', clear='CLx'),
 '15c': dict(name='HP-15C', short='15C', key='5', kind='advanced scientific programmable', slug='hp15c',
   history=('The HP-15C of 1982 is the flagship of the Voyager series and one of the most admired calculators ever built. '
            'Into the same pocket-sized case HP fitted complex-number arithmetic, matrix operations, a root finder (SOLVE) '
            'and numerical integration (∫), all usable from the keyboard or from programs of up to 448 lines. It was made '
            'until 1989, and demand never faded: HP brought it back as the 15C Limited Edition in 2011 and the '
            '15C Collector\'s Edition in 2023.'),
   facts=[('Introduced', '1982'), ('Series', 'Voyager (10C, 11C, 12C, 15C, 16C)'), ('Program memory', 'up to 448 lines'),
          ('Advanced functions', 'complex numbers, matrices, SOLVE and ∫'), ('Entry', 'RPN with a four-level stack and LAST X')],
   examples=[('Multiply 6 by 7', '6 ENTER 7 ×', '42.0000'), ('4 factorial', '4 f x!', '24.0000'), ('Sine of 30°', '30 SIN', '0.5000'),
             ('π', 'g π', '3.1416'),
             ('Solve x² − 2 = 0 (program LBL 1: x², 2, −, RTN)', '1 ENTER 2 f SOLVE 1', '1.4142'),
             ('Integrate x² from 0 to 3 (program LBL 2: x², RTN)', '0 ENTER 3 f ∫ 2', '9.0000'),
             ('Size of the complex number 3 + 4i', '3 ENTER 4 f I g ABS', '5.0000 (C shows)')],
   prog=[('g P/R', 'switch to program mode (PRGM shows)'), ('f LBL A', '001-42,21,11'), ('g x²', '002- 43 11'), ('g RTN', '003- 43 32'),
         ('g P/R', 'back to run mode'), ('5 GSB A', 'runs the program: 25.0000')],
   listex='001-42,21,11', regs='R0–R9, R.0–R.9 and I', prgmkey='g P/R (the blue g, then R/S)', fnote=' Outside program mode, f then R/S also enters it; inside program mode, f then R/S keys in PSE, so leave with g, then R/S.', clear='←'),
}

PCKEYS = {
    'common': [('0–9 . , + − * /', 'Digits, decimal point and arithmetic'), ('Enter', 'ENTER'), ('F or Tab', 'f (gold shift)'),
               ('G', 'g (blue shift)'), ('C or _', 'CHS'), ('E', 'EEX'), ('S / R', 'STO / RCL'), ('X', 'x≷y'), ('D', 'R↓'),
               ('Space', 'R/S'), ('↓ / ↑', 'SST / BST'), ('^', 'yˣ'), ('%', '%'), ('O', 'ON')],
    '12c': [('Backspace or Esc', 'CLx'), ('N I V M U', 'n, i, PV, PMT, FV')],
    'sci': [('Backspace or Esc', '← (correct or clear x)'), ('Q', '√x'), ('I', '1/x'), ('L', 'LN')],
}


HPG = {'11c': ('hp11c-oh-en.pdf', 'HP&rsquo;s <i>HP-11C Owner&rsquo;s Handbook and Problem-Solving Guide</i>'),
       '12c': ('hp12c-ug-en.pdf', 'HP&rsquo;s <i>HP 12c User&rsquo;s Guide</i>'),
       '15c': ('hp15c-ce-oh-en.pdf', 'HP&rsquo;s <i>HP 15c Owner&rsquo;s Handbook</i> (the edition HP publishes today, for the 15c Collector&rsquo;s Edition; its keystrokes are the HP-15C&rsquo;s)')}


def guide(model):
    i = M[model]; n = i['name']; e = html.escape
    keys = PCKEYS['common'] + (PCKEYS['12c'] if model == '12c' else PCKEYS['sci'])
    rows = lambda items: ''.join('<tr><td>%s</td><td>%s</td></tr>' % (a, b) for a, b in items)
    ex = ''.join('<tr><td>%s</td><td><code>%s</code></td><td><b>%s</b></td></tr>' % (e(a), e(b), e(c)) for a, b, c in i['examples'])
    prog = ''.join('<tr><td><code>%s</code></td><td>%s</td></tr>' % (e(a), e(b)) for a, b in i['prog'])
    facts = ''.join('<tr><th>%s</th><td>%s</td></tr>' % (a, b) for a, b in i['facts'])
    zipname = '%s-Desktop-Calculator-v%s.zip' % (n, VER)
    return '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{n} Desktop Calculator: User Guide</title>
<style>
@page{{size:Letter;margin:18mm 17mm 18mm 17mm}}
body{{font:10.5pt/1.5 "Segoe UI",Arial,Helvetica,sans-serif;color:#1c1b19;margin:0}}
h1{{font-size:26pt;line-height:1.1;margin:0 0 6pt}}
h2{{font-size:15pt;margin:18pt 0 6pt;padding-top:6pt;border-top:2px solid #e0a32a;break-after:avoid}}
h3{{font-size:11.5pt;margin:10pt 0 4pt;break-after:avoid}}
p,li{{margin:4pt 0}} ol,ul{{padding-left:18pt;margin:4pt 0}}
code,kbd{{font:9.5pt Consolas,"Cascadia Mono",monospace}}
kbd{{border:1px solid #bbb;border-bottom-width:2px;border-radius:3px;padding:0 3px;background:#f6f5f2}}
table{{border-collapse:collapse;width:100%;margin:6pt 0}}
td,th{{border-bottom:1px solid #e2ded5;padding:4pt 6pt;text-align:left;vertical-align:top;font-size:10pt}}
th{{background:#f6f5f2}} tr{{break-inside:avoid}}
.cover{{break-after:page;padding-top:4mm}}
.sub{{font-size:13pt;color:#555;margin-bottom:14pt}}
.brand{{display:flex;align-items:center;gap:10pt;margin-bottom:18pt}} .brand svg{{width:44pt;height:44pt}} .brand span{{font:700 16pt Arial;color:#c9820a}}
.note{{background:#fff6e3;border-left:4px solid #e0a32a;padding:6pt 10pt;margin:8pt 0;break-inside:avoid}}
figure{{margin:8pt 0;text-align:center;break-inside:avoid}} figure img{{max-width:100%;border:1px solid #ddd;border-radius:6px}}
figcaption{{font-size:9pt;color:#666;margin-top:3pt}}
.toc{{columns:3;column-gap:14pt;font-size:9.5pt}} .toc li{{margin:2pt 0;break-inside:avoid}}
.small{{font-size:9pt;color:#555}} .facts th{{width:34%}}
.tribute{{font-style:italic;color:#3a3833;border-left:3px solid #c9820a;padding-left:10pt}}
</style></head><body>
<section class="cover">
  <div class="brand">{logo}<span>CryptSecure</span></div>
  <h1>{n} Desktop Calculator</h1>
  <div class="sub">User guide · version {ver} · {kind} · for iPhone, iPad, Android, Mac, Windows, Linux and Chromebook</div>
  <figure><img src="img/{model}-calculator.png" alt="The {n} calculator" style="max-width:62%"><figcaption>The {n}, running HP's own software</figcaption></figure>
  <p>This is the {n} for every screen you own. Start it and it works: HP's original {n} system software is built in and runs on an emulation of the calculator's own processor, so every key, function, program step and error message behaves exactly as it does on the calculator in your hand.</p>
  <p>Use it two ways. The <b>web app</b> runs in any modern browser and can sit on a phone or tablet home screen like an app. The <b>desktop app</b>, a Chrome or Edge extension, opens in its own small window with <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>{key}</kbd>, can float above Excel or Word, shows the whole stack and saves programs on <b>magnetic cards</b>.</p>
  <h3>Contents</h3>
  <ol class="toc">
    <li>The {n}: a tribute</li><li>What's in the zip</li><li>Install the desktop app</li><li>Phones, tablets and any browser</li>
    <li>First start</li><li>The keyboard</li><li>Worked examples</li><li>PC keyboard shortcuts</li><li>Stack view, paper tape, copy and paste</li>
    <li>Floating beside Excel</li><li>Programs</li><li>Magnetic cards</li><li>Memory backup</li><li>Settings</li>
    <li>Troubleshooting</li><li>Credits and license</li>
  </ol>
</section>

<h2>1. The {n}: a tribute</h2>
<p class="tribute">{history}</p>
<table class="facts">{facts}</table>
<p>This edition keeps the original faithfully: the landscape Voyager keyboard with gold <b>f</b> labels above the keys and blue <b>g</b> labels on their fronts, the ten-digit liquid-crystal display with its annunciators, and HP's own software. Only the maker's badge is changed, to the CryptSecure mark: this is an independent tribute, not an HP product.</p>

<h2>2. What's in the zip</h2>
<table><tr><th>Item</th><th>What it is</th></tr>
<tr><td><code>{n}-extension</code> folder</td><td>The desktop app for Chrome and Edge (section 3).</td></tr>
<tr><td><code>{n}.html</code></td><td>The same calculator as one file. Double-click it to open it in any browser, including Safari and Firefox. Works offline.</td></tr>
<tr><td><code>{n}-User-Guide.pdf</code></td><td>This guide.</td></tr>
<tr><td><code>README.txt</code>, <code>COPYING.txt</code></td><td>Quick start, and the GPL-3.0 license.</td></tr></table>
<p class="small">The download is <code>{zipname}</code>. Nothing else is needed: no account, no internet connection, no ROM file to find.</p>
<p><b>HP&rsquo;s own guide.</b> {hpgt} (<code>{hpg}</code>) is beside the download on the product page and attached to the GitHub release. The calculator runs HP&rsquo;s own ROM, so every keystroke and example in it applies as printed.</p>

<h2>3. Install the desktop app (Chrome or Edge)</h2>
<ol>
<li>Unzip the download somewhere permanent, for example your Documents folder. The browser runs the app from that folder.</li>
<li>Open <code>chrome://extensions</code> in Chrome, or <code>edge://extensions</code> in Edge. Brave, Opera and Vivaldi work the same way.</li>
<li>Turn on <b>Developer mode</b> (top right in Chrome, left side in Edge).</li>
<li>Click <b>Load unpacked</b> and choose the <code>{n}-extension</code> folder.</li>
<li>Pin the {short} icon to the toolbar. Click it, or press <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>{key}</kbd> (Mac: <kbd>Control</kbd>+<kbd>Shift</kbd>+<kbd>{key}</kbd>), to open the calculator in its own window.</li>
</ol>
<div class="note">To use the shortcut from any program, even when the browser is in the background, open <code>chrome://extensions/shortcuts</code> and set it to <b>Global</b>.</div>

<h2>4. Phones, tablets and any browser</h2>
<p>The web app works in Safari, Chrome, Edge, Firefox and Samsung Internet on iPhone, iPad, Android phones and tablets, Mac, Windows, Linux and Chromebook. Open the {n} Try page on opey.org, or the <code>{n}.html</code> file, and add it to your home screen so it opens full-screen like an app and also works offline:</p>
<table><tr><th>Device and browser</th><th>Add to Home Screen</th></tr>
<tr><td>iPhone or iPad, Safari</td><td>Share button ▸ <b>Add to Home Screen</b></td></tr>
<tr><td>iPhone or iPad, Chrome, Edge or Firefox (iOS 16.4 or later)</td><td>Share button in the address bar ▸ <b>Add to Home Screen</b></td></tr>
<tr><td>Android, Chrome</td><td>⋮ menu ▸ <b>Add to Home screen</b></td></tr>
<tr><td>Android, Samsung Internet</td><td>Menu ▸ <b>Add page to</b> ▸ <b>Home screen</b></td></tr>
<tr><td>Android, Firefox</td><td>⋮ menu ▸ <b>Install</b> (or <b>Add to Home screen</b>)</td></tr></table>
<p>The calculator is landscape, like the real {short}: turn a phone sideways for the biggest keys.</p>
<figure><img src="img/{model}-phone.png" alt="On a phone held sideways" style="max-width:78%"><figcaption>On a phone held sideways</figcaption></figure>

<h2>5. First start</h2>
<p>The calculator comes up switched on and ready, showing <b>{zero}</b>. Your work is kept automatically: close the window or the browser, and it comes back exactly as you left it, with the stack, registers, modes and programs, just as the real {short}'s Continuous Memory keeps them with the power off. The <b>ON</b> key switches the display off and on.</p>

<h2>6. The keyboard</h2>
<p>Every key does up to three things. The white legend on the key is its main function. Press the gold <b>f</b> key first for the gold function printed above the key; press the blue <b>g</b> key first for the blue function printed on the front of the key. The display shows <b>f</b> or <b>g</b> while a shift is pending. On screen you can also tap a label itself: a gold label does f and that key, and a blue label does g and that key, in one step. If you have already pressed f or g, tapping the label just completes it.</p>
<p>Program mode is <b>{prgmkey}</b>, or tap the <b>P/R</b> label. Press it again to leave program mode.{fnote} The display then shows <b>PRGM</b> and the line number, for example <code>{top}</code>.</p>
<p>In program mode the {short} shows each step as <b>key codes</b>: the row and column of each key you pressed (row 1 at the top, column 0 for the tenth key), with digit keys shown as the digit. So <code>{listex}</code> is line 1, made of the keys in row 4 column 2 (f), row 2 column 1 and row 1 column 1. These codes are how listings and magnetic cards record programs.</p>

<h2>7. Worked examples</h2>
<p>Each of these comes from the kind of example in the original owner's handbook, and was checked on this calculator.</p>
<table><tr><th>Problem</th><th>Keys</th><th>Display</th></tr>{ex}</table>

<h2>8. PC keyboard shortcuts</h2>
<table><tr><th>PC key</th><th>{short} key</th></tr>{pckeys}
<tr><td>Ctrl+C / Ctrl+V</td><td>Copy X / paste a number into X</td></tr></table>
<p class="small">The keyboard icon on the toolbar shows this list at any time.</p>

<h2>9. Stack view, paper tape, copy and paste</h2>
<p>Click <b>Stack</b> on the toolbar to show the four-level stack (T, Z, Y, X) and LAST X beside the calculator{finregs}. Values are shown to the full ten digits, whatever FIX, SCI or ENG the display is set to. The copy button beside each register copies its value; <kbd>Ctrl</kbd>+<kbd>C</kbd> copies X.</p>
<figure><img src="img/{model}-stack.png" alt="Stack view" style="max-width:88%"><figcaption>The stack view beside the calculator</figcaption></figure>
<h3>With Excel and Word</h3>
<ul>
<li><b>Copy</b> gives the number as Excel on your computer writes it: <b>1234.5</b> in the US, <b>1234,5</b> in Germany. Paste it straight into a cell. To copy the calculator's own format instead, turn off <b>Copy and paste numbers in this computer's format</b> in Settings.</li>
<li><b>Paste</b> (<kbd>Ctrl</kbd>+<kbd>V</kbd>) keys a copied number into X for you. It understands what Excel and Word put on the clipboard: currency signs (<b>$1,234.50</b>, <b>1.234,50 €</b>), thousands separators, accounting negatives (<b>(1,234.50)</b>), a minus sign after the number (<b>12.50-</b>) and the typographic minus. A paste is always a new number: one you were keying in is finished first and moves up to Y.</li>
<li><b>A block of cells</b> copied from Excel pastes into the data registers, one cell each, starting at R0. Recall them with <b>RCL</b>.</li>
</ul>
<h3>Paper tape</h3>
<p>Click <b>Tape</b> on the toolbar for a paper tape beside the calculator, as on HP's printing calculators: each number you key in with the function that used it, and each result marked <b>***</b>. Keys in program mode are not printed. <b>Print…</b> sends the tape to your printer or to a PDF; <b>Copy</b> copies it as text for Word or email, <b>Copy picture</b> as an image; <b>Save as text</b> and <b>Save as picture</b> keep it in a file; <b>Tear off</b> clears it.</p>
<figure><img src="img/{model}-tape.png" alt="The paper tape" style="max-width:88%"><figcaption>2 ENTER 3 + 4 × on the paper tape</figcaption></figure>

<h2>10. Floating beside Excel</h2>
<p>Click <b>On top</b> to float the calculator above every other window, so it stays visible beside a spreadsheet, a document or a browser. Everything works in the floating window: the keys, the PC keyboard, the stack and its copy buttons, <kbd>Ctrl</kbd>+<kbd>C</kbd> and <kbd>Ctrl</kbd>+<kbd>V</kbd>. Close the floating window to bring the calculator back. On top works in Chrome and Edge, in the desktop app, the web app and on the opey.org Try page. In the desktop app, <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>{key}</kbd> brings it forward from any program (section 3).</p>

<h2>11. Programs</h2>
<p>Programs are keyed in exactly as on the {short}. Press {prgmkey} to enter program mode, key the steps, then press it again to return. This example squares a number:</p>
<table><tr><th>Keys</th><th>Display or result</th></tr>{prog}</table>
<p>Open <b>Cards</b> on the toolbar to see the program as a listing (<b>Show the program</b>), save it as a text file, copy it, or type or paste a listing and click <b>Key in this listing</b>: the calculator keys it in itself, line by line, as you would.</p>

<h2>12. Magnetic cards</h2>
<p>HP's programmable calculators of the 1970s saved programs on small magnetic cards. This edition brings the idea to the {short}: a card is a small file you can keep, label, share and read back at any time.</p>
<ul>
<li><b>Write program card</b> records the program in the calculator.</li>
<li><b>Write data card</b> records the storage registers {regs}.</li>
<li><b>Read a card</b> reads either kind back. You can also drag a card file onto the calculator.</li>
</ul>
<p>Write a label on the card before you write it. Reading a program card replaces the program in the calculator; turn that switch off to add the card's program after the one already there. Reading a data card leaves the stack untouched. Registers that the current program has taken over are skipped, and the calculator tells you which. A card written on one model can't be read by another, just as the original cards were made for their own machine.</p>
<figure><img src="img/{model}-cards.png" alt="The magnetic card reader" style="max-width:70%"><figcaption>Writing a card</figcaption></figure>

<h2>13. Memory backup</h2>
<p><b>Save backup</b> (in Cards) writes the whole calculator to one file: programs, registers, stack and modes. <b>Restore backup</b> puts it all back. Use it before trying something drastic, or to move your calculator to another computer or browser.</p>

<h2>14. Settings</h2>
<table><tr><th>Setting</th><th>What it does</th></tr>
<tr><td>Speed</td><td>Real runs programs at the {short}'s own pace; 2×, 10× and Max run them faster.</td></tr>
<tr><td>Key click</td><td>A soft click on each key press.</td></tr>
<tr><td>Copy and paste numbers in this computer's format</td><td>On: copy gives numbers as Excel on this computer writes them (1234,5 in Germany). Off: the calculator's own format.</td></tr>
<tr><td>Theme</td><td>Light or dark surroundings; the calculator itself always looks the same.</td></tr>
<tr><td>Run self-test</td><td>Runs HP's own built-in diagnostic, the same as holding <b>ON</b> and pressing <b>×</b> on the calculator. It checks the ROM, every memory register and the display. A healthy {short} shows <b>-8,8,8,8,8,8,8,8,8,8,</b> with every annunciator lit. Your memory is saved before the test and put back afterwards; press any key to return.</td></tr>
<tr><td>Run keyboard test</td><td>Runs HP&rsquo;s own keyboard test, the same as holding <b>ON</b> and pressing <b>&divide;</b> on the calculator. Press every key left to right, top to bottom, with <b>ENTER</b> pressed in its third row and again in its fourth; the key the test wants next is lit on the faceplate. HP&rsquo;s own ROM shows the model number when every key arrived in order, and <b>Error 9</b> when one did not. Your memory is saved first and put back afterwards.</td></tr>
<tr><td>Clear everything</td><td>The same as removing the batteries: all memory is cleared and the calculator starts fresh at {zero}.</td></tr></table>

<h2>15. Troubleshooting</h2>
<table><tr><th>What you see</th><th>What to do</th></tr>
<tr><td><b>Error 0</b> to <b>Error 9</b></td><td>The {short}'s own error messages, the same as on the calculator: for example dividing by zero. Press any key to clear it.</td></tr>
<tr><td>Program mode does not start</td><td>Program mode is <b>{prgmkey}</b>, or a tap on the <b>P/R</b> label.{fnote} The gold <b>PRGM</b> under the <b>CLEAR</b> bracket is CLEAR PRGM: it erases the program instead.</td></tr>
<tr><td>Keys do nothing</td><td>The display may be off: press <b>ON</b>. Check that no f or g is pending (press the shift key again).</td></tr>
<tr><td>A program runs forever</td><td>Press <b>R/S</b> (or <kbd>Space</kbd>) to stop it.</td></tr>
<tr><td>The window is too small</td><td>Drag its corner; the calculator scales to fit.</td></tr>
<tr><td>Memory was lost after clearing the browser</td><td>Clearing site data erases the saved memory. Keep a backup or cards of anything important.</td></tr>
<tr><td>The shortcut does nothing</td><td>Another app may use it. Change it at <code>chrome://extensions/shortcuts</code>.</td></tr></table>

<h2>16. Credits and license</h2>
<p><b>Privacy:</b> no account, no tracking and no network requests. Your memory, programs, cards and settings stay on your own device.</p>
<p>The {n} system software is © Hewlett-Packard. The ROM image built into this calculator comes from Eric Smith's Nonpareil project (github.com/brouhaha/nonpareil), preserved by the HP calculator community for heritage and non-commercial use. The emulation of the calculator's Nut processor is a JavaScript port of Nonpareil (GPL-3.0). This software is free software under the GNU General Public License version 3.</p>
<p>{n}, Hewlett-Packard and HP are trademarks of HP Inc. This independent tribute is not affiliated with or endorsed by HP. With thanks to the Museum of HP Calculators (hpmuseum.org), hpcalc.org and the HP calculator community, who keep these machines alive.</p>
<p class="small">{n} Desktop Calculator {ver} · CryptSecure · Opey’s IT</p>
</body></html>
'''.format(hpg=HPG[model][0], hpgt=HPG[model][1], n=n, ver=VER, kind=i['kind'], model=model, logo=LOGO, history=e(i['history']), facts=facts, short=i['short'], key=i['key'],
           zipname=zipname, zero=('0.00' if model == '12c' else '0.0000'), listex=i['listex'], ex=ex,
           pckeys=rows([(a.replace('/', ' / '), b) for a, b in keys]), finregs=(', and the financial registers n, i, PV, PMT and FV' if model == '12c' else ''),
           prgmkey=i['prgmkey'], fnote=i['fnote'], prog=prog, regs=i['regs'], top=('00-' if model == '12c' else '000-'))


def pdf(model):
    from playwright.sync_api import sync_playwright
    n = M[model]['name']
    src = os.path.join(ROOT, 'docs', model + '-guide.html'); out = os.path.join(ROOT, 'dist', model, n + '-User-Guide.pdf')
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); p = b.new_page()
        p.goto('file://' + src); p.wait_for_timeout(600)
        p.pdf(path=out, format='Letter', print_background=True, display_header_footer=True, header_template='<span></span>',
              footer_template='<div style="font-size:8px;color:#888;width:100%;text-align:center">' + n +
              ' Desktop Calculator · User guide · page <span class="pageNumber"></span> of <span class="totalPages"></span></div>',
              margin={'top': '16mm', 'bottom': '16mm', 'left': '16mm', 'right': '16mm'})
        b.close()
    return out


if __name__ == '__main__':
    for m in sys.argv[1:] or list(M):
        os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
        open(os.path.join(ROOT, 'docs', m + '-guide.html'), 'w', encoding='utf-8').write(guide(m))
        print('wrote', pdf(m))
