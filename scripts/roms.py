#!/usr/bin/env python3
"""Converts the Voyager ROM dumps from a Nonpareil checkout (ncd/<model>/<model>.rom, text "addr:word")
into roms/<model>.bin (16-bit little-endian words) for the build.

    git clone https://github.com/brouhaha/nonpareil
    python3 scripts/roms.py path/to/nonpareil
"""
import os, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = sys.argv[1] if len(sys.argv) > 1 else 'nonpareil'
os.makedirs(os.path.join(ROOT, 'roms'), exist_ok=True)
for m in ('11c', '12c', '15c'):
    words = {}
    for line in open(os.path.join(src, 'ncd', m, m + '.rom')):
        line = line.strip()
        if line and not line.startswith('#'):
            a, v = line.split(':'); words[int(a, 16)] = int(v, 16)
    n = max(words) + 1
    open(os.path.join(ROOT, 'roms', m + '.bin'), 'wb').write(b''.join(struct.pack('<H', words.get(i, 0)) for i in range(n)))
    print(m, hex(n), 'words')
