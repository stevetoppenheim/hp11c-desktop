const { makeWorker } = require('./wtest.js');
(async () => {
  const m = process.argv[2] || '11c';
  const progs = {
    '11c': ['001- 42,21,11', '002- 43 11', '003- 43 32'],
    '15c': ['001- 42,21,11', '002- 43 11', '003- 43 32'],
    '12c': ['01- 20', '02- 43,33 00']    // x, then GTO 00: R/S multiplies X by Y
  };
  const w = makeWorker(m); await w.settle();
  w.send({ cmd: 'keyIn', text: progs[m].join('\n'), replace: true, id: 1 });
  await w.wait(() => w.last('keyedIn') || w.last('error'), 60000);
  console.log('keyIn:', JSON.stringify(w.last('keyedIn') || w.last('error')), 'display', w.disp());
  w.send({ cmd: 'listing', id: 2 });
  await w.wait(() => w.last('listing'), 60000);
  console.log('listing:', JSON.stringify(w.last('listing').lines), 'display after', w.disp());
  if (m === '12c') console.log('run 6 ENTER 7 R/S ->', await w.keys([29, 36, 17, 31]));
  else console.log('run 5 GSB A ->', await w.keys([28, 32, 11]));
  w.send({ cmd: 'keyIn', text: progs[m].join('\n'), replace: false, id: 3 });
  await w.wait(() => w.msgs.filter(x => x.type === 'keyedIn').length > 1 || w.last('error'), 60000);
  w.send({ cmd: 'listing', id: 4 });
  await w.wait(() => w.msgs.filter(x => x.type === 'listing').length > 1, 60000);
  console.log('after append:', JSON.stringify(w.last('listing').lines));
  w.send({ cmd: 'stop' });
})();
