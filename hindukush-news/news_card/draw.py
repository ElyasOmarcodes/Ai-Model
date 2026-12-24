"""The pieces the news cards are drawn with. All positions are pixels of a 1080 x 1080 card.

Ornaments are shapes of the logo (hanging banner, the letter he) or real data: the map of the news, the skyline and the contour lines
of the Hindu Kush."""
import json
from functools import lru_cache
from html import escape
from pathlib import Path

import cv2
import numpy as np

from .photo import bgr, ease, mix, uri

HERE = Path(__file__).resolve().parent


def _read(name):
    return json.loads((HERE/"assets"/name).read_text(encoding="utf-8"))


LOGO, SOCIAL, MOUNTAINS, RIDGE, RELIEF = map(_read, ("logo.json", "social.json", "mountains.json", "ridge.json", "relief/relief.json"))
FONTS = {400: "Modam-Regular.ttf", 700: "Modam-Bold.ttf", 900: "Modam-Black.ttf"}

# colours of the organisation
NAVY, AMBER, WHITE = "#021E45", "#FFB200", "#FFFFFF"
ORANGE, GOLD = "#FF8A00", "#FFB71A"                         # the two ends of the orange in the logo
SHEET = "#F4F7FC"                                           # the light ground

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
        way = f'x1="{max(-to[0], 0)}" y1="0" x2="{max(to[0], 0)}" y2="{to[1]}"'
    inner = "".join(f'<stop offset="{s[0]:g}" stop-color="{s[1]}" stop-opacity="{s[2] if len(s) > 2 else 1}"/>' for s in stops)
    return f'<linearGradient id="{name}" {way}>{inner}</linearGradient>'


def shadow(name, dy, blur, strength):
    return (f'<filter id="{name}" x="-30%" y="-30%" width="160%" height="170%" color-interpolation-filters="sRGB">'
            f'<feDropShadow dx="0" dy="{dy}" stdDeviation="{blur}" flood-color="#000A20" flood-opacity="{strength}"/></filter>')


def clip(name, shape):
    return f'<clipPath id="{name}">{shape}</clipPath>'


# ------------------------------------------------------------------------------------------------ the logo
FLAP = "M283 220V166C284 134 295 114 318 98L491-6V46C490 71 481 82 462 96Z"            # its banner
_U = 5110/323                                               # one unit of the banner in units of the letters
_WIDE = (60-35*_U, 5179)                                    # left edge of the banner, right edge of the letter he


def logo(right, w, name="lg", letters=WHITE):
    """the logo hangs by its banner from the upper edge of the card; right = its right edge, w = its whole width.
    Returns the drawing and the height at which the banner ends"""
    k = w/(_WIDE[1]-_WIDE[0])
    y = -4+(93*_U-40)*k                                     # the banner begins just above the card
    return (f'<defs>{grad(name, ORANGE, GOLD)}</defs><g transform="translate({right-_WIDE[1]*k:.2f} {y:.2f}) scale({k:.5f})">'
            f'<g transform="translate({60-318*_U:.1f} {40-87*_U:.1f}) scale({_U:.4f})">{path(FLAP, f"url(#{name})")}</g>'
            f'<g transform="{LOGO["tr"]}">{path(LOGO["letters"], letters)}{path(LOGO["he"], f"url(#{name})")}</g></g>'), y+(40+133*_U)*k


def he(x, y, h, fill):
    """the amber letter of the logo, the mark of every source; x, y = its upper left corner, h = its height"""
    k = h/974.73
    return f'<g transform="translate({x-4159.5*k:.3f} {y-726.38*k:.3f}) scale({k:.5f})"><g transform="{LOGO["tr"]}">{path(LOGO["he"], fill)}</g></g>'


HE = 1019.8/974.73                                          # width of that letter in heights


def letters(x, y, w, fill):
    """the whole logo in one colour; x, y = upper left corner of its letters, w = their width"""
    k = w/5110
    return (f'<g transform="translate({x-60*k:.2f} {y-40*k:.2f}) scale({k:.5f})" fill="{fill}">'
            f'<g transform="translate({60-318*_U:.1f} {40-87*_U:.1f}) scale({_U:.4f})"><path d="{FLAP}"/></g>'
            f'<g transform="{LOGO["tr"]}"><path d="{LOGO["letters"]}"/><path d="{LOGO["he"]}"/></g></g>')


# ------------------------------------------------------------------------------------------------ real things
def contour(fine, bold, w=1.1, extra=""):
    """the map of Noshaq and Tirich Mir, 30 km across: a line every 150 m, a stronger one every 1050 m"""
    return (f'<g fill="none" stroke-linejoin="round" {extra}><path d="{MOUNTAINS["fine"]}" stroke="{fine}" stroke-width="{w}"/>'
            f'<path d="{MOUNTAINS["bold"]}" stroke="{bold}" stroke-width="{w*1.9:.2f}"/></g>')


