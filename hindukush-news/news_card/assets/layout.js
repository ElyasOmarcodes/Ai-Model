() => {
  // Everything is placed by what is really drawn, not by the box around the type.
  const sheet = document.createElement('canvas'), pen = sheet.getContext('2d', {willReadFrequently: true});
  const ink = (text, style, size) => {                       // width of a line, the empty space at its left and right end, how far it reaches above and below its baseline
    pen.font = `${style.fontWeight} ${size}px Modam`; pen.direction = style.direction; pen.textAlign = 'left';
    const m = pen.measureText(text);
    return {width: m.width, left: -m.actualBoundingBoxLeft, right: m.width-m.actualBoundingBoxRight, up: m.actualBoundingBoxAscent, down: m.actualBoundingBoxDescent}; };

  // single lines
  document.querySelectorAll('[data-fit]').forEach(e => {
    let size = parseFloat(getComputedStyle(e).fontSize);
    while (e.getComputedTextLength() > +e.dataset.fit && size > 12) e.style.fontSize = (size -= .5)+'px'; });
  document.querySelectorAll('[data-ink]').forEach(e => {
    const s = getComputedStyle(e), m = ink(e.textContent, s, parseFloat(s.fontSize));
    e.style.transform = `translateX(${(m.right-m.left)/2}px)`; });
  document.querySelectorAll('[data-shrink]').forEach(e => {
    let size = parseFloat(getComputedStyle(e).fontSize);
    while (e.scrollWidth > e.clientWidth+1 && size > 15) e.style.fontSize = (size -= .5)+'px'; });

  document.querySelectorAll('[data-wrap]').forEach(e => {     // a short text of several lines in a box of this height
    let size = parseFloat(getComputedStyle(e).fontSize);
    while (e.scrollHeight > +e.dataset.wrap+2 && size > 15) e.style.fontSize = (size -= .5)+'px'; });

  // how far the letters of a line reach below (or above) its baseline, column by column, in type of 100 px
  const reach = (text, style, below, W) => {
    sheet.width = W; sheet.height = 260; const m = ink(text, style, 100);
    pen.fillText(text, style.direction == 'rtl' ? W-20-m.width+m.right : 20-m.left, 130);
    const d = pen.getImageData(0, 0, W, 260).data, out = new Float32Array(W).fill(below ? -999 : 999);
    for (let y = 0; y < 260; y++) for (let x = 0; x < W; x++) if (d[(y*W+x)*4+3] > 80) out[x] = below ? y-130 : Math.min(out[x], y-130);
    return out; };
  // the smallest distance of two baselines, in em, at which no dot of the upper line comes near the letters of the lower one
  const apart = (up, down, style) => {
    const W = Math.ceil(Math.max(ink(up, style, 100).width, ink(down, style, 100).width))+40, a = reach(up, style, true, W), b = reach(down, style, false, W);
    let most = 0;
    for (let x = 0; x < W; x++) for (let i = Math.max(0, x-11); i <= Math.min(W-1, x+11); i++) if (a[i] > -900 && b[x] < 900) most = Math.max(most, a[i]-b[x]+11);
    return most/100; };

  // headlines: every way to break the text into lines is tried
  document.querySelectorAll('[data-headline]').forEach(box => {
    const o = JSON.parse(box.dataset.headline), style = getComputedStyle(box), n = o.words.length, cache = {}, rtl = style.direction == 'rtl';
    const text = (i, j) => o.words.slice(i, j).map(w => w.text).join(' ');
    const width = (i, j) => cache[i*(n+1)+j] ??= ink(text(i, j), style, 100).width/100;
    const col = box.parentElement, others = [...col.children].filter(e => e != box), gap = parseFloat(getComputedStyle(col).rowGap) || 0;
    const W = col.clientWidth, H = o.room-others.reduce((s, e) => s+e.offsetHeight+gap, 0);
    const whole = {};                                      // width of every key phrase in the largest type
    o.words.forEach((w, i) => { if (w.strong && !(w.run in whole)) { let j = i; while (j < n && o.words[j].run == w.run) j++; whole[w.run] = width(i, j)*o.size*.94; } });
    const hand = o.words.some(w => w.end);                 // the writer has broken the lines: one more break only if the type would become much smaller without it
    let best = null;
    const look = (cuts, from) => {
      const all = [...cuts, n], k = all.length, w = all.map((b, i) => width(i ? all[i-1] : 0, b)), long = Math.max(...w);
      const size = Math.min(o.size, W/long, H/((k-1)*o.leading+1));
      let cost = 5*(1-size/o.size)+.05*k+(k > 3 ? .3 : 0)+(size < o.least ? 3 : 0);   // a fourth line only for very long headlines
      if (!hand) {
        w.forEach((v, i) => { const lack = 1-v/long; cost += (i == k-1 ? .35 : 1)*lack*lack*1.6; });
        if (k > 1 && w[k-1]/long < .34) cost += .3;          // a last line of one short word
        if (k > 1 && w[0]/long < .5) cost += .25; }
      cuts.forEach(c => { const a = o.words[c-1], b = o.words[c]; cost += a.end ? -9 : (a.cut ?? 0)+(hand ? 1 : 0);
        if (a.strong && b.strong && a.run == b.run) cost += whole[a.run] <= W ? .5 : .12; });      // the key phrase stays on one line if it fits on one
      if (!best || cost < best.cost) best = {cost, size, all};
      if (k < o.lines) for (let c = from; c < n; c++) if (!o.words[c-1].tied || o.words[c-1].end) look([...cuts, c], c+1); };
    look([], 1);
    const size = Math.max(Math.floor(best.size*4)/4, o.least), rows = best.all.map((b, i) => [i ? best.all[i-1] : 0, b]);
    let leading = o.leading;
    rows.slice(1).forEach(([a, b], i) => { leading = Math.max(leading, Math.min(1.62, apart(text(...rows[i]), text(a, b), style))); });
    box.style.fontSize = size+'px'; box.style.lineHeight = leading;
    rows.forEach(([a, b]) => {
      const row = document.createElement('div'), m = ink(text(a, b), style, size);
      for (let c = a, d; c < b; c = d) {                     // words of one colour are one piece
        d = c+1; while (d < b && o.words[d].strong == o.words[c].strong) d++;
        const s = document.createElement('span'); s.className = o.words[c].strong ? 'strong' : 'plain'; s.textContent = text(c, d);
        if (c > a) row.append(' '); row.append(s); }
      row.style.transform = `translateX(${o.center ? (m.right-m.left)/2 : rtl ? m.right : -m.left}px)`;
      box.append(row); });
    const above = -((leading-1)/2+.115)*size, below = -((leading+1)/2-.955)*size;          // the column counts from the top of the letters to the baseline
    box.style.marginTop = above+'px'; box.style.marginBottom = below+'px';
    const all = [...col.children], tall = all.reduce((s, e) => { const c = getComputedStyle(e); return s+e.offsetHeight+parseFloat(c.marginTop)+parseFloat(c.marginBottom); }, gap*(all.length-1));
    const low = ink(text(...rows[rows.length-1]), style, size).down;                         // so far the last line reaches below its baseline
    box.dataset.set = JSON.stringify({size, lines: rows.length, leading, tall, low, small: best.size < o.least});
  });
  document.querySelectorAll('[data-set]').forEach(box => {    // two headlines in one column: together they are as tall as the column, and the lower one tells how far it reaches
    const all = [...box.parentElement.children], heads = all.filter(e => e.dataset.set);
    if (heads.length < 2) return;
    const gap = parseFloat(getComputedStyle(box.parentElement).rowGap) || 0, own = heads.map(e => JSON.parse(e.dataset.set));
    if (!heads[0].dataset.tail) { heads[0].dataset.tail = 1; heads[0].style.marginBottom = parseFloat(heads[0].style.marginBottom)+Math.max(0, own[0].low-6)+'px'; }
    const tall = all.reduce((s, e) => { const c = getComputedStyle(e); return s+e.offsetHeight+parseFloat(c.marginTop)+parseFloat(c.marginBottom); }, gap*(all.length-1));
    box.dataset.set = JSON.stringify({...JSON.parse(box.dataset.set), tall, low: own[own.length-1].low, small: own.some(o => o.small)}); });
}
