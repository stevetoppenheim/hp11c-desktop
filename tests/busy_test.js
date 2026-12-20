// busy_test.js: no key lost when keys are clicked at a quick person's pace, on a fast or a slow computer.
// The real worker runs at the calculator's real speed, keys are pressed 70 ms and 120 ms apart (as a quick mouse
// or thumb does), and every key must reach the calculator, including keys pressed while the previous one is still
// being worked out (f DIM A on the HP-15C keeps it busy). Each case runs twice: frames on time, and the frame
// timer firing 250 ms late (a slow phone, a loaded PC).
//   node tests/busy_test.js [11c 12c 15c]
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.join(__dirname, '..');
const D = { 0: 47, 1: 37, 2: 38, 3: 39, 4: 27, 5: 28, 6: 29, 7: 17, 8: 18, 9: 19, '.': 48 };
const K = (s) => s.split(' ').flatMap((t) => t[0] === '#' ? [...t.slice(1)].map((c) => D[c]) : [Number(t)]);
const SUM = ['#123456789 36 #987654321 40', 1111111110];
const CASES = {
  '11c': [SUM, ['#77 36 #77 20 #7 30', 5922]],
  '12c': [SUM, ['#77 36 #77 20 #7 30', 5922]],
  '15c': [SUM, ['#77 36 #77 20 #7 30', 5922],
          // 2x2 matrix [[1,2],[3,4]] keyed into A in USER mode, then its determinant: -2
          ['#2 36 #2 42 23 11 42 16 #1 42 45 #1 44 11 #2 44 11 #3 44 11 #4 44 11 42 45 45 16 11 42 16 #9', -2]],
};

function worker(model, late) {
  const msgs = [];
  const timer = (fn, ms, ...a) => setTimeout(fn, late && fn.name === 'loop' ? late : ms, ...a);
  const ctx = { console, setTimeout: timer, clearTimeout, performance: require('perf_hooks').performance, Uint8Array, Uint16Array,
    atob: (s) => Buffer.from(s, 'base64').toString('binary'), btoa: (s) => Buffer.from(s, 'binary').toString('base64') };
  ctx.self = ctx; ctx.postMessage = (m) => msgs.push(m);
  vm.createContext(ctx);
  for (const f of ['nut.js', 'voyager.js', 'app/voyager-maps.js', 'app/models.js', 'app/worker.js'])
    vm.runInContext(fs.readFileSync(path.join(ROOT, f), 'utf8'), ctx, { filename: f });
  const send = (m) => ctx.onmessage({ data: m });
  send({ cmd: 'init', model, rom: fs.readFileSync(path.join(ROOT, 'roms', model + '.bin')).toString('base64'), settings: { speed: 1 } });
  const x = () => { for (let i = msgs.length - 1; i >= 0; i--) if (msgs[i].type === 'regs') return msgs[i].regs.X; };
  return { send, x };
}
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  let ok = 0, n = 0;
  for (const model of (process.argv.slice(2).length ? process.argv.slice(2) : ['11c', '12c', '15c'])) {
    for (const late of [0, 250]) {
      for (const [keys, want] of CASES[model]) {
        const w = worker(model, late);
        await wait(1500);
        for (const k of K(keys)) { w.send({ cmd: 'key', down: true, k }); await wait(70); w.send({ cmd: 'key', down: false, k }); await wait(120); }
        await wait(4000); w.send({ cmd: 'refresh' }); await wait(1000);
        const got = Number(w.x()), good = Math.abs(got - want) <= 1e-9 * Math.max(1, Math.abs(want));
        n++; if (good) ok++;
        console.log((good ? 'PASS ' : 'FAIL ') + model.toUpperCase() + ' ' + keys + (late ? ' (frames ' + late + ' ms late)' : '') + ' -> ' + got);
        w.send({ cmd: 'stop' });
      }
    }
  }
  console.log('RESULT ' + (ok === n ? 'PASS' : 'FAIL') + ': ' + ok + ' of ' + n);
  process.exit(ok === n ? 0 : 1);
})();
