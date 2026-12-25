"""Designs in full colour: orange, royal blue, ribbons and bands."""
from math import asin, ceil, cos, hypot, sin

import numpy as np

from ..draw import AMBER, GOLD, NAVY, ORANGE, WHITE, _said, clip, column, contour, dot, foot, grad, he, headline, line, path, rect, shadow, source, svg
from ..maps import Map
from .dark import said
from .tools import (CLOTH, DARK, DEEP, INK, LIGHT, SEA, SEAS, STRONG, badge, big, both, chart, crop, ground, haze, image, locator, logo, names, open_map, over, shade, start,
                    stick, trail, window)


# ------------------------------------------------------------------------------------------------ an orange poster: the key phrase first, very large
def poster(n):
    run = next((w["run"] for w in n.words if w["strong"]), None)
    key = [w for w in n.words if w["strong"] and w["run"] == run]
    top = 1080-100-n.tall-n.low
    Y = top-46
    s = f'<defs>{grad("e1", "#FFB81C", "#FF9A0A", "#FB8300", box=(0, Y, 300, 1080))}{shadow("e2", 8, 14, .28)}</defs>{rect(0, 0, 1080, 1080, "url(#e1)")}'
    s += big(-260, Y+110, 1640, "#F08300", 'opacity=".32"')
    d = lambda k: f"M0 -20H1080V{Y+k-150}A150 150 0 0 1 930 {Y+k}H0Z"
    s += f'<g filter="url(#e2)">{path(d(12), WHITE)}</g>'+window(n, "e3", d(0), 0, 0, 1080, Y, (.5, .5), shade)
    s += open_map(n, n.flip(44, 262), top-10, 262, 1080-92-top+10, 58, CLOTH, NAVY, NAVY, NAVY, WHITE, 1.12)
    tx, tw = n.flip(344, 688), 688
    parts = [said(n, 29, NAVY, NAVY, 700, 14, 1.5)]
    if key and len(key) < len(n.words):
        parts += [headline(n, 238, 118, 46, 2, NAVY, NAVY, words=[{**w, "tied": False} for w in key]), headline(n, 400, 40, 27, 4, NAVY, NAVY)]
    else:
        parts += [headline(n, 270, 60, 37, color=NAVY, strong=NAVY)]
    return svg(s+logo(1024, 196, dark=.4))+column(n, tx, top, tw, *parts, gap=24)+foot(n, 1040, .8, NAVY, NAVY, x=48, w=984)


# ------------------------------------------------------------------------------------------------ a two-sided ribbon: blue comes down, folds, and goes on in orange
def fold(n):
    top, ty = start(n, 100)
    w = 82
    Y, a = top-w-44, 58
    s = ground("#FFFFFF", "#E1EAFC")
    s += image(shade(crop(n, 1080, Y+w, (.55, .46))), 0, 0, 1080, Y+w)
    b = a+w                                                 # the ribbon hangs on the left in all languages, as the logo always hangs on the right
    s += f'<defs>{shadow("z1", 8, 12, .34)}{grad("z2", "#3468DC", "#1B47A8", box=(0, 0, 0, Y))}{grad("z3", (0, "#F07C00"), (.12, "#FF9410"), (1, "#FFB41C"), box=(a, 0, 1080, 0))}'
    s += f'{grad("z4", (0, "#00102E", 0), (1, "#00102E", .5), box=(0, Y-34, 0, Y))}{grad("z5", (0, "#7A3500", .5), (1, "#7A3500", 0), box=(a+w*.5, Y+w*.5, a+w*.5+26, Y+w*.5-26))}</defs>'
    s += f'<g filter="url(#z1)">{path(f"M{a} -20H{b}V{Y+2}H{a}Z", "url(#z2)")}</g>{path(f"M{a} {Y-34}H{b}V{Y+2}H{a}Z", "url(#z4)")}'
    band = f"M{a} {Y}H1100V{Y+w}H{b}Z"
    s += f'<g filter="url(#z1)">{path(band, "url(#z3)")}</g>{path(band, "url(#z5)")}'
    # fine seams along both edges of the ribbon
    s += line(f"M{a+8} -20V{Y}M{b-8} -20V{Y}", "#9DBBF8", 1.6, 'stroke-dasharray="8 6" opacity=".8"')+line(f"M{a+19} {Y+8}H1100M{b+3} {Y+w-8}H1100", "#8A3C00", 1.6, 'stroke-dasharray="8 6" opacity=".6"')
    side, m = ("right", 46) if n.rtl else ("left", b+34)
    label = f'<div class="a" style="{side}:{m}px;top:{Y}px;height:{w}px;max-width:850px;display:flex;align-items:center">{_said(n, he(44, NAVY), 31, 14, f"max-width:100%;color:{NAVY}")}</div>'
    s += open_map(n, n.flip(44, 262), top-24, 262, 1080-90-top+24, 58)
    return svg(s+logo(1024, 196, dark=.4))+label+column(n, n.flip(346, 688), ty, 688, headline(n, 236, 62, 38, color=NAVY, strong=STRONG))+foot(n, 1040, .8, INK, NAVY, x=46, w=988)


