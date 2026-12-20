// speed_test.js: the Speed setting as a person uses it. The same program (a loop adding the squares of 1 to 50) is
// keyed in and run at Real, 2x, 10x and Max: it gives the same answer at every speed, 2x takes about half the time
// of Real, 10x about a tenth, Max no longer than 10x. At Max, a quick click is still one keystroke: 1 2 3 gives 123,
// and SST in program mode moves one line. Runs the real worker in Node, keys clicked 70 ms down, 120 ms apart.
//   node tests/speed_test.js [11c 12c 15c]
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.join(__dirname, '..');
const D = { 0: 47, 1: 37, 2: 38, 3: 39, 4: 27, 5: 28, 6: 29, 7: 17, 8: 18, 9: 19, '.': 48 };
const K = (s) => s.split(' ').flatMap((t) => t[0] === '#' ? [...t.slice(1)].map((c) => D[c]) : [Number(t)]);
const SUM50 = 42925;      // 1^2 + 2^2 + ... + 50^2
// program mode on, the program, program mode off; then how to run it
const PROG = {
  '11c': ['43 31 42 21 13 #0 44 #0 #1.050 44 25 42 21 #1 45 25 43 44 43 11 44 40 #0 42 29 22 #1 45 #0 43 32 43 31', '42 13'],
  '15c': ['43 31 42 21 13 #0 44 #0 #1.050 44 25 42 21 #1 45 25 43 44 43 11 44 40 #0 42 29 25 22 #1 45 #0 43 32 43 31', '42 13'],
  '12c': ['42 31 42 33 44 #0 #0 44 #1 45 #0 36 20 44 40 #1 45 #0 #1 30 44 #0 43 35 43 33 #15 43 33 #04 45 #1 42 31', '43 33 #00 #50 31'],
};
const PRGM = { '11c': '43 31', '15c': '43 31', '12c': '42 31' }, SST = { '11c': 21, '15c': 21, '12c': 32 };

function worker(model) {
  const msgs = [];
  const ctx = { console, setTimeout, clearTimeout, performance: require('perf_hooks').performance, Uint8Array, Uint16Array,
    atob: (s) => Buffer.from(s, 'base64').toString('binary'), btoa: (s) => Buffer.from(s, 'binary').toString('base64') };
  ctx.self = ctx; ctx.postMessage = (m) => msgs.push(m);
  vm.createContext(ctx);
  for (const f of ['nut.js', 'voyager.js', 'app/voyager-maps.js', 'app/models.js', 'app/worker.js'])
    vm.runInContext(fs.readFileSync(path.join(ROOT, f), 'utf8'), ctx, { filename: f });
  const send = (m) => ctx.onmessage({ data: m });
  send({ cmd: 'init', model, rom: fs.readFileSync(path.join(ROOT, 'roms', model + '.bin')).toString('base64'), settings: { speed: 1 } });
  const last = (t) => { for (let i = msgs.length - 1; i >= 0; i--) if (msgs[i].type === t) return msgs[i]; };
  return { send, x: () => (last('regs') || { regs: {} }).regs.X, lcd: () => ((last('lcd') || {}).text || '').trim() };
}
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
async function click(w, k) { w.send({ cmd: 'key', down: true, k }); await wait(70); w.send({ cmd: 'key', down: false, k }); await wait(120); }
async function keys(w, s) { for (const k of K(s)) await click(w, k); }

(async () => {
  let ok = 0, n = 0;
  const check = (what, good, info) => { n++; if (good) ok++; console.log((good ? 'PASS ' : 'FAIL ') + what + (good ? '' : '  -> ' + JSON.stringify(info))); };
  for (const model of (process.argv.slice(2).length ? process.argv.slice(2) : ['11c', '12c', '15c'])) {
    const M = model.toUpperCase(), w = worker(model);
    await wait(1500);
    w.send({ cmd: 'settings', settings: { speed: 0 } });
    await keys(w, PROG[model][0]); await wait(1000);
    const t = {};
    for (const [name, sp] of [['Real', 1], ['2x', 2], ['10x', 10], ['Max', 0]]) {
      w.send({ cmd: 'settings', settings: { speed: sp } });
      await keys(w, '35');                                   // CLx: a fresh X, so the answer is the program's own
      const t0 = Date.now(); await keys(w, PROG[model][1]);
      let got;
      for (;;) { await wait(50); w.send({ cmd: 'refresh' }); await wait(10); got = Number(w.x()); if (got === SUM50 || Date.now() - t0 > 180000) break; }
      t[name] = (Date.now() - t0) / 1000;
      check(M + ' at ' + name + ': the program gives ' + SUM50 + ' (' + t[name].toFixed(1) + ' s)', got === SUM50, got);
    }
    check(M + ': 2x takes about half the time of Real', t['2x'] > t.Real * 0.35 && t['2x'] < t.Real * 0.65, t);
    check(M + ': 10x takes about a tenth of the time of Real', t['10x'] < t.Real * 0.2, t);
    check(M + ': Max is no slower than 10x', t.Max <= t['10x'] * 1.2 + 0.3, t);
    // at Max, a click is one keystroke
    w.send({ cmd: 'settings', settings: { speed: 0 } });
    await keys(w, '35 #123'); await wait(800); w.send({ cmd: 'refresh' }); await wait(300);
    check(M + ' at Max: clicking 1 2 3 gives 123', Number(w.x()) === 123, w.x());
    await keys(w, PRGM[model]); await wait(500);
    const before = w.lcd(); await click(w, SST[model]); await wait(800);
    const ln = (s) => parseInt((s.match(/^(\d+)/) || [])[1], 10), after = w.lcd();
    check(M + ' at Max: SST in program mode moves one line (' + before + ' -> ' + after + ')', ln(after) === ln(before) + 1, [before, after]);
    await keys(w, PRGM[model]);
    w.send({ cmd: 'stop' });
  }
  console.log('RESULT ' + (ok === n ? 'PASS' : 'FAIL') + ': ' + ok + ' of ' + n);
  process.exit(ok === n ? 0 : 1);
})();
