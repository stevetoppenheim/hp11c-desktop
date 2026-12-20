const HP41 = require('./nut.js'); global.HP41 = HP41;
const Voyager = require('./voyager.js');
const fs = require('fs');
const vm = require('vm');
const ctx = { self: {} }; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(__dirname + '/app/voyager-maps.js', 'utf8'), ctx);
const MAPS = ctx.self.VOYAGER_MAPS;
function make(model) {
  const d = MAPS[model];
  const def = { model, chips: model === '15c' ? 2 : 1, lcd: d.lcd };
  const v = new Voyager(def);
  const b = fs.readFileSync(__dirname + '/roms/' + model + '.bin');
  v.loadRom(new Uint16Array(b.buffer, b.byteOffset, b.length / 2));
  v.coldReset();
  v.key = {}; for (const uk in d.hw) v.key[uk] = d.hw[uk];
  return v;
}
function settle(v, max = 400000) {
  let n = 0;
  while (n < max) { const r = v.run(2000); n += 2000; if (!v.awake && !v.keyDown) break; }
  return n;
}
function tap(v, uk) {
  v.press(v.key[uk]); v.run(3000); v.release(); settle(v);
}
function disp(v) { const s = v.lcdSnapshot(); return Voyager.segText(s) + (Voyager.annText(s) ? '  [' + Voyager.annText(s) + ']' : ''); }
module.exports = { make, settle, tap, disp, Voyager };
if (require.main === module) {
  const m = process.argv[2] || '11c';
  const v = make(m); const n0 = settle(v);
  console.log('after reset', n0, v.awake, JSON.stringify(disp(v)));
  tap(v, 41); console.log('ON ->', JSON.stringify(disp(v)));
  for (const k of (process.argv[3] || '').split(',').filter(Boolean)) { tap(v, +k); console.log(k, '->', JSON.stringify(disp(v))); }
}
