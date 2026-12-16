// node render.js <svg|html> <out.png> <outWidth>  — renders at the file's own width/height, transparent background
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [inp, out, w] = process.argv.slice(2);
  const b = await chromium.launch(); const p0 = await b.newPage();
  await p0.goto('file://' + path.resolve(inp));
  const sz = await p0.evaluate(() => { const r = document.documentElement.getBoundingClientRect(); const s=document.documentElement;
    return { w: +(s.getAttribute('width')||r.width), h: +(s.getAttribute('height')||r.height) }; });
  await p0.close();
  const p = await b.newPage({ viewport: { width: Math.round(sz.w), height: Math.round(sz.h) }, deviceScaleFactor: (+w || sz.w) / sz.w });
  await p.goto('file://' + path.resolve(inp)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
  await p.screenshot({ path: out, omitBackground: true }); await b.close();
})();
