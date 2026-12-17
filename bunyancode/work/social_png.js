// Renders social/svg/*.svg to social/png/*.png at their exact size (node work/social_png.js [scale])
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const scale = +(process.argv[2] || 1); const dir = path.resolve('social/svg'), out = path.resolve(scale > 1 ? 'social/png@2x' : 'social/png');
  fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch();
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.svg'))) {
    const s = fs.readFileSync(path.join(dir, f), 'utf8'); const [, w, h] = s.match(/width="([\d.]+)" height="([\d.]+)"/).map(Number);
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: scale });
    await p.goto('file://' + path.join(dir, f)); await p.waitForTimeout(150);
    await p.screenshot({ path: path.join(out, f.replace('.svg', scale > 1 ? `@${scale}x.png` : '.png')) }); await p.close();
  }
  await b.close();
})();
