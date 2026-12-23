"""Shared pieces of the ten date cards: brand assets, texts, the three dates, page rendering.
Fonts, logo and the liquid-glass engine are those of the approved rate card (../hindukush-rates/standalone)."""
import json
import os
import sys
import tempfile
from itertools import count
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CARD = ROOT.parent/"hindukush-rates/standalone/rate_card"
sys.path.insert(0, str(CARD.parent))
from rate_card import glass, layout  # noqa: E402

CACHE = HERE/"cache"
CACHE.mkdir(exist_ok=True)
S, W = 2, 1080                                              # device pixels per layout pixel, page size
NAVY, DEEP, ROYAL, BLUE, SKY, OR1, OR2 = "#021E45", "#00122E", "#14307A", "#2450B0", "#6F9BF2", "#FF8A00", "#FFB71A"
T = json.loads((HERE/"texts.json").read_text(encoding="utf-8"))
KINDS = ("solar", "lunar", "greg")

# the day of the user's own sample cards: weekday (0 = Saturday), then (day, month, year)
TODAY = {"week": 4, "solar": (2, 10, 1405), "lunar": (13, 7, 1448), "greg": (23, 12, 2026)}

LOCAL = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
_ids = count(1)


def digits(n, lang, kind):
    """as on the current cards: Pashto/Persian digits for the two Hijri dates, Latin digits for the Gregorian one"""
    return str(n) if lang == "en" or kind == "greg" else str(n).translate(LOCAL)


def info(lang, kind):
    d, m, y = TODAY[kind]
    t = T[lang][kind]
    return dict(kind=kind, label=t["label"], day=digits(d, lang, kind), month=t["months"][m-1], year=digits(y, lang, kind), d=d, m=m, y=y)


def grad(stops, x1=0, y1=0, x2=0, y2=1, units=""):
    """(paint, definition); a stop is (offset, colour[, opacity])"""
    i = f"k{next(_ids)}"
    inner = "".join(f'<stop offset="{s[0]}" stop-color="{s[1]}"' + (f' stop-opacity="{s[2]}"' if len(s) > 2 else "") + "/>" for s in stops)
    return f"url(#{i})", f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{units}>{inner}</linearGradient>'


_L = json.loads((CARD/"assets/logo.json").read_text(encoding="utf-8"))
FLAP = layout.FLAP                                          # the slanted banner of the logo


def logo(w, ink="#fff", he=None, flap=False, style=""):
    """the wordmark, w wide; flap=True adds the orange banner behind it"""
    a, g = grad([(0, OR1), (1, OR2)])
    b, h = grad([(0, OR1), (1, OR2)])
    k, u = w/5110, 5110/323
    f = f'<g transform="translate({60-318*u:.1f} {40-87*u:.1f}) scale({u:.4f})"><path d="{FLAP}" fill="{b}"/></g>' if flap else ""
    x, y, ww, hh = (-500, -1440, 5670, 3580) if flap else (60, 40, 5110, 1680)
    return (f'<svg width="{ww*k:.1f}" height="{hh*k:.1f}" viewBox="{x} {y} {ww} {hh}" style="display:block;{style}"><defs>{g}{h}</defs>{f}'
            f'<g transform="{_L["tr"]}"><path fill="{ink}" d="{_L["letters"]}"/><path fill="{he or a}" d="{_L["he"]}"/></g></svg>')


def flap(w, fill, style="", defs="", extra=""):
    return f'<svg class="a" width="{w}" height="{w*226/208:.1f}" viewBox="283 -6 208 226" style="{style}"><defs>{defs}</defs><path d="{FLAP}" fill="{fill}" {extra}/></svg>'


def icon(name, size, color="#fff", style=""):
    s = (ROOT/"assets/icons"/f"{name}.svg").read_text(encoding="utf-8")
    s = s[s.index(">")+1:s.rindex("</svg>")]
    return f'<svg width="{size}" height="{size}" viewBox="0 0 256 256" fill="{color}" style="flex:none;display:block;{style}">{s}</svg>'


