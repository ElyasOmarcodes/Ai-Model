// usage: node render.js in.svg out.png width [bg]
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [inp, out, w, bg] = process.argv.slice(2);
  const svg = fs.readFileSync(inp, 'utf8');
  const vb = svg.match(/viewBox="([^"]+)"/)[1].split(/[ ,]+/).map(Number);
  const W = +w, H = Math.round(W * vb[3] / vb[2]);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  const s = svg.replace(/<svg([^>]*?) width="[^"]*" height="[^"]*"/, `<svg$1 width="${W}" height="${H}"`);
  await p.setContent(`<html><body style="margin:0;background:${bg||'transparent'}">${s}</body></html>`);
  await p.screenshot({ path: out, omitBackground: !bg, clip: { x: 0, y: 0, width: W, height: H } });
  await b.close();
})();
