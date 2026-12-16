// node render_cover.js <out.png> [dpi=300] [onlyLayerId] [showGuides]
// Renders cover/cover.html at print resolution. With onlyLayerId, every other layer is hidden (transparent PNG layer for PSD).
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [out, dpi = '300', only = '', guides = ''] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 820 }, deviceScaleFactor: (+dpi) / 96 });
  await p.goto('file://' + path.resolve(__dirname, '../cover/' + (process.env.COVER || 'cover.html')));
  await p.evaluate(async ([only, guides]) => {
    const L = [...document.querySelectorAll('.L')];
    if (only) L.forEach(e => e.style.display = e.id === only ? 'block' : 'none');
    if (guides) document.getElementById('guides').style.display = 'block';
    await document.fonts.ready;
    await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
  }, [only, guides]);
  await p.waitForTimeout(1500);
  const box = await p.evaluate(() => { const r = document.body.getBoundingClientRect(); return { w: r.width, h: r.height }; });
  await p.screenshot({ path: out, omitBackground: true, clip: { x: 0, y: 0, width: box.w, height: box.h } });
  if (process.env.PDF) { const S = require('./spec.json'); const W = 2*S.bleed + 2*S.trim_w + S.spine, H = 2*S.bleed + S.trim_h;
    await p.pdf({ path: process.env.PDF, width: W + 'mm', height: H + 'mm', printBackground: true, pageRanges: '1' }); }
  await b.close();
})();