# ------------------------------------------------------------------------------------------------ slanting bands
def diag(n):
    top, ty = start(n, 104, 176)
    k = .27
    c = min(top-70+k*330, 812)                              # the edge of the photo passes 70 above the texts where they begin
    X = lambda x: x if n.rtl else 1080-x
    at = lambda x, d=0: c-k*x+d
    s = f'<defs>{grad("b1", "#173F9C", "#0A2560", NAVY, box=(0, c-300, 300, 1080))}{grad("b2", ORANGE, GOLD, box=(X(0), 0, X(1080), 0))}{grad("b3", "#3D72E6", "#2450B4", box=(X(0), 0, X(1080), 0))}{shadow("b4", -4, 14, .4)}{shadow("b5", 10, 14, .45)}</defs>'
    s += rect(0, 0, 1080, 1080, "url(#b1)")+contour("#1E489F", "#2450AE", 1, 'opacity=".32"')
    h = ceil(c)+6
    s += f'<defs>{clip("b6", path(f"M0 0H1080V{at(1080) if n.rtl else at(0):.1f}L0 {at(0) if n.rtl else at(1080):.1f}Z", "#000"))}</defs><g clip-path="url(#b6)">{image(shade(crop(n, 1080, h, (.5, .46))), 0, 0, 1080, h)}</g>'
    band = lambda x0, x1, d0, d1, cut=0: f"M{X(x0)} {at(x0, d0):.1f}L{X(x1)} {at(x1, d0):.1f}L{X(x1+cut)} {at(x1+cut, d1):.1f}L{X(x0)} {at(x0, d1):.1f}Z"
    s += f'<g filter="url(#b4)">{path(band(-20, 1100, 4, 58), "url(#b3)")}</g>{path(band(-20, 760, 4, 42, -20), "url(#b2)")}{path(band(784, 850, 4, 42, -20), "url(#b2)")}'
    s += path(band(-20, 1100, -4, 8), WHITE)
    q, mx = 122, 178
    my = at(mx, 24)
    cx = X(mx)
    s += f'<g filter="url(#b5)"><circle cx="{cx}" cy="{my:.1f}" r="{q}" fill="{WHITE}"/></g><circle cx="{cx}" cy="{my:.1f}" r="{q-9}" fill="{SEA}"/>'
    m = chart(n, cx-q+30, my-q+30, 2*q-60, 2*q-66, 50)
    s += locator(n, m, (cx-q+9, my-q+9, 2*q-18, 2*q-18), LIGHT, q-9)+stick(n, m, 50, NAVY, WHITE)+names(n, cx, my+q+76, 270, AMBER, "#DCE7FF", 1.14)
    return svg(s+logo(1024, 196))+column(n, n.flip(350, 684), ty, 684, source(n, 30, "#CFE0FF"), headline(n, 268, 58, 37), gap=20)+foot(n, 1040, .8, "#1D4BB0", WHITE, x=46, w=988)


