// Faceplate geometry check, run inside the calculator page (Chrome or WebKit).
// FONTS: optional {sans, serif} to stand in for another platform's fonts.
// Returns {problems: [...], labels: n}. A problem is any key face, gold label, blue label or
// bracket title whose text overflows its box, wraps onto a second line, or touches a neighbour.
(async function (FONTS) {
  const d = (document.querySelector('iframe') || {}).contentDocument || document;
  const calc = d.querySelector('#calc');
  if (FONTS) {
    for (const el of calc.querySelectorAll('*')) {
      const ff = getComputedStyle(el).fontFamily;
      if (!ff) continue;
      el.style.setProperty('font-family', /times|georgia|serif/i.test(ff) && !/sans-serif/i.test(ff) ? FONTS.serif : FONTS.sans, 'important');
    }
    await new Promise(r => setTimeout(r, 400));
  }
  const problems = [];
  const textRect = (el) => {
    const r = d.createRange(); r.selectNodeContents(el);
    const rs = Array.from(r.getClientRects()).filter(x => x.width > 0.5);
    if (!rs.length) return null;
    const lines = new Set(rs.map(x => Math.round(x.top + x.height / 2)));
    const box = rs.reduce((a, b) => ({ left: Math.min(a.left, b.left), right: Math.max(a.right, b.right), top: Math.min(a.top, b.top), bottom: Math.max(a.bottom, b.bottom) }),
      { left: 1e9, right: -1e9, top: 1e9, bottom: -1e9 });
    // a line break shows as text boxes whose vertical centres are more than half a line apart
    const centres = [...lines].sort((a, b) => a - b);
    const fs = parseFloat(getComputedStyle(el).fontSize);
    const wrapped = centres.length > 1 && centres[centres.length - 1] - centres[0] > fs * 0.9;
    return Object.assign(box, { wrapped });
  };
  const name = (el) => (el.closest('.key') ? 'key ' + el.closest('.key').dataset.k : el.dataset.fk ? 'gold over ' + el.dataset.fk : el.className) + ' "' + el.textContent.trim() + '"';
  let n = 0;
  const rows = {};
  for (const el of calc.querySelectorAll('.face, .blue, .gold, .bracket span')) {
    if (!el.textContent.trim()) continue;
    n++;
    const t = textRect(el); if (!t) { problems.push(name(el) + ': not rendered'); continue; }
    if (t.wrapped) problems.push(name(el) + ': wraps onto two lines');
    // the box the text must stay inside: the key for faces and blue labels, the label cell for gold
    const host = el.classList.contains('gold') ? el : (el.closest('.key') || el);
    const hb = host.getBoundingClientRect();
    if (t.left < hb.left - 1 || t.right > hb.right + 1) problems.push(name(el) + ': text ' + Math.round(t.right - t.left) + ' px wide in a ' + Math.round(hb.width) + ' px ' + (host === el ? 'label' : 'key'));
    if (el.classList.contains('gold')) {
      const row = Math.round(hb.top / 5);
      (rows[row] = rows[row] || []).push({ el, t });
    }
  }
  // neighbouring gold labels in the same row must not touch
  for (const r of Object.values(rows)) {
    r.sort((a, b) => a.t.left - b.t.left);
    for (let i = 1; i < r.length; i++) if (r[i].t.left < r[i - 1].t.right + 1) problems.push(name(r[i - 1].el) + ' touches ' + name(r[i].el));
  }
  // bracket titles (CLEAR, BOND, DEPRECIATION) must not sit on a gold label
  for (const s of calc.querySelectorAll('.bracket span')) {
    const a = textRect(s); if (!a) continue;
    for (const g of calc.querySelectorAll('.gold')) {
      const b = textRect(g); if (!b) continue;
      if (a.left < b.right && b.left < a.right && a.top < b.bottom - 1 && b.top < a.bottom - 1) problems.push('bracket "' + s.textContent.trim() + '" overlaps ' + name(g));
    }
  }
  return JSON.stringify({ problems, labels: n });
})
