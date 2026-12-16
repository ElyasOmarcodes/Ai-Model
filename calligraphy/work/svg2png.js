// node svg2png.js in.svg out.png size
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => { const [i, o, n] = process.argv.slice(2); const N = +n;
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: N, height: N } });
  await p.setContent(`<html><body style="margin:0;background:transparent"><img src="data:image/svg+xml;base64,${fs.readFileSync(i).toString('base64')}" style="width:${N}px;height:${N}px;display:block"></body></html>`);
  await p.waitForTimeout(500); await p.screenshot({ path: o, omitBackground: true }); await b.close(); })();
