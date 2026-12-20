#!/bin/sh
# Full release build for the Voyager models, in order.
set -e
cd "$(dirname "$0")/.."
M="${*:-11c 12c 15c}"
python3 scripts/build.py $M
python3 scripts/shots.py $M
python3 scripts/guide.py $M
python3 scripts/package.py $M     # the release zips first: the pages state the download's size
python3 scripts/pages.py $M
python3 scripts/package.py $M     # again, to copy the finished pages beside the zips
