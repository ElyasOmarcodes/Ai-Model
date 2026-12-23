// node shot.js in.html outPrefix  -> prefix-bg.png, prefix-fg.png (transparent), prefix.json (glass shapes)
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [,, inp, out] = process.argv; const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
  await p.goto('file://' + inp); await p.evaluate(() => document.fonts.ready);
  const g = await p.evaluate(() => [...document.querySelectorAll('[data-glass]')].map(e => { const r = e.getBoundingClientRect();
    return Object.assign({ x: r.x, y: r.y, w: r.width, h: r.height, r: Math.min(parseFloat(getComputedStyle(e).borderTopLeftRadius) || 0, r.height / 2, r.width / 2) }, JSON.parse(e.dataset.glass || '{}')); }));
  fs.writeFileSync(out + '.json', JSON.stringify(g));
  await p.evaluate(() => { document.getElementById('fg').style.display = 'none'; }); await p.screenshot({ path: out + '-bg.png' });
  await p.evaluate(() => { document.getElementById('fg').style.display = ''; document.getElementById('bg').style.display = 'none'; document.documentElement.style.background = document.body.style.background = 'transparent'; });
  await p.screenshot({ path: out + '-fg.png', omitBackground: true }); await b.close();
})();
