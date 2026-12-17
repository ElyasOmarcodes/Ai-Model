// node svg2png.js in.svg out.png width   (keeps aspect ratio, transparent)
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const [i, o, n] = process.argv.slice(2); const s = fs.readFileSync(i, 'utf8');
  const [, w, h] = s.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/).map(Number); const W = +n, H = Math.round(W * h / w);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.setContent(`<html><body style="margin:0;background:transparent"><img src="data:image/svg+xml;base64,${Buffer.from(s).toString('base64')}" style="width:${W}px;height:${H}px;display:block"></body></html>`);
  await p.waitForTimeout(500); await p.screenshot({ path: o, omitBackground: true }); await b.close(); })();
