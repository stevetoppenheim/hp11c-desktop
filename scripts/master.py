#!/usr/bin/env python3
"""Assembles the master record for each model, then one collection zip.

    python3 scripts/master.py [11c 12c 15c]       (after scripts/release.sh and the test suites)
"""
import hashlib, os, shutil, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docs
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'master')
VER = '1.0.4'
# the results of the full run on this release build, shared with the memory (dist/TEST-RESULTS.md)
TESTS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dist', 'TEST-RESULTS.md'), encoding='utf-8').read().split('\n', 1)[1]


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 16), b''): h.update(b)
    return h.hexdigest()


def start_here(m, i, files):
    import package as _pk; hpg = _pk.HPGUIDE[m]
    n, s, slug = i['n'], i['s'], i['slug']
    return f'''# {n} Desktop Calculator {VER}: master record

Everything needed to install, publish and maintain the {n} Desktop Calculator, in the order you use it.

## What this is

The {n} {i['kind']} calculator ({i['year']}) with HP's original system software built in, running on an emulation of the Voyager's Nut processor. It ships as:

* a **desktop app** for Chrome and Edge (own window, Ctrl+Shift+{i['key']} global hotkey, On top, stack view);
* a **web app** in one HTML file, for Safari, Chrome, Edge, Firefox and Samsung Internet on iPhone, iPad, Android, Mac, Windows, Linux and Chromebook;
* **magnetic cards** for programs and registers, program listings, memory backups;
* a **user guide** (PDF), the **opey.org product page** and **Try page**, a **GitHub** package and **store** uploads.

## Folders

| Folder | Contents | Use it to |
|---|---|---|
| `01-Install-and-Use` | `{n}-Desktop-Calculator-v{VER}.zip`, `{n}.html`, `{n}-User-Guide.pdf`, `README.txt`, `HP-Original-Guide/` (HP's own guide) | Install it yourself, or give it to someone |
| `02-GitHub` | `{slug}-desktop-github-v{VER}.zip`, `UPLOAD-TO-GITHUB.md` | Publish the source and the release |
| `03-Website-WordPress` | `{slug}-product-page.html`, `{slug}-try-page.html`, `media/` (the zip and the guide the pages link to; HP's guide is uploaded from `01-Install-and-Use/HP-Original-Guide/`), `preview-screenshots/`, `WORDPRESS-INSTRUCTIONS.md` | Publish on opey.org |
| `04-Store-Submissions` | Chrome Web Store and Edge Add-ons zips, `STORE-NOTES.md` | Submit to the browser stores (optional) |
| `05-Developer-Documentation` | README, building and testing, the usage audit, credits, changelog, privacy, security, license | Maintain and rebuild |
| `00-PROJECT-MEMORY.md` | Decisions, tests and results, build history | Pick the project up later |
| `CHECKSUMS-SHA256.txt` | SHA-256 of every file | Check nothing changed |
| `00-DEPLOYMENT-AUDIT.md` | The audit this record passed before delivery: every file, link, name, version and stated fact, and the GitHub package rebuilt clean into the identical calculator | Confirm it is ready to publish |

## Publish in this order

1. **WordPress media:** upload `03-Website-WordPress/media/{n}-Desktop-Calculator-v{VER}.zip`, `{n}-User-Guide.pdf`, and HP's guide `01-Install-and-Use/HP-Original-Guide/{hpg}` (December 2026, so they land in `/wp-content/uploads/2026/12/`; delete the previous release's guide first, as `WORDPRESS-INSTRUCTIONS.md` step 1 says). HP's guide can be a large scan: if WordPress refuses it as larger than the site's maximum upload size (shown under Media, Add New), ask the host to raise the limit, or put the file into `/wp-content/uploads/2026/12/` under the same name with the host's file manager.
2. **Try page** (slug `{slug}-try-page`) and **product page** (slug `{slug}`): follow `03-Website-WordPress/WORDPRESS-INSTRUCTIONS.md`.
3. **GitHub:** follow `02-GitHub/UPLOAD-TO-GITHUB.md` (repository `stevetoppenheim/{slug}-desktop`: steps to create it, or to update a previous release).
4. **Browser stores** (optional): `04-Store-Submissions/STORE-NOTES.md`.

## Tested (version {VER}, 19 December 2026)

{TESTS.strip()}
'''


