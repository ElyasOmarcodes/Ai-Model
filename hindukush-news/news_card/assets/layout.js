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
    const s = getComputedStyle(e), m = ink(e.textContent, s, parseFloat(s.fontSize)), way = e.dataset.ink;
    const shift = way == 'left' ? m.width/2-m.left : way == 'right' ? m.right-m.width/2 : (m.right-m.left)/2;
    e.style.transform = `translateX(${shift}px)`; });
  document.querySelectorAll('[data-shrink]').forEach(e => {
    let size = parseFloat(getComputedStyle(e).fontSize);
    while (e.scrollWidth > e.clientWidth+1 && size > 15) e.style.fontSize = (size -= .5)+'px'; });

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
    const width = (i, j) => cache[i*99+j] ??= ink(text(i, j), style, 100).width/100;
    const col = box.parentElement, others = [...col.children].filter(e => e != box), gap = parseFloat(getComputedStyle(col).rowGap) || 0;
    const W = col.clientWidth, H = o.room-others.reduce((s, e) => s+e.offsetHeight+gap, 0);
    let best = null;
    const look = (cuts, from) => {
      const all = [...cuts, n], k = all.length, w = all.map((b, i) => width(i ? all[i-1] : 0, b)), long = Math.max(...w);
      const size = Math.min(o.size, W/long, H/((k-1)*o.leading+1));
      let cost = 5*(1-size/o.size)+.05*k;
      w.forEach((v, i) => { const lack = 1-v/long; cost += (i == k-1 ? .35 : 1)*lack*lack*1.6; });
      if (k > 1 && w[k-1]/long < .34) cost += .3;            // a last line of one short word
      if (k > 1 && w[0]/long < .5) cost += .25;
      cuts.forEach(c => { const a = o.words[c-1], b = o.words[c]; cost += a.end ? -9 : a.cut ?? 0;
        if (a.strong && b.strong && a.run == b.run) cost += .25; });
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
      row.style.transform = `translateX(${rtl ? m.right : -m.left}px)`;
      box.append(row); });
    let above = -((leading-1)/2+.115)*size, below = -((leading+1)/2-.955)*size;            // the column counts from the top of the letters to the baseline
    if (o.strips) {                                        // every line stands on its own strip; strips that touch become one shape with round corners
      const p = o.strips, W = box.clientWidth, high = leading*size, last = rows.length-1;
      const m = rows.map(([a, b]) => ink(text(a, b), style, size)), edges = m.map(v => v.width-v.left-v.right+2*p.pad);
      for (let t = 0; t < 3; t++) edges.slice(1).forEach((_, i) => { if (Math.abs(edges[i]-edges[i+1]) < 2*p.r+10) edges[i] = edges[i+1] = Math.max(edges[i], edges[i+1]); });
      const base = i => (i+.5)*high+.315*size, top = i => base(i)-Math.max(m[i].up, .74*size)-p.air, end = i => base(i)+Math.max(m[i].down, .3*size)+p.air*.8;
      const Y = [top(0)];                                    // where one strip ends and the next begins: beside every dot that reaches out of its line, never through it
      for (let i = 0; i < last; i++) { const half = base(i)+.55*high-.2*size; Y.push(edges[i] > edges[i+1] ? Math.max(half, end(i)) : edges[i] < edges[i+1] ? Math.min(half, top(i+1)) : half); }
      Y.push(end(last));
      above = -Y[0]; below = Y[last+1]-high*rows.length;
      const X = d => rtl ? W+p.pad-d : d-p.pad, pts = [[X(0), Y[0]]];
      edges.forEach((w, i) => pts.push([X(w), Y[i]], [X(w), Y[i+1]]));
      pts.push([X(0), Y[last+1]]);
      const q = pts.filter((v, i) => { const l = pts[(i+pts.length-1) % pts.length]; return Math.hypot(v[0]-l[0], v[1]-l[1]) > .01; });
      const c = q.filter((v, i) => { const a = q[(i+q.length-1) % q.length], b = q[(i+1) % q.length]; return !(Math.abs(a[0]-v[0]) < .01 && Math.abs(b[0]-v[0]) < .01); });
      const toward = (a, b, d) => { const l = Math.hypot(b[0]-a[0], b[1]-a[1]), t = Math.min(d, l/2)/l; return [a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t]; };
      const d = c.map((v, i) => { const a = toward(v, c[(i+c.length-1) % c.length], p.r), b = toward(v, c[(i+1) % c.length], p.r);
        return `${i ? 'L' : 'M'}${a}Q${v} ${b}`; }).join('')+'Z';
      box.style.position = 'relative';
      box.insertAdjacentHTML('afterbegin', `<svg width="${W}" height="${high*rows.length}" style="position:absolute;left:0;top:0;overflow:visible;z-index:-1;filter:drop-shadow(0 10px 18px rgba(0,10,32,.34))"><path d="${d}" fill="${p.fill}" stroke="#8FB2FF" stroke-opacity="${p.edge}" stroke-width="1.5"/></svg>`);
    }
    box.style.marginTop = above+'px'; box.style.marginBottom = below+'px';
    const all = [...col.children], tall = all.reduce((s, e) => { const c = getComputedStyle(e); return s+e.offsetHeight+parseFloat(c.marginTop)+parseFloat(c.marginBottom); }, gap*(all.length-1));
    box.dataset.set = JSON.stringify({size, lines: rows.length, leading, tall, small: best.size < o.least});
  });
}
