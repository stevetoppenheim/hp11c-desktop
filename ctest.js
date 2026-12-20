const { makeWorker } = require('./wtest.js');
(async () => {
  for (const m of ['11c', '12c', '15c']) {
    const w = makeWorker(m); await w.settle();
    // put 1.5 in R3 and -2.25E-7 in R.1, plus a program
    await w.keys([37, 48, 28, 44, 39]);
    await w.keys([38, 48, 38, 28, 26, 17, 16, 16, 44, 48, 37]);
    w.send({ cmd: 'writeData', id: 1 }); const d = await w.wait(() => w.last('dataCard'), 60000);
    console.log(m, 'data card:', Object.keys(d.registers).length, 'registers; R3 =', d.registers['3'].value, ' R.1 =', d.registers['.1'].value, ' display after:', w.disp());
    w.send({ cmd: 'reset' }); await w.settle();
    w.send({ cmd: 'readData', registers: d.registers, id: 2 }); const r = await w.wait(() => w.last('dataLoaded'), 60000);
    console.log('   read back', r.loaded.length, 'skipped', r.skipped.length, ' display', w.disp());
    console.log('   RCL 3 ->', await w.keys([45, 39]), '  RCL .1 ->', await w.keys([45, 48, 37]));
    w.send({ cmd: 'stop' });
  }
})();
