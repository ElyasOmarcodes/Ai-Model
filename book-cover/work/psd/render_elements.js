// node render_elements.js <html> <outDir>
// Renders every element with an id (except the .L layer wrappers) alone on a transparent page at 300 dpi,
// and measures geometry for the PSD builder: bounding boxes, path CTMs, text runs and baselines.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const DPI = 300;
// per-element overrides so the PSD layer holds the raw pixels; opacity / blend / mask / effects are set on the layer instead
const OVERRIDE = {
  'bg-pat-front': 'opacity:1 !important;mask:none !important', 'bg-pat-back': 'opacity:1 !important;mask:none !important',
  'f-band-pat': 'opacity:1 !important;mix-blend-mode:normal !important',
  'f-hero': 'filter:none !important', 'f-tag': 'opacity:1 !important',
  'b-wm': 'opacity:1 !important', 'b-publine': 'opacity:1 !important',
};
(async () => {
  const [html, outDir] = process.argv.slice(2);
  fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 820 }, deviceScaleFactor: DPI / 96 });
  await p.goto('file://' + path.resolve(html));
  await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => {}))); });
  await p.waitForTimeout(1200);
  const ids = await p.evaluate(() => [...document.querySelectorAll('[id]')].filter(e => !e.classList.contains('L') && e.closest('#guides') == null
      && !['gz','f1','m1','f2','band','mF','gF','mB','gB'].includes(e.id)).map(e => e.id));
  const box = await p.evaluate(() => { const r = document.body.getBoundingClientRect(); return { w: r.width, h: r.height }; });
  for (const id of ids) {
    await p.evaluate(([id, ov]) => {
      let st = document.getElementById('__iso'); if (!st) { st = document.createElement('style'); st.id = '__iso'; document.head.appendChild(st); }
      st.textContent = `body *{visibility:hidden !important} #${id}, #${id} *{visibility:visible !important} #${id} [id]{visibility:hidden !important}
        #${id} [id] *{visibility:hidden !important} defs, defs *{visibility:visible !important} #${id}{${ov || ''}}`;
    }, [id, OVERRIDE[id]]);
    await p.waitForTimeout(60);
    await p.screenshot({ path: path.join(outDir, id + '.png'), omitBackground: true, clip: { x: 0, y: 0, width: box.w, height: box.h } });
  }
  await p.evaluate(() => document.getElementById('__iso').remove());
  // ---- measurements (CSS px) ----
  const M = await p.evaluate((ids) => {
    const out = {};
    const rect = r => ({ x: r.left, y: r.top, w: r.width, h: r.height });
    for (const id of ids) {
      const e = document.getElementById(id); const cs = getComputedStyle(e);
      const o = { tag: e.tagName.toLowerCase(), rect: rect(e.getBoundingClientRect()) };
      if (o.tag === 'path') {
        const m = e.getScreenCTM(); o.ctm = [m.a, m.b, m.c, m.d, m.e, m.f]; o.d = e.getAttribute('d'); o.fill = getComputedStyle(e).fill;
      } else if (o.tag === 'rect') {
        o.fill = e.getAttribute('fill');
      } else {
        o.bg = cs.backgroundImage !== 'none' ? cs.backgroundImage : cs.backgroundColor; o.radius = cs.borderTopLeftRadius;
        // text runs: text nodes not inside a nested element that has its own id
        const runs = [];
        const walk = n => {
          for (const c of n.childNodes) {
            if (c.nodeType === 3) { const t = c.textContent.replace(/\s+/g, ' '); if (t) { const s = getComputedStyle(c.parentElement);
              runs.push({ t, family: s.fontFamily, weight: s.fontWeight, size: parseFloat(s.fontSize), color: s.color, lh: s.lineHeight, ls: s.letterSpacing }); } }
            else if (c.nodeType === 1) { if (c.tagName === 'BR') runs.push({ t: '\r' }); else if (!c.id && getComputedStyle(c).display !== 'none') walk(c); }
          }
        };
        walk(e);
        if (runs.some(r => r.t !== '\r' && r.t.trim())) {
          o.runs = runs; o.align = cs.textAlign; o.alignLast = cs.textAlignLast; o.lineHeight = cs.lineHeight; o.fontSize = parseFloat(cs.fontSize);
          const mk = () => { const s = document.createElement('span'); s.style.cssText = 'display:inline-block;width:0;height:0;vertical-align:baseline'; return s; };
          const a = mk(), z = mk(); e.insertBefore(a, e.firstChild); e.appendChild(z);
          const ra = a.getBoundingClientRect(), rz = z.getBoundingClientRect();
          o.mStart = { x: ra.left, y: ra.top }; o.mEnd = { x: rz.left, y: rz.top };
          // content box (without padding) for paragraph text
          const r = e.getBoundingClientRect(); o.content = rect(r);
          a.remove(); z.remove();
        }
      }
      out[id] = o;
    }
    return out;
  }, ids);
  fs.writeFileSync(path.join(outDir, 'measure.json'), JSON.stringify({ cssW: box.w, cssH: box.h, scale: DPI / 96, ids, M }, null, 1));
  await b.close();
  console.log('rendered', ids.length, 'elements');
})();