def memory(m, i):
    n = i['n']
    # the results of the full run on this release build (tests/run_all.sh), written beside this script before a release
    TESTS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dist', 'TEST-RESULTS.md'), encoding='utf-8').read().strip()
    return f'''# {n} Desktop Calculator: project memory

Version {VER}, 19 December 2026. Part of the HP Calculator Collection (11C, 12C, 15C, 48GX, 50g, 35s) planned on 14 December 2026, following the HP-41CX Desktop Calculator 1.0.0.

## Decisions

* **The ROM is built in.** The {n} ROM image comes from Eric Smith's Nonpareil project (`ncd/{m}/{m}.rom`), preserved by the HP calculator community for heritage and non-commercial use. It is credited in the guide, the pages and CREDITS.md. No download, no setup. Since 18 December 2026 the GitHub package also holds it (`roms/{m}.bin`; owner: "always include the roms").
* **Engine:** the HP-41CX's tested Nut CPU (`nut.js`, ported from Nonpareil, GPL-3.0) with a Voyager machine layer (`voyager.js`): one or two R2D2 chips of ROM and RAM, the display driven from registers 9 and 10 using Nonpareil's segment maps, display on/off/toggle/blink instructions, no peripheral bus.
* **Faceplate:** drawn from scratch; labels checked against Nonpareil's overlays and HP's handbooks. CryptSecure badge in place of the HP logo; independent tribute wording everywhere.
* **Magnetic cards** (owner's request, 14 December 2026): program cards (key-code listing, keyed in by the calculator itself) and data cards (storage registers R0–R9, R.0–R.9{', I' if m != '12c' else ''}; registers taken over by the program are detected with RCL and skipped; the stack is never touched). Cards are JSON files with the extension `.card` and refuse to load on another model.
* **Platforms:** desktop app for Chrome and Edge (Manifest V3); web app for every modern browser with Add to Home Screen. Firefox and Safari use the web app (no extension build, because it could not be tested here).

## Register map (found by storing a value in each register)

R0–R9, R.0–R.9{' and I' if m != '12c' else ''} map to fixed R2D2 addresses listed in `app/models.js`. X lives in the CPU's N register; Y, Z, T in RAM 0, 1, 2; LAST X at 0x{({'11c': 3, '12c': 0xea, '15c': 0x13})[m]:02x}.{' The financial registers n, i, PV, PMT, FV are at 0xef, 0xee, 0xed, 0xec, 0xeb.' if m == '12c' else ''}

## Tests (all on the release build)

{TESTS}

## Corrective actions during the build

1. 11C program navigation used GTO CHS nnn (15C syntax); the 11C uses GTO . nnn. Fixed and retested.
2. 12C listings: GTO line operands (`43,33 00`) are digits, not key codes. Parser fixed.
3. 12C labels: the original 12C has no blue labels on ÷ × − +; corrected from Nonpareil's key art. BOND spans PRICE and YTM; CLEAR spans Σ to PREFIX.
4. Bracket labels overlapped the gold legends; rows given more room after the visual audit.
5. The user guide cover spilled onto page 2; cover picture and contents resized.
6. Test harness depended on a temporary file; now reads the repository's own maps.
7. Extension test polled without letting Playwright process events; fixed (the extension itself was fine).
8. **Owner's report (14 December 2026): f, g and program mode did not work for him.** The earlier tests drove the engine directly instead of pressing the faceplate like a person, so new user-level suites were written (every function by mouse, every PC shortcut, programming, the human audit). They found and fixed:
   * a faceplate key pressed while the calculator was still busy with the previous key was dropped; such keys are now held and delivered in order;
   * at 2×, 10× and Max speed a click was timed in calculator time, so a short click on SST or BST looked like a long hold and repeated; the calculator now runs at real speed while a key is held down;
   * the "running" message was read out as garbage to screen readers; decoded.
   Added: tapping a gold label does f and that key; the guide states the program-mode keys (g P/R on the 11C and 15C, f P/R on the 12C).
9. **Diagnostics on every platform.** Settings has **Run self-test**, HP's own ON + × diagnostic (ROM checksums, every RAM register, every segment). Memory is saved before it and restored after. It passes on all three models in the desktop web app, the extension, the Try page and iPhone, Pixel and iPad touch profiles. The HP-15C first failed it with Error 9 (code 3, RAM test), as other 15C emulators and HP's own 15C Limited Edition do. A trace of HP's test routine (0x1790-0x17E7) showed why: in register 0x19 of the second memory chip, bits 1, 3 and 5 read back as copies of bits 0, 2 and 4. The ROM compensates for this (by -0x2A and +0x2A at that address), and the emulation now models it. Normal firmware never reads 0x19, so calculations are unaffected; all suites were re-run.
10. **Owner's report (14 December 2026, 12:58–13:04): garbled keys, f/g and program mode "broken" on all three.**
   * The garbled keys, reproduced exactly: the pages were UTF-8, and Edge on Windows reads a file opened from disk as Windows-1252, so every symbol broke (√x became "â^šx"). Our tests ran Chrome on Linux, which defaults to UTF-8, so they never saw it: an audit gap. Fix: every page, script and extension file is built as pure ASCII, with special characters as escapes. Proven in Chrome and in WebKit (Safari's engine) with iPhone, iPad and Mac profiles: each page opened from disk with Windows-1252 as the default, and served as Windows-1252, ISO-8859-1 and Shift-JIS.
   * Program mode: f and g, and g P/R (11C, 15C) or f P/R (12C), worked in every setup. But a tap on a blue label pressed the key without g, so tapping the blue P/R ran R/S on the 11C and 15C instead of entering program mode. A tap on a gold label also pressed f a second time if f was already lit. Fix: a blue label does g and its key, a gold label does f and its key, and neither presses the shift twice. The guide now names the program-mode keys and the P/R label, and its troubleshooting table says that the gold PRGM under CLEAR erases the program.
   * Faceplate audit: each faceplate was compared key by key with the authentic Voyager artwork (Nonpareil's keycaps and overlays). Every key face, gold and blue label and bracket matches. The thin light frame round the keyboard was missing and is added. The 12C CLEAR bracket spans Σ to PREFIX: CLEAR is centred over x≷y, and the handbook writes "f CLEAR PREFIX".
   * New suites: labels (every gold and blue function reached by label tap, by shift then key, and by shift then label tap, compared from the same start), Chrome character sets, and WebKit/Safari.
11. **Owner's report (14 December 2026, 18:05 and 18:11): on the Try pages he could not enter program mode with the f key, on all three models.** Reproduced on each Try page inside the WordPress theme, by mouse and by phone touch, every way in:
   * HP-12C on a phone: a tap on the gold P/R label landed on the R/S key below it (the phone's touch adjustment moves a tap to the nearest element it treats as clickable, and the label was not one), so R/S ran instead of program mode. f then R/S worked. Fix: every gold label is a button of its own. Found first on the HP-41CX Try page.
   * HP-11C and HP-15C, every device: f then R/S is PSE, as on the real calculators, where program mode is the blue P/R (g, then R/S). At the owner's direction, f then R/S (or a tap on the gold PSE label) outside program mode now enters program mode as well, with a message saying how to leave it (g, then R/S). Inside program mode, f then R/S still keys in PSE, so programs keep their pauses. Each Try page has a Program mode card for its model.
   * Added to the suites: every way into program mode, including f then R/S and the label taps, on each Try page inside the theme mock-up, by mouse and by phone touch, with the hint checked.
12. **Version 1.0.2 (18 December 2026): the owner's desktop items, and a usage audit of each model** ("an audit for each according to how one uses the calculator ... with prog modes and actual programs"). Added: the paper tape; copy and paste in the computer's own number format, with currency, accounting negatives, the typographic minus and a trailing minus; a block of Excel cells into R0, R1...; On top from the Try page. The new usage audit (`tests/usage_test.py`, coverage in `docs/USAGE-AUDIT.md`) clicks the owner's handbook work on the faceplate, each answer checked against an independent calculation. It found:
   * **Keys lost at a quick pace while the calculator was busy.** On the HP-15C, 2 ENTER 2 f DIM A, f MATRIX 1, USER, then 1 2 3 4 STO A clicked at 70 ms gave a determinant of 1 instead of -2; slow clicks were right. A press made while the calculator was still finishing the previous key was taken for that key still held. A press the calculator never read is now delivered again once it is waiting for a key, as in the HP-41CX 1.2.0. `tests/busy_test.js` clicks at that pace on all three models, frames on time and 250 ms late: it fails on the 1.0.1 engine and passes on 1.0.2.
   * **On top: the stack readout stopped updating in the floating window** (it looked its cells up in the page left behind). `tests/pin_test.py` now uses On top as a person does beside Excel: keys, PC keyboard, stack, copy buttons, Ctrl+C and Ctrl+V, ten times, in the web app and on the Try page.
   * Audit of the audit: no test covered the Speed setting (`tests/speed_test.js` now: the same answer at Real, 2x, 10x and Max, the right pace, a click still one keystroke); D.MY dates were switched on but never used (now used); the usage audit named a 12C loop program that it did not run (now runs); `docs/BUILDING-AND-TESTING.md` listed 6 of the 21 suites (now all).
13. **Version 1.0.3 (19 December 2026): documents only; the calculators' code is unchanged apart from the version.** The company name is Opey's IT (the guide covers and the product page's tribute said "Opey IT"; the release audit now refuses it). The WordPress steps delete the previous guide before uploading (WordPress would otherwise rename the new one and the pages would keep the old guide), and the GitHub steps cover updating a repository that already has a release. The guide has one name everywhere (`{n}-User-Guide.pdf`). Every suite was rerun on the 1.0.3 build.
'''