ICONS = {k: k for k in KINDS}                                # drawn for these cards: sun, crescent with two stars, globe


def tile(kind, size, bg, fg="#fff", shadow=True):
    sh = f"box-shadow:0 3px 9px {bg[1]}45;" if shadow else ""
    return (f'<span style="flex:none;width:{size}px;height:{size}px;border-radius:{size*.3:.0f}px;display:grid;place-items:center;'
            f'background:linear-gradient(150deg,{bg[0]},{bg[1]});{sh}">{icon(ICONS[kind], round(size*.62), fg)}</span>')


def social(size, color, gap=12):
    return f'<div style="display:flex;gap:{gap}px">' + "".join(f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="{color}">{p}</svg>' for p in layout.SOCIAL) + "</div>"


def qr(size, site, color=NAVY):
    import segno
    m = [list(r) for r in segno.make(("https://"+site).upper(), error="l", micro=False).matrix]
    d = "".join(f"M{x} {y}h1v1h-1z" for y, r in enumerate(m) for x, v in enumerate(r) if v)
    return f'<svg width="{size}" height="{size}" viewBox="0 0 {len(m)} {len(m)}" shape-rendering="crispEdges" style="display:block"><path fill="{color}" d="{d}"/></svg>'


def contacts(lang, color="#fff", px=25, gap=20, line="#ffffff40", ic=None, weight=700):
    """site | handle | icons, always left to right"""
    t = T[lang]
    return (f'<div style="display:flex;align-items:center;gap:{gap}px;direction:ltr;color:{color};white-space:nowrap">'
            f'<div style="display:flex;align-items:center;gap:{px*.38:.0f}px;font:{weight} {px}px/1 Modam">{icon("globe-simple-duotone", round(px*1.08), color)}{t["site"]}</div>'
            f'<i style="width:2px;height:{px*1.2:.0f}px;background:{line};border-radius:1px"></i><div style="font:400 {px*.92:.1f}px/1 Modam">{t["handle"]}</div>{social(ic or round(px*.92), color, round(px*.52))}</div>')


def g(style):
    return f'data-glass="{style}"'


def uri(path):
    return Path(path).resolve().as_uri()


def html(lang, bg, fg, css="", ink=NAVY):
    fonts = "".join(f"@font-face{{font-family:Modam;src:url('{uri(CARD/'fonts'/f)}');font-weight:{w}}}" for w, f in layout.FONT_FILES.items())
    return f"""<!doctype html><meta charset="utf-8"><style>{fonts}
*{{box-sizing:border-box;margin:0;padding:0}} html,body{{width:{W}px;height:{W}px;overflow:hidden}}
body{{font-family:Modam;direction:{T[lang]["dir"]};color:{ink};-webkit-font-smoothing:antialiased}}
#bg,#fg{{position:absolute;inset:0;overflow:hidden}} .a{{position:absolute}} .c{{display:grid;place-items:center}}{css}</style><div id="bg">{bg}</div><div id="fg">{fg}</div>"""


SHAPES = """() => [...document.querySelectorAll('[data-glass]')].map(e => {
  const r = e.getBoundingClientRect(), c = parseFloat(getComputedStyle(e).borderTopLeftRadius) || 0;
  return {x: r.x, y: r.y, w: r.width, h: r.height, r: Math.min(c, r.height / 2, r.width / 2), style: e.dataset.glass}; })"""
HIDE = """() => { document.getElementById('fg').style.display = ''; document.getElementById('bg').style.display = 'none';
  document.documentElement.style.background = document.body.style.background = 'transparent'; }"""


FIT = """() => document.querySelectorAll('[data-fit]').forEach(e => {        // long month names shrink instead of spilling over
  const max = +e.dataset.fit; let px = parseFloat(getComputedStyle(e).fontSize);
  while (e.getBoundingClientRect().width > max && px > 12) e.style.fontSize = (px -= .5) + 'px'; })"""


INK = """() => document.querySelectorAll('[data-ink]').forEach(e => {        // centre the drawn shape, not the type box
  const s = getComputedStyle(e), c = document.createElement('canvas').getContext('2d');
  c.font = `${s.fontWeight} ${s.fontSize} Modam`; c.direction = 'ltr'; c.textAlign = 'left';
  const m = c.measureText(e.textContent), dx = (m.width - m.actualBoundingBoxRight + m.actualBoundingBoxLeft) / 2;
  const dy = (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent - m.fontBoundingBoxAscent + m.fontBoundingBoxDescent) / 2;
  e.style.display = 'inline-block'; e.style.transform = `translate(${dx}px,${dy}px)`; })"""


def ink(text, style=""):
    """digits whose ink is exactly in the middle of their box"""
    return f'<span data-ink="1" style="display:inline-block;{style}">{text}</span>'


def fit(w, text, style="", tag="span"):
    """text that is never wider than w"""
    return f'<{tag} data-fit="{w}" style="display:inline-block;white-space:nowrap;{style}">{text}</{tag}>'


def dec(png):
    return cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED)


