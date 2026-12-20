// Engine tests: worked examples from the HP owner's handbooks, run on the real ROMs.
const h = require('../harness.js');
const D = { 0: 47, 1: 37, 2: 38, 3: 39, 4: 27, 5: 28, 6: 29, 7: 17, 8: 18, 9: 19, '.': 48 };
function keysFor(seq) {
  const out = [];
  for (const t of seq.split(/\s+/).filter(Boolean)) {
    if (/^[0-9.]+$/.test(t)) for (const ch of t) out.push(D[ch]);
    else out.push(+t.replace(/^k/, ''));
  }
  return out;
}
let pass = 0, fail = 0;
function run(model, name, seq, expect) {
  const v = h.make(model); h.settle(v); h.tap(v, 41); h.tap(v, 35);
  for (const k of keysFor(seq)) { v.press(v.key[k]); v.run(3000); v.release(); h.settle(v, 60000000); }
  const got = h.disp(v).trim();
  const ok = expect instanceof RegExp ? expect.test(got) : got === expect;
  if (ok) pass++; else fail++;
  console.log((ok ? 'PASS ' : 'FAIL ') + model + '  ' + name.padEnd(42) + ' -> ' + JSON.stringify(got) + (ok ? '' : '   expected ' + expect));
}
// key codes: row/column, as printed in the handbooks (k36 = ENTER, k42 = f, k43 = g)
const T = {
  '11c': [
    ['6 ENTER 7 ×', '6 k36 7 k20', '42.0000'],
    ['2 ENTER 3 yˣ', '2 k36 3 k14', '8.0000'],
    ['30 SIN (degrees)', '30 k23', '0.5000'],
    ['2 √x', '2 k11', '1.4142'],
    ['5 f x!', '5 k42 k47', '120.0000'],
    ['f π', 'k42 k16', '3.1416'],
    ['1 Σ+ 2 Σ+ 3 Σ+ g x̄', '1 k49 2 k49 3 k49 k43 k47', '2.0000'],
    ['f FIX 2 then 1 ENTER 3 ÷', 'k42 k17 2 1 k36 3 k10', '0.33'],
    ['100 g LOG', '100 k43 k13', '2.0000'],
    ['1 EEX 99 ENTER ×  (overflow shows 9.99…)', '1 k26 99 k36 k20', /^9\.999999 99$|9\.999999/],
    ['program: f LBL A g x² g RTN, 9 GSB A', 'k43 k31 k42 k21 k11 k43 k11 k43 k32 k43 k31 9 k32 k11', '81.0000'],
  ],
  '12c': [
    ['6 ENTER 7 ×', '6 k36 7 k20', '42.00'],
    ['mortgage: 360 n, .5 i, 100000 PV, PMT', '360 k11 .5 k12 100000 k13 k14', '-599.55'],
    ['savings: 12 n 1 i 100 CHS PMT FV', '12 k11 1 k12 100 k16 k14 k15', '1,268.25'],
    ['12% 30 → 3.6 (%)', '30 k36 12 k25', '3.60'],
    ['Δ%: 50 → 60', '50 k36 60 k24', '20.00'],
    ['NPV: 10 i, -1000 CF0, 600 CFj, 600 CFj', '10 k12 1000 k16 k43 k13 600 k43 k14 600 k43 k14 k42 k13', '41.32'],
    ['IRR of the same flows', '1000 k16 k43 k13 600 k43 k14 600 k43 k14 k42 k15', '13.07'],
    ['days between 6.032026 and 12.252026 (M.DY)', 'k43 k28 6.032026 k36 12.252026 k43 k26', '205.00'],
    ['g 12× : 30 years → 360 n', '30 k43 k11', '360.00'],
    ['program: × then R/S runs it', 'k42 k31 k20 k42 k31 6 k36 7 k31', '42.00'],
  ],
  '15c': [
    ['6 ENTER 7 ×', '6 k36 7 k20', '42.0000'],
    ['4 f x!', '4 k42 k47', '24.0000'],
    ['30 SIN (degrees)', '30 k23', '0.5000'],
    ['g π', 'k43 k26', '3.1416'],
    ['SOLVE x² − 2 = 0 from 1, 2', 'k43 k31 k42 k21 1 k43 k11 2 k30 k43 k32 k43 k31 1 k36 2 k42 k10 1', '1.4142'],
    ['∫ x² dx from 0 to 3 = 9', 'k43 k31 k42 k21 2 k43 k11 k43 k32 k43 k31 0 k36 3 k42 k20 2', '9.0000'],
    ['matrix: DIM A 2×2, STO 5 into A(1,1), RCL A', '2 k36 k42 k23 k11 k42 k16 1 5 k44 k11 k42 k16 1 k45 k11', '5.0000'],
    ['complex: 3 ENTER 4 f I, g ABS → 5', '3 k36 4 k42 k25 k43 k16', /5\.0000/],
    ['1 EEX 3 → 1000', '1 k26 3 k36', '1,000.0000'],
  ]
};
for (const m of process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(T)) for (const [n, s, e] of T[m]) run(m, n, s, e);
console.log('\n' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
