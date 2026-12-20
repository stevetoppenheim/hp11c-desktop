#!/usr/bin/env python3
"""Writes the text documents for each model: README.md (GitHub), README.txt (quick start in the zip),
CREDITS.md, CHANGELOG.md, PRIVACY.md, SECURITY.md, docs/BUILDING-AND-TESTING.md."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I = {
    '11c': dict(n='HP-11C', s='11C', key='1', zero='0.0000', slug='hp11c', kind='scientific programmable', year='1981'),
    '12c': dict(n='HP-12C', s='12C', key='2', zero='0.00', slug='hp12c', kind='financial programmable', year='1981'),
    '15c': dict(n='HP-15C', s='15C', key='5', zero='0.0000', slug='hp15c', kind='advanced scientific programmable', year='1982'),
}
SITE = 'https://www.opey.org/opeyit/'


# each model's own functions, as its owner's handbook presents them
HIGHLIGHTS = {
    '11c': 'Its own functions:** statistics and linear regression (L.R., y-hat, r), hyperbolic functions, factorial and gamma, permutations and combinations, random numbers, and programs with labels A to E, subroutines and indirect addressing through I.',
    '12c': 'Its own functions:** time value of money (n, i, PV, PMT, FV), amortization (AMORT), cash flows with NPV and IRR, bonds (PRICE, YTM), depreciation (SL, SOYD, DB), dates and days between, percentages and statistics.',
    '15c': 'Its own functions:** SOLVE, numerical integration (\u222b), complex numbers, matrices up to 8 by 8 with determinants, inverses and linear systems, statistics and linear regression.'}


def readme_md(m):
    i = I[m]
    return '''# {n} Desktop Calculator

The {n} {kind} calculator ({year}) for every screen you own: a Chrome and Edge desktop app, and a single-file web app for Safari, Chrome, Edge, Firefox and Samsung Internet on iPhone, iPad, Android, Mac, Windows, Linux and Chromebook.

**Start it and it works.** HP's original {n} system software is built in and runs on a JavaScript emulation of the Voyager's Nut processor, ported from Eric Smith's Nonpareil. Every key, function, program step and error message behaves exactly as on the calculator.

* **Try it:** {site}{slug}-try-page/
* **Download:** the release zip (desktop app, web app and user guide), or {site}{slug}/
* **User guide:** `{n}-User-Guide.pdf` in the release, with HP's own guide beside it

## Features

* **The real thing, built in:** the {n} ROM runs unchanged on an emulated Nut CPU.
* **Faithful faceplate:** the landscape Voyager keyboard, gold f and blue g functions, the ten-digit LCD and its annunciators.
* **Every device:** desktop app for Chrome and Edge; web app for any modern browser; Add to Home Screen on phones and tablets.
* **On the desk:** its own window, the global hotkey Ctrl+Shift+{key} (Mac: Control+Shift+{key}), "On top" over Excel, stack view, copy and paste with Excel and Word (Ctrl+C / Ctrl+V) in your computer's own number format, a block of Excel cells into R0, R1...
* **Paper tape:** every number, function and result listed beside the calculator; print it, copy it as text or a picture, or save it.
* **Program and data cards:** write programs and storage registers to labelled card files and read them back: a modern addition in the style of HP's magnetic cards (the {n} itself has no card reader).
* **Programs:** read the program as a key-code listing, save it, or key a listing in.
* **Continuous Memory:** everything is kept between sessions; full memory backup and restore.
* **{highlights}
* **Speed:** real speed by default, or 2×, 10× and Max for long programs.
* **HP's self-tests** from Settings: the built-in diagnostic (ON + ×) and the keyboard test (ON + ÷), as on the calculator.
* **HP's own guide** beside the download and with the GitHub release: every keystroke and example applies as printed.
* **Key click and Theme:** the feel of the real keys; System, Light or Dark.
* **Private and offline:** no account, no telemetry, no network requests; it works offline.

## Install

**Phone or tablet:** open the Try page and choose Add to Home Screen (Safari: Share, Add to Home Screen; Android Chrome: menu, Add to Home screen; Samsung Internet: Menu, Add page to, Home screen).

**Desktop app (Chrome or Edge):** unzip the release, open `chrome://extensions` or `edge://extensions`, turn on Developer mode, click Load unpacked and choose the `{n}-extension` folder. Set the shortcut to Global at `chrome://extensions/shortcuts`.

**Any browser:** double-click `{n}.html`.

## Build from source

The {n} ROM image is in `roms/{m}.bin`, converted from the Nonpareil project's `ncd/{m}/{m}.rom` by `scripts/roms.py`.

```
python3 scripts/build.py {m}                  # dist/{m}/: web app and extension
python3 scripts/shots.py {m} && python3 scripts/guide.py {m}   # screenshots and user guide (Playwright)
python3 scripts/package.py {m}                # release zip, store zips
```

See `docs/BUILDING-AND-TESTING.md` for the test suites.

## Repository layout

| Path | What |
|---|---|
| `nut.js` | Nut CPU emulator (from Nonpareil, GPL-3.0) |
| `voyager.js` | Voyager machine: ROM, R2D2 memory, LCD, display instructions |
| `roms/` | the {n} ROM image (`{m}.bin`, from Nonpareil) |
| `app/` | the calculator page, worker, faceplate definitions, styles |
| `ext/` | extension background script |
| `scripts/` | build, guide, screenshots, pages, packaging |
| `tests/` | engine, browser, extension and magnetic card tests |

## License and credits

GPL-3.0. The {n} system software is © Hewlett-Packard; the ROM image (`roms/{m}.bin`) comes from the Nonpareil project, preserved by the HP calculator community for heritage and non-commercial use. HP and {n} are trademarks of HP Inc. This independent tribute is not affiliated with or endorsed by HP. See `CREDITS.md`.
'''.format(m=m, site=SITE, highlights=HIGHLIGHTS[m], **i)


def quick(m):
    i = I[m]
    return '''{n} DESKTOP CALCULATOR 1.0.4 - QUICK START
==========================================

The {n} for every screen you own. HP's original {n} software is built in.

FIRST START
  Click the icon or press Ctrl+Shift+{key}. It comes up as a genuine {n}
  showing {zero}. That's it.

DESKTOP APP (Chrome or Edge, Windows / Mac / Linux / Chromebook)
  1. Keep this folder somewhere permanent (for example Documents).
  2. Open chrome://extensions (Edge: edge://extensions).
  3. Turn on Developer mode, click "Load unpacked", choose {n}-extension.
  4. Optional: chrome://extensions/shortcuts -> set Ctrl+Shift+{key} to Global
     so it opens from Excel or any program.

ANY BROWSER (Safari, Firefox, Chrome, Edge, Samsung Internet)
  Double-click {n}.html. Works offline.

iPHONE, iPAD, ANDROID
  Open {site}{slug}-try-page/ and add it to your home screen:
    iPhone / iPad, Safari ............ Share > Add to Home Screen
    iPhone / iPad, Chrome/Edge/Firefox Share (address bar) > Add to Home Screen
    Android, Chrome .................. menu > Add to Home screen
    Android, Samsung Internet ........ Menu > Add page to > Home screen
  Turn the phone sideways for the biggest keys.

MAGNETIC CARDS
  Toolbar > Cards: write a program card or a data card, read a card back,
  or drop a .card file on the calculator.

MORE
  The user guide, {n}-User-Guide.pdf, covers everything.

COPYING
  GPL-3.0 (COPYING.txt). The {n} system software is (c) Hewlett-Packard;
  ROM image from the Nonpareil project. Independent tribute, not affiliated
  with HP Inc.
'''.format(site=SITE, **i)


def credits(m):
    i = I[m]
    return '''# Credits

* **Hewlett-Packard** designed the {n} and wrote its system software. The {n} system software (ROM) is © Hewlett-Packard. HP and {n} are trademarks of HP Inc.
* **Eric Smith** wrote Nonpareil (https://github.com/brouhaha/nonpareil), the microcode-level simulator whose Nut CPU this project ports to JavaScript (GPL-3.0), and preserved the Voyager ROM images. The ROM image built into the calculator, and kept in the repository as `roms/{m}.bin`, is `ncd/{m}/{m}.rom` from Nonpareil, preserved by the HP calculator community for heritage and non-commercial use. The display segment and keyboard maps come from Nonpareil's model definitions.
* **The HP calculator community**: the Museum of HP Calculators (hpmuseum.org), hpcalc.org and HP Literature (literature.hpcalc.org), and everyone who keeps these machines alive.

This project is an independent, non-commercial tribute, not affiliated with or endorsed by HP Inc. CryptSecure is a trademark of Opey's IT.
'''.format(m=m, **i)


def changelog(m):
    i = I[m]
    return '''# Changelog

## 1.0.4 (2026-12-19)

### Added
- **HP's keyboard test** (Settings, Diagnostics: Run keyboard test), the same as holding ON and pressing ÷ on the
  real {n}. Press every key left to right, top to bottom, with ENTER pressed in its third row and again in its
  fourth; the key the test wants next is lit on the faceplate. HP's own ROM shows the model number when every key
  arrived in order, and Error 9 when one did not. Memory is saved first and put back afterwards. Checked on the
  desktop, iPhone, Pixel and iPad (touch), the Try page and the extension by `tests/selftest_platforms.py`.
- **HP's own guide** for the {n}, beside the download on the product page, with the GitHub
  release. The calculator runs HP's own ROM, so every keystroke and example in it applies as printed.
- Tests for the Theme and Key click settings (`tests/settings_test.py`), now required of every calculator in the
  collection.

### Fixed
- `tests/selftest_platforms.py` ended with a passing exit status even when a check failed.

## 1.0.3 (2026-12-19)

### Changed
- The documents only: the company name (Opey's IT) on the user guide's cover and the product page; the user guide has one file name everywhere, `{n}-User-Guide.pdf`; the publishing steps delete the previous guide before uploading the new one, and cover updating a GitHub repository that already has a release. The calculator itself is unchanged apart from its version number.

## 1.0.2 (2026-12-18)

### Added
- **Paper tape.** Click **Tape** on the toolbar: a paper tape beside the calculator lists each number keyed in, each function, and each result, as an adding machine does. **Print…** sends it to your printer or a PDF; **Copy** copies it as text for Word or email, **Copy picture** as an image; **Save as text**, **Save as picture**; **Tear off** clears it.
- **Copy and paste with Excel and Word in the computer's own format.** Ctrl+C copies X as Excel on the same computer writes numbers (1234,5 in Germany); a switch in Settings gives plain numbers. Paste understands currency signs, thousands separators, accounting negatives (1,234.50), the typographic minus and a trailing minus (12.50-). A paste is always a new number. A block of Excel cells pastes into the data registers R0, R1 and on.
- **On top from the Try page**, through the page itself.

### Fixed
- **Keys clicked quickly while the calculator was busy could be lost.** A key pressed while the calculator was still working out the previous one (f DIM A on the HP-15C, for example) could be taken for that key still held. On the HP-15C, keying a matrix in at a quick pace gave a wrong determinant. A press the calculator never read is now delivered again once it is ready, as in the HP-41CX.
- **On top: the stack stopped updating in the floating window.** It now updates there as on the page.

## 1.0.1 (2026-12-15)

- **Program mode with the f key on the HP-11C and HP-15C.** On the real calculators program mode is the blue P/R (g, then R/S) and the gold function over R/S is PSE. Outside program mode, f then R/S (or a tap on the gold PSE label) now enters program mode too, with a message saying how to leave it (g, then R/S). Inside program mode, f then R/S still keys in PSE, so programs keep their pauses. Each Try page has a Program mode card for its model.
- **Label taps on phones.** A tap on a gold label could be moved by the phone's touch adjustment onto the key below, so the key was pressed without f (on the 12C, the gold P/R label ran R/S instead of entering program mode). Every label is now a button of its own.

## 1.0.0 (2026-12-14)

### Added
* The {n} with its original system software built in, on a Nut CPU emulation ported from Nonpareil.
* Faithful landscape Voyager faceplate: gold f and blue g functions, CLEAR{extra} brackets, ten-digit LCD with annunciators.
* Desktop app for Chrome and Edge: own window, Ctrl+Shift+{key} global hotkey, stack view that widens the window.
* Web app for any modern browser on phones, tablets and computers, with Add to Home Screen.
* Magnetic cards: program cards and data cards, labelled, read back by click or drag and drop.
* Program listings in key codes: read, save, copy and key in.
* Continuous Memory, full memory backup and restore, "On top" floating window, copy and paste.
* User guide (PDF), product and Try pages for opey.org.
'''.format(extra=(', BOND and DEPRECIATION' if m == '12c' else ''), **i)


PRIVACY = '''# Privacy

The calculator collects nothing. No data collection: the extension and the single-file page do not collect, transmit, sell or share any personal or usage data. There are no analytics, no telemetry, no ads and no remote code.

No network requests. Everything the calculator needs is built in. Its memory and settings are kept in your own browser's local storage, and files you save (cards, listings, backups) go only where you put them.
'''
SECURITY = '''# Security

The calculator makes no network requests: everything it needs is built in. The extension asks for one permission, `storage`, to remember its window size and position. It runs no remote code.

To report a problem, open an issue on the GitHub repository.
'''


def building(m):
    i = I[m]
    return '''# Building and testing

## Build

```
python3 scripts/roms.py path/to/nonpareil
python3 scripts/build.py {m}
python3 scripts/shots.py {m}
python3 scripts/guide.py {m}
python3 scripts/pages.py {m}
python3 scripts/package.py {m}
```

## Tests

| Command | What it checks |
|---|---|
| `node tests/engine-tests.js {m}` | Worked examples from the owner's handbook, run on the real ROM |
| `node ctest.js`, `node ptest.js {m}` | Magnetic data cards through the engine worker; program key-in, listing, append, running |
| `xvfb-run -a python3 tests/every_function.py {m}` | Every function of every key pressed with the real mouse, display read back and checked |
| `xvfb-run -a python3 tests/labels_test.py {m}` | Every gold and blue function reached three ways (its label, shift then key, PC keys): the same result |
| `xvfb-run -a python3 tests/keyboard_test.py {m}` | Every PC keyboard shortcut |
| `xvfb-run -a python3 tests/usage_test.py {m}` | The owner's work, as in the handbook, clicked on the faceplate, each answer checked against an independent calculation (see USAGE-AUDIT.md) |
| `xvfb-run -a python3 tests/programming_test.py {m}` | Programs keyed in by clicking, read back, edited (GTO, delete, insert, SST, BST), run and stopped |
| `xvfb-run -a python3 tests/prgm_everywhere.py {m}` | Into and out of program mode every way, in the extension, the web app and the Try page, by mouse and by touch |
| `xvfb-run -a python3 tests/human_audit.py {m}` | A person's session in each edition: program mode, a program, a card, a backup |
| `xvfb-run -a python3 tests/desktop_test.py {m}` | Excel and Word as a US and a German computer: paste formats, copy format, a block of cells into R0..., the paper tape |
| `xvfb-run -a python3 tests/pin_test.py {m}` | On top: the floating window in the web app and the Try page, keys, PC keyboard, stack, copy and paste, ten times |
| `node tests/busy_test.js {m}` | Keys clicked at a quick pace while the calculator is busy, with frames on time and 250 ms late: none lost |
| `node tests/speed_test.js {m}` | Real, 2x, 10x, Max: the same answer, the right pace, a click still one keystroke |
| `xvfb-run -a python3 tests/browser_test.py {m}` | Mouse, keyboard, stack, clipboard, persistence, programs, backup, 600-key stress, background windows; touch on phones and tablets |
| `xvfb-run -a python3 tests/card_test.py` | Magnetic cards in the page: write, read, drag and drop, cards from another model refused |
| `xvfb-run -a python3 tests/save_restore_test.py {m}` | Every way of saving and restoring: listing, cards, backup file, dropped files, closing and reopening |
| `xvfb-run -a python3 tests/visual_test.py {m}` | The faceplate against the model's labels; the display drawn segment by segment; sizes on phones |
| `xvfb-run -a python3 tests/selftest_platforms.py {m}` | HP's own self-test from Settings on every platform, memory unchanged afterwards |
| `xvfb-run -a python3 tests/encoding_test.py {m}`, `python3 tests/webkit_test.py {m}` | Pure ASCII pages under four character sets; Safari's engine as iPhone, iPad and Mac |
| `xvfb-run -a python3 tests/ext_test.py {m}`, `xvfb-run -a python3 tests/firstrun_test.py` | The unpacked extension: window, shortcut, built-in ROM, Stack widening, memory after reopening; no error on the first start |
| `sh tests/run_all.sh` | All of the above |
'''.format(m=m, **i)


USAGE_ROWS = {
  '12c': [('A mortgage: 12x, 12/, PV, PMT; a year amortized with AMORT (interest, principal, balance)', 'usage_test.py'),
          ('Cash flows: CF0, CFj, Nj, NPV, IRR', 'usage_test.py, every_function.py'),
          ('Bonds: PRICE with accrued interest, YTM', 'usage_test.py, every_function.py'),
          ('Depreciation: SL, SOYD, DB', 'usage_test.py, every_function.py'),
          ('Dates: DATE, days between (M.DY and D.MY)', 'usage_test.py, every_function.py'),
          ('Percentages: %, %T, delta %; statistics: mean, s, y-hat, x-hat', 'usage_test.py, every_function.py'),
          ('A program with a counted loop (STO +, x=0, GTO)', 'usage_test.py, speed_test.js')],
  '11c': [('Programs with labels A and B run from their keys; an ISG loop on I', 'usage_test.py, speed_test.js'),
          ('Hyperbolics, factorial, permutations and combinations, H.MS', 'usage_test.py, every_function.py'),
          ('Statistics, L.R., y-hat and r', 'usage_test.py, every_function.py')],
  '15c': [('SOLVE and integrate on a program', 'usage_test.py, every_function.py'),
          ('Matrices: DIM, keyed in with USER and STO, determinant; a linear system A x = B by matrix division', 'usage_test.py, busy_test.js'),
          ('Complex numbers', 'usage_test.py, every_function.py'),
          ('An ISG loop on I in a program', 'usage_test.py, speed_test.js')],
}
COMMON_ROWS = [
  ('Every key clicked or tapped; every gold and blue function three ways (label, shift then key, PC keys)', 'every_function.py, labels_test.py, keyboard_test.py'),
  ('Keys clicked quickly, also while the calculator is busy and on a slow computer (frames 250 ms late)', 'busy_test.js, browser_test.py'),
  ('Program mode in and out every way, in every edition, by mouse and touch', 'prgm_everywhere.py, human_audit.py'),
  ('Programs keyed in, read back, edited (GTO, delete, insert, SST, BST), run and stopped', 'programming_test.py'),
  ('Programs and data on magnetic cards; listings in and out; backups; closing and reopening', 'card_test.py, save_restore_test.py, browser_test.py'),
  ('Copy and paste with Excel and Word as a US and a German computer; a block of cells into R0...', 'desktop_test.py, browser_test.py'),
  ('The paper tape: numbers, functions, results; print, copy, save', 'desktop_test.py'),
  ('Stack view and its copy buttons', 'browser_test.py, pin_test.py'),
  ('On top beside Excel: keys, PC keyboard, stack, copy and paste, ten times (web app and Try page)', 'pin_test.py'),
  ('Speed: Real, 2x, 10x, Max', 'speed_test.js'),
  ("HP's own self-test, on every platform", 'selftest_platforms.py'),
  ('The faceplate and the display, drawn exactly; phones upright and sideways', 'visual_test.py, browser_test.py'),
  ('The extension: first start, window, shortcut, memory after reopening', 'firstrun_test.py, ext_test.py'),
  ('Pages opened from disk under four character sets; Safari on iPhone, iPad and Mac', 'encoding_test.py, webkit_test.py'),
]


def usage_audit(m):
    i = I[m]
    rows = '\n'.join('| %s | %s |' % r for r in USAGE_ROWS[m] + COMMON_ROWS)
    return """# {n}: usage audit coverage

How a person uses the {n}, and the test that does the same thing on the shipped build with the answer checked.
Answers are checked against an independent calculation, not against the calculator itself. A row without a test
is a gap and stops a release.

| What a user does | Test (in tests/) |
|---|---|
""".format(**i) + rows + '\n'


def write_all(m, dest):
    files = {'README.md': readme_md(m), 'README.txt': quick(m), 'CREDITS.md': credits(m), 'CHANGELOG.md': changelog(m),
             'PRIVACY.md': PRIVACY, 'SECURITY.md': SECURITY, 'docs/BUILDING-AND-TESTING.md': building(m),
             'docs/USAGE-AUDIT.md': usage_audit(m)}
    for k, v in files.items():
        p = os.path.join(dest, k); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(v)
    return list(files)


if __name__ == '__main__':
    for m in sys.argv[1:] or list(I):
        print(m, write_all(m, os.path.join(ROOT, 'dist', m, 'docs-text')))
