// node build_psd_v2.js <elementsDir> <composite.png> <guides.png> <out.psd>
// Builds a fully layered, editable PSD for cover v2 with ag-psd:
//   real text layers (Qomra / Scheherazade), vector shape layers (title glyphs, band, boxes, circles),
//   gradient fills, layer masks, a drop-shadow effect, blend modes, groups, guides and 300 ppi.
// Pixel previews of every layer come from render_elements.js (Chromium), so the file opens looking exactly like the PNG.
const fs = require('fs'); const path = require('path'); const { PNG } = require('pngjs');
const { writePsdBuffer } = require('ag-psd');
const [elDir, compPath, guidesPath, outPath] = process.argv.slice(2);
const spec = require('../spec.json');
const Mx = JSON.parse(fs.readFileSync(path.join(elDir, 'measure.json')));
const M = Mx.M, K = Mx.scale;                     // CSS px -> document px (300 dpi)
const MM = 300 / 25.4;
const C = spec.palette || { main: '#9B1B20', main2: '#C2272D', deep: '#5E0D11', ink: '#2E2623', paper: '#F7F2EA', line: '#CBB89B' };
const hex = h => ({ r: parseInt(h.slice(1, 3), 16), g: parseInt(h.slice(3, 5), 16), b: parseInt(h.slice(5, 7), 16) });
const rgb = s => { const m = s.match(/[\d.]+/g).map(Number); return { r: m[0], g: m[1], b: m[2] }; };

const comp = PNG.sync.read(fs.readFileSync(compPath));
const DW = comp.width, DH = comp.height;

// ---------- pixels ----------
function readFull(file) {
  const p = PNG.sync.read(fs.readFileSync(file));
  if (p.width === DW && p.height === DH) return p;
  const o = new PNG({ width: DW, height: DH });          // pad / crop to document size
  for (let y = 0; y < Math.min(DH, p.height); y++) p.data.copy(o.data, y * DW * 4, y * p.width * 4, y * p.width * 4 + Math.min(DW, p.width) * 4);
  return o;
}
function crop(p) {
  let x0 = DW, y0 = DH, x1 = -1, y1 = -1;
  for (let y = 0; y < DH; y++) for (let x = 0; x < DW; x++) if (p.data[(y * DW + x) * 4 + 3]) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  if (x1 < 0) return null;
  const w = x1 - x0 + 1, h = y1 - y0 + 1, d = new Uint8ClampedArray(w * h * 4);
  for (let y = 0; y < h; y++) d.set(p.data.subarray(((y0 + y) * DW + x0) * 4, ((y0 + y) * DW + x0 + w) * 4), y * w * 4);
  return { left: x0, top: y0, right: x0 + w, bottom: y0 + h, imageData: { width: w, height: h, data: d } };
}
const px = id => crop(readFull(path.join(elDir, id + '.png')));

