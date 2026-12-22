// node work/render.js [scale=2] [filter]  -> launch/output/{png,jpg}
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const scale = +(process.argv[2] || 2), filt = process.argv[3] || '';
  const dir = path.join(__dirname, 'html'), out = path.join(__dirname, '..', 'output');
  for (const d of ['png', 'jpg']) fs.mkdirSync(path.join(out, d), { recursive: true });
  const b = await chromium.launch();
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.html') && f.includes(filt)).sort()) {
    const s = fs.readFileSync(path.join(dir, f), 'utf8');
    const w = +(s.match(/--w:(\d+)px/) || [0, 1080])[1], h = +(s.match(/--h:(\d+)px/) || [0, 1350])[1];
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: scale });
    await p.goto('file://' + path.join(dir, f), { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    const n = f.replace('.html', '');
    await p.screenshot({ path: path.join(out, 'png', n + '.png') });
    await p.screenshot({ path: path.join(out, 'jpg', n + '.jpg'), type: 'jpeg', quality: 95 });
    await p.close(); console.log(n, w * scale + 'x' + h * scale);
  }
  await b.close();
})();
