// Exports brand/assets/assets.html: card and letterhead as PNG and as print PDF (card 91x61 mm incl. 3 mm bleed, letterhead A4).
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const url = 'file://' + path.resolve('brand/assets/assets.html');
  const p = await b.newPage({ viewport: { width: 1200, height: 1000 }, deviceScaleFactor: 2 });
  await p.goto(url); await p.evaluate(() => document.fonts.ready);
  for (const id of ['card-front', 'card-back', 'letterhead']) await (await p.$('#' + id)).screenshot({ path: `brand/assets/${id}.png` });
  const pdf = async (file, hide, zoom, w, h, pages) => {
    const q = await b.newPage(); await q.goto(url); await q.evaluate(() => document.fonts.ready);
    await q.addStyleTag({ content: `${hide}{display:none!important} body{background:none} .a{margin:0;zoom:${zoom};break-after:page} @page{size:${w} ${h};margin:0}` });
    await q.pdf({ path: 'brand/assets/' + file, width: w, height: h, printBackground: true, pageRanges: pages }); await q.close();
  };
  await pdf('business-card-print.pdf', '#letterhead', .3149, '91mm', '61mm', '1-2');
  await pdf('letterhead-A4.pdf', '#card-front,#card-back', 1, '210mm', '297mm', '1');
  await b.close();
})();