# ------------------------------------------------------------------------------------------------ the lower third of a news channel
def lower(n):
    strip, H = 68, max(n.tall+n.low+58, 210)
    y1 = 1080-strip
    y0 = y1-H
    k = .3
    X = lambda x: x if n.rtl else 1080-x
    s = image(shade(crop(n, 1080, y0+10, (.5, .5))), 0, 0, 1080, y0+10)
    s += f'<defs>{grad("j1", "#2C5FD0", DEEP, box=(0, y0, 0, y1))}{shadow("j2", -6, 16, .4)}{grad("j3", WHITE, "#E9F0FD", box=(0, y0, 0, y1))}{grad("j4", GOLD, ORANGE, box=(0, y0-60, 0, y1))}</defs>'
    s += f'<g filter="url(#j2)">{rect(0, y0, 1080, H+strip, "url(#j1)")}</g>'
    a = 304
    s += path(f"M{X(a+H*k)} {y0}H{X(1090)}V{y1}H{X(a)}Z", "url(#j4)")+path(f"M{X(a+16+H*k)} {y0}H{X(1090)}V{y1}H{X(a+16)}Z", "url(#j3)")
    s += rect(0, y1, 1080, strip, NAVY)+rect(0, y1, 1080, 5, ORANGE)
    mh = H-(114 if n.spot else 82)
    m = chart(n, X(150)-126, y0+16, 252, mh, 54)
    end = y1-(80 if over(m, 252, mh) and n.spot else 74)
    s += f'<defs>{clip("j5", path(f"M{X(-10)} {y0}H{X(a+H*k)}L{X(a)} {y1}H{X(-10)}Z", "#000"))}</defs><g clip-path="url(#j5)">{locator(n, m, (min(X(-10), X(400)), y0, 410, H), DARK, 0)}<defs>{grad("j6", (0, "#173C93", 0), (1, "#163A8F", 1), box=(0, end-26, 0, end))}</defs>{rect(0, end-26, 1080, 140, "url(#j6)")}</g>'
    s += stick(n, m, 54, WHITE, NAVY)+names(n, X(148), y1-22, 250, AMBER, WHITE, 1.1)
    side = "right" if n.rtl else "left"
    cut = "polygon(20px 0,100% 0,100% 100%,0 100%)" if n.rtl else "polygon(0 0,calc(100% - 20px) 0,100% 100%,0 100%)"
    label = (f'<div class="a" style="{side}:0;top:{y0-62}px;height:62px;max-width:880px;display:flex;align-items:center;padding:0 44px;clip-path:{cut};background:linear-gradient(180deg,{GOLD},{ORANGE})">'
             f'{_said(n, he(38, NAVY), 29, 14, f"max-width:100%;color:{NAVY}")}</div>')
    tw = 1080-46-(a+16+H*k*.8+16)
    return svg(s+logo(1024, 196, dark=.4))+label+column(n, n.flip(1080-46-tw, tw), y0+34+(H-58-n.tall-n.low)/2, tw, headline(n, 236, 58, 37, color=NAVY, strong=STRONG))+foot(n, y1+strip/2+2, .78, "#1D4BB0", WHITE, x=46, w=988)


