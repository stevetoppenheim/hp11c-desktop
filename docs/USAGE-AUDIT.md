# HP-11C: usage audit coverage

How a person uses the HP-11C, and the test that does the same thing on the shipped build with the answer checked.
Answers are checked against an independent calculation, not against the calculator itself. A row without a test
is a gap and stops a release.

| What a user does | Test (in tests/) |
|---|---|
| Programs with labels A and B run from their keys; an ISG loop on I | usage_test.py, speed_test.js |
| Hyperbolics, factorial, permutations and combinations, H.MS | usage_test.py, every_function.py |
| Statistics, L.R., y-hat and r | usage_test.py, every_function.py |
| Every key clicked or tapped; every gold and blue function three ways (label, shift then key, PC keys) | every_function.py, labels_test.py, keyboard_test.py |
| Keys clicked quickly, also while the calculator is busy and on a slow computer (frames 250 ms late) | busy_test.js, browser_test.py |
| Program mode in and out every way, in every edition, by mouse and touch | prgm_everywhere.py, human_audit.py |
| Programs keyed in, read back, edited (GTO, delete, insert, SST, BST), run and stopped | programming_test.py |
| Programs and data on magnetic cards; listings in and out; backups; closing and reopening | card_test.py, save_restore_test.py, browser_test.py |
| Copy and paste with Excel and Word as a US and a German computer; a block of cells into R0... | desktop_test.py, browser_test.py |
| The paper tape: numbers, functions, results; print, copy, save | desktop_test.py |
| Stack view and its copy buttons | browser_test.py, pin_test.py |
| On top beside Excel: keys, PC keyboard, stack, copy and paste, ten times (web app and Try page) | pin_test.py |
| Speed: Real, 2x, 10x, Max | speed_test.js |
| HP's own self-test, on every platform | selftest_platforms.py |
| The faceplate and the display, drawn exactly; phones upright and sideways | visual_test.py, browser_test.py |
| The extension: first start, window, shortcut, memory after reopening | firstrun_test.py, ext_test.py |
| Pages opened from disk under four character sets; Safari on iPhone, iPad and Mac | encoding_test.py, webkit_test.py |
