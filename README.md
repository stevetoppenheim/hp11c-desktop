# HP-11C Desktop Calculator

The HP-11C scientific programmable calculator (1981) for every screen you own: a Chrome and Edge desktop app, and a single-file web app for Safari, Chrome, Edge, Firefox and Samsung Internet on iPhone, iPad, Android, Mac, Windows, Linux and Chromebook.

**Start it and it works.** HP's original HP-11C system software is built in and runs on a JavaScript emulation of the Voyager's Nut processor, ported from Eric Smith's Nonpareil. Every key, function, program step and error message behaves exactly as on the calculator.

* **Try it:** https://www.opey.org/opeyit/hp11c-try-page/
* **Download:** the release zip (desktop app, web app and user guide), or https://www.opey.org/opeyit/hp11c/
* **User guide:** `HP-11C-User-Guide.pdf` in the release, with HP's own guide beside it

## Features

* **The real thing, built in:** the HP-11C ROM runs unchanged on an emulated Nut CPU.
* **Faithful faceplate:** the landscape Voyager keyboard, gold f and blue g functions, the ten-digit LCD and its annunciators.
* **Every device:** desktop app for Chrome and Edge; web app for any modern browser; Add to Home Screen on phones and tablets.
* **On the desk:** its own window, the global hotkey Ctrl+Shift+1 (Mac: Control+Shift+1), "On top" over Excel, stack view, copy and paste with Excel and Word (Ctrl+C / Ctrl+V) in your computer's own number format, a block of Excel cells into R0, R1...
* **Paper tape:** every number, function and result listed beside the calculator; print it, copy it as text or a picture, or save it.
* **Program and data cards:** write programs and storage registers to labelled card files and read them back: a modern addition in the style of HP's magnetic cards (the HP-11C itself has no card reader).
* **Programs:** read the program as a key-code listing, save it, or key a listing in.
* **Continuous Memory:** everything is kept between sessions; full memory backup and restore.
* **Its own functions:** statistics and linear regression (L.R., y-hat, r), hyperbolic functions, factorial and gamma, permutations and combinations, random numbers, and programs with labels A to E, subroutines and indirect addressing through I.
* **Speed:** real speed by default, or 2×, 10× and Max for long programs.
* **HP's self-tests** from Settings: the built-in diagnostic (ON + ×) and the keyboard test (ON + ÷), as on the calculator.
* **HP's own guide** beside the download and with the GitHub release: every keystroke and example applies as printed.
* **Key click and Theme:** the feel of the real keys; System, Light or Dark.
* **Private and offline:** no account, no telemetry, no network requests; it works offline.

## Install

**Phone or tablet:** open the Try page and choose Add to Home Screen (Safari: Share, Add to Home Screen; Android Chrome: menu, Add to Home screen; Samsung Internet: Menu, Add page to, Home screen).

**Desktop app (Chrome or Edge):** unzip the release, open `chrome://extensions` or `edge://extensions`, turn on Developer mode, click Load unpacked and choose the `HP-11C-extension` folder. Set the shortcut to Global at `chrome://extensions/shortcuts`.

**Any browser:** double-click `HP-11C.html`.

## Build from source

The HP-11C ROM image is in `roms/11c.bin`, converted from the Nonpareil project's `ncd/11c/11c.rom` by `scripts/roms.py`.

```
python3 scripts/build.py 11c                  # dist/11c/: web app and extension
python3 scripts/shots.py 11c && python3 scripts/guide.py 11c   # screenshots and user guide (Playwright)
python3 scripts/package.py 11c                # release zip, store zips
```

See `docs/BUILDING-AND-TESTING.md` for the test suites.

## Repository layout

| Path | What |
|---|---|
| `nut.js` | Nut CPU emulator (from Nonpareil, GPL-3.0) |
| `voyager.js` | Voyager machine: ROM, R2D2 memory, LCD, display instructions |
| `roms/` | the HP-11C ROM image (`11c.bin`, from Nonpareil) |
| `app/` | the calculator page, worker, faceplate definitions, styles |
| `ext/` | extension background script |
| `scripts/` | build, guide, screenshots, pages, packaging |
| `tests/` | engine, browser, extension and magnetic card tests |

## License and credits

GPL-3.0. The HP-11C system software is © Hewlett-Packard; the ROM image (`roms/11c.bin`) comes from the Nonpareil project, preserved by the HP calculator community for heritage and non-commercial use. HP and HP-11C are trademarks of HP Inc. This independent tribute is not affiliated with or endorsed by HP. See `CREDITS.md`.
