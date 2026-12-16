// Renders brand/guidelines/index.html to one PNG per page and a PDF.
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + path.resolve('brand/guidelines/index.html'));
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(800);
  const els = await p.$$('.pg');
  for (let i = 0; i < els.length; i++)
    await els[i].screenshot({ path: `brand/guidelines/pages/page-${String(i + 1).padStart(2, '0')}.png` });
  await p.pdf({ path: 'brand/BunyanCode-Brand-Guidelines.pdf', width: '1920px', height: '1080px', printBackground: true });
  await b.close(); console.log(els.length);
})();