// ---------- vector paths ----------
const corner = (x, y) => ({ linked: false, points: [x, y, x, y, x, y] });
const rectPath = (x, y, w, h) => ({ paths: [{ open: false, operation: 'combine', fillRule: 'non-zero', knots: [corner(x, y), corner(x + w, y), corner(x + w, y + h), corner(x, y + h)] }] });
function roundRectPath(x, y, w, h, r) {
  const k = 0.5523 * r, X = x + w, Y = y + h;
  const kn = (ix, iy, ax, ay, ox, oy) => ({ linked: true, points: [ix, iy, ax, ay, ox, oy] });
  return { paths: [{ open: false, operation: 'combine', fillRule: 'non-zero', knots: [
    kn(x + r - k, y, x + r, y, x + r, y), kn(X - r, y, X - r, y, X - r + k, y),
    kn(X, y + r - k, X, y + r, X, y + r), kn(X, Y - r, X, Y - r, X, Y - r + k),
    kn(X - r + k, Y, X - r, Y, X - r, Y), kn(x + r, Y, x + r, Y, x + r - k, Y),
    kn(x, Y - r + k, x, Y - r, x, Y - r), kn(x, y + r, x, y + r, x, y + r - k)] }] };
}
function ellipsePath(cx, cy, rx, ry) {
  const kx = 0.5523 * rx, ky = 0.5523 * ry;
  return { paths: [{ open: false, operation: 'combine', fillRule: 'non-zero', knots: [
    { linked: true, points: [cx - kx, cy - ry, cx, cy - ry, cx + kx, cy - ry] }, { linked: true, points: [cx + rx, cy - ky, cx + rx, cy, cx + rx, cy + ky] },
    { linked: true, points: [cx + kx, cy + ry, cx, cy + ry, cx - kx, cy + ry] }, { linked: true, points: [cx - rx, cy + ky, cx - rx, cy, cx - rx, cy - ky] }] }] };
}
// SVG path (M L H V C Z, absolute + relative) -> Photoshop bezier knots, through the element's screen CTM
function svgToPaths(d, ctm) {
  const T = (x, y) => [(ctm[0] * x + ctm[2] * y + ctm[4]) * K, (ctm[1] * x + ctm[3] * y + ctm[5]) * K];
  const tok = d.match(/[a-zA-Z]|-?\d*\.?\d+(?:e-?\d+)?/g); let i = 0, cmd = '', cx = 0, cy = 0, sx = 0, sy = 0;
  const subs = []; let cur = null;
  const num = () => parseFloat(tok[i++]);
  const start = (x, y) => { cur = { pts: [{ in: [x, y], a: [x, y], out: [x, y] }] }; subs.push(cur); sx = x; sy = y; };
  const lineTo = (x, y) => cur.pts.push({ in: [x, y], a: [x, y], out: [x, y] });
  const curveTo = (x1, y1, x2, y2, x, y) => { cur.pts[cur.pts.length - 1].out = [x1, y1]; cur.pts.push({ in: [x2, y2], a: [x, y], out: [x, y] }); };
  while (i < tok.length) {
    if (/[a-zA-Z]/.test(tok[i])) cmd = tok[i++];
    const rel = cmd === cmd.toLowerCase(), c = cmd.toUpperCase();
    if (c === 'Z') { const f = cur.pts[0], l = cur.pts[cur.pts.length - 1];
      if (cur.pts.length > 1 && Math.hypot(f.a[0] - l.a[0], f.a[1] - l.a[1]) < 1e-6) { f.in = l.in; cur.pts.pop(); }
      cx = sx; cy = sy; cur = null; continue; }
    if (c === 'M') { let x = num(), y = num(); if (rel) { x += cx; y += cy; } start(x, y); cx = x; cy = y; cmd = rel ? 'l' : 'L'; continue; }
    if (!cur) start(cx, cy);
    if (c === 'L') { let x = num(), y = num(); if (rel) { x += cx; y += cy; } lineTo(x, y); cx = x; cy = y; }
    else if (c === 'H') { let x = num(); if (rel) x += cx; lineTo(x, cy); cx = x; }
    else if (c === 'V') { let y = num(); if (rel) y += cy; lineTo(cx, y); cy = y; }
    else if (c === 'C') { let a = [num(), num(), num(), num(), num(), num()]; if (rel) a = a.map((v, j) => v + (j % 2 ? cy : cx)); curveTo(...a); cx = a[4]; cy = a[5]; }
    else throw new Error('unsupported path command ' + cmd);
  }
  // to document px + polygon samples for winding / containment
  const comps = subs.map(s => {
    const knots = s.pts.map(p => ({ linked: false, points: [...T(...p.in), ...T(...p.a), ...T(...p.out)] }));
    const poly = [];
    for (let j = 0; j < knots.length; j++) {
      const A = knots[j].points, B = knots[(j + 1) % knots.length].points;
      for (let t = 0; t < 1; t += 1 / 8) { const u = 1 - t;
        poly.push([u*u*u*A[2] + 3*u*u*t*A[4] + 3*u*t*t*B[0] + t*t*t*B[2], u*u*u*A[3] + 3*u*u*t*A[5] + 3*u*t*t*B[1] + t*t*t*B[3]]); }
    }
    let area = 0; for (let j = 0; j < poly.length; j++) { const p = poly[j], q = poly[(j + 1) % poly.length]; area += p[0] * q[1] - q[0] * p[1]; }
    return { knots, poly, area: area / 2 };
  });
  const inside = (pt, poly) => { let c = false; for (let a = 0, b = poly.length - 1; a < poly.length; b = a++) {
    const [xi, yi] = poly[a], [xj, yj] = poly[b]; if ((yi > pt[1]) !== (yj > pt[1]) && pt[0] < (xj - xi) * (pt[1] - yi) / (yj - yi) + xi) c = !c; } return c; };
  const big = comps.reduce((m, c) => Math.abs(c.area) > Math.abs(m.area) ? c : m, comps[0]);
  const outerSign = Math.sign(big.area);
  // a contour is a hole if it winds against the outer contours AND lies inside an outer contour
  comps.forEach(c => {
    c.parent = null;
    if (Math.sign(c.area) !== outerSign) {
      let best = null; for (const o of comps) if (o !== c && Math.sign(o.area) === outerSign && inside(c.poly[0], o.poly) && (!best || Math.abs(o.area) < Math.abs(best.area))) best = o;
      c.parent = best;
    }
  });
  const order = [];
  const outers = comps.filter(c => !c.parent);
  const overlaps = (a, b) => a.poly.some(pt => inside(pt, b.poly)) || b.poly.some(pt => inside(pt, a.poly));
  outers.forEach(o => {
    order.push({ c: o, op: 'combine' });
    const hs = comps.filter(h => h.parent === o); hs.forEach(h => order.push({ c: h, op: 'subtract' }));
    // a hole must not cut other shapes that pass through it (e.g. the ر stroke through the ring of ړ): add them back
    if (hs.length) outers.forEach(x => { if (x !== o && !comps.some(h => h.parent === x) && hs.some(h => overlaps(x, h))) order.push({ c: x, op: 'combine' }); });
  });
  return { paths: order.map(({ c, op }) => ({ open: false, operation: op, fillRule: 'non-zero', knots: c.knots })), holes: order.filter(o => o.op === 'subtract').length };
}