def ground(fill=NAVY, quiet=("#05234D", "#072853"), inside=("#092D62", "#0B336C"), logo_fill="#03224B", x=-190, y=560, w=1500, begin=0):
    """a plain colour with the contour lines of the mountains, very quiet; inside the large letters of the logo they are a little clearer.
    begin: the letters only show below that height"""
    return (f'<defs><mask id="lt" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1080">{letters(x, y, w, "#fff")}</mask>'
            f'{clip("lb", rect(0, begin, 1080, 1080-begin, "#000"))}</defs>{rect(0, 0, 1080, 1080, fill)}{contour(*quiet, 1)}'
            f'<g clip-path="url(#lb)">{letters(x, y, w, logo_fill)}<g mask="url(#lt)">{contour(*inside, 1)}</g></g>')


@lru_cache(None)
def _slopes(region):
    """light (-1 .. 1) and height (in metres) of a region"""
    read = lambda name: cv2.imread(str(HERE/"assets"/"relief"/f"{name}.webp"), 0).astype(np.float32)
    v, h = read(region)/127.5-1, read(region+"-high")*6000/255
    return v, cv2.resize(h, v.shape[::-1], interpolation=cv2.INTER_LINEAR)


BLUE = "#08265F", "#1F54BA", "#B4CDFF", "#EDF3FF"           # shade, flat land, light and snow of the mountains on the maps
SOFT = "#0E2F78", "#3E74DE", "#D4E2FF", "#FFFFFF"            # the same on royal blue
DEEP = "#0B2766", "#1D459F", "#7FA5F2", "#D9E6FF"            # on a light ground
PALER = "#8FA9DE", "#C3D2F4", "#F4F8FF", "#FFFFFF"           # on a white card
FIRE = "#C65F00", "#FFAE0A", "#FFE7A6", "#FFF6DC"            # the place of the news


def terrain(m, colours, name, rings=None, scale=2, strength=1.35, snow=(3600, 5400)):
    """the real mountains of a map, lit from the upper left, within its region or within other rings (a province, a country)"""
    at, (v, h) = RELIEF[m.region], _slopes(m.region)
    k = at["step"]*m.k                                      # units of the card per pixel of the relief
    size = [max(8, round(n*k*scale)) for n in v.shape[::-1]]
    way = cv2.INTER_AREA if k*scale < 1 else cv2.INTER_CUBIC
    v, h = (cv2.resize(v, size, interpolation=way)*strength).clip(-1, 1), cv2.resize(h, size, interpolation=way)
    dark, flat, light, white = map(bgr, colours)
    a = np.where(v[..., None] > 0, mix(flat, light, v.clip(0, 1)), mix(flat, dark, (-v).clip(0, 1)))
    a = mix(a, mix(white, dark, (.12-v).clip(0, .75)), ease(h, *snow)*.8)
    return (f'<defs>{clip(name, path(m.path(rings), "#000", """clip-rule="evenodd" """))}</defs><g clip-path="url(#{name})"><image x="{at["x"]*m.k+m.dx:.2f}" y="{at["y"]*m.k+m.dy:.2f}" '
            f'width="{size[0]/scale:.2f}" height="{size[1]/scale:.2f}" preserveAspectRatio="none" href="{uri(a.astype(np.float32), "webp", 92)}"/></g>')


def pin(x, y, h, fill=AMBER, hole=NAVY):
    """the pin of a map, h high; its tip stands at x, y"""
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({h/100:.4f})"><path d="M0 0C-9-19-35-39-35-65A35 35 0 1 1 35-65C35-39 9-19 0 0Z" fill="{fill}"/>'
            f'<circle cy="-65" r="14.5" fill="{hole}"/></g>')


def skyline(kind, x, y, w, high=1.0, low=1080):
    """the near, middle or far mountains between Ishkashim and Noshaq; the highest summit of all three stands at the height y"""
    d = RIDGE[kind]
    step = w/(len(d)-1)
    return f"M{x} {low}"+"".join(f"L{x+i*step:.1f} {y+v*w*high:.1f}" for i, v in enumerate(d))+f"L{x+w} {low}Z"


# ------------------------------------------------------------------------------------------------ texts
RISE = {400: .792, 700: .8075, 900: .815}                   # Modam: baseline below the top of a line of height 1, in em


def is_rtl(s):
    return any("\u0620" <= c <= "\u06d3" and not c.isdigit() for c in s)


def txt(x, y, s, size, color=WHITE, weight=700, anchor="middle", fit=None):
    """a single line on the baseline y. anchor: "middle", "left" or "right": x is that edge of the drawn shape, not of its box"""
    more = f' data-fit="{fit}"' if fit else ""
    way = "rtl" if is_rtl(s) else "ltr"
    return (f'<text x="{x:g}" y="{y:g}" text-anchor="middle" data-ink="{anchor}"{more} style="direction:{way};font-family:Modam;'
            f'font-size:{size}px;font-weight:{weight};fill:{color};white-space:pre">{escape(s)}</text>')


