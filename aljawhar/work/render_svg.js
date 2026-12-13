// node render_svg.js <svg> <out.png> <width> [hideIds,comma] [onlyIds,comma] [opaque]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [inp, out, w, hide, only, opaque] = process.argv.slice(2);
  const W = +w, scale = W / 1024;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1024, height: 1280 }, deviceScaleFactor: scale });
  await p.goto('file://' + path.resolve(inp));
  await p.evaluate(async ([hide, only]) => {
    const svg = document.documentElement;
    const groups = [...svg.children].filter(e => e.tagName === 'g' && e.id);
    if (only) { const keep = only.split(','); groups.forEach(g => { if (!keep.includes(g.id)) g.style.display = 'none'; }); }
    if (hide) hide.split(',').forEach(id => { const e = document.getElementById(id); if (e) e.style.display = 'none'; });
    await document.fonts.ready;
  }, [hide || '', only || '']);
  await p.waitForTimeout(300);
  await p.screenshot({ path: out, omitBackground: opaque !== 'opaque', clip: { x: 0, y: 0, width: 1024, height: 1280 } });
  await b.close();
})();
