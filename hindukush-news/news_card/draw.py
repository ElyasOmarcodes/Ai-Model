"""The pieces the news cards are drawn with. All positions are pixels of a 1080 x 1080 card.

Ornaments are shapes of the logo (hanging banner, the letter he) or real data: the map of the news, the contour lines of the Hindu Kush."""
import json
from functools import lru_cache
from html import escape
from math import ceil, floor
from pathlib import Path

import cv2
import numpy as np

from .photo import bgr, ease, mix, uri

HERE = Path(__file__).resolve().parent


def _read(name):
    return json.loads((HERE/"assets"/name).read_text(encoding="utf-8"))


LOGO, SOCIAL, MOUNTAINS, RELIEF = map(_read, ("logo.json", "social.json", "mountains.json", "relief/relief.json"))
FONTS = {400: "Modam-Regular.ttf", 700: "Modam-Bold.ttf", 900: "Modam-Black.ttf"}

# colours of the organisation
NAVY, AMBER, WHITE = "#021E45", "#FFB200", "#FFFFFF"
ORANGE, GOLD = "#FF8A00", "#FFB71A"                         # the two ends of the orange in the logo

# mountains on the maps: shade, flat land, light, snow
ROYAL = "#0E2F78", "#3E74DE", "#D4E2FF", "#FFFFFF"           # a region on royal blue ...
MIST = "#17398F", "#2650B4", "#4B7ADF", "#4B7ADF"            # ... and its neighbours
CLEAR = "#3E69C6", "#7DA1EC", "#E0EAFF", "#FFFFFF"           # a region on a white card ...
FOG = "#A9BCE3", "#DCE6F8", "#F8FAFF", "#FFFFFF"             # ... and its neighbours
FIRE = "#C65F00", "#FFAE0A", "#FFE7A6", "#FFF6DC"            # the place of the news


# ------------------------------------------------------------------------------------------------ simple shapes
def svg(inner):
    """one layer over the whole card"""
    return f'<svg class="a" width="1080" height="1080" viewBox="0 0 1080 1080" style="left:0;top:0">{inner}</svg>'


