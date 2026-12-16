// Exports brand/assets/assets.html blocks to PNG (2x) and the business card to a print PDF (91x61mm incl. 3mm bleed).
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const url = 'file://' + path.resolve('brand/assets/assets.html');
  const p = await b.newPage({ viewport: { width: 1700, height: 1000 }, deviceScaleFactor: 2 });
  await p.goto(url); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(600);
  for (const id of ['cover', 'profile', 'post', 'card-front', 'card-back'])
    await (await p.$('#' + id)).screenshot({ path: `brand/assets/${id}.png` });
  // print PDF: one card side per page
  const q = await b.newPage(); await q.goto(url); await q.evaluate(() => document.fonts.ready);
  await q.addStyleTag({ content: '#cover,#profile,#post{display:none!important} body{background:none} .a{margin:0;zoom:.3149;page-break-after:always} @page{size:91mm 61mm;margin:0}' });
  await q.waitForTimeout(500);
  await q.pdf({ path: 'brand/assets/business-card-print.pdf', width: '91mm', height: '61mm', printBackground: true, pageRanges: '1-2' });
  await b.close();
})();
