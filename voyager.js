/*
 * HP Voyager series (HP-11C, HP-12C, HP-15C) machine model.
 *
 * The Voyagers use the same Nut CPU as the HP-41, so this file reuses the
 * tested Nut engine (nut.js) and replaces only what differs on a Voyager:
 *   - ROM: one or two 6K-word R2D2 chips (0x0000-0x17FF, 0x2000-0x37FF)
 *   - data memory inside the R2D2 chips instead of HP-41 RAM modules
 *   - the LCD, which is driven from two R2D2 registers (9 and 10)
 *   - display on / off / toggle / blink instructions
 *   - no peripheral bus, no printer, no timer chip
 *
 * Segment and keyboard maps come from Eric Smith's Nonpareil model
 * definitions (GPL-3.0).  This file is GPL-3.0.
 */
(function (root) {
  'use strict';
  const HP41 = root.HP41 || (typeof require === 'function' ? require('./nut.js') : null);
  const WSIZE = 14;
  const BLINK_CYCLES = 2400;          // about 0.6 s at the Voyager word rate

  // Annunciator names, in display order (they sit under digits 2..10)
  const ANN = ['USER', 'f', 'g', 'BEGIN', 'G', 'RAD', 'D.MY', 'C', 'PRGM'];

  function Voyager(def) {
    HP41.call(this);
    this.def = def;                    // {model, chips, lcd, keys}
    this.clearRoms();
    this.blink = false;
    this.blinkCount = 0;
    this.blinkOn = true;
    this.lastLcd = null;
    const T = this.ops, self = this;
    T[0x030] = () => { self.lcdEnable = true; self.blink = true; self.blinkOn = true; self.blinkCount = BLINK_CYCLES; self.lcdDirty = true; };
    T[0x2e0] = () => { self.lcdEnable = false; self.blink = false; self.lcdDirty = true; };
    T[0x320] = () => { self.lcdEnable = !self.lcdEnable; self.lcdDirty = true; };
    T[0x3f0] = () => { self.pfAddr = (self.c[1] << 4) | self.c[0]; };
    T[0x270] = () => { self.ramAddr = ((self.c[2] << 8) | (self.c[1] << 4) | self.c[0]) & 0x3ff; };
    this.configRam();
  }
  Voyager.prototype = Object.create(HP41.prototype);
  Voyager.prototype.constructor = Voyager;
  const P = Voyager.prototype;

  Voyager.CYCLES_PER_SEC = 3840;       // 215 kHz LC oscillator, 56 clocks per word
  Voyager.ANNUNCIATORS = ANN;

  // words: Uint16Array of the whole instruction space (0x1800 or 0x3800 words)
  P.loadRom = function (words) {
    for (let page = 0; page < 16; page++) this.rom[0][page] = null;
    for (let page = 0; page * 4096 < words.length; page++) {
      const w = new Uint16Array(4096);
      w.set(words.subarray(page * 4096, Math.min(words.length, (page + 1) * 4096)));
      this.rom[0][page] = w;
    }
  };
  P.hasOs = function () { return !!this.rom[0][0]; };

  P.configRam = function () {
    this.ramExists.fill(0);
    const chips = (this.def && this.def.chips) || 1;
    for (let i = 0; i < chips; i++) {
      const io = 0x08 + 0x10 * i;
      for (let a = 0; a < 8; a++) this.ramExists[0x10 * i + a] = 1;
      for (let a = 0; a < 0x20; a++) this.ramExists[(i === 0 ? 0xe0 : 0xc0) + a] = 1;
      for (let a = 0; a < 3; a++) this.ramExists[io + a] = 1;
    }
  };

  // no peripheral bus on a Voyager
  P.pfRead = function () { return false; };
  P.pfWriteN = function () { return false; };
  P.pfWrite = function () { return false; };
  P.tmFlags = function () {};

  // Registers 8-10 of each R2D2 chip: 8 always reads zero; 9 and 10 hold the display
  // bitmap. Only the first chip drives the LCD, and only there do the low bits read back
  // as zero. On the HP-15C's second chip (0x19, 0x1A) they hold full words, except that
  // in 0x19 bits 1, 3 and 5 read back as copies of bits 0, 2 and 4. HP's own self-test
  // (ON + x) relies on this: it shifts its test pattern by -0x2A after 0x555... and by
  // +0x2A after 0xAAA..., and reads 0x19 back and restores it between its two passes.
  // The calculator's normal firmware never reads 0x19.
  P.ioReg = function (addr) {
    const r = addr & 0x0f;
    if ((addr & 0xf0) >= 0x40 || r < 8 || r > 10) return -1;
    if (r > 8 && addr >= 0x10) return 3;            // second chip: plain memory
    return r - 8;                      // 0: always reads zero, 1-2: display bitmap
  };
  P.ramRead = function (addr) {
    const io = this.ioReg(addr), o = addr * WSIZE;
    if (io === 0) { this.c.fill(0); return; }
    for (let i = 0; i < WSIZE; i++) this.c[i] = this.ram[o + i];
    if (io === 1 || io === 2) { this.c[1] &= 0xc; this.c[0] = 0; }   // bits 5..0 are not implemented
    else if (addr === 0x19) {                                          // bits 1, 3, 5 follow bits 0, 2, 4
      const n0 = this.c[0] & 5, n1 = this.c[1] & 1;
      this.c[0] = n0 | (n0 << 1);
      this.c[1] = (this.c[1] & 0xc) | n1 | (n1 << 1);
    }
  };
  P.ramWrite = function (addr) {
    if (this.ioReg(addr) === 0) return;
    const o = addr * WSIZE;
    for (let i = 0; i < WSIZE; i++) this.ram[o + i] = this.c[i];
    const io = this.ioReg(addr); if (io === 1 || io === 2) this.lcdDirty = true;
  };

  P.step = function () {
    const r = HP41.prototype.step.call(this);
    if (this.blink && r && --this.blinkCount <= 0) {
      this.blinkOn = !this.blinkOn; this.blinkCount = BLINK_CYCLES; this.lcdDirty = true;
    }
    return r;
  };

  // segments per digit: bit 0..6 = a..g, bit 7 = decimal point, bit 8 = comma tail
  P.lcdSnapshot = function () {
    const lcd = this.def.lcd, digits = [], ann = [];
    const lit = this.lcdEnable && (!this.blink || this.blinkOn);
    for (let d = 0; d < 11; d++) {
      let s = 0;
      for (let seg = 0; seg < 10; seg++) {
        const m = lcd[d][seg];
        if (!m || !lit) continue;
        const v = this.ram[m[0] * WSIZE + (m[1] >> 2)] & (1 << (m[1] & 3));
        if (!v) continue;
        if (seg === 9) ann[d - 2] = 1; else s |= 1 << seg;
      }
      digits.push(s);
    }
    const a = []; for (let i = 0; i < ANN.length; i++) a.push(ann[i] ? 1 : 0);
    return { on: lit, voyager: true, digits, ann: a, blink: this.blink };
  };

  // Plain-text rendering of the display (for tests and the clipboard)
  const SEG_CHARS = {
    0x3f: '0', 0x06: '1', 0x5b: '2', 0x4f: '3', 0x66: '4', 0x6d: '5', 0x7d: '6', 0x07: '7', 0x7f: '8', 0x6f: '9',
    0x00: ' ', 0x40: '-', 0x77: 'A', 0x7c: 'b', 0x39: 'C', 0x58: 'c', 0x5e: 'd', 0x79: 'E', 0x71: 'F', 0x3d: 'G',
    0x76: 'H', 0x74: 'h', 0x30: 'I', 0x10: 'i', 0x1e: 'J', 0x38: 'L', 0x54: 'n', 0x5c: 'o', 0x73: 'P', 0x50: 'r',
    0x78: 't', 0x3e: 'U', 0x1c: 'u', 0x6e: 'y', 0x7d1: '6', 0x08: '_', 0x01: '¯', 0x67: 'q', 0x63: '°', 0x37: 'N',
    0x27: '7', 0x5f: 'a', 0x7e: 'W', 0x61: 'z',
    // the raised lower-case letters of the "running" message
    0x21: 'r', 0x62: 'u', 0x23: 'n', 0x02: 'i'
  };
  Voyager.segText = function (snap) {
    if (!snap.on) return '';
    let s = '';
    snap.digits.forEach((v, i) => {
      if (i === 0) { s += (v & 0x40) ? '-' : ' '; return; }
      const ch = SEG_CHARS[v & 0x7f];
      s += ch === undefined ? '?' : ch;
      if (v & 0x80) s += (v & 0x100) ? ',' : '.';
    });
    return s.replace(/\s+$/, '').replace(/runnin9$/, 'running');
  };
  Voyager.annText = function (snap) {
    return snap.ann.map((v, i) => v ? ANN[i] : null).filter(Boolean).join(' ');
  };

  // continuous memory: the R2D2 registers keep their contents with power off
  P.coldReset = function () {
    HP41.prototype.coldReset.call(this);
    this.blink = false; this.configRam();
  };
  const sv = P.saveState, ld = P.loadState;
  P.saveState = function () { const s = sv.call(this); s.model = this.def.model; s.blink = this.blink; s.v = 1; return s; };
  P.loadState = function (s) {
    if (s && s.model && s.model !== this.def.model) return false;
    const ok = ld.call(this, s); if (ok) { this.blink = !!s.blink; this.blinkOn = true; this.blinkCount = BLINK_CYCLES; } return ok;
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = Voyager;
  else root.Voyager = Voyager;
})(typeof self !== 'undefined' ? self : (typeof globalThis !== 'undefined' ? globalThis : this));