def rect(x, y, w, h, fill, r=0, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="{fill}" {extra}/>'


def path(d, fill="none", extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def line(d, color, w=1.5, extra=""):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w:g}" {extra}/>'


def dot(x, y, r, fill, extra=""):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" {extra}/>'


def grad(name, *stops, to=(0, 1), box=None):
    """linear gradient; stops: "#colour" or (offset, "#colour"[, opacity]). It runs from 0,0 to `to` of the shape,
    or, with box = (x1, y1, x2, y2), between two points of the card"""
    if isinstance(stops[0], str):
        stops = [(i/(len(stops)-1), c) for i, c in enumerate(stops)]
    if box:
        way = 'gradientUnits="userSpaceOnUse" x1="{:g}" y1="{:g}" x2="{:g}" y2="{:g}"'.format(*box)
    else:
        way = f'x1="0" y1="0" x2="{to[0]}" y2="{to[1]}"'
    inner = "".join(f'<stop offset="{s[0]:g}" stop-color="{s[1]}" stop-opacity="{s[2] if len(s) > 2 else 1}"/>' for s in stops)
    return f'<linearGradient id="{name}" {way}>{inner}</linearGradient>'


def shadow(name, dy, blur, strength):
    return (f'<filter id="{name}" x="-30%" y="-30%" width="160%" height="170%" color-interpolation-filters="sRGB">'
            f'<feDropShadow dx="0" dy="{dy}" stdDeviation="{blur}" flood-color="#000A20" flood-opacity="{strength}"/></filter>')


def clip(name, shape):
    return f'<clipPath id="{name}">{shape}</clipPath>'


def mask(name, shape):
    """white shows, black hides"""
    return f'<mask id="{name}" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1080">{shape}</mask>'


# ------------------------------------------------------------------------------------------------ the logo
FLAP = "M283 220V166C284 134 295 114 318 98L491-6V46C490 71 481 82 462 96Z"            # its banner
_U = 5110/323                                               # one unit of the banner in units of the letters
_WIDE = (60-35*_U, 5179)                                    # left edge of the banner, right edge of the letter he


def logo(right, w, shade=.42):
    """The logo hangs by its banner from the upper edge of the card; right = its right edge, w = its whole width.
    shade: how strong the soft shadow behind its letters is"""
    k = w/(_WIDE[1]-_WIDE[0])
    y = -4+(93*_U-40)*k                                     # the banner begins just above the card
    dark = path(LOGO["letters"]+LOGO["he"], "#00102E", f'stroke="#00102E" stroke-width="{30/k:.0f}" transform="{LOGO["tr"]}"')
    blur = lambda name, much: f'<filter id="{name}" x="-30%" y="-90%" width="160%" height="280%"><feGaussianBlur stdDeviation="{much/k:.1f}"/></filter>'
    return (f'<defs>{grad("lg", ORANGE, GOLD)}{blur("ls", 16)}{blur("lt", 4)}</defs><g transform="translate({right-_WIDE[1]*k:.2f} {y:.2f}) scale({k:.5f})">'
            f'<g filter="url(#ls)" opacity="{shade}">{dark}</g><g filter="url(#lt)" opacity="{shade*.55:.2f}">{dark}</g>'
            f'<g transform="translate({60-318*_U:.1f} {40-87*_U:.1f}) scale({_U:.4f})">{path(FLAP, "url(#lg)")}</g>'
            f'<g transform="{LOGO["tr"]}">{path(LOGO["letters"], WHITE)}{path(LOGO["he"], "url(#lg)")}</g></g>')


HE = 1019.8/974.73                                          # width of the letter he in heights


def he(h, fill):
    """the amber letter of the logo, the mark of every source, h high, as a picture of its own"""
    k = h/974.73
    return (f'<svg width="{h*HE:.2f}" height="{h:.2f}" viewBox="0 0 {h*HE:.3f} {h:.3f}" style="flex:none;overflow:visible"><g transform="translate({-4159.5*k:.3f} {-726.38*k:.3f}) scale({k:.5f})">'
            f'<g transform="{LOGO["tr"]}">{path(LOGO["he"], fill)}</g></g></svg>')


# ------------------------------------------------------------------------------------------------ real things
def contour(fine, bold, w=1.1, extra=""):
    """the map of Noshaq and Tirich Mir, 30 km across: a line every 150 m, a stronger one every 1050 m"""
    return (f'<g fill="none" stroke-linejoin="round" {extra}><path d="{MOUNTAINS["fine"]}" stroke="{fine}" stroke-width="{w}"/>'
            f'<path d="{MOUNTAINS["bold"]}" stroke="{bold}" stroke-width="{w*1.9:.2f}"/></g>')


@lru_cache(None)
def _relief(large):
    """where the pictures of the mountains lie"""
    return _read("large/relief.json") if large else RELIEF


@lru_cache(None)
def _slopes(region, large=False):
    """light (-1 .. 1) and height (in metres) of a region"""
    read = lambda name: cv2.imread(str(HERE/"assets"/("large" if large else "relief")/f"{name}.webp"), 0).astype(np.float32)
    v, h = read(region)/127.5-1, read(region+"-high")*6000/255
    return v, cv2.resize(h, v.shape[::-1], interpolation=cv2.INTER_LINEAR)


def terrain(m, colours, name, win, rings=None, scale=2, strength=1.35, snow=(3600, 5400)):
    """the real mountains of a map, lit from the upper left, within its region or within other rings (a province, a country), as far as the window win shows them"""
    at, (v, h), shape = _relief(m.large)[m.region], _slopes(m.region, m.large), m.points(rings or m.rings)
    k, x, y = at["step"]*m.k, at["x"]*m.k+m.dx, at["y"]*m.k+m.dy                    # size of a pixel of the relief on the card, and where the relief begins
    xs, ys = [p[0] for r in shape for p in r], [p[1] for r in shape for p in r]
    a, b = max(0, floor((max(win[0], min(xs))-x)/k)-1), min(v.shape[1], ceil((min(win[0]+win[2], max(xs))-x)/k)+1)
    c, d = max(0, floor((max(win[1], min(ys))-y)/k)-1), min(v.shape[0], ceil((min(win[1]+win[3], max(ys))-y)/k)+1)
    if b-a < 2 or d-c < 2:
        return ""
    size, way = [max(4, round(n*k*scale)) for n in (b-a, d-c)], cv2.INTER_AREA if k*scale < 1 else cv2.INTER_CUBIC
    v, h = (cv2.resize(v[c:d, a:b], size, interpolation=way)*strength).clip(-1, 1), cv2.resize(h[c:d, a:b], size, interpolation=way)
    dark, flat, light, white = map(bgr, colours)
    p = np.where(v[..., None] > 0, mix(flat, light, v.clip(0, 1)), mix(flat, dark, (-v).clip(0, 1)))
    p = mix(p, mix(white, dark, (.12-v).clip(0, .75)), ease(h, *snow)*.8)
    return (f'<defs>{clip(name, path(m.path(rings), "#000", """clip-rule="evenodd" """))}</defs><g clip-path="url(#{name})"><image x="{x+a*k:.2f}" y="{y+c*k:.2f}" '
            f'width="{(b-a)*k:.2f}" height="{(d-c)*k:.2f}" preserveAspectRatio="none" href="{uri(p.astype(np.float32), "webp", 92)}"/></g>')


def pin(x, y, h, fill, hole):
    """the pin of a map, h high; its tip stands at x, y, with two fine rings around that point"""
    rings = "".join(f'<circle r="{r}" fill="none" stroke="{fill}" stroke-width="{w}" opacity="{o}"/>' for r, w, o in ((24, 2.6, .95), (40, 2.2, .5)))
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({h/100:.4f})">{rings}<path d="M0 0C-9-19-35-39-35-65A35 35 0 1 1 35-65C35-39 9-19 0 0Z" fill="{fill}"/>'
            f'<circle cy="-65" r="14.5" fill="{hole}"/></g>')


