// Runs the real worker code in Node with a small self/postMessage shim
const fs = require('fs'), vm = require('vm');
function makeWorker(model, state) {
  const msgs = [];
  const ctx = { self: {}, console, setTimeout, clearTimeout, performance: require('perf_hooks').performance, atob: s => Buffer.from(s, 'base64').toString('binary'), btoa: s => Buffer.from(s, 'binary').toString('base64'), Uint8Array, Uint16Array };
  ctx.self = ctx; ctx.postMessage = m => { msgs.push(m); if (ctx.onmsg) ctx.onmsg(m); };
  vm.createContext(ctx);
  for (const f of ['nut.js', 'voyager.js', 'app/voyager-maps.js', 'app/models.js', 'app/worker.js'])
    vm.runInContext(fs.readFileSync(__dirname + '/' + f, 'utf8'), ctx, { filename: f });
  const rom = fs.readFileSync(__dirname + '/roms/' + model + '.bin').toString('base64');
  const w = {
    msgs, ctx,
    send(m) { ctx.onmessage({ data: m }); },
    last(type) { for (let i = msgs.length - 1; i >= 0; i--) if (msgs[i].type === type) return msgs[i]; },
    wait(pred, ms = 20000) { return new Promise((res, rej) => { const t0 = Date.now(); const chk = () => { const r = pred(); if (r) return res(r); if (Date.now() - t0 > ms) return rej(new Error('timeout')); setTimeout(chk, 10); }; chk(); }); },
    disp() { const l = w.last('lcd'); return l ? l.text.trim() : ''; },
    async settle(ms = 300) { let prev = -1; for (;;) { await new Promise(r => setTimeout(r, ms)); if (msgs.length === prev) return; prev = msgs.length; } },
    async keys(ks) { w.send({ cmd: 'tap', keys: ks }); await w.settle(); return w.disp(); }
  };
  w.send({ cmd: 'init', model, rom, state, settings: { speed: 0 } });
  return w;
}
module.exports = { makeWorker };
if (require.main === module) (async () => {
  const w = makeWorker(process.argv[2] || '11c');
  await w.settle();
  console.log('boot:', JSON.stringify(w.disp()));
  console.log('6x7:', await w.keys([29, 36, 17, 20]));
  w.send({ cmd: 'stop' });
})();
