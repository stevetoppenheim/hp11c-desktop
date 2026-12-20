/* Faceplate definitions for the Voyager series.
   Each key: user keycode -> [main label, gold (f) label above, blue (g) label on the key front].
   Labels follow the original HP keyboards. */
self.VOYAGER_MODELS = (function () {
  const R = (a, b) => '<i>' + a + '</i><sup>' + b + '</sup>';
  const xy = '<i>x</i>≷<i>y</i>';
  const common = {
    41: ['ON', '', ''], 42: ['f', '', ''], 43: ['g', '', '']
  };
  const m11 = Object.assign({}, common, {
    11: ['√<i>x</i>', 'A', R('x', '2')], 12: [R('e', 'x'), 'B', 'LN'], 13: [R('10', 'x'), 'C', 'LOG'], 14: [R('y', 'x'), 'D', '%'], 15: ['1/<i>x</i>', 'E', 'Δ%'],
    16: ['CHS', 'π', 'ABS'], 17: ['7', 'FIX', 'DEG'], 18: ['8', 'SCI', 'RAD'], 19: ['9', 'ENG', 'GRD'], 10: ['÷', '<i>x</i>≤<i>y</i>', '<i>x</i>&lt;0'],
    21: ['SST', 'LBL', 'BST'], 22: ['GTO', 'HYP', 'HYP<sup>−1</sup>'], 23: ['SIN', '<i>x</i>≷(i)', 'SIN<sup>−1</sup>'], 24: ['COS', '(i)', 'COS<sup>−1</sup>'], 25: ['TAN', 'I', 'TAN<sup>−1</sup>'],
    26: ['EEX', '→R', '→P'], 27: ['4', '<i>x</i>≷I', 'SF'], 28: ['5', 'DSE', 'CF'], 29: ['6', 'ISG', 'F?'], 20: ['×', '<i>x</i>&gt;<i>y</i>', '<i>x</i>&gt;0'],
    31: ['R/S', 'PSE', 'P/R'], 32: ['GSB', 'Σ', 'RTN'], 33: ['R↓', 'PRGM', 'R↑'], 34: [xy, 'REG', 'RND'], 35: ['←', 'PREFIX', 'CL<i>x</i>'],
    36: ['E<br>N<br>T<br>E<br>R', 'RAN #', 'LST<i>x</i>'], 37: ['1', '<i>P</i><sub>y,x</sub>', '<i>C</i><sub>y,x</sub>'], 38: ['2', '→H.MS', '→H'], 39: ['3', '→RAD', '→DEG'], 30: ['−', '<i>x</i>≠<i>y</i>', '<i>x</i>≠0'],
    44: ['STO', 'FRAC', 'INT'], 45: ['RCL', 'USER', 'MEM'], 47: ['0', '<i>x</i>!', '<i>x̄</i>'], 48: ['•', '<i>ŷ</i>,<i>r</i>', '<i>s</i>'], 49: ['Σ+', 'L.R.', 'Σ−'], 40: ['+', '<i>x</i>=<i>y</i>', '<i>x</i>=0']
  });
  const m15 = Object.assign({}, common, {
    11: ['√<i>x</i>', 'A', R('x', '2')], 12: [R('e', 'x'), 'B', 'LN'], 13: [R('10', 'x'), 'C', 'LOG'], 14: [R('y', 'x'), 'D', '%'], 15: ['1/<i>x</i>', 'E', 'Δ%'],
    16: ['CHS', 'MATRIX', 'ABS'], 17: ['7', 'FIX', 'DEG'], 18: ['8', 'SCI', 'RAD'], 19: ['9', 'ENG', 'GRD'], 10: ['÷', 'SOLVE', '<i>x</i>≤<i>y</i>'],
    21: ['SST', 'LBL', 'BST'], 22: ['GTO', 'HYP', 'HYP<sup>−1</sup>'], 23: ['SIN', 'DIM', 'SIN<sup>−1</sup>'], 24: ['COS', '(i)', 'COS<sup>−1</sup>'], 25: ['TAN', 'I', 'TAN<sup>−1</sup>'],
    26: ['EEX', 'RESULT', 'π'], 27: ['4', '<i>x</i>≷', 'SF'], 28: ['5', 'DSE', 'CF'], 29: ['6', 'ISG', 'F?'], 20: ['×', '∫<sub><i>y</i></sub><sup><i>x</i></sup>', '<i>x</i>=0'],
    31: ['R/S', 'PSE', 'P/R'], 32: ['GSB', 'Σ', 'RTN'], 33: ['R↓', 'PRGM', 'R↑'], 34: [xy, 'REG', 'RND'], 35: ['←', 'PREFIX', 'CL<i>x</i>'],
    36: ['E<br>N<br>T<br>E<br>R', 'RAN #', 'LST<i>x</i>'], 37: ['1', '→R', '→P'], 38: ['2', '→H.MS', '→H'], 39: ['3', '→RAD', '→DEG'], 30: ['−', 'Re≷Im', 'TEST'],
    44: ['STO', 'FRAC', 'INT'], 45: ['RCL', 'USER', 'MEM'], 47: ['0', '<i>x</i>!', '<i>x̄</i>'], 48: ['•', '<i>ŷ</i>,<i>r</i>', '<i>s</i>'], 49: ['Σ+', 'L.R.', 'Σ−'], 40: ['+', '<i>P</i><sub>y,x</sub>', '<i>C</i><sub>y,x</sub>']
  });
  const m12 = Object.assign({}, common, {
    11: ['<i>n</i>', 'AMORT', '12×'], 12: ['<i>i</i>', 'INT', '12÷'], 13: ['PV', 'NPV', 'CF<sub>0</sub>'], 14: ['PMT', 'RND', 'CF<sub><i>j</i></sub>'], 15: ['FV', 'IRR', 'N<sub><i>j</i></sub>'],
    16: ['CHS', '', 'DATE'], 17: ['7', '', 'BEG'], 18: ['8', '', 'END'], 19: ['9', '', 'MEM'], 10: ['÷', '', ''],
    21: [R('y', 'x'), 'PRICE', '√<i>x</i>'], 22: ['1/<i>x</i>', 'YTM', R('e', 'x')], 23: ['%T', 'SL', 'LN'], 24: ['Δ%', 'SOYD', 'FRAC'], 25: ['%', 'DB', 'INTG'],
    26: ['EEX', '', 'ΔDYS'], 27: ['4', '', 'D.MY'], 28: ['5', '', 'M.DY'], 29: ['6', '', '<i>x̄</i><sub>w</sub>'], 20: ['×', '', ''],
    31: ['R/S', 'P/R', 'PSE'], 32: ['SST', 'Σ', 'BST'], 33: ['R↓', 'PRGM', 'GTO'], 34: [xy, 'FIN', '<i>x</i>≤<i>y</i>'], 35: ['CL<i>x</i>', 'REG', '<i>x</i>=0'],
    36: ['E<br>N<br>T<br>E<br>R', 'PREFIX', 'LST<i>x</i>'], 37: ['1', '', '<i>x̂</i>,<i>r</i>'], 38: ['2', '', '<i>ŷ</i>,<i>r</i>'], 39: ['3', '', '<i>n</i>!'], 30: ['−', '', ''],
    44: ['STO', '', ''], 45: ['RCL', '', ''], 47: ['0', '', '<i>x̄</i>'], 48: ['•', '', '<i>s</i>'], 49: ['Σ+', '', 'Σ−'], 40: ['+', '', '']
  });
  // bracket labels printed on the face above groups of keys: [row, first column, last column, text]
  const clear = [[3, 2, 5, 'CLEAR']];
  // storage register -> memory address (found by storing a value in each register in turn)
  const regs = (names, addrs) => names.map((n, i) => [n, addrs[i]]);
  const N20 = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '.0', '.1', '.2', '.3', '.4', '.5', '.6', '.7', '.8', '.9'];
  const R11 = regs(N20.concat(['I']), [0xe0, 0xe1, 0xe2, 0xe3, 0xe4, 0xe5, 0xe6, 0xe7, 0xe8, 0xe9, 0xea, 0xeb, 0xec, 0xed, 0xee, 0xef, 0xf0, 0xf1, 0xf2, 0xf3, 0xfd]);
  const R12 = regs(N20, [0xe6, 0xe0, 0xe1, 0xe2, 0xe3, 0xe4, 0xe5, 0xf0, 0xf1, 0xf2, 0xf3, 0xf4, 0xf5, 0xf6, 0xf7, 0xf8, 0xf9, 0xfa, 0xfb, 0xfc]);
  const R15 = regs(N20.concat(['I']), [0x10, 0x11, 0xc0, 0xc1, 0xc2, 0xc3, 0xc4, 0xc5, 0xc6, 0xc7, 0xc8, 0xc9, 0xca, 0xcb, 0xcc, 0xcd, 0xce, 0xcf, 0xd0, 0xd1, 0x12]);
  return {
    '11c': { name: 'HP-11C', short: '11C', title: 'Scientific Programmable', keys: m11, brackets: clear, top: 'silver', lstx: 0x03, chips: 1, prgmLines: 203, clearKey: 35, prgmKey: [43, 31], sstKey: 21, gto: [22, 48], lineDigits: 3, clearPrgm: [42, 33], regs: R11 },
    '15c': { name: 'HP-15C', short: '15C', title: 'Advanced Scientific Programmable', keys: m15, brackets: clear, top: 'silver', lstx: 0x13, chips: 2, prgmLines: 448, clearKey: 35, prgmKey: [43, 31], sstKey: 21, gto: [22, 16], lineDigits: 3, clearPrgm: [42, 33], regs: R15 },
    '12c': { name: 'HP-12C', short: '12C', title: 'Financial Programmable', keys: m12, brackets: [[2, 1, 2, 'BOND'], [2, 3, 5, 'DEPRECIATION'], [3, 2, 6, 'CLEAR']], top: 'gold', lstx: 0xea, chips: 1, prgmLines: 99, clearKey: 35, prgmKey: [42, 31], sstKey: 32, gto: [43, 33, 48], lineDigits: 2, clearPrgm: [42, 33], regs: R12 }
  };
})();