GH_UPLOAD = '''# Upload to GitHub

The folder `{slug}-desktop/` in `{slug}-desktop-github-v{VER}.zip` is the complete repository: source, tests, documentation, build scripts and the {n} ROM image (`roms/{m}.bin`, from the Nonpareil project).

**If the repository does not exist yet:** create **stevetoppenheim/{slug}-desktop** (public, no README, no .gitignore, no license: the folder has them). Unzip `{slug}-desktop-github-v{VER}.zip`, drag **the contents** of the `{slug}-desktop` folder (including the `app`, `ext`, `roms`, `scripts`, `tests`, `web` and `docs` folders) onto the repository page's upload area, and commit with the message "{n} Desktop Calculator {VER}".

**If a previous release is already there:** delete the files the new folder no longer has (compare the repository with the folder; GitHub's web page deletes one file at a time, or use GitHub Desktop: clone, delete everything except the hidden `.git` folder, copy in the folder's contents, commit, push). Otherwise upload the folder's contents over it as above; files with the same names are replaced. Commit with the message "{n} Desktop Calculator {VER}".

Then Releases ▸ Draft a new release ▸ tag `v{VER}`, title "{n} Desktop Calculator {VER}". Attach `{n}-Desktop-Calculator-v{VER}.zip`, `{n}-User-Guide.pdf`, `{n}.html` and `HP-Original-Guide/{hpg}` from `01-Install-and-Use`. Paste the {VER} section of `CHANGELOG.md` as the description. Publish.
'''
WP = '''# WordPress instructions (opey.org/opeyit)

1. Media: if `{n}-User-Guide.pdf` from a previous release is already in the Media Library, open it and **Delete permanently** first; otherwise WordPress saves the new guide under another name (ending -1) and the pages keep linking the old one. Then Media ▸ Add New: upload `media/{n}-Desktop-Calculator-v{VER}.zip`, `media/{n}-User-Guide.pdf` and HP's guide `../01-Install-and-Use/HP-Original-Guide/{hpg}` (one copy in the master; the product page links it). Open each and check its File URL is `.../wp-content/uploads/2026/12/` followed by exactly that name. HP's guide can be a large scan: if WordPress refuses it as larger than the site's maximum upload size (shown under Media, Add New), ask the host to raise the limit, or put it into `/wp-content/uploads/2026/12/` under the same name with the host's file manager.
2. Product page, slug `{slug}`: if it exists, open it, replace its Custom HTML block with all of `{slug}-product-page.html`, and click **Update**. Otherwise Pages ▸ Add New, title "{n}", slug `{slug}`, one **Custom HTML** block with all of `{slug}-product-page.html`, **Publish**.
3. Try page, slug `{slug}-try-page`: the same, with `{slug}-try-page.html` (title "{n}: try it"). Paste it in one go; it is large because the whole calculator is inside it.
4. Open both pages on a phone and a computer. The Try page should show the calculator at {zero}.
5. On the product page, click Download the User Guide: its cover must say version {VER}. Click Download the .zip: it must be `{n}-Desktop-Calculator-v{VER}.zip`. Then delete the previous release's zip from the Media Library.

`preview-screenshots/` shows both pages in the site's 693 px column and on a phone.
'''
STORE = '''# Store notes

The two zips are ready for the Chrome Web Store and Microsoft Edge Add-ons. Their listing name is "{s} Desktop Calculator" (the HP trademark is not used as the product name). Single purpose: an RPN calculator. Permission: `storage` only (window position). No remote code, no data collected (PRIVACY.md).
'''