# ------------------------------------------------------------------------------------------------ two ribbons in one flowing line
def wave(n):
    top, ty = start(n, 100)
    X = lambda x: x if n.rtl else 1080-x
    y = top-142
    pts = lambda *v: [(X(px), y+py) for px, py in v]

    def flow(a, b):
        """a band between two curves, each given by start, two handles, middle, two handles, end"""
        f = lambda p: f"C{p[1][0]:.0f} {p[1][1]:.0f} {p[2][0]:.0f} {p[2][1]:.0f} {p[3][0]:.0f} {p[3][1]:.0f}C{p[4][0]:.0f} {p[4][1]:.0f} {p[5][0]:.0f} {p[5][1]:.0f} {p[6][0]:.0f} {p[6][1]:.0f}"
        b = b[::-1]
        return f"M{a[0][0]:.0f} {a[0][1]:.0f}{f(a)}L{b[0][0]:.0f} {b[0][1]:.0f}{f(b)}Z"
    edge = pts((-20, 34), (130, 108), (300, 118), (480, 66), (650, 16), (850, -56), (1100, -30))
    o2 = pts((-20, 92), (130, 142), (310, 146), (490, 92), (660, 42), (860, -34), (1100, -12))
    b1 = pts((-20, -16), (150, 128), (330, 148), (500, 84), (660, 24), (880, -72), (1100, -92))
    b2 = pts((-20, 22), (150, 150), (330, 176), (506, 116), (670, 58), (880, -18), (1100, -56))
    s = f'<defs>{grad("w1", ORANGE, "#FFC23C", ORANGE, box=(X(0), 0, X(1080), 0))}{grad("w2", "#14307A", "#3D72E6", "#17409C", box=(X(0), 0, X(1080), 0))}{shadow("w3", 8, 12, .28)}{grad("w4", WHITE, "#DFE9FC", box=(0, y, 0, 1080))}</defs>'
    h = round(y+190)
    s += image(shade(crop(n, 1080, h, (.5, .44))), 0, 0, 1080, h)
    c = edge
    s += path(f"M{c[0][0]} {c[0][1]}C{c[1][0]} {c[1][1]} {c[2][0]} {c[2][1]} {c[3][0]} {c[3][1]}C{c[4][0]} {c[4][1]} {c[5][0]} {c[5][1]} {c[6][0]} {c[6][1]}L{X(1100)} 1100L{X(-20)} 1100Z", "url(#w4)")
    s += f'<g filter="url(#w3)">{path(flow(edge, o2), "url(#w1)")}</g><g filter="url(#w3)">{path(flow(b1, b2), "url(#w2)")}</g>'
    s += open_map(n, n.flip(44, 256), top+16, 256, 1080-90-top-16, 54)
    return svg(s+logo(1024, 196, dark=.4))+column(n, n.flip(340, 694), ty, 694, f'<div style="max-width:570px">{source(n, 30, "#21489A")}</div>', headline(n, 268, 58, 37, color=NAVY, strong=STRONG), gap=20)+foot(n, 1040, .8, INK, NAVY, x=46, w=988)


# ------------------------------------------------------------------------------------------------ the table of the map room
def spread(n, x, y, wide):
    """the map of the news with its pin at x, y and the region `wide` wide; small countries come nearer"""
    m = Map(n.region, 0, 0, wide, wide*3, n.at, 0, n.land, large=True)
    if not n.at:
        m.dx, m.dy = m.dx+x-(m.box[0]+m.box[2]/2), m.dy+y-(m.box[1]+m.box[3]/2)
        return m
    if n.region != "afghanistan" and m.part:
        p = np.array(max(m.points(m.part), key=len))
        big_ = np.ptp(p, axis=0).max()
        z = min(3.2, max(1, 210/max(big_, 1)))
        m.k, m.dx, m.dy = m.k*z, m.dx*z, m.dy*z
    px, py = m.at(*n.at)
    m.dx, m.dy = m.dx+x-px, m.dy+y-py
    return m


def desk(n, night=False):
    """a large map as the ground, the photo as a print lying on it; night: the same in deep blue"""
    top = 1080-100-n.tall-n.low
    X = lambda x: x if n.rtl else 1080-x
    px, py = X(196), 408
    floor, ink = ("#02173A", WHITE) if night else ("#F4F8FF", NAVY)
    s = f'<defs>{shadow("r1", 14, 20, .5 if night else .32)}{grad("r2", (0, floor, 0), (.62, floor, .93), (1, floor, 1), box=(0, top-170, 0, top-10))}{grad("r3", GOLD, ORANGE)}</defs>'+rect(0, 0, 1080, 1080, "#0F3380" if night else "#C3D4F6")
    m = spread(n, px, py, 1180)
    s += locator(n, m, (0, 0, 1080, 1080), SEAS if night else LIGHT, 0)
    s += rect(0, top-170, 1080, 1250-top, "url(#r2)")
    s += haze("r4", "#0B2C70" if night else "#EAF1FE")
    w, x0 = 640, 384
    y0, h = 176, top-60-176
    x = n.flip(x0, w)
    if n.at:
        s += trail(X(196+58), X(x0+6), py, ink)
    s += f'<g transform="rotate({-1.6 if n.rtl else 1.6} {x+w/2} {y0+h/2})"><g filter="url(#r1)">{rect(x, y0, w, h, WHITE, 6)}</g>{image(crop(n, w-32, h-32, (.5, .5)), x+16, y0+16, w-32, h-32)}</g>'
    s += dot(X(x0+4), py, 10, ORANGE, f'stroke="{WHITE}" stroke-width="4"') if n.at else ""
    s += stick(n, m, 104, ink, NAVY if night else WHITE)
    s += badge("r5", X(196), py+86, both(n))
    return (svg(s+(logo(1028, 200) if night else logo(1028, 200, NAVY)))+column(n, 52, top, 976, source(n, 30, "#CFE0FF" if night else "#21489A"), headline(n, 262, 60, 38, color=ink, strong=AMBER if night else STRONG), gap=19)
            + foot(n, 1038, .82, "#16377C" if night else INK, ink, x=52, w=976))


