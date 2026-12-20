/* Voyager calculator front end: faceplate, LCD, stack view, PC keyboard,
   clipboard, programs and memory files, persistence. */
{
  'use strict';
  const MODEL = window.VOYAGER_MODEL;
  const M = window.VOYAGER_MODELS[MODEL];
  const appRoot = document.getElementById('app');
  const $ = (s) => appRoot.querySelector(s) || document.querySelector(s);
  const LS = {
    get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } }
  };
  const K_STATE = 'hpv.' + MODEL + '.state', K_SET = 'hpv.' + MODEL + '.settings';
  const settings = Object.assign({ speed: 1, sound: true, stack: false, tape: false, theme: '', localFormat: true }, LS.get(K_SET, {}));
  const saveSettings = () => LS.set(K_SET, settings);
  if (settings.theme) document.documentElement.dataset.theme = settings.theme;

  // ---------------- faceplate ----------------
  const ROWS = [[11, 12, 13, 14, 15, 16, 17, 18, 19, 10], [21, 22, 23, 24, 25, 26, 27, 28, 29, 20],
    [31, 32, 33, 34, 35, 36, 37, 38, 39, 30], [41, 42, 43, 44, 45, null, 47, 48, 49, 40]];
  const NUM = new Set([17, 18, 19, 27, 28, 29, 37, 38, 39, 47, 48]);
  const keyEls = new Map();
  const plain = (h) => (h || '').replace(/<br>/g, '').replace(/<[^>]+>/g, '');
  function buildKeys() {
    const grid = $('#keys');
    ROWS.forEach((row, r) => row.forEach((k, c) => {
      if (k === null) return;
      const [main, f, g] = M.keys[k];
      const wrap = document.createElement('div');
      wrap.className = 'kc' + (k === 36 ? ' enter' : '');
      wrap.style.gridColumn = String(c + 1); wrap.style.gridRow = k === 36 ? (r + 1) + ' / span 2' : String(r + 1);
      const gl = document.createElement('div'); gl.className = 'gold'; gl.innerHTML = f || '&nbsp;';
      // a label is a button of its own, so a phone's touch adjustment does not move a tap on it to the key below
      if (f) { gl.dataset.fk = k; gl.title = 'f ' + plain(f); gl.setAttribute('role', 'button'); gl.setAttribute('aria-label', 'f ' + plain(f)); gl.addEventListener('click', () => {}); }
      const b = document.createElement('button');
      b.className = 'key' + (k === 42 ? ' f' : k === 43 ? ' g' : '');
      b.dataset.k = k;
      b.setAttribute('aria-label', plain(main) + (f ? ', f: ' + plain(f) : '') + (g ? ', g: ' + plain(g) : ''));
      const face = document.createElement('span'); face.className = 'face' + (NUM.has(k) ? ' num' : ''); face.innerHTML = main;
      const blue = document.createElement('span'); blue.className = 'blue'; blue.innerHTML = g || '';
      b.append(face, blue);
      wrap.append(gl, b); grid.appendChild(wrap); keyEls.set(k, b);
    }));
    // bracket labels such as CLEAR over groups of gold labels
    requestAnimationFrame(placeBrackets);
  }
  function placeBrackets() {
    const grid = $('#keys');
    grid.querySelectorAll('.bracket').forEach(e => e.remove());
    for (const [row, c1, c2, text] of M.brackets) {
      const a = keyEls.get(ROWS[row - 1][c1 - 1]).parentElement, b = keyEls.get(ROWS[row - 1][c2 - 1]).parentElement;
      const ga = a.querySelector('.gold'), gb = b.querySelector('.gold');
      const left = a.offsetLeft + 2, right = b.offsetLeft + b.offsetWidth - 2, top = a.offsetTop + ga.offsetTop + 8;
      const br = document.createElement('div'); br.className = 'bracket';
      Object.assign(br.style, { left: left + 'px', width: (right - left) + 'px', top: top + 'px' });
      br.innerHTML = '<span>' + text + '</span>';
      grid.appendChild(br);
    }
  }

  // ---------------- LCD ----------------
  // seven-segment digits with decimal point and comma tail, slanted like the real LCD
  const NS = 'http://www.w3.org/2000/svg';
  const DW = 33, DH = 50;
  const SEG = {
    a: '5,1 25,1 21,5 9,5', b: '26,2 26,23 22,21 22,6', c: '26,27 26,48 22,44 22,29', d: '5,49 25,49 21,45 9,45',
    e: '4,27 8,29 8,44 4,48', f: '4,2 8,6 8,21 4,23', g: '5,25 9,22.5 21,22.5 25,25 21,27.5 9,27.5'
  };
  const cells = [];
  function buildLcd() {
    const svg = $('#digits');
    svg.setAttribute('viewBox', '0 0 ' + (11 * DW + 4) + ' ' + (DH + 4));
    for (let d = 0; d < 11; d++) {
      const g = document.createElementNS(NS, 'g');
      g.setAttribute('transform', 'translate(' + (d * DW + 4) + ',1) skewX(-6)');
      const cell = { segs: [], last: -1 };
      'abcdefg'.split('').forEach(n => {
        const p = document.createElementNS(NS, 'polygon'); p.setAttribute('points', SEG[n]); p.setAttribute('class', 'off');
        g.appendChild(p); cell.segs.push(p);
      });
      const dp = document.createElementNS(NS, 'rect'); dp.setAttribute('x', 28); dp.setAttribute('y', 44); dp.setAttribute('width', 4.2); dp.setAttribute('height', 4.6); dp.setAttribute('class', 'off');
      const cm = document.createElementNS(NS, 'polygon'); cm.setAttribute('points', '28.5,49.5 32.2,49.5 29.5,54 27,54'); cm.setAttribute('class', 'off');
      g.append(dp, cm); cell.dp = dp; cell.cm = cm;
      if (d === 0) cell.segs.forEach((p, i) => { if (i !== 6) p.style.display = 'none'; });
      if (d === 0) { dp.style.display = 'none'; cm.style.display = 'none'; }
      svg.appendChild(g); cells.push(cell);
    }
    // annunciators sit under particular digits, as on the real display
    const ann = $('#ann');
    const names = ['USER', 'f', 'g', 'BEGIN', 'G', 'RAD', 'D.MY', 'C', 'PRGM'];
    const x = [45, 88, 105, 124, 181, 187, 211, 244, 271];
    names.forEach((n, i) => { const s = document.createElement('span'); s.textContent = n; s.style.left = (x[i] / 302 * 100) + '%'; ann.appendChild(s); });
  }
  const setCls = (el, on) => { const v = on ? 's' : 'off'; if (el.getAttribute('class') !== v) el.setAttribute('class', v); };
  let lcdText = '', lcdRaw = [];
  function renderLcd(s, text) {
    lcdRaw = s.digits.slice();
    $('#lcd').classList.toggle('dark', !s.on);
    for (let d = 0; d < 11; d++) {
      const v = s.digits[d], c = cells[d];
      if (v === c.last) continue; c.last = v;
      for (let i = 0; i < 7; i++) setCls(c.segs[i], v & (1 << i));
      setCls(c.dp, v & 0x80); setCls(c.cm, v & 0x100);
    }
    const spans = $('#ann').children;
    for (let i = 0; i < spans.length; i++) spans[i].classList.toggle('on', !!(s.on && s.ann[i]));
    lastAnn = s.on ? s.ann.slice() : [];
    lcdText = (text || '').trim();
    $('#lcd').setAttribute('aria-label', s.on ? (lcdText || 'blank') : 'off');
    tapeResult();
  }

  // ---------------- sound ----------------
  let actx = null;
  function click() {
    if (!settings.sound) return;
    try {
      if (!actx) actx = new (window.AudioContext || window.webkitAudioContext)();
      if (actx.state === 'suspended') actx.resume();
      const t = actx.currentTime, o = actx.createOscillator(), g = actx.createGain();
      o.type = 'square'; o.frequency.value = 2200; g.gain.setValueAtTime(0.025, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.018);
      o.connect(g).connect(actx.destination); o.start(t); o.stop(t + 0.02);
    } catch (e) {}
  }

  // ---------------- engine ----------------
  let worker = null, ready = false, latestState = null, regs = null, workerUrl = null;
  const waiters = new Map(); let reqId = 0;
  function romB64() { return window.VOYAGER_ROM_B64 || (document.getElementById('rom-src') || {}).textContent || ''; }
  function makeWorker() {
    if (window.VOYAGER_WORKER_URL) return new Worker(window.VOYAGER_WORKER_URL);
    if (!workerUrl) {
      const src = ['nut-src', 'voyager-src', 'maps-src', 'models-src', 'worker-src'].map(id => document.getElementById(id).textContent).join('\n');
      workerUrl = URL.createObjectURL(new Blob([src], { type: 'text/javascript' }));
    }
    return new Worker(workerUrl);
  }
  let storageWarned = false;
  function storeState(st) {
    if (LS.set(K_STATE, st)) { storageWarned = false; return; }
    if (!storageWarned) { storageWarned = true; toast('Browser storage is full: use Programs → Save backup to keep your memory'); }
  }
  function startEngine() {
    if (worker) { worker.terminate(); worker = null; }
    ready = false;
    worker = makeWorker();
    worker.onmessage = onWorker;
    worker.onerror = (e) => toast('Engine error: ' + (e.message || 'unknown'));
    worker.postMessage({ cmd: 'init', model: MODEL, rom: romB64().trim(), state: LS.get(K_STATE, null), settings: { speed: settings.speed } });
  }
  function request(m) {
    return new Promise((res) => {
      const id = ++reqId; waiters.set(id, res); m.id = id; send(m);
    });
  }
  function onWorker(e) {
    const m = e.data;
    if (m.reply && waiters.has(m.reply)) { const w = waiters.get(m.reply); waiters.delete(m.reply); w(m); }
    switch (m.type) {
      case 'ready': ready = true; send({ cmd: 'refresh' }); break;
      case 'lcd': renderLcd(m.lcd, m.text); break;
      case 'regs': regs = m.regs; renderStack(); break;
      case 'state': if (m.state) { latestState = m.state; if (!away) storeState(m.state); } break;
      case 'error': $('#progErr').textContent = m.msg; toast(m.msg, 6000); break;
    }
  }
  // the keyboard test: the key HP's test wants next is lit on the faceplate (ENTER is pressed in row 3 and row 4)
  const KT_ORDER = [11, 12, 13, 14, 15, 16, 17, 18, 19, 10, 21, 22, 23, 24, 25, 26, 27, 28, 29, 20,
                    31, 32, 33, 34, 35, 36, 37, 38, 39, 30, 41, 42, 43, 44, 45, 36, 47, 48, 49, 40];
  let ktAt = -1;
  function ktMark() { keyEls.forEach(b => b.classList.remove('target')); if (ktAt >= 0 && ktAt < KT_ORDER.length) keyEls.get(KT_ORDER[ktAt]).classList.add('target'); }
  const send = (m) => {
    const ktStep = (k) => { if (ktAt >= 0) { ktAt = (k === KT_ORDER[ktAt]) ? ktAt + 1 : -1; ktMark(); } };
    if (m.cmd === 'key' && m.down) ktStep(m.k);
    if (m.cmd === 'tap') m.keys.forEach(ktStep);
    if (worker && ready) worker.postMessage(m);
  };
  // whether a number is being keyed in (the display has no cursor to show it): digits, the point and EEX open one,
  // CHS keeps it open, any other key (a shifted digit too) finishes it. A paste is always a new number (see pasteText).
  let entryOpen = false, shiftLit = false;
  const ENTRY_KEYS = new Set([47, 37, 38, 39, 27, 28, 29, 17, 18, 19, 48, 26]);
  let shiftWhich = 0;
  function noteKey(k) {
    if (k === 42 || k === 43) { shiftLit = true; shiftWhich = k; return; }
    const shifted = shiftLit ? shiftWhich : 0;
    const wasEntry = entryOpen;
    if (shiftLit) { shiftLit = false; entryOpen = false; }
    else if (ENTRY_KEYS.has(k)) entryOpen = true; else if (!(k === 16 && entryOpen)) entryOpen = false;
    tapeKey(k, shifted, wasEntry);
  }
  // ---------------- the paper tape ----------------
  // a function key prints the number keyed in before it (if any) and the function's name; once the calculator has
  // finished, the result prints with *** (as an HP-97 in NORM, or HP's printing desktop calculators)
  const TAPE_MAX = 2000;
  let tapeLines = [], tapeWait = 0, tapeTimer = 0;
  function keyName(k, shifted) {
    const d = (M.keys || {})[k] || [];
    const raw = shifted === 42 ? d[1] : shifted === 43 ? d[2] : d[0];
    return plain(raw || '').replace(/\s+/g, '') || String(k);
  }
  function tapeKey(k, shifted, wasEntry) {
    if (annOn(8) || !settings.tape) return;                       // program mode: keys are program lines
    if (!shifted && (ENTRY_KEYS.has(k) || (k === 16 && entryOpen))) return;    // still keying a number in
    flushResult();                                               // the previous function's result, if not printed yet
    const num = wasEntry ? (lcdText || '').trim() : '';
    const name = keyName(k, shifted);
    tapeAdd((num ? num.padStart(14) : ''.padStart(14)) + '  ' + name);
    tapeWait = (k === 36 && !shifted) ? 0 : 1; pendingResult = ''; clearTimeout(tapeTimer);   // ENTER calculates nothing: no result line
  }
  let pendingResult = '';
  function flushResult() {
    clearTimeout(tapeTimer);
    if (tapeWait && pendingResult && !annOn(8)) tapeAdd(pendingResult.padStart(14) + '  ***');
    tapeWait = 0; pendingResult = '';
  }
  function tapeResult() {                                         // called as the display changes: the latest result,
    if (!tapeWait || entryOpen) return;                           // printed once the display settles or the next key comes
    const t = (lcdText || '').trim();
    if (!t || /running/i.test(t)) return;
    pendingResult = t; clearTimeout(tapeTimer); tapeTimer = setTimeout(flushResult, 450);
  }
  function tapeAdd(line) {
    tapeLines.push(line); if (tapeLines.length > TAPE_MAX) tapeLines.splice(0, tapeLines.length - TAPE_MAX);
    const el = $('#paper'); if (!el) return;
    el.textContent = tapeLines.join('\n'); el.scrollTop = el.scrollHeight;
  }
  const tapeText = () => tapeLines.map(l => l.replace(/\s+$/, '')).join('\n');
  function tapePicture(scale) {
    if (!tapeLines.length) return null;
    const k = scale || 2, lh = 16 * k, c = document.createElement('canvas');
    c.width = 260 * k; c.height = (tapeLines.length * 16 + 16) * k;
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
    g.fillStyle = '#111'; g.font = (12 * k) + 'px ui-monospace, Consolas, monospace';
    tapeLines.forEach((l, i) => g.fillText(l, 8 * k, (i + 1) * lh));
    return c;
  }
  function printTape() {
    const t = tapeText(); if (!t) { toast('Nothing on the tape yet'); return; }
    const f = document.createElement('iframe'); f.setAttribute('aria-hidden', 'true'); f.title = 'Printout';
    f.style.cssText = 'position:fixed;right:0;bottom:0;width:0;height:0;border:0;visibility:hidden';
    document.body.appendChild(f);
    const d = f.contentDocument;
    d.open(); d.write('<!DOCTYPE html><html><head><title>' + document.title + ' tape</title><style>@page{margin:12mm}body{margin:0}pre{font:10pt ui-monospace,Consolas,monospace;width:62mm}</style></head><body><pre></pre></body></html>'); d.close();
    d.querySelector('pre').textContent = t;
    setTimeout(() => { try { f.contentWindow.focus(); f.contentWindow.print(); } finally { setTimeout(() => f.remove(), 60000); } }, 50);
  }
  function setTape(on, quiet) {
    settings.tape = on; saveSettings(); fit.classList.toggle('with-tape', on);
    $('#bTape').setAttribute('aria-pressed', String(on)); layout();
    if (quiet) return;
    try {
      if (window.chrome && chrome.windows && chrome.windows.getCurrent && !pipWin) chrome.windows.getCurrent(w => {
        if (w && w.type === 'popup' && w.state === 'normal') chrome.windows.update(w.id, { width: Math.max(320, w.width + (on ? 264 : -264)) });
      });
    } catch (e) {}
  }
  function bindTape() {
    $('#bTape').onclick = () => setTape(!settings.tape);
    $('#bPrPrint').onclick = printTape;
    $('#bPrCopy').onclick = () => { const t = tapeText(); if (!t) { toast('Nothing on the tape yet'); return; } copyText(t, true); };
    $('#bPrCopyPic').onclick = () => {
      const c = tapePicture(2); if (!c) { toast('Nothing on the tape yet'); return; }
      c.toBlob(async (b) => { try { await navigator.clipboard.write([new ClipboardItem({ 'image/png': b })]); toast('Tape copied as a picture'); } catch (e) { toast('The browser did not allow copying a picture; use Save as picture.'); } });
    };
    $('#bPrSave').onclick = () => { const t = tapeText(); if (!t) { toast('Nothing on the tape yet'); return; } download(document.title + ' tape.txt', t.replace(/\n/g, '\r\n') + '\r\n', 'text/plain;charset=utf-8'); };
    $('#bPrPng').onclick = () => { const c = tapePicture(2); if (!c) { toast('Nothing on the tape yet'); return; } c.toBlob(b => download(document.title + ' tape.png', b, 'image/png')); };
    $('#bPrClear').onclick = () => { tapeLines = []; $('#paper').textContent = ''; };
    fit.classList.toggle('with-tape', !!settings.tape); $('#bTape').setAttribute('aria-pressed', String(!!settings.tape));
  }
  const tap = (keys) => { click(); keys.forEach(noteKey); send({ cmd: 'tap', keys }); };

  // ---------------- pointer input ----------------
  let held = null;
  function bindPointer(root) {
    root.addEventListener('pointerdown', (e) => {
      // a tap on a gold label does f and that key, so it is never a wasted tap
      // a tap on a gold label does f and that key; on a blue label, g and that key (as if you had
      // pressed the shift first). If that shift is already lit, only the key is sent.
      const g = e.target.closest('.gold[data-fk]');
      if (g) { e.preventDefault(); const k = +g.dataset.fk; let seq = annOn(1) ? [k] : [42, k]; seq = prgmRoute(seq); seq.forEach(x => flash(x)); tap(seq); return; }
      const bl = e.target.closest('.key .blue');
      if (bl && bl.textContent.trim()) {
        e.preventDefault(); const k = +bl.closest('.key').dataset.k; const seq = annOn(2) ? [k] : [43, k]; seq.forEach(x => flash(x)); tap(seq); return;
      }
      const b = e.target.closest('.key'); if (!b) return;
      e.preventDefault(); click();
      { const r = prgmRoute([+b.dataset.k]); if (r.length > 1) { flash(+b.dataset.k); tap(r); return; } }
      if (held) release();
      held = b; b.classList.add('down');
      try { b.setPointerCapture(e.pointerId); } catch (x) {}
      noteKey(+b.dataset.k); send({ cmd: 'key', k: +b.dataset.k, down: true });
    });
    const release = () => { if (!held) return; held.classList.remove('down'); held = null; send({ cmd: 'key', down: false }); };
    root.addEventListener('pointerup', release);
    root.addEventListener('pointercancel', release);
    root.addEventListener('lostpointercapture', release);
    root.addEventListener('contextmenu', (e) => { if (e.target.closest('.key')) e.preventDefault(); });
  }

  // annunciators as last shown: 0 USER, 1 f, 2 g, 3 BEGIN, 4 G, 5 RAD, 6 D.MY, 7 C, 8 PRGM
  let lastAnn = [];
  const annOn = (i) => !!lastAnn[i];
  // On the HP-11C and HP-15C program mode is the blue P/R (g, then R/S) and the gold function over
  // R/S is PSE. Outside program mode, f then R/S (or a tap on the gold PSE label) enters program
  // mode as well, at the owner's request, so the f key works on every model. Inside program mode,
  // f then R/S still keys in PSE, so programs keep their pauses.
  function prgmRoute(seq) {
    if (fin || annOn(8)) return seq;
    const n = seq.length;
    if (n >= 2 && seq[n - 2] === 42 && seq[n - 1] === 31) { toast('Program mode. To leave it: g, then R/S (the blue P/R). In program mode, f then R/S keys in PSE.', 5000); return seq.slice(0, n - 2).concat([43, 31]); }
    if (n === 1 && seq[0] === 31 && annOn(1)) { toast('Program mode. To leave it: g, then R/S (the blue P/R). In program mode, f then R/S keys in PSE.', 5000); return [43, 31]; }
    return seq;
  }

  // ---------------- PC keyboard ----------------
  const DIG = { 0: 47, 1: 37, 2: 38, 3: 39, 4: 27, 5: 28, 6: 29, 7: 17, 8: 18, 9: 19 };
  const SST = M.sstKey;
  const fin = MODEL === '12c';
  // [PC keys, calculator keys, description]
  const MAP = [
    [['0–9', '.'], null, 'Digits and decimal point'],
    [['+', '-', '*', '/'], null, 'Arithmetic'],
    [['Enter'], [36], 'ENTER'],
    [['Backspace', 'Esc'], [35], fin ? 'CLx' : '← (correct / clear x)'],
    [['F', 'Tab'], [42], 'f (gold shift)'],
    [['G'], [43], 'g (blue shift)'],
    [['C', '_'], [16], 'CHS'],
    [['E'], [26], 'EEX'],
    [['S'], [44], 'STO'],
    [['R'], [45], 'RCL'],
    [['X'], [34], 'x≷y'],
    [['D'], [33], 'R↓'],
    [['Space'], [31], 'R/S'],
    [['↓'], [SST], 'SST'],
    [['↑'], [43, SST], 'BST'],
    [['^'], fin ? [21] : [14], 'yˣ'],
    [['%'], fin ? [25] : [43, 14], '%']
  ].concat(fin ? [
    [['N'], [11], 'n'], [['I'], [12], 'i'], [['V'], [13], 'PV'], [['M'], [14], 'PMT'], [['U'], [15], 'FV']
  ] : [
    [['Q'], [11], '√x'], [['I'], [15], '1/x'], [['L'], [43, 12], 'LN']
  ]).concat([[['O'], [41], 'ON (switch on or off)']]);
  const LETTER = {};
  MAP.forEach(([pc, keys]) => { if (keys) pc.forEach(p => { LETTER[p.length === 1 ? p.toUpperCase() : p] = keys; }); });
  function mapKey(e) {
    const k = e.key;
    if (/^[0-9]$/.test(k)) return [DIG[k]];
    switch (k) {
      case '.': case ',': case 'Decimal': return [48];
      case 'Enter': return [36];
      case '+': return [40]; case '-': return [30]; case '*': return [20]; case '/': return [10];
      case 'Backspace': case 'Delete': case 'Escape': return [35];
      case 'Tab': return [42];
      case ' ': return [31];
      case 'ArrowDown': return [SST];
      case 'ArrowUp': return [43, SST];
      case '_': case '~': return [16];
    }
    const u = k.length === 1 ? k.toUpperCase() : '';
    return LETTER[u] || null;
  }
  function flash(k) { const el = keyEls.get(k); if (!el) return; el.classList.add('down'); setTimeout(() => el.classList.remove('down'), 110); }
  function onKeyDown(e) {
    if (e.target && e.target.closest && e.target.closest('input,textarea,[contenteditable]')) return;
    if (sheetOpen()) { if (e.key === 'Escape') closeSheets(); return; }
    if ((e.ctrlKey || e.metaKey) && !e.altKey) {
      if (e.key.toLowerCase() === 'c') { e.preventDefault(); copyText(regs ? regs.X : ''); }
      return;
    }
    if (e.altKey || !ready) return;
    const keys = mapKey(e);
    if (!keys) return;
    e.preventDefault();
    if (e.repeat && keys.length === 1 && keys[0] !== 35 && keys[0] !== SST) return;
    const routed = prgmRoute(keys);
    routed.forEach(flash);
    tap(routed);
  }
  function buildHelp() {
    const t = $('#helpTable');
    t.innerHTML = MAP.map(([pc, , d]) => '<tr><td>' + pc.map(p => '<kbd>' + p + '</kbd>').join(' ') + '</td><td>' + d + '</td></tr>').join('') +
      '<tr><td><kbd>Ctrl</kbd>+<kbd>C</kbd> / <kbd>Ctrl</kbd>+<kbd>V</kbd></td><td>Copy X / paste a number</td></tr>';
  }

  // ---------------- clipboard ----------------
  // the decimal mark of this computer (Excel uses the same one): 1234.5 copies as 1234,5 on a German computer
  const LOCAL_DECIMAL = (() => { try { return (new Intl.NumberFormat().formatToParts(1.5).find(p => p.type === 'decimal') || {}).value || '.'; } catch (e) { return '.'; } })();
  const localNumber = (t) => settings.localFormat && LOCAL_DECIMAL !== '.' && /^-?\d+(\.\d+)?(E-?\d+)?$/.test(t) ? t.replace('.', LOCAL_DECIMAL) : t;
  function parseNumber(t) {
    t = t.trim().replace(/[\s'\u2019$\u20ac\u00a3\u00a5\u20b9]/g, '').replace(/[\u2212\u2012\u2013\u2014\ufe63\uff0d]/g, '-');   // spaces of every kind, currency, the typographic minus signs
    if (/^-?\(.*\)$/.test(t)) t = '-' + t.replace(/^-/, '').slice(1, -1);                      // accounting negatives: (12.50)
    if (/^\+/.test(t)) t = t.slice(1);
    if (/-$/.test(t) && !/^-/.test(t)) t = '-' + t.slice(0, -1);                                 // trailing minus: 12.50-
    if (t.includes('.') && t.includes(',')) t = t.lastIndexOf(',') > t.lastIndexOf('.') ? t.replace(/\./g, '').replace(',', '.') : t.replace(/,/g, '');
    else if (t.includes(',')) {
      // a comma alone: this computer's decimal mark if it is one (1,5 on a German computer), else thousands (1,234)
      if (settings.localFormat && LOCAL_DECIMAL === ',') t = t.replace(',', '.');
      else t = /,\d{3}(,\d{3})*$/.test(t) && !/^-?0,/.test(t) ? t.replace(/,/g, '') : t.replace(',', '.');
    } else if (settings.localFormat && LOCAL_DECIMAL === ',' && /^-?\d{1,3}(\.\d{3})+$/.test(t)) t = t.replace(/\./g, '');   // 1.234.567 in Germany
    if (!/^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$/.test(t)) return null;
    const v = Number(t); return isFinite(v) ? v : null;
  }
  function numberKeys(v) {
    const keys = [], neg = v < 0; v = Math.abs(v);
    let [m, e] = v.toExponential(9).split('e'); const exp = parseInt(e, 10);
    m = m.replace(/\.?0+$/, ''); const digits = m.replace('.', '');
    const push = (s) => { for (const ch of s) keys.push(ch === '.' ? 48 : DIG[ch]); };
    if (v === 0) push('0');
    else if (exp >= 0 && exp <= 9 && digits.length <= 10) { const ip = digits.slice(0, exp + 1).padEnd(exp + 1, '0'), fp = digits.slice(exp + 1); push(ip + (fp ? '.' + fp : '')); }
    else if (exp < 0 && exp >= -3 && digits.length - exp - 1 <= 10) push('.' + '0'.repeat(-exp - 1) + digits);
    else { push(m); keys.push(26); push(String(Math.abs(exp))); if (exp < 0) keys.push(16); }
    if (neg) { const ei = keys.indexOf(26); if (ei >= 0) keys.splice(ei, 0, 16); else keys.push(16); }
    return keys;
  }
  // the data registers a block of cells goes into: R0 to R9, then R.0 to R.9 (STO . n)
  const regKeys = (i) => i < 10 ? [DIG[i]] : [48, DIG[i - 10]];
  function pasteText(text) {
    // a block of Excel cells: each number into the data registers R0, R1... (STO n, keyed in)
    const cells = (text || '').split(/[\t\r\n]+/).map(x => x.trim()).filter(Boolean);
    if (cells.length > 1) {
      const vals = cells.map(parseNumber);
      if (vals.some(v => v === null)) { toast('The cells must all hold numbers'); return; }
      if (vals.length > 20) { toast('At most 20 cells (R0 to R.9) at a time'); return; }
      const keys = entryOpen ? [36] : [];
      vals.forEach((v, i) => keys.push(...numberKeys(v), 44, ...regKeys(i)));
      tap(keys); toast('Stored ' + vals.length + ' numbers in R0 to ' + (vals.length - 1 < 10 ? 'R' + (vals.length - 1) : 'R.' + (vals.length - 11)), 5000);
      return;
    }
    const v = parseNumber(text || '');
    if (v === null) { toast('The clipboard does not hold a number'); return; }
    // a paste is a new number: one still being keyed in is finished with ENTER first and goes up to Y
    tap((entryOpen ? [36] : []).concat(numberKeys(v))); toast('Pasted ' + text.trim().slice(0, 24));
  }
  async function copyText(t, asIs) {
    if (!t) return;
    if (!asIs) t = localNumber(t);
    try { await navigator.clipboard.writeText(t); toast('Copied ' + t); }
    catch (e) {
      const ta = document.createElement('textarea'); ta.value = t; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select(); let ok = false; try { ok = document.execCommand('copy'); } catch (x) {}
      ta.remove(); toast(ok ? 'Copied ' + t : 'Copy is blocked here: ' + t);
    }
  }

  // ---------------- stack panel ----------------
  const REGS = [['T', 'T'], ['Z', 'Z'], ['Y', 'Y'], ['X', 'X'], ['L', 'LSTx']].concat(fin ? [['n', 'n'], ['i', 'i'], ['PV', 'PV'], ['PMT', 'PMT'], ['FV', 'FV']] : []);
  const CPSVG = '<svg viewBox="0 0 24 24"><rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/></svg>';
  function buildStack() {
    $('#regs').innerHTML = REGS.map(([k, label]) => '<div class="reg' + (k === 'X' ? ' x' : '') + (k === 'n' ? ' sep' : '') + '"><b>' + label + '</b><span id="r' + k + '">0</span><button class="cp" data-r="' + k + '" title="Copy ' + label + '" aria-label="Copy ' + label + '">' + CPSVG + '</button></div>').join('');
    $('#regs').addEventListener('click', (e) => { const b = e.target.closest('.cp'); if (b && regs) copyText(regs[b.dataset.r]); });
  }
  function renderStack() {
    if (!regs) return;
    for (const [k] of REGS) { const el = $('#r' + k); if (el && el.textContent !== regs[k]) { el.textContent = regs[k]; el.title = regs[k]; } }
  }
  function setStack(on) {
    settings.stack = on; saveSettings();
    fit.classList.toggle('with-stack', on);
    $('#bStack').setAttribute('aria-pressed', on);
    layout(); if (on) send({ cmd: 'refresh' });
    try {
      if (window.chrome && chrome.windows && chrome.windows.getCurrent && !pipWin) chrome.windows.getCurrent(w => {
        if (w && w.type === 'popup' && w.state === 'normal') chrome.windows.update(w.id, { width: Math.max(320, w.width + (on ? 234 : -234)) });
      });
    } catch (e) {}
  }

  // ---------------- layout ----------------
  const fit = $('#fit');
  function layout() {
    const st = $('#stage'), W = st.clientWidth, H = st.clientHeight - ($('#turn').offsetHeight ? 30 : 0);
    if (!W || !H) return;
    const withStack = fit.classList.contains('with-stack') || fit.classList.contains('with-tape');
    const portrait = withStack && W < 600 && H > W;
    fit.style.flexDirection = portrait ? 'column' : 'row';
    $('#stack').style.width = portrait ? '648px' : ''; $('#tape').style.width = portrait ? '648px' : '';
    fit.style.transform = 'none';
    const fw = fit.offsetWidth, fh = fit.offsetHeight;
    const s = Math.min((W - 12) / fw, (H - 12) / fh, 2.2);
    fit.style.transform = 'translate(' + (-fw * s / 2) + 'px,' + (-fh * s / 2) + 'px) scale(' + s + ')';
  }

  // ---------------- sheets ----------------
  const sheetOpen = () => !!appRoot.querySelector('.sheet.open');
  function closeSheets() { appRoot.querySelectorAll('.sheet.open').forEach(s => s.classList.remove('open')); }
  function openSheet(id) { closeSheets(); $(id).classList.add('open'); }
  let toastTimer = null;
  function toast(t, ms) { const el = $('#toast'); el.textContent = t; el.classList.add('show'); clearTimeout(toastTimer); toastTimer = setTimeout(() => el.classList.remove('show'), ms || 2600); }

  function download(name, text, type) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([text], { type: type || 'text/plain' }));
    a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }
  const today = () => new Date().toISOString().slice(0, 10);

  function bindMenu() {
    $('#bMenu').onclick = () => openSheet('#menu');
    $('#bHelp').onclick = () => openSheet('#help');
    $('#bProgs').onclick = () => openSheet('#progs');
    $('#bStack').onclick = () => setStack(!settings.stack);
    bindTape();
    appRoot.querySelectorAll('[data-close]').forEach(b => b.onclick = closeSheets);
    appRoot.querySelectorAll('.sheet').forEach(s => s.addEventListener('pointerdown', (e) => { if (e.target === s) closeSheets(); }));
    const seg = (id, key, apply) => {
      const el = $(id);
      const paint = () => el.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(String(settings[key]) === b.dataset.v)));
      el.onclick = (e) => { const b = e.target.closest('button'); if (!b) return; settings[key] = key === 'speed' ? +b.dataset.v : b.dataset.v; saveSettings(); paint(); apply(); };
      paint();
    };
    seg('#speed', 'speed', () => send({ cmd: 'settings', settings: { speed: settings.speed } }));
    seg('#theme', 'theme', () => { if (settings.theme) document.documentElement.dataset.theme = settings.theme; else delete document.documentElement.dataset.theme; });
    const sw = $('#swSound'); sw.setAttribute('aria-checked', String(settings.sound));
    sw.onclick = () => { settings.sound = !settings.sound; saveSettings(); sw.setAttribute('aria-checked', String(settings.sound)); };
    const swl = $('#swLocal'); swl.setAttribute('aria-checked', String(settings.localFormat));
    swl.onclick = () => { settings.localFormat = !settings.localFormat; saveSettings(); swl.setAttribute('aria-checked', String(settings.localFormat)); };
    $('#bReset').onclick = () => { $('#confirmReset').hidden = false; };
    $('#bResetNo').onclick = () => { $('#confirmReset').hidden = true; };
    $('#bResetYes').onclick = () => { $('#confirmReset').hidden = true; send({ cmd: 'reset' }); closeSheets(); toast('Memory cleared'); };
    $('#bSelfTest').onclick = async () => {
      closeSheets(); toast('Self-test running…', 4000);
      const r = await request({ cmd: 'selfTest' });
      const msg = r.passed ? 'Self-test passed: every segment and annunciator lit. Press any key to return to your calculator.'
        : 'Self-test result: ' + r.text.trim() + '. Press any key: your memory is restored.';
      $('#selfTestResult').textContent = msg; toast(msg, 9000);
    };
    $('#bKeyTest').onclick = async () => {
      closeSheets(); ktAt = 0; ktMark();
      toast('Keyboard test: press every key in order, left to right, top to bottom (the lit key is next). ENTER twice: in row 3 and row 4.', 9000);
      const r = await request({ cmd: 'keyTest' });
      ktAt = -1; ktMark();
      const msg = r.passed ? 'Keyboard test passed: every key worked, in order (the calculator shows ' + r.text + '). Press any key to return to your calculator.'
        : 'Keyboard test: ' + r.text + ' (a key was pressed out of order, or did not register). Press any key: your memory is restored.';
      $('#selfTestResult').textContent = msg; toast(msg, 9000);
    };
    $('#bPasteX').onclick = async () => { try { pasteText(await navigator.clipboard.readText()); } catch (e) { toast('Press Ctrl+V to paste'); } };
  }

  // ---------------- magnetic cards and programs ----------------
  let listing = [];
  const cardSettingKey = 'replaceOnRead';
  if (settings[cardSettingKey] === undefined) settings[cardSettingKey] = true;
  const trimFill = (lines) => { const l = lines.slice(); if (fin) while (l.length && /43[ ,]+33[ ,]+0+$/.test(l[l.length - 1])) l.pop(); return l; };
  function animate(cls) { const r = $('#reader'); r.classList.remove('pass', 'out'); void r.offsetWidth; r.classList.add(cls); }
  function showCard(kind, label) { $('#cardKind').textContent = kind.toUpperCase(); $('#cardLabel').textContent = label || 'Untitled'; }
  const safeName = (s) => (s || '').replace(/[^A-Za-z0-9 ._-]+/g, ' ').replace(/\s+/g, ' ').trim();
  async function writeCard(kind) {
    const err = $('#progErr'); err.textContent = '';
    const label = $('#cardName').value.trim() || (kind === 'program' ? 'Program' : 'Data') + ' ' + today();
    showCard(kind, label); animate('out');
    const card = { format: 'CryptSecure magnetic card', version: 1, model: MODEL, calculator: M.name, kind, label, written: new Date().toISOString() };
    if (kind === 'program') {
      const m = await request({ cmd: 'listing' });
      card.program = trimFill(m.lines || []);
      if (!card.program.length) { err.textContent = 'There is no program in the calculator to write.'; return; }
    } else {
      const m = await request({ cmd: 'writeData' });
      card.registers = m.registers;
    }
    download(safeName(M.name + ' ' + label) + '.card', JSON.stringify(card, null, 1), 'application/json');
    toast((kind === 'program' ? 'Program card written: ' + card.program.length + ' lines' : 'Data card written: ' + Object.keys(card.registers).length + ' registers'));
  }
  async function readCardText(text, name) {
    const err = $('#progErr'); err.textContent = '';
    let card = null;
    try { card = JSON.parse(text); } catch (e) { card = null; }
    if (!card || card.format !== 'CryptSecure magnetic card') {
      if (/^\s*\d{1,3}\s*[-–]/m.test(text)) card = { kind: 'program', model: MODEL, label: name || 'Listing', program: text.split(/\r?\n/).filter(l => l.trim() && !/^\s*#/.test(l)) };
      else { err.textContent = 'This file is not a magnetic card.'; toast('This file is not a magnetic card'); return; }
    }
    if (card.model && card.model !== MODEL) { err.textContent = 'This card was written on an ' + (card.calculator || card.model.toUpperCase()) + '. The ' + M.name + ' cannot read it.'; toast(err.textContent, 5000); return; }
    showCard(card.kind, card.label); animate('pass');
    if (card.kind === 'data') {
      const m = await request({ cmd: 'readData', registers: card.registers });
      if (m.type === 'dataLoaded') toast('Data card read: ' + m.loaded.length + ' registers' + (m.skipped.length ? ' (' + m.skipped.length + ' in use by the program were skipped)' : ''), 5000);
    } else {
      const m = await request({ cmd: 'keyIn', text: card.program.join('\n'), replace: !!settings[cardSettingKey] });
      if (m.type === 'keyedIn') toast('Program card read: ' + m.lines + ' lines');
    }
  }
  function bindPrograms() {
    const ta = $('#progText'), err = $('#progErr');
    if (!info().hasI) $('#regI').hidden = true;
    const sw = $('#swReplace'); sw.setAttribute('aria-checked', String(!!settings[cardSettingKey]));
    sw.onclick = () => { settings[cardSettingKey] = !settings[cardSettingKey]; saveSettings(); sw.setAttribute('aria-checked', String(settings[cardSettingKey])); };
    $('#cardName').oninput = () => { $('#cardLabel').textContent = $('#cardName').value.trim() || 'Untitled'; };
    $('#bWriteProg').onclick = () => writeCard('program');
    $('#bWriteData').onclick = () => writeCard('data');
    $('#bReadCard').onclick = () => $('#pfile').click();
    $('#pfile').onchange = async (e) => { const f = e.target.files[0]; e.target.value = ''; if (f) readCardText(await f.text(), f.name.replace(/\.[^.]+$/, '')); };
    const setList = (lines) => {
      listing = trimFill(lines); ta.value = listing.join('\n');
      $('#bSaveProg').disabled = $('#bCopyProg').disabled = !listing.length;
    };
    $('#bReadProg').onclick = async () => {
      err.textContent = ''; $('#bReadProg').disabled = true;
      const m = await request({ cmd: 'listing' });
      $('#bReadProg').disabled = false; setList(m.lines || []);
      toast(listing.length ? listing.length + ' program lines' : 'Program memory is empty');
    };
    const text = () => '# ' + M.name + ' program listing, ' + today() + '\n# Key codes as shown in program mode (row and column of each key; digits stand for themselves)\n' + ta.value.trim() + '\n';
    $('#bSaveProg').onclick = () => download(M.name + ' program ' + today() + '.txt', text());
    $('#bCopyProg').onclick = () => copyText(ta.value.trim(), true);
    $('#bKeyIn').onclick = async () => {
      err.textContent = '';
      const t = ta.value.trim(); if (!t) { err.textContent = 'Paste or type a listing first.'; return; }
      const m = await request({ cmd: 'keyIn', text: t, replace: $('#cbReplace').checked });
      if (m.type === 'keyedIn') toast('Keyed in ' + m.lines + ' lines');
    };
    $('#bSaveMem').onclick = async () => {
      const m = await request({ cmd: 'save' });
      download(M.name + ' memory ' + today() + '.json', JSON.stringify({ app: 'CryptSecure ' + M.name, model: MODEL, saved: new Date().toISOString(), state: m.state }), 'application/json');
    };
    $('#bLoadMem').onclick = () => $('#mfile').click();
    $('#mfile').onchange = async (e) => {
      const f = e.target.files[0]; e.target.value = ''; if (!f) return;
      try {
        const j = JSON.parse(await f.text());
        const m = await request({ cmd: 'loadMemory', state: j.state || j });
        if (m.type === 'memoryLoaded') { toast('Memory restored'); err.textContent = ''; }
      } catch (x) { err.textContent = 'That file is not an ' + M.name + ' backup.'; }
    };
  }
  const info = () => ({ hasI: MODEL !== '12c' });
  // drop a card (or a listing) anywhere on the calculator to read it
  function bindDrop(doc) {
    let depth = 0;
    const has = (e) => e.dataTransfer && Array.from(e.dataTransfer.types || []).includes('Files');
    doc.addEventListener('dragenter', (e) => { if (has(e)) { e.preventDefault(); depth++; $('#drop').classList.add('open'); } });
    doc.addEventListener('dragover', (e) => { if (has(e)) e.preventDefault(); });
    doc.addEventListener('dragleave', () => { depth = Math.max(0, depth - 1); if (!depth) $('#drop').classList.remove('open'); });
    doc.addEventListener('drop', async (e) => {
      if (!has(e)) return; e.preventDefault(); depth = 0; $('#drop').classList.remove('open');
      const f = e.dataTransfer.files[0]; if (!f) return;
      const t = await f.text();
      if (/"state"\s*:/.test(t) && !/magnetic card/.test(t)) { try { const j = JSON.parse(t); const m = await request({ cmd: 'loadMemory', state: j.state || j }); if (m.type === 'memoryLoaded') toast('Memory restored'); } catch (x) { toast('That file is not an ' + M.name + ' backup'); } return; }
      openSheet('#progs'); readCardText(t, f.name.replace(/\.[^.]+$/, ''));
    });
  }

  // ---------------- always on top (Document Picture-in-Picture) ----------------
  let pipWin = null;
  // On the Try page the calculator is in a frame, which cannot ask for a floating window itself; the page around
  // it (same site) can, so the frame asks through it, as the HP-42S does
  function pipHost() {
    try { if (window.top !== window && window.top.documentPictureInPicture && window.top.location.href) return window.top; } catch (e) {}
    return 'documentPictureInPicture' in window ? window : null;
  }
  async function togglePip() {
    if (pipWin) { pipWin.close(); return; }
    const host = pipHost();
    if (!host) { toast('This browser cannot float a window on top'); return; }
    try {
      const r = appRoot.getBoundingClientRect();
      pipWin = await host.documentPictureInPicture.requestWindow({ width: Math.round(Math.max(420, r.width)), height: Math.round(Math.max(300, r.height)) });
    } catch (e) { toast('Could not open a floating window here'); pipWin = null; return; }
    for (const s of document.querySelectorAll('style,link[rel=stylesheet]')) pipWin.document.head.appendChild(s.cloneNode(true));
    if (document.documentElement.dataset.theme) pipWin.document.documentElement.dataset.theme = document.documentElement.dataset.theme;
    pipWin.document.title = document.title;
    pipWin.document.body.appendChild(appRoot);
    $('#pinned').hidden = false; $('#bPin').setAttribute('aria-pressed', 'true');
    bindDoc(pipWin);
    new pipWin.ResizeObserver(layout).observe(appRoot);
    pipWin.addEventListener('pagehide', () => {
      document.body.prepend(appRoot); $('#pinned').hidden = true; $('#bPin').setAttribute('aria-pressed', 'false');
      pipWin = null; setTimeout(() => { layout(); placeBrackets(); }, 0);
    });
    setTimeout(layout, 30);
  }

  // ---------------- one live copy across windows ----------------
  let away = false;
  const bc = ('BroadcastChannel' in window) ? new BroadcastChannel('hpv-' + MODEL) : null;
  const myId = Math.random().toString(36).slice(2);
  async function claim() { if (!bc) return; bc.postMessage({ t: 'takeover', id: myId }); await new Promise(r => setTimeout(r, 350)); }
  if (bc) bc.onmessage = async (e) => {
    const m = e.data;
    if (m.t === 'takeover' && m.id !== myId && worker) {
      const s = await Promise.race([request({ cmd: 'save' }), new Promise(r => setTimeout(r, 500))]);
      if (s && s.state) storeState(s.state); else if (latestState) storeState(latestState);
      away = true; worker.terminate(); worker = null; ready = false; $('#away').classList.add('open');
    }
  };

  function bindDoc(win) {
    win.document.addEventListener('keydown', onKeyDown);
    win.document.addEventListener('paste', (e) => {
      if (!ready || (e.target && e.target.closest && e.target.closest('input,textarea'))) return;
      const t = (e.clipboardData || window.clipboardData).getData('text'); if (!t) return;
      e.preventDefault(); pasteText(t);
    });
    win.addEventListener('resize', layout);
    bindDrop(win.document);
  }

  async function main() {
    buildLcd(); buildKeys(); buildStack(); buildHelp();
    bindPointer($('#calc')); bindMenu(); bindPrograms(); bindDoc(window);
    $('#bPin').onclick = togglePip;
    if (pipHost()) $('#bPin').hidden = false;
    $('#bUseHere').onclick = async () => { away = false; $('#away').classList.remove('open'); await claim(); startEngine(); };
    new ResizeObserver(layout).observe($('#stage'));
    fit.classList.toggle('with-stack', !!settings.stack);
    $('#bStack').setAttribute('aria-pressed', String(!!settings.stack));
    layout();
    const flush = () => { if (latestState && !away) storeState(latestState); };
    window.addEventListener('pagehide', flush);
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') { request({ cmd: 'save' }).then(m => { if (m.state) { latestState = m.state; flush(); } }); } });
    await claim();
    startEngine();
    window.__VOYAGER = { send, request, get lcd() { return lcdText; }, get raw() { return lcdRaw.map(x => x.toString(16)).join(' '); }, get regs() { return regs; }, get ready() { return ready; } };
  }
  main();
}