// ---------- fills ----------
const solid = h => ({ type: 'color', color: typeof h === 'string' ? hex(h) : h });
const grad = (stops, angle, opac) => ({ type: 'solid', name: 'Custom', style: 'linear', angle, scale: 1, align: true, reverse: false, dither: false,
  colorStops: stops.map(([c, l]) => ({ color: hex(c), location: l, midpoint: 0.5 })),
  opacityStops: opac || [{ opacity: 1, location: 0, midpoint: 0.5 }, { opacity: 1, location: 1, midpoint: 0.5 }] });
// Photoshop angle 90 = first stop at the bottom; CSS/SVG band runs deep (top) -> main (60%) -> main2 (bottom)
const bandGrad = () => grad([[C.main2, 0], [C.main, 0.4], [C.deep, 1]], 90);
const R = id => { const r = M[id].rect; return { x: r.x * K, y: r.y * K, w: r.w * K, h: r.h * K }; };

function shapeLayer(id, name, vectorMask, fill, extra = {}) {
  const p = px(id); return { name, ...p, vectorMask, vectorFill: fill, vectorStroke: { strokeEnabled: false, fillEnabled: true }, ...extra };
}
function rasterLayer(id, name, extra = {}) { return { name, ...px(id), ...extra }; }

// ---------- text ----------
const FONTS = { 'Qomra|300': 'itfQomraArabic-Light', 'Qomra|400': 'itfQomraArabic-Regular', 'Qomra|500': 'itfQomraArabic-Medium',
  'Qomra|700': 'itfQomraArabic-Bold', 'Qomra|900': 'itfQomraArabic-Black', 'Ayah|700': 'ScheherazadeNew-Bold' };
