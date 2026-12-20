# Building and testing

## Build

```
python3 scripts/roms.py path/to/nonpareil
python3 scripts/build.py 11c
python3 scripts/shots.py 11c
python3 scripts/guide.py 11c
python3 scripts/pages.py 11c
python3 scripts/package.py 11c
```

## Tests

| Command | What it checks |
|---|---|
| `node tests/engine-tests.js 11c` | Worked examples from the owner's handbook, run on the real ROM |
| `node ctest.js`, `node ptest.js 11c` | Magnetic data cards through the engine worker; program key-in, listing, append, running |
| `xvfb-run -a python3 tests/every_function.py 11c` | Every function of every key pressed with the real mouse, display read back and checked |
| `xvfb-run -a python3 tests/labels_test.py 11c` | Every gold and blue function reached three ways (its label, shift then key, PC keys): the same result |
| `xvfb-run -a python3 tests/keyboard_test.py 11c` | Every PC keyboard shortcut |
| `xvfb-run -a python3 tests/usage_test.py 11c` | The owner's work, as in the handbook, clicked on the faceplate, each answer checked against an independent calculation (see USAGE-AUDIT.md) |
| `xvfb-run -a python3 tests/programming_test.py 11c` | Programs keyed in by clicking, read back, edited (GTO, delete, insert, SST, BST), run and stopped |
| `xvfb-run -a python3 tests/prgm_everywhere.py 11c` | Into and out of program mode every way, in the extension, the web app and the Try page, by mouse and by touch |
| `xvfb-run -a python3 tests/human_audit.py 11c` | A person's session in each edition: program mode, a program, a card, a backup |
| `xvfb-run -a python3 tests/desktop_test.py 11c` | Excel and Word as a US and a German computer: paste formats, copy format, a block of cells into R0..., the paper tape |
| `xvfb-run -a python3 tests/pin_test.py 11c` | On top: the floating window in the web app and the Try page, keys, PC keyboard, stack, copy and paste, ten times |
| `node tests/busy_test.js 11c` | Keys clicked at a quick pace while the calculator is busy, with frames on time and 250 ms late: none lost |
| `node tests/speed_test.js 11c` | Real, 2x, 10x, Max: the same answer, the right pace, a click still one keystroke |
| `xvfb-run -a python3 tests/browser_test.py 11c` | Mouse, keyboard, stack, clipboard, persistence, programs, backup, 600-key stress, background windows; touch on phones and tablets |
| `xvfb-run -a python3 tests/card_test.py` | Magnetic cards in the page: write, read, drag and drop, cards from another model refused |
| `xvfb-run -a python3 tests/save_restore_test.py 11c` | Every way of saving and restoring: listing, cards, backup file, dropped files, closing and reopening |
| `xvfb-run -a python3 tests/visual_test.py 11c` | The faceplate against the model's labels; the display drawn segment by segment; sizes on phones |
| `xvfb-run -a python3 tests/selftest_platforms.py 11c` | HP's own self-test from Settings on every platform, memory unchanged afterwards |
| `xvfb-run -a python3 tests/encoding_test.py 11c`, `python3 tests/webkit_test.py 11c` | Pure ASCII pages under four character sets; Safari's engine as iPhone, iPad and Mac |
| `xvfb-run -a python3 tests/ext_test.py 11c`, `xvfb-run -a python3 tests/firstrun_test.py` | The unpacked extension: window, shortcut, built-in ROM, Stack widening, memory after reopening; no error on the first start |
| `sh tests/run_all.sh` | All of the above |
