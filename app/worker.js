/* Runs the Voyager calculator in a Web Worker so it keeps real speed while
   other windows have focus. */
(function () {
  'use strict';
  const HP41 = self.HP41, Voyager = self.Voyager, MAPS = self.VOYAGER_MAPS, MODELS = self.VOYAGER_MODELS;
  let calc = null, model = null, info = null, keyOf = {};
  let speed = 1, last = 0, budget = 0, timer = null;
  let lastLcd = '', lastRegs = '', lastRegsTime = 0, saveDirty = false, lastSave = 0;
  const queue = []; let qPressed = false, qPressCycle = 0, qReleaseCycle = 0, mouseDown = false;
  let job = null;            // automated key sequence with a callback (listings, imports)
  let heldDirect = false, selfTestEnded = false;    // the current mouse/touch key went straight to the calculator

  function post(m) { self.postMessage(m); }

  function unb64(s) { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }

  function boot(m) {
    model = m.model; info = MODELS[model];
    const map = MAPS[model];
    calc = new Voyager({ model, chips: info.chips, lcd: map.lcd });
    keyOf = {}; for (const k in map.hw) keyOf[k] = map.hw[k];
    const bytes = m.rom instanceof ArrayBuffer ? new Uint8Array(m.rom) : unb64(m.rom);
    calc.loadRom(new Uint16Array(bytes.buffer, bytes.byteOffset, bytes.length >> 1));
    let restored = false;
    if (m.state) { try { restored = calc.loadState(m.state); } catch (e) { restored = false; } }
    if (!restored) {
      calc.coldReset();
      // First start: switch on and clear the "Pr Error" memory-reset message,
      // so the calculator opens ready to use (0.0000).
      for (const k of [41, info.clearKey]) queue.push(keyOf[k] | 0x100);
    }
    lastLcd = ''; lastRegs = '';
    post({ type: 'ready', restored, model });
    last = performance.now(); budget = 0;
    if (!timer) loop();
  }

  const fmt = (r) => HP41.formatNum(HP41.decodeReg(r));
  function regs() {
    const out = { X: fmt(calc.n), Y: fmt(calc.reg(0)), Z: fmt(calc.reg(1)), T: fmt(calc.reg(2)), L: fmt(calc.reg(info.lstx)) };
    if (model === '12c') { out.n = fmt(calc.reg(0xef)); out.i = fmt(calc.reg(0xee)); out.PV = fmt(calc.reg(0xed)); out.PMT = fmt(calc.reg(0xec)); out.FV = fmt(calc.reg(0xeb)); }
    return out;
  }

  function publish(force) {
    const s = calc.lcdSnapshot();
    const key = (s.on ? 1 : 0) + s.digits.join(',') + '|' + s.ann.join('');
    if (force || key !== lastLcd) { lastLcd = key; post({ type: 'lcd', lcd: s, text: Voyager.segText(s) }); }
    const now = performance.now();
    if (force || ((calc.ramDirty || !calc.awake) && now - lastRegsTime > 80)) {
      calc.ramDirty = false; lastRegsTime = now;
      const r = regs(), k = JSON.stringify(r);
      if (force || k !== lastRegs) { lastRegs = k; saveDirty = true; post({ type: 'regs', regs: r }); }
    }
    if (saveDirty && now - lastSave > 1000 && !job) { saveDirty = false; lastSave = now; post({ type: 'state', state: calc.saveState() }); }
  }

  function idle() { return calc.kbState === 0 && !calc.awake; }

  let lostRetry = 0;
  function serviceQueue() {
    if (calc.lostKey) {
      // a key the ROM never read (pressed while it was still finishing the previous key's function): deliver it
      // once more, when the ROM has gone back to waiting for a key (as in the HP-41CX 1.2.0)
      const k = calc.lostKey; calc.lostKey = 0;
      if (calc.cycle - lostRetry > 200) { lostRetry = calc.cycle; queue.unshift(k); qPressed = false; mouseDown = false; heldDirect = false; }
    }
    if (qPressed) {
      if (calc.cycle - qPressCycle >= 60) { calc.release(); if (!calc.releasePending) { qPressed = false; qReleaseCycle = calc.cycle; } }
      return;
    }
    if (!queue.length || mouseDown) return;
    const strict = queue[0] & 0x100;
    const ok = calc.kbState === 0 && (!calc.awake || (!strict && calc.cycle - qReleaseCycle > 4000) || calc.cycle - qReleaseCycle > 2000000);
    if (!ok) return;
    const item = queue.shift();
    if (typeof item === 'function') { item(); return; }
    if (calc.press(item & 0xff)) { qPressed = true; qPressCycle = calc.cycle; }
  }

  function loop() {
    timer = null;
    if (!calc) return;
    const now = performance.now(), dt = now - last; last = now;
    const deadline = now + 12;
    if (calc.lostKey && !mouseDown) serviceQueue();      // picks up a key the ROM did not read
    // While a key is held down by the mouse or a finger, run at the calculator's real speed so
    // the hold lasts as long in calculator time as it does in real time (at Max speed a click
    // would otherwise look like holding the key for seconds, and SST/BST would repeat).
    if (!mouseDown && (queue.length || qPressed || speed === 0 || job)) {
      do {
        serviceQueue();
        calc.run(qPressed ? 40 : 400);
        if (!calc.awake && !queue.length && !qPressed) break;
      } while (performance.now() < deadline);
      budget = 0;
    } else if (calc.awake || mouseDown) {
      budget += Math.min(dt, 250) * (Voyager.CYCLES_PER_SEC / 1000) * (mouseDown ? 1 : (speed || 1));
      let n = Math.floor(budget);
      while (n > 0 && calc.awake) {
        const ran = calc.run(Math.min(n, 2000)); n -= ran; budget -= ran;
        if (performance.now() > deadline) { budget = Math.min(budget, 2000); break; }
      }
      if (!calc.awake) budget = 0;
    }
    if (job && !queue.length && !qPressed && !calc.awake) { const j = job; job = null; j(); }
    publish(false);
    timer = setTimeout(loop, (calc.awake || queue.length || calc.blink) ? 4 : 16);
  }
  function kick() { if (!calc) return; if (timer) clearTimeout(timer); loop(); }

  // ----- program listings -----
  // The program is read the way a person would: in program mode, step through
  // it with SST and write down what the display shows for each line.
  const text = () => Voyager.segText(calc.lcdSnapshot()).trim();
  function runKeys(codes, done) {
    for (const c of codes) queue.push(keyOf[c] | 0x100);
    job = done; kick();
  }
  function enterPrgm(cb) {
    const s = calc.lcdSnapshot();
    const inPrgm = s.on && s.ann[8];
    const pre = []; if (!s.on) pre.push(41);
    if (!inPrgm) pre.push(...info.prgmKey);
    runKeys(pre, cb);
  }
  const DIGIT_KEYS = { 0: 47, 1: 37, 2: 38, 3: 39, 4: 27, 5: 28, 6: 29, 7: 17, 8: 18, 9: 19 };
  function digitKey(d) { return DIGIT_KEYS[d]; }
  function gotoLine(n) {
    const ds = String(n).padStart(info.lineDigits, '0').split('').map(d => digitKey(+d));
    return info.gto.concat(ds);
  }
  // walk the whole program in PRGM mode; cb(lines) is called with the calculator at line 000
  function walk(cb) {
    const lines = [];
    enterPrgm(() => {
      runKeys(gotoLine(0), () => {
        const first = text();
        let guard = info.prgmLines + 2;
        const step = () => {
          runKeys([info.sstKey], () => {
            const t = text();
            if (/^0+-/.test(t) || t === first || !guard--) { cb(lines); return; }
            lines.push(t); step();
          });
        };
        step();
      });
    });
  }
  function readListing(reply) {
    const saved = calc.saveState();
    walk((lines) => {
      calc.loadState(saved); calc.release(true); queue.length = 0; qPressed = false; calc.ramDirty = true;
      publish(true); post({ type: 'listing', lines, reply });
    });
  }
  // Key a listing in: each line is the key codes the calculator displays ("42,21,11" or "42 21 11").
  function keyIn(listing, replace, reply) {
    const codes = [];
    let count = 0;
    for (let raw of listing.split(/\r?\n/)) {
      raw = raw.replace(/#.*$|;.*$/, '').trim();
      if (!raw) continue;
      let body = raw.replace(/^\d{1,3}\s*[-–:]\s*/, '');
      if (/^\d{1,3}$/.test(raw) && raw.length === 3) continue;     // bare line number 000
      const toks = body.split(/[\s,]+/).filter(Boolean);
      if (!toks.length) continue;
      const lineCodes = [];
      for (let t of toks) {
        const prev2 = lineCodes.slice(-2).join(',');
        if (/^\d{2}$/.test(t) && (t[0] === '0' || (model === '12c' && prev2 === '43,33'))) { lineCodes.push(digitKey(+t[0]), digitKey(+t[1])); continue; }
        if (/^\.\d$/.test(t)) { lineCodes.push(48, digitKey(+t[1])); continue; }
        if (/^\d$/.test(t)) { lineCodes.push(digitKey(+t)); continue; }
        if (/^[1-4]\d$/.test(t) && keyOf[+t] !== undefined) { lineCodes.push(+t); continue; }
        throw new Error('Line "' + raw + '": "' + t + '" is not a key code. Use the codes the calculator shows, such as 42,21,11.');
      }
      codes.push(...lineCodes);
      count++;
    }
    if (count > info.prgmLines) throw new Error('That listing has ' + count + ' lines; the ' + info.name + ' holds at most ' + info.prgmLines + '.');
    const finish = () => {
      calc.ramDirty = true; publish(true); post({ type: 'state', state: calc.saveState() });
      post({ type: 'keyedIn', lines: count, reply });
    };
    if (replace) enterPrgm(() => runKeys(info.clearPrgm.concat(codes, info.prgmKey), finish));
    else walk((lines) => runKeys(gotoLine(model === '12c' ? lines.filter(l => !/43[ ,]+33[ ,]+0+$/.test(l.replace(/^\d+-\s*/, ''))).length : lines.length).concat(codes, info.prgmKey), finish));
  }

  // ----- HP's built-in self-test: hold ON and press × (from power off) -----
  // Memory is saved first and put back when the test ends, so the test can never cost a
  // program (a failing test on the HP-15C overwrites memory, as on the real calculator).
  let selfTestSaved = null;
  function selfTest(reply) {
    selfTestSaved = calc.saveState();
    const begin = () => {
      calc.press(keyOf[41]); calc.run(3000);
      calc.press(keyOf[20]); calc.run(3000); calc.release(true);
      let last = '', same = 0, n = 0;
      const poll = () => {
        calc.run(40000); const t = Voyager.segText(calc.lcdSnapshot()).trim();
        same = (t === last) ? same + 1 : 0; last = t; n++;
        if ((same >= 6 && t && !/running/.test(t)) || n > 400) {
          const s = calc.lcdSnapshot();
          publish(true);
          post({ type: 'selfTest', text: t, ann: Voyager.annText(s), passed: /^-8,8,8,8,8,8,8,8,8,8,$/.test(t.replace(/\s/g, '')), reply });
          return;
        }
        setTimeout(poll, 0);
      };
      poll();
    };
    if (calc.lcdSnapshot().on) runKeys([41], begin); else begin();
  }
  // ----- HP's keyboard test: hold ON and press ÷, then every key left to right, top to bottom, with ENTER
  // pressed once in its third row and again in its fourth. The ROM shows the model number (11, 12 or 15) when
  // every key arrived in order, and Error 9 when one did not. Memory is saved first and put back afterwards.
  let kbTest = null;
  function keyTest(reply) {
    selfTestSaved = calc.saveState(); kbTest = reply;
    const begin = () => {
      calc.press(keyOf[41]); calc.run(3000); calc.press(keyOf[10]); calc.run(3000); calc.release(true);
      publish(true); kick(); setTimeout(watchKeyTest, 200);
    };
    if (calc.lcdSnapshot().on) runKeys([41], begin); else begin();
  }
  function watchKeyTest() {
    if (kbTest === null || !calc) return;
    const t = Voyager.segText(calc.lcdSnapshot()).trim();
    const want = model.slice(0, 2);
    if (!calc.awake && !queue.length && !calc.keyDown && (t === want || /Error\s*9/.test(t))) {
      const reply = kbTest; kbTest = null;
      post({ type: 'keyTest', passed: t === want, text: t, reply }); return;
    }
    setTimeout(watchKeyTest, 100);
  }
  function endSelfTest() {
    if (kbTest !== null) return false;   // the keyboard test is still taking keys
    if (!selfTestSaved) return false;
    calc.loadState(selfTestSaved); selfTestSaved = null; calc.release(true); queue.length = 0; qPressed = false;
    calc.ramDirty = true; publish(true); post({ type: 'state', state: calc.saveState() }); kick();
    return true;
  }

  // ----- magnetic cards -----
  // Which storage registers exist right now: on the 11C, 12C and 15C, program
  // lines take over registers as a program grows. Each register is recalled the
  // way you would check it by hand (RCL n); "Error" means it is in use by the program.
  function regKeys(name) {
    if (name === 'I') return [45, 25];
    if (name[0] === '.') return [45, 48, digitKey(+name[1])];
    return [45, digitKey(+name)];
  }
  function probeRegs(cb) {
    const saved = calc.saveState();
    const avail = [];
    const list = info.regs.slice();
    const pre = []; if (!calc.lcdSnapshot().on) pre.push(41);
    const s = calc.lcdSnapshot(); if (s.on && s.ann[8]) pre.push(...info.prgmKey);
    const next = () => {
      if (!list.length) {
        calc.loadState(saved); calc.release(true); queue.length = 0; qPressed = false; calc.ramDirty = true;
        cb(avail); return;
      }
      const [name, addr] = list.shift();
      runKeys(regKeys(name), () => {
        if (/Error/i.test(text())) { runKeys([35], next); return; }
        avail.push([name, addr]); next();
      });
    };
    runKeys(pre, next);
  }
  function hex(addr) { return calc.reg(addr).slice().reverse().map(x => x.toString(16)).join(''); }
  function writeDataCard(reply) {
    probeRegs((avail) => {
      const registers = {};
      for (const [name, addr] of avail) registers[name] = { value: fmt(calc.reg(addr)), raw: hex(addr) };
      publish(true); post({ type: 'dataCard', registers, reply });
    });
  }
  function readDataCard(registers, reply) {
    probeRegs((avail) => {
      const have = new Map(avail);
      const loaded = [], skipped = [];
      for (const name of Object.keys(registers || {})) {
        const r = registers[name], addr = have.get(name);
        if (addr === undefined || !r || !/^[0-9a-f]{14}$/i.test(r.raw || '')) { skipped.push(name); continue; }
        const nib = r.raw.toLowerCase().split('').reverse().map(c => parseInt(c, 16));
        for (let i = 0; i < WSIZE; i++) calc.ram[addr * WSIZE + i] = nib[i];
        loaded.push(name);
      }
      calc.ramDirty = true; publish(true); post({ type: 'state', state: calc.saveState() });
      post({ type: 'dataLoaded', loaded, skipped, reply });
    });
  }
  const WSIZE = 14;

  self.onmessage = (e) => {
    const m = e.data;
    switch (m.cmd) {
      case 'init': speed = (m.settings && m.settings.speed !== undefined) ? m.settings.speed : 1; boot(m); break;
      case 'key':
        if (!calc || job) return;
        if (m.down && endSelfTest()) { selfTestEnded = true; break; }   // any key after the test returns to your calculator
        if (!m.down && selfTestEnded) { selfTestEnded = false; break; }
        // A key pressed while the calculator is still busy with the previous one (or while
        // keys are waiting) goes into the queue, so no keystroke is ever lost. A key pressed
        // when the calculator is idle is held for as long as the finger or mouse holds it,
        // so holding SST still shows the program line, as on the real calculator.
        if (m.down) {
          const busy = calc.awake || calc.kbState !== 0 || calc.releasePending || (calc.keyDown && !calc.keyRead) || calc.unread || calc.lostKey || queue.length || qPressed;
          if (busy) { heldDirect = false; queue.push(keyOf[m.k]); }
          else { heldDirect = true; mouseDown = true; calc.press(keyOf[m.k]); }
        } else if (heldDirect) { heldDirect = false; mouseDown = false; calc.release(); }
        kick(); break;
      case 'tap':
        if (!calc || job) return;
        if (endSelfTest()) break;
        for (const k of m.keys) if (keyOf[k] !== undefined) queue.push(keyOf[k]);
        kick(); break;
      case 'settings': if ('speed' in m.settings) speed = m.settings.speed; break;
      case 'reset':
        if (!calc) return;
        calc.coldReset(); calc.release(true); queue.length = 0; qPressed = false; job = null;
        for (const k of [41, info.clearKey]) queue.push(keyOf[k] | 0x100);
        publish(true); kick(); break;
      case 'save': if (calc) post({ type: 'state', state: calc.saveState(), reply: m.id }); break;
      case 'loadMemory':
        if (!calc) return;
        try {
          if (!m.state || m.state.model !== model) throw new Error('This backup is not from an ' + info.name + '.');
          if (!calc.loadState(m.state)) throw new Error('This file is not a valid ' + info.name + ' backup.');
          queue.length = 0; qPressed = false; job = null; calc.release(true); calc.ramDirty = true;
          publish(true); post({ type: 'state', state: calc.saveState() }); post({ type: 'memoryLoaded', reply: m.id }); kick();
        } catch (err) { post({ type: 'error', msg: err.message, reply: m.id }); }
        break;
      case 'listing': if (calc && !job) readListing(m.id); break;
      case 'keyIn':
        if (!calc || job) return;
        try { keyIn(m.text, !!m.replace, m.id); } catch (err) { post({ type: 'error', msg: err.message, reply: m.id }); }
        break;
      case 'selfTest': if (calc && !job) selfTest(m.id); break;
      case 'keyTest': if (calc && !job && kbTest === null) keyTest(m.id); break;
      case 'writeData': if (calc && !job) writeDataCard(m.id); break;
      case 'readData': if (calc && !job) readDataCard(m.registers, m.id); break;
      case 'refresh': if (calc) { calc.ramDirty = true; publish(true); } break;
      case 'stop': if (timer) clearTimeout(timer); timer = null; calc = null; break;
    }
  };
})();
