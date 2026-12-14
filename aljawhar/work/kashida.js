// Justify Arabic lines with kashida (tatweel) to a target width, measured with the real font in Chromium.
// usage: node kashida.js '<json lines>' width fontSize weight
const { chromium } = require('playwright');
(async () => {
  const [linesJson, W, size, weight] = process.argv.slice(2);
  const lines = JSON.parse(linesJson);
  const b = await chromium.launch(); const p = await b.newPage();
  await p.setContent(`<style>@font-face{font-family:R;src:url("file:///home/user/Ai-Model/aljawhar/template/fonts/ReadexPro[HEXP,wght].ttf");font-weight:160 700}
    span{font-family:R;font-weight:${weight};font-size:${size}px;white-space:pre;direction:rtl;word-spacing:-4px}</style><span id=s></span>`);
  await p.evaluate(() => document.fonts.ready);
  const out = await p.evaluate(async ([lines, W]) => {
    const s = document.getElementById('s');
    const width = t => { s.textContent = t; return s.getBoundingClientRect().width; };
    const nonJoin = new Set('اأإآدذرزوؤةىءـ');
    const isAr = c => /[ؠ-ي]/.test(c);
    return lines.map(line => {
      let chars = [...line];
      // candidate slots: per word, joining positions from the end (classical kashida goes near word end)
      const words = []; let cur = [];
      chars.forEach((c, i) => { if (c === ' ') { if (cur.length) words.push(cur); cur = []; } else cur.push(i); });
      if (cur.length) words.push(cur);
      const slots = words.map(w => w.filter((i, k) => k < w.length - 1 && isAr(chars[i]) && !nonJoin.has(chars[i]) && isAr(chars[w[k + 1]])).reverse());
      const count = new Map();
      const build = () => chars.map((c, i) => c + 'ـ'.repeat(count.get(i) || 0)).join('');
      let guard = 0;
      while (width(build()) < W && guard++ < 400) {
        // add one kashida to the word with fewest so far (spread evenly), at its last joining slot
        let best = null, bestN = 1e9;
        slots.forEach(sl => { if (!sl.length) return; const n = sl.reduce((a, i) => a + (count.get(i) || 0), 0); if (n < bestN) { bestN = n; best = sl; } });
        if (!best) break;
        const i = best[0]; count.set(i, (count.get(i) || 0) + 1);
        if (width(build()) > W) { count.set(i, count.get(i) - 1); break; }
      }
      return { text: build(), width: width(build()) };
    });
  }, [lines, +W]);
  console.log(JSON.stringify(out)); await b.close();
})();