function textLayer(id, name, opts = {}) {
  const m = M[id];
  // runs -> trimmed string + style runs
  let runs = m.runs.map(r => ({ ...r }));
  while (runs.length && runs[0].t !== '\r' && !(runs[0].t = runs[0].t.replace(/^\s+/, ''))) runs.shift();
  while (runs.length && runs[runs.length - 1].t !== '\r' && !(runs[runs.length - 1].t = runs[runs.length - 1].t.replace(/\s+$/, ''))) runs.pop();
  runs.forEach((r, j) => { if (r.t === '\r') { if (runs[j - 1]) runs[j - 1].t = runs[j - 1].t.replace(/\s+$/, ''); if (runs[j + 1]) runs[j + 1].t = runs[j + 1].t.replace(/^\s+/, ''); } });
  runs = runs.filter(r => r.t.length);
  const base = runs.find(r => r.family);
  const st = r => {
    const s = r.family ? r : base; const font = FONTS[s.family.replace(/["']/g, '').split(',')[0].trim() + '|' + s.weight];
    if (!font) throw new Error('no font for ' + s.family + ' ' + s.weight);
    const o = { font: { name: font }, fontSize: s.size * K, fillColor: rgb(s.color), autoKerning: true, ligatures: true, kashida: 0 };
    const ls = parseFloat(s.ls); if (ls) o.tracking = Math.round(ls / s.size * 1000);
    if (opts.leading) { o.autoLeading = false; o.leading = opts.leading; }
    return o;
  };
  const text = runs.map(r => r.t).join('');
  const styleRuns = runs.map(r => ({ length: r.t.length, style: st(r) }));
  const t = { text, antiAlias: 'smooth', style: st(base), styleRuns, paragraphStyle: { justification: opts.just || 'center', autoHyphenate: false } };
  // anchor: baseline of the first line; x by justification
  const a = m.mStart, z = m.mEnd; let ax, ay;
  const rotated = Math.abs(a.x - z.x) < 0.01 && Math.abs(a.y - z.y) > 0.5;
  if (opts.box) {
    const c = m.content, lh = parseFloat(m.lineHeight), fs_ = m.fontSize;
    const half = (lh - fs_ * 1.4) / 2;                       // CSS half-leading vs Photoshop "ascent" first baseline
    t.shapeType = 'box'; t.transform = [1, 0, 0, 1, c.x * K, (c.y + half) * K]; t.boxBounds = [0, 0, c.w * K, (c.h + 40) * K];
  } else {
    if (rotated) { ax = a.x; ay = (a.y + z.y) / 2; t.transform = [0, 1, -1, 0, ax * K, ay * K]; }
    else {
      ay = a.y;
      if (opts.just === 'right') ax = Math.max(a.x, z.x);
      else if (opts.multiline) ax = m.content.x + m.content.w / 2;
      else ax = (a.x + z.x) / 2;
      t.transform = [1, 0, 0, 1, ax * K, ay * K];
    }
    t.shapeType = 'point';
  }
  return { name, ...px(id), text: t, ...opts.extra };
}

// ---------- masks ----------
function radialMask(layer, cxmm, cymm, rmm) {
  const w = layer.right - layer.left, h = layer.bottom - layer.top, d = new Uint8ClampedArray(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const dx = (layer.left + x) / MM - cxmm, dy = (layer.top + y) / MM - cymm;
    const v = Math.max(0, 1 - Math.hypot(dx, dy) / rmm) * 255, o = (y * w + x) * 4; d[o] = d[o + 1] = d[o + 2] = v; d[o + 3] = 255;
  }
  return { top: layer.top, left: layer.left, bottom: layer.bottom, right: layer.right, defaultColor: 0, imageData: { width: w, height: h, data: d } };
}

// ---------- document ----------
const B = spec.bleed, TW = spec.trim_w, SP = spec.spine, FX0 = B, BX0 = B + TW + SP, BX1 = BX0 + TW;
const full = id => { const p = readFull(path.join(elDir, id + '.png')); return { left: 0, top: 0, right: DW, bottom: DH, imageData: { width: DW, height: DH, data: new Uint8ClampedArray(p.data) } }; };

const patF = rasterLayer('bg-pat-front', 'نقش (مخ) · Pattern front', { opacity: 0.55 }); patF.mask = radialMask(patF, FX0, B, 120);
const patB = rasterLayer('bg-pat-back', 'نقش (شا) · Pattern back', { opacity: 0.5 }); patB.mask = radialMask(patB, BX1 + B, B, 95);

const title1 = svgToPaths(M['f-title-1'].d, M['f-title-1'].ctm), title2 = svgToPaths(M['f-title-2'].d, M['f-title-2'].ctm);
const sTitle = svgToPaths(M['s-title'].d, M['s-title'].ctm), bTitle = svgToPaths(M['b-title'].d, M['b-title'].ctm), quote = svgToPaths(M['b-quote'].d, M['b-quote'].ctm);
console.log('holes:', title1.holes, title2.holes, sTitle.holes, bTitle.holes, quote.holes);
const vm = p => ({ paths: p.paths });

const r = { band: R('f-band'), rule: R('f-rule'), sbg: R('s-bg'), box: R('b-box'), blogo: R('b-logo'), slogo: R('s-logo'), q1: R('b-qr1'), q2: R('b-qr2'), div: R('b-div') };
const lead = id => parseFloat(M[id].lineHeight) * K;

const children = [
  { name: 'شالید · Background', opened: false, children: [
    { name: 'کاغذ · Paper colour', ...full('bg-paper'), vectorFill: solid(C.paper) },
    patF, patB,
    rasterLayer('bg-shade', 'سیوری · Vignette'),
  ] },
  { name: 'مخ · FRONT', opened: true, children: [
    shapeLayer('f-band', 'سره پټۍ · Band', rectPath(r.band.x, r.band.y, r.band.w, r.band.h), bandGrad()),
    rasterLayer('f-band-pat', 'د پټۍ نقش · Band pattern', { opacity: 0.35, blendMode: 'screen' }),
    shapeLayer('f-rule', 'طلايي کرښه · Gold rule', rectPath(r.rule.x, r.rule.y, r.rule.w, r.rule.h), solid('#D9B46A')),
    rasterLayer('f-hero', 'انځور (څلی، قرآن، بوټونه، وسله) · Hero', { effects: { dropShadow: [{ enabled: true, present: true, showInDialog: true,
      color: { r: 60, g: 10, b: 10 }, blendMode: 'multiply', opacity: 0.35, angle: 90, useGlobalLight: false,
      distance: { units: 'Pixels', value: 1.2 * MM }, size: { units: 'Pixels', value: 1.6 * MM }, choke: { units: 'Pixels', value: 0 } }] } }),
    { name: 'عنوان · Title (vector)', opened: true, children: [
      shapeLayer('f-title-1', 'نړېدلي (شکل) · title word 1', vm(title1), solid(C.ink)),
      shapeLayer('f-title-2', 'څلي (شکل) · title word 2', vm(title2), solid(C.main)),
    ] },
    textLayer('f-sub', 'فرعي عنوان · Subtitle'),
    textLayer('f-author', 'ټولوونکی · Author'),
    textLayer('f-tag', 'د ګوټ لیکنه · Corner tag', { extra: { opacity: 0.85 } }),
  ] },
  { name: 'عطف · SPINE', opened: true, children: [
    shapeLayer('s-bg', 'د عطف رنګ · Spine colour', rectPath(r.sbg.x, r.sbg.y, r.sbg.w, r.sbg.h), bandGrad()),
    shapeLayer('s-title', 'عنوان (شکل) · Spine title', vm(sTitle), solid('#FFFFFF')),
    textLayer('s-sub', 'فرعي عنوان · Spine subtitle'),
    textLayer('s-author', 'ټولوونکی · Spine author'),
    shapeLayer('s-logo', 'د لوګو ځای · Logo circle', ellipsePath(r.slogo.x + r.slogo.w / 2, r.slogo.y + r.slogo.h / 2, r.slogo.w / 2, r.slogo.h / 2), solid('#FFFFFF')),
    textLayer('s-logo-t', 'لوګو متن · Logo text'),
  ] },
  { name: 'شا · BACK', opened: true, children: [
    rasterLayer('b-wm', 'کم رنګه انځور · Watermark', { opacity: 0.13 }),
    shapeLayer('b-quote', 'د نقل نښه · Quote mark', vm(quote), solid(C.main)),
    shapeLayer('b-title', 'عنوان (شکل) · Back title', vm(bTitle), solid(C.ink)),
    textLayer('b-ayah', 'آیت · Ayah (Al Imran 169)', { multiline: true, leading: lead('b-ayah') }),
    textLayer('b-ref', 'د آیت حواله · Reference'),
    shapeLayer('b-div', 'وېشونکې کرښه · Divider', rectPath(r.div.x, r.div.y, r.div.w, r.div.h),
      grad([[C.line, 0], [C.line, 1]], 0, [{ opacity: 0, location: 0, midpoint: 0.5 }, { opacity: 1, location: 0.5, midpoint: 0.5 }, { opacity: 0, location: 1, midpoint: 0.5 }])),
    textLayer('b-blurb', 'لنډه پېژندنه · Blurb', { box: true, just: 'justify-center', leading: lead('b-blurb') }),
    { name: 'د خپرندویې بکس · Publisher box', opened: true, children: [
      shapeLayer('b-box', 'سور بکس · Box', roundRectPath(r.box.x, r.box.y, r.box.w, r.box.h, 3.2 * MM), grad([[C.main2, 0], [C.main, 1]], 0)),
      shapeLayer('b-logo', 'د لوګو ځای · Logo circle', ellipsePath(r.blogo.x + r.blogo.w / 2, r.blogo.y + r.blogo.h / 2, r.blogo.w / 2, r.blogo.h / 2), solid('#FFFFFF')),
      textLayer('b-logo-t', 'لوګو متن · Logo text'),
      textLayer('b-pub', 'د خپرندویې نوم · Publisher', { just: 'right' }),
      textLayer('b-publine', 'پته، ټیلیفون · Contact line', { just: 'right', extra: { opacity: 0.9 } }),
      shapeLayer('b-qr1', 'QR ۱ ځای · QR box 1', roundRectPath(r.q1.x, r.q1.y, r.q1.w, r.q1.h, 1 * MM), solid('#FFFFFF')),
      textLayer('b-qr1-t', 'QR ۱ متن'),
      shapeLayer('b-qr2', 'QR ۲ ځای · QR box 2', roundRectPath(r.q2.x, r.q2.y, r.q2.w, r.q2.h, 1 * MM), solid('#FFFFFF')),
      textLayer('b-qr2-t', 'QR ۲ متن'),
    ] },
  ] },
];
// guides overlay (hidden)
const g = PNG.sync.read(fs.readFileSync(guidesPath));
children.push({ name: 'ګایډونه (چاپ نه کېږي) · Guides overlay', hidden: true, ...crop(g.width === DW ? g : readFull(guidesPath)) });

const guides = [];
for (const x of [3, 151, 166, 314, 8, 146, 171, 309, 145, 172]) guides.push({ location: Math.round(x * MM), direction: 'vertical' });
for (const y of [3, 213, 8, 208]) guides.push({ location: Math.round(y * MM), direction: 'horizontal' });

const psd = {
  width: DW, height: DH, channels: 3, bitsPerChannel: 8, colorMode: 3,
  imageData: { width: DW, height: DH, data: new Uint8ClampedArray(comp.data) },
  imageResources: { resolutionInfo: { horizontalResolution: 300, horizontalResolutionUnit: 'PPI', widthUnit: 'Inches', verticalResolution: 300, verticalResolutionUnit: 'PPI', heightUnit: 'Inches' },
    gridAndGuidesInformation: { guides } },
  // ag-psd lists layers bottom -> top
  children,
};
const walk = (ls, d = 0) => ls.forEach(l => { for (const t of [l, l.mask]) if (t && t.imageData) { const { width: w, height: h } = t.imageData; if (!(w > 0 && h > 0)) console.log("BAD", l.name, w, h); } if (l.children) walk(l.children, d + 1); });
walk(children);
const buf = writePsdBuffer(psd, { generateThumbnail: false, noBackground: true });
fs.writeFileSync(outPath, buf);
console.log('wrote', outPath, (buf.length / 1e6).toFixed(1), 'MB');