# ------------------------------------------------------------------------------------------------ texts
def is_rtl(s):
    return any("\u0620" <= c <= "\u06d3" and not c.isdigit() for c in s)


def txt(x, y, s, size, color=WHITE, weight=700, fit=None):
    """a single line on the baseline y; its letters, not its box, stand with their middle at x. fit: it becomes smaller until it is not wider than that"""
    more = f' data-fit="{fit:g}"' if fit else ""
    way = "rtl" if is_rtl(s) else "ltr"
    return (f'<text x="{x:g}" y="{y:g}" text-anchor="middle" data-ink=""{more} style="direction:{way};font-family:Modam;'
            f'font-size:{size}px;font-weight:{weight};fill:{color};white-space:pre">{escape(s)}</text>')


def _said(news, mark, size, gap, look):
    """a mark and who says it; the text becomes smaller until it fits"""
    return (f'<div style="display:flex;align-items:center;gap:{gap}px;direction:{news.t["dir"]};font:700 {size}px/1 Modam;white-space:nowrap;{look}">{mark}'
            f'<span data-shrink="" style="flex:0 1 auto;min-width:0">{escape(news.source)}</span></div>')


def source(news, size, color):
    """who says it, beside the amber letter of the logo on a small blue tile"""
    h = size*1.42+2
    mark = f'<span style="flex:none;width:{h:.1f}px;height:{h:.1f}px;border-radius:{h*.3:.1f}px;background:linear-gradient(180deg,#1E48A6,{NAVY});display:grid;place-items:center">{he(size*.86, AMBER)}</span>'
    return _said(news, mark, size, 14, f"max-width:100%;color:{color}")


def tag(news, x, y, h=58, size=27):
    """who says it on an amber label with a white lower edge, like the banners of the date card; x = its outer edge, y = its upper edge"""
    side, m = ("right", 1080-x) if news.rtl else ("left", x)
    look = (f"height:{h}px;max-width:900px;padding:0 {h*.36:.0f}px;background:linear-gradient(180deg,{GOLD},{ORANGE});border-radius:15px;"
            f"box-shadow:0 5px 0 {WHITE},0 14px 20px rgba(0,10,32,.34);color:{NAVY}")
    return f'<div class="a" style="{side}:{m:g}px;top:{y:g}px">{_said(news, he(size*1.34, NAVY), size, 13, look)}</div>'


def headline(news, room, size, least, lines=4, color=WHITE, strong=AMBER, center=False, words=None):
    """The headline. layout.js finds the lines: as large as possible, good places to break, even lengths; and the distance between them,
    so that no dot of one line touches the next. room: the height that source and headline may take together; words: only a part of the headline"""
    data = json.dumps(dict(words=words or news.words, center=center, room=room, size=size, least=least, lines=lines, leading=1.36 if news.rtl else 1.24), ensure_ascii=False)
    return f'<div class="head" data-headline="{escape(data)}" style="font:900 {size}px/1.4 Modam;color:{color};--strong:{strong};white-space:nowrap{";text-align:center" if center else ""}"></div>'


def column(news, x, y, w, *items, gap=0, center=False):
    """source and headline as one group, w wide, from the height y down"""
    return (f'<div class="a" style="left:{x}px;top:{y:.2f}px;width:{w}px;display:flex;flex-direction:column;'
            f'align-items:{"center" if center else "flex-start"};gap:{gap}px;direction:{news.t["dir"]}">{"".join(items)}</div>')


GLOBE = f'<g fill="none" stroke="{WHITE}" stroke-width="2"><circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4.4" ry="10"/><path d="M2 12h20"/></g>'


def foot(news, y, k=.8, tile="#16377C", ink=WHITE, x=0, w=1080):
    """the site at the left end, the handle and the icons at the right end of a line of the width w, always left to right, around the height y, k times as large"""
    def icon(shape):
        return (f'<span style="width:{38*k:.1f}px;height:{38*k:.1f}px;border-radius:{11*k:.1f}px;background:{tile};display:grid;place-items:center">'
                f'<svg width="{20*k:.1f}" height="{20*k:.1f}" viewBox="0 0 24 24">{shape}</svg></span>')
    return (f'<div class="a" style="left:{x}px;width:{w}px;top:{y-30}px;height:60px;display:flex;justify-content:space-between;align-items:center;direction:ltr;color:{ink};white-space:nowrap">'
            f'<span style="display:flex;align-items:center;gap:{14*k:.1f}px;font:700 {26*k:.2f}px/1 Modam">{icon(GLOBE)}<span>{news.t["site"]}</span></span>'
            f'<span style="display:flex;align-items:center;gap:{8*k:.1f}px;font:400 {24*k:.2f}px/1 Modam"><span style="margin-right:{8*k:.1f}px">{news.t["handle"]}</span>'
            f'{"".join(icon(path(d, WHITE)) for d in SOCIAL.values())}</span></div>')
