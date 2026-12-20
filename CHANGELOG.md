# Changelog

## 1.0.4 (2026-12-19)

### Added
- **HP's keyboard test** (Settings, Diagnostics: Run keyboard test), the same as holding ON and pressing ÷ on the
  real HP-11C. Press every key left to right, top to bottom, with ENTER pressed in its third row and again in its
  fourth; the key the test wants next is lit on the faceplate. HP's own ROM shows the model number when every key
  arrived in order, and Error 9 when one did not. Memory is saved first and put back afterwards. Checked on the
  desktop, iPhone, Pixel and iPad (touch), the Try page and the extension by `tests/selftest_platforms.py`.
- **HP's own guide** for the HP-11C, beside the download on the product page, with the GitHub
  release. The calculator runs HP's own ROM, so every keystroke and example in it applies as printed.
- Tests for the Theme and Key click settings (`tests/settings_test.py`), now required of every calculator in the
  collection.

### Fixed
- `tests/selftest_platforms.py` ended with a passing exit status even when a check failed.

## 1.0.3 (2026-12-19)

### Changed
- The documents only: the company name (Opey's IT) on the user guide's cover and the product page; the user guide has one file name everywhere, `HP-11C-User-Guide.pdf`; the publishing steps delete the previous guide before uploading the new one, and cover updating a GitHub repository that already has a release. The calculator itself is unchanged apart from its version number.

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
* The HP-11C with its original system software built in, on a Nut CPU emulation ported from Nonpareil.
* Faithful landscape Voyager faceplate: gold f and blue g functions, CLEAR brackets, ten-digit LCD with annunciators.
* Desktop app for Chrome and Edge: own window, Ctrl+Shift+1 global hotkey, stack view that widens the window.
* Web app for any modern browser on phones, tablets and computers, with Add to Home Screen.
* Magnetic cards: program cards and data cards, labelled, read back by click or drag and drop.
* Program listings in key codes: read, save, copy and key in.
* Continuous Memory, full memory backup and restore, "On top" floating window, copy and paste.
* User guide (PDF), product and Try pages for opey.org.