# ------------------------------------------------------------------------------------------------ a pin as large as the photo in it
def marker(x, y, R, D):
    """the outline of a pin: a circle of the radius R round x, y-D that ends in a tip at x, y"""
    a = asin(R/D)-.13                                       # the sides leave the circle a little lower than a straight line to the tip would
    px, py = R*cos(a), D-R*sin(a)
    u, v, L = sin(a), cos(a), hypot(px, py)                 # the direction of the circle where they leave it
    side = lambda s: ((x+s*px, y-py), (x+s*(px-u*L*.42), y-py+v*L*.42), (x+s*L*.13, y-L*.26))
    (a0, a1, a2), (b0, b1, b2) = side(-1), side(1)
    f = lambda p: f"{p[0]:.1f} {p[1]:.1f}"
    return f"M{x} {y}C{f(a2)} {f(a1)} {f(a0)}A{R:.1f} {R:.1f} 0 1 1 {f(b0)}C{f(b1)} {f(b2)} {x} {y}Z"


def spot(n, night=False):
    """the photo stands in the head of a large pin, and its tip in the place of the news"""
    top = 1080-100-n.tall-n.low
    floor, ink = ("#02173A", WHITE) if night else ("#F4F8FF", NAVY)
    py = top-74
    R = min(276, (py-40)/2.56)
    D, px = 1.56*R, 350                                     # on the left in all languages: the logo always hangs on the right
    s = f'<defs>{shadow("x1", 14, 18, .45)}{grad("x2", (0, floor, 0), (.62, floor, .93), (1, floor, 1), box=(0, top-84, 0, top-4))}</defs>'+rect(0, 0, 1080, 1080, "#0F3380" if night else "#C3D4F6")
    m = spread(n, px, py-4, 1240)
    s += locator(n, m, (0, 0, 1080, 1080), SEAS if night else LIGHT, 0)+rect(0, top-84, 1080, 1200-top, "url(#x2)")
    s += haze("x4", "#0B2C70" if night else "#EAF1FE")
    s += "".join(f'<ellipse cx="{px}" cy="{py}" rx="{r}" ry="{r*.42:.1f}" fill="none" stroke="{ink}" stroke-width="{w}" opacity="{o}"/>' for r, w, o in ((54, 4, .9), (88, 2.6, .5), (124, 1.8, .28)))
    body = f'{grad("x3", GOLD, ORANGE, "#F27600", box=(0, py-D-R, 0, py))}' if night else f'{grad("x3", "#2E63D6", DEEP, NAVY, box=(0, py-D-R, 0, py))}'
    s += f'<defs>{body}</defs><g filter="url(#x1)">{path(marker(px, py, R, D), "url(#x3)")}</g>'
    cx, cy, q = px, py-D, R-26
    s += f'<circle cx="{cx}" cy="{cy:.1f}" r="{q+9:.1f}" fill="{WHITE}"/><defs>{clip("x5", f"""<circle cx="{cx}" cy="{cy:.1f}" r="{q:.1f}"/>""")}</defs><g clip-path="url(#x5)">{image(crop(n, 2*q, 2*q, (.5, .5)), cx-q, cy-q, 2*q, 2*q)}</g>'
    s += trail(px+66, 650, py, ink)+badge("x6", 800, py, both(n))
    return (svg(s+(logo(1028, 200) if night else logo(1028, 200, NAVY)))+column(n, 52, top, 976, source(n, 30, "#CFE0FF" if night else "#21489A"), headline(n, 262, 60, 38, color=ink, strong=AMBER if night else STRONG), gap=19)
            + foot(n, 1038, .82, "#16377C" if night else INK, ink, x=52, w=976))


LOOKS = {"poster": poster, "fold": fold, "diag": diag, "lower": lower, "wave": wave, "desk": desk, "night": lambda n: desk(n, True), "spot": spot, "beacon": lambda n: spot(n, True)}