def compose(back, front, shapes, styles, calm):
    """as glass.compose, but calm=None leaves the backdrop alone (dark cards)"""
    img = back[..., 2::-1].astype(np.float32)
    if calm is not None:
        img = glass._calm(img, calm)
        img += np.random.default_rng(1).normal(0, 1.3, img.shape[:2]).astype(np.float32)[..., None]
    for s in shapes:
        st = styles[s["style"]]
        glass.track(img, s) if st is None else glass.pane(img, s, **st)
    a = front[..., 3:].astype(np.float32)/255
    return np.clip(img*(1-a)+front[..., 2::-1]*a, 0, 255).astype(np.uint8)[..., ::-1]


def render(pages):
    """pages: [(html, glass styles or None, calm)] -> finished BGR pictures. Without glass the page is simply photographed."""
    from playwright.sync_api import sync_playwright
    out = []
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
        page = b.new_page(viewport={"width": W, "height": W}, device_scale_factor=S)
        for i, (text, styles, calm) in enumerate(pages):
            f = Path(folder)/f"{i}.html"
            f.write_text(text, encoding="utf-8")
            page.goto(f.as_uri())
            page.evaluate("document.fonts.ready.then(() => Promise.all([...document.images].map(i => i.decode()))).then(() => 1)")
            page.evaluate(FIT)
            page.evaluate(INK)
            if not styles:
                out.append(dec(page.screenshot())[..., :3])
                continue
            shapes = page.evaluate(SHAPES)
            page.evaluate("document.getElementById('fg').style.display = 'none'")
            back = page.screenshot()
            page.evaluate(HIDE)
            out.append(compose(dec(back), dec(page.screenshot(omit_background=True)), shapes, styles, calm))
        b.close()
    return out


def shots(pages):
    """pages on a transparent ground: [html] -> [BGRA float32], for designs that are finished in numpy"""
    from playwright.sync_api import sync_playwright
    out = []
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
        page = b.new_page(viewport={"width": W, "height": W}, device_scale_factor=S)
        for i, text in enumerate(pages):
            f = Path(folder)/f"{i}.html"
            f.write_text(text, encoding="utf-8")
            page.goto(f.as_uri())
            page.evaluate("document.fonts.ready.then(() => Promise.all([...document.images].map(i => i.decode()))).then(() => 1)")
            page.evaluate(FIT)
            page.evaluate(INK)
            out.append(dec(page.screenshot(omit_background=True)).astype(np.float32))
        b.close()
    return out


def over(img, layer, k=1.):
    """BGRA layer on a BGR picture"""
    a = layer[..., 3:]/255*k
    return img*(1-a)+layer[..., :3]*a


def save(name, img, folder=None):
    folder = Path(folder or ROOT/"designs")
    folder.mkdir(exist_ok=True, parents=True)
    cv2.imwrite(str(folder/f"{name}.png"), img, [cv2.IMWRITE_PNG_COMPRESSION, 6])
    cv2.imwrite(str(folder/f"{name}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 95])