def source(news, size=30, color=AMBER):
    """the amber letter of the logo and who says it"""
    h = size*1.42
    return (f'<div style="display:flex;align-items:center;gap:14px;min-width:0;flex:0 1 auto;color:{color};font:400 {size}px/1 Modam;white-space:nowrap">'
            f'<svg width="{h*HE:.2f}" height="{h:.2f}" viewBox="0 0 {h*HE:.3f} {h:.3f}" style="flex:none;overflow:visible">{he(0, 0, h, AMBER)}</svg>'
            f'<span data-shrink="" style="flex:0 1 auto;min-width:0">{escape(news.source)}</span></div>')


def headline(news, room, size, least, lines=3, leading=None, color=WHITE, strong=AMBER, strips=None):
    """The headline. layout.js finds the lines: as large as possible, good places to break, even lengths; and the distance between them,
    so that no dot of one line touches the next. room: the height that source and headline may take together.
    strips: dict(fill, edge, pad, air, r) puts every line on a strip of that colour; edge: how clear its blue rim is, for dark photos"""
    data = json.dumps(dict(words=news.words, room=room, size=size, least=least, lines=lines, leading=leading or (1.36 if news.rtl else 1.24), strips=strips),
                      ensure_ascii=False)
    return (f'<div class="head" data-headline="{escape(data)}" style="font:900 {size}px/1.4 Modam;color:{color};--strong:{strong};white-space:nowrap;z-index:0"></div>')


def label(news, h=58, size=27, strong=.34, extra=""):
    """a label with the letter of the logo and who says it, as on the date card; strong: its shadow"""
    k = size*1.34
    return (f'<div style="height:{h}px;max-width:900px;padding:0 {h*.36:.0f}px;display:flex;align-items:center;gap:13px;direction:{news.t["dir"]};{extra}'
            f'background:linear-gradient(180deg,{GOLD},{ORANGE});border-radius:15px;box-shadow:0 8px 18px rgba(0,10,32,{strong});color:{NAVY};font:700 {size}px/1 Modam;white-space:nowrap">'
            f'<svg width="{k*HE:.2f}" height="{k:.2f}" viewBox="0 0 {k*HE:.3f} {k:.3f}" style="flex:none;overflow:visible">{he(0, 0, k, NAVY)}</svg>'
            f'<span data-shrink="" style="flex:0 1 auto;min-width:0">{escape(news.source)}</span></div>')


def tag(news, x, y, *look, **more):
    """such a label at a fixed place; x = its outer edge, y = its upper edge"""
    side, m = ("right", 1080-x) if news.rtl else ("left", x)
    return f'<div class="a" style="{side}:{m:g}px;top:{y:g}px">{label(news, *look, **more)}</div>'


def column(news, x, y, w, *items, gap=24):
    """source and headline as one group, w wide, from the height y down"""
    return (f'<div class="a" style="left:{x}px;top:{y:.2f}px;width:{w}px;display:flex;flex-direction:column;'
            f'align-items:flex-start;gap:{gap}px;direction:{news.t["dir"]}">{"".join(items)}</div>')


GLOBE = '<g fill="none" stroke="{0}" stroke-width="2"><circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4.4" ry="10"/><path d="M2 12h20"/></g>'


def foot(news, y, k=.8, chip="#16377C", ink=WHITE, slash=AMBER, x=0, w=1080, place="center"):
    """site / handle and icons, always left to right, around the height y, k times as large"""
    def tile(icon):
        return (f'<span style="width:{38*k:.1f}px;height:{38*k:.1f}px;border-radius:{11*k:.1f}px;background:{chip};display:grid;place-items:center">'
                f'<svg width="{20*k:.1f}" height="{20*k:.1f}" viewBox="0 0 24 24">{icon}</svg></span>')
    return (f'<div class="a" style="left:{x}px;width:{w}px;top:{y-30}px;height:60px;display:flex;justify-content:{place};align-items:center;gap:{20*k:.1f}px;direction:ltr;'
            f'color:{ink};white-space:nowrap"><span style="display:flex;align-items:center;gap:{14*k:.1f}px;font:700 {26*k:.2f}px/1 Modam">{tile(GLOBE.format(WHITE))}<span>{news.t["site"]}</span></span>'
            f'<i style="width:{3*k:.2f}px;height:{30*k:.1f}px;background:{slash};transform:skewX(-23deg)"></i>'
            f'<span style="display:flex;align-items:center;gap:{8*k:.1f}px;font:400 {24*k:.2f}px/1 Modam"><span style="margin-right:{8*k:.1f}px">{news.t["handle"]}</span>'
            f'{"".join(tile(path(d, WHITE)) for d in SOCIAL.values())}</span></div>')