def build(m):
    i = docs.I[m]; n, slug = i['n'], i['slug']
    d = os.path.join(ROOT, 'dist', m); rel = os.path.join(d, 'release')
    root = os.path.join(OUT, '%s-Master-Record-v%s' % (n, VER)); shutil.rmtree(root, ignore_errors=True)
    def put(src, sub, name=None):
        dst = os.path.join(root, sub); os.makedirs(dst, exist_ok=True)
        shutil.copy(src, os.path.join(dst, name or os.path.basename(src)))
    put(os.path.join(rel, '%s-Desktop-Calculator-v%s.zip' % (n, VER)), '01-Install-and-Use')
    put(os.path.join(d, n + '.html'), '01-Install-and-Use')
    put(os.path.join(d, n + '-User-Guide.pdf'), '01-Install-and-Use')
    put(os.path.join(d, 'docs-text', 'README.txt'), '01-Install-and-Use')
    import package as _pk
    hpg = _pk.HPGUIDE[m]
    put(os.path.join(rel, hpg), '01-Install-and-Use/HP-Original-Guide')
    open(os.path.join(root, '01-Install-and-Use', 'HP-Original-Guide', 'ABOUT.txt'), 'w').write(
        "HP's own guide for the %s, as published by Hewlett-Packard (copyright Hewlett-Packard), included for owners of\n"
        "this calculator. The calculator runs HP's own %s ROM, so every keystroke and example in it applies as printed.%s\n"
        % (n, n, "\nThis is the handbook HP publishes today, for the HP 15c Collector's Edition; its keystrokes are those of the HP-15C." if m == '15c' else ''))
    put(os.path.join(rel, '%s-desktop-github-v%s.zip' % (slug, VER)), '02-GitHub')
    open(os.path.join(root, '02-GitHub', 'UPLOAD-TO-GITHUB.md'), 'w').write(GH_UPLOAD.format(VER=VER, m=m, hpg=hpg, **i))
    for f in (slug + '-product-page.html', slug + '-try-page.html'): put(os.path.join(rel, f), '03-Website-WordPress')
    put(os.path.join(rel, '%s-Desktop-Calculator-v%s.zip' % (n, VER)), '03-Website-WordPress/media')
    put(os.path.join(rel, n + '-User-Guide.pdf'), '03-Website-WordPress/media')
    for kind in ('product', 'try'):
        for nm in ('desk', 'phone'):
            p = '/tmp/pc_%s_%s_%s.png' % (m, kind, nm)
            if os.path.exists(p):
                from PIL import Image
                dst = os.path.join(root, '03-Website-WordPress', 'preview-screenshots'); os.makedirs(dst, exist_ok=True)
                Image.open(p).convert('RGB').save(os.path.join(dst, '%s-page-%s.jpg' % (kind, 'in-your-theme' if nm == 'desk' else 'phone')), 'JPEG', quality=78)
    open(os.path.join(root, '03-Website-WordPress', 'WORDPRESS-INSTRUCTIONS.md'), 'w').write(WP.format(VER=VER, hpg=hpg, **i))
    for f in os.listdir(os.path.join(rel, 'store')): put(os.path.join(rel, 'store', f), '04-Store-Submissions')
    open(os.path.join(root, '04-Store-Submissions', 'STORE-NOTES.md'), 'w').write(STORE.format(VER=VER, **i))
    for k in ('README.md', 'CREDITS.md', 'CHANGELOG.md', 'PRIVACY.md', 'SECURITY.md', 'docs/BUILDING-AND-TESTING.md', 'docs/USAGE-AUDIT.md'):
        put(os.path.join(d, 'docs-text', k), '05-Developer-Documentation')
    put(os.path.join(ROOT, 'LICENSE'), '05-Developer-Documentation', 'LICENSE.txt')
    open(os.path.join(root, '00-PROJECT-MEMORY.md'), 'w').write(memory(m, i))
    files = []
    for r, _, fs in os.walk(root):
        for f in sorted(fs): files.append(os.path.relpath(os.path.join(r, f), root))
    open(os.path.join(root, '00-START-HERE.md'), 'w').write(start_here(m, i, files))
    with open(os.path.join(root, 'CHECKSUMS-SHA256.txt'), 'w') as c:
        for f in sorted(files + ['00-START-HERE.md']):
            if f != 'CHECKSUMS-SHA256.txt': c.write('%s  %s\n' % (sha(os.path.join(root, f)), f))
    z = os.path.join(OUT, '%s-Master-Record-v%s.zip' % (n, VER))
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for r, _, fs in os.walk(root):
            for f in sorted(fs): p = os.path.join(r, f); zf.write(p, os.path.relpath(p, OUT))
    print(m, os.path.getsize(z), 'bytes')
    return z


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for m in sys.argv[1:] or list(docs.I):
        build(m)
