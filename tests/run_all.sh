#!/bin/sh
# Every test suite, in order, on the current build. Summary in /tmp/voy_all.txt
cd "$(dirname "$0")/.."
OUT=/tmp/voy_all.txt; : > $OUT
# every test's full output is kept; a test that crashes or exits non-zero is reported with the end of its log
LOGS=${LOGS:-/tmp/voy_logs}; mkdir -p "$LOGS"
run() { name="$1"; shift; "$@" > "$LOGS/$name.log" 2>&1; rc=$?
  r=$(grep -E "^FAIL|passed|failed|^RESULT|Traceback|Error:" "$LOGS/$name.log" | grep -v "^PASS"); echo "== $name" >> $OUT; echo "$r" >> $OUT
  if [ $rc -ne 0 ]; then echo "FAIL exit $rc (full log: $LOGS/$name.log)" >> $OUT; tail -15 "$LOGS/$name.log" | sed 's/^/  | /' >> $OUT; fi; }
run engine node tests/engine-tests.js
run every-function timeout 3600 xvfb-run -a python3 tests/every_function.py
run keyboard timeout 1800 xvfb-run -a python3 tests/keyboard_test.py
run programming timeout 2400 xvfb-run -a python3 tests/programming_test.py
run user-audit timeout 2400 xvfb-run -a python3 tests/human_audit.py
run browser timeout 2400 xvfb-run -a python3 tests/browser_test.py
run cards timeout 900 xvfb-run -a python3 tests/card_test.py
run extension timeout 900 xvfb-run -a python3 tests/ext_test.py
run save-restore timeout 1800 xvfb-run -a python3 tests/save_restore_test.py
run visual timeout 1800 xvfb-run -a python3 tests/visual_test.py
run hp-self-test timeout 3000 xvfb-run -a python3 tests/selftest_platforms.py
run settings timeout 900 xvfb-run -a python3 tests/settings_test.py
run program-mode-everywhere env VOY_TRY=${VOY_TRY:-http://localhost:8743} timeout 3600 xvfb-run -a python3 tests/prgm_everywhere.py
run encoding timeout 1800 xvfb-run -a python3 tests/encoding_test.py
run webkit timeout 3600 python3 tests/webkit_test.py
run first-run timeout 600 xvfb-run -a python3 tests/firstrun_test.py
run usage timeout 2400 xvfb-run -a python3 tests/usage_test.py
run desktop timeout 2400 xvfb-run -a python3 tests/desktop_test.py
run busy timeout 900 node tests/busy_test.js
run speed timeout 1500 node tests/speed_test.js
run on-top env VOY_TRY=${VOY_TRY:-http://localhost:8743} timeout 2400 xvfb-run -a python3 tests/pin_test.py
echo DONE >> $OUT
