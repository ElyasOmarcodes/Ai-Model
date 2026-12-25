"""More light designs."""
from math import cos, pi, radians, sin

import cv2
import numpy as np

from ..draw import AMBER, GOLD, NAVY, ORANGE, WHITE, clip, column, dot, foot, grad, headline, line, mask, path, rect, shadow, source, svg, txt
from ..photo import bgr, ease, mix, picture
from .tools import (BLUE, DEEP, INK, LIGHT, SEA, STRONG, WARM, backdrop, blur, box, centre_foot, chart, crop, flap, ground, image, laid, locator, logo, names, open_map, over, pill,
                    rounded, start, stick, window)


# ------------------------------------------------------------------------------------------------ the sister of the rate card
def sheet(n):
    x, w, pad, side = 44, 992, 18, 232
    bottom = 948
    h = bottom-136
    y = 136
    ph = h-2*pad-n.tall-n.low-40
    cx, px, pw = n.flip(x+pad, side), n.flip(x+pad+side+14, w-2*pad-side-14), w-2*pad-side-14
    s = backdrop()
    s += f'<defs>{blur("s1", 26)}{clip("s2", rect(x, y, w, h, "#000", 46))}{shadow("s3", 18, 30, .2)}{grad("s4", "#FFA02A", "#FF8B0A")}{shadow("s5", 8, 12, .2)}</defs>'
    s += f'<g filter="url(#s3)">{rect(x, y, w, h, "#E9F0FE", 46)}</g><g clip-path="url(#s2)"><g filter="url(#s1)">{backdrop("be")}</g>{rect(x, y, w, h, "#FFFFFF", 0, """opacity=".66" """)}</g>'
    s += rect(x+1, y+1, w-2, h-2, "none", 45, 'stroke="#fff" stroke-width="2"')
    s += f'<g filter="url(#s5)">{rect(cx, y+pad, side, ph, "url(#s4)", 30)}{rect(px, y+pad, pw, ph, "#DDE7FB", 30)}</g>'
    s += window(n, "s6", box(px, y+pad, pw, ph, 30), px, y+pad, pw, ph, (.5, .5))
    c = chart(n, cx+16, y+pad+26, side-32, ph-(126 if n.spot else 100)-26, 54)
    low = y+pad+ph
    soft = low-(180 if over(c, side-32, ph-152) else 124)   # a map that came nearer goes on behind the names: it fades away sooner
    s += locator(n, c, (cx, y+pad, side, ph), WARM, 30)
    s += f'<defs>{clip("s7", rect(cx, y+pad, side, ph, "#000", 30))}{grad("s8", (0, "#FF930F", 0), (1, "#FF8F0D", 1), box=(0, soft, 0, low-92))}</defs><g clip-path="url(#s7)">{rect(cx, soft, side, low-soft, "url(#s8)")}</g>'
    s += stick(n, c, 54, NAVY, WHITE)
    s += names(n, cx+side/2, y+pad+ph-26, side-30, WHITE, NAVY, 1.16)
    return (svg(s+logo(1030, 196, NAVY))+column(n, x+38, y+pad+ph+28, w-76, source(n, 28, "#21489A"), headline(n, 250, 56, 36, color=NAVY, strong=STRONG), gap=18)
            + pill(n, 1008, .98))


# ------------------------------------------------------------------------------------------------ the photo melts into white
def melt(n):
    top, ty = start(n, 104)
    p = n.pic
    a = laid(n, max(top+30, min(1080*p.h/p.w, top+110)), (.5, .46))
    x, y = p.grid()
    v = y+(x-540)*(.16 if n.rtl else -.16)                                                # the melting line rises towards the map
    t = ease(v, top-250, top-30)
    a = mix(a, a*.55+.45*bgr("#C9DAFB"), ease(v, top-330, top-120)*.8)
    paper = mix(np.broadcast_to(bgr("#FFFFFF"), a.shape), bgr("#E3ECFD"), ease(np.broadcast_to(y, a.shape[:2]), top, 1080))
    a = mix(a, paper, np.broadcast_to(t, a.shape[:2]))
    s = f'<defs>{blur("m1", 34)}{grad("m2", "#5C8BF0", "#2450B4")}{grad("m3", "#FFC53D", "#FF8A00")}</defs>'
    s += f'<g filter="url(#m1)">{flap(n.flip(-150, 430), top-70, 430, "url(#m2)", """opacity=".34" """)}{flap(n.flip(760, 420), top+60, 420, "url(#m3)", """opacity=".42" """)}</g>'
    s += open_map(n, n.flip(44, 256), top-26, 256, 1080-94-top+26, 54)
    tx, tw = n.flip(330, 706), 706
    ex = n.flip(1052)
    s += line(f"M{ex} {top-44}V{1080-92}", "#7C9BD8", 2, 'stroke-dasharray="7 7"')
    return picture(a)+svg(s+logo(1024, 196, dark=.42))+column(n, tx-(14 if n.rtl else -14), ty, tw, source(n, 30, "#21489A"), headline(n, 262, 58, 36, color=NAVY, strong=STRONG), gap=20)+centre_foot(n, 1034, .8, INK, NAVY, STRONG)


# ------------------------------------------------------------------------------------------------ torn paper
def rough(m, seed, *parts):
    """a random line of m points: the sum of soft noises (width of a wave in points, height)"""
    rng, out = np.random.default_rng(seed), np.zeros(m, np.float32)
    for wide, high in parts:
        k = int(m/wide)+4
        out += np.interp(np.arange(m)/wide, np.arange(k), rng.normal(0, 1, k)).astype(np.float32)*high if wide > 3 else rng.normal(0, 1, m).astype(np.float32)*high
    return out


def torn(n):
    p = n.pic
    top, ty = start(n, 96)
    a = laid(n, max(top-30, min(1080*p.h/p.w, top+60)), (.5, .5))
    S = p.scale
    x, y = p.grid()
    u = np.arange(2400, dtype=np.float32)*1080/2400                                       # the tear is drawn once, whatever the size of the picture
    edge_ = lambda seed, *q: np.interp(x[0], u, rough(2400, seed, *q)).astype(np.float32)
    fall = (x[0]-540)*(-.045 if n.rtl else .045)
    e1 = top-58+fall+edge_(5, (420, 7), (130, 4.5), (44, 2.6), (15, 1.4), (5, .7))
    core = 9+np.abs(edge_(9, (200, 6), (60, 4.5), (18, 2.5), (6, 1.0)))
    e0 = e1-30+edge_(12, (500, 8), (120, 4.5), (40, 2.4), (13, 1.3), (5, .6))+(x[0]-540)*(-.02 if n.rtl else .02)
    core0 = 4+np.abs(edge_(14, (150, 4), (40, 2.5), (12, 1.4)))
    yy = np.broadcast_to(y, a.shape[:2])
    noise = grain(a.shape[:2], S)
    edge = lambda e: ((yy-e)*S+.5).clip(0, 1)

    def dim(v, e, near, far):
        """the shadow of a torn sheet: its own shape, blurred twice"""
        m = cv2.resize(edge(e), (540, round(540*v.shape[0]/v.shape[1])), interpolation=cv2.INTER_AREA)
        m = cv2.GaussianBlur(m, (0, 0), near/2)*.62+cv2.GaussianBlur(m, (0, 0), far/2)*.44
        return v*(1-cv2.resize(m, v.shape[1::-1], interpolation=cv2.INTER_LINEAR))[..., None]

    a = dim(a, e0, 6, 34)
    white = (np.float32([.985, .975, .965])+noise[..., None]*.035).clip(0, 1)
    orange = mix(np.broadcast_to(bgr("#FFB52E"), a.shape), bgr("#FB8500"), np.broadcast_to(x/1080, a.shape[:2]))*(1+noise[..., None]*.03)
    a = mix(a, white, edge(e0))
    a = mix(a, dim(orange, e1, 5, 20), edge(e0+core0))
    paper = mix(np.broadcast_to(bgr("#FBFCFF"), a.shape), bgr("#E6EDFC"), ease(yy, top-40, 1080))*(1+noise[..., None]*.012)
    a = mix(a, white, edge(e1))
    a = mix(a, paper, edge(e1+core))
    s = open_map(n, n.flip(44, 256), top+4, 256, 1080-88-top, 54)
    return picture(a)+svg(s+logo(1024, 196, dark=.42))+column(n, n.flip(336, 700), ty, 700, source(n, 29, "#21489A"), headline(n, 262, 58, 36, color=NAVY, strong=STRONG), gap=19)+foot(n, 1034, .8, INK, NAVY, x=44, w=992)


def grain(size, S):
    """the grain of paper: fibres of several lengths, -1 .. 1"""
    rng = np.random.default_rng(3)
    v = rng.normal(0, 1, size).astype(np.float32)
    v = cv2.GaussianBlur(v, (0, 0), .8*S, sigmaY=.35*S+.1)*1.6+cv2.GaussianBlur(rng.normal(0, 1, size).astype(np.float32), (0, 0), 2.2*S)*5
    return (v/max(v.std(), 1e-6)*.45).clip(-1.4, 1.4)


# ------------------------------------------------------------------------------------------------ a photo that makes room for logo and map
def notch(n):
    M, r = 34, 40
    bottom = 1080-126-n.tall-n.low
    lw, lh, mw, mh = 268, 128, 276, 226
    X = 1080-M
    if n.rtl:
        p = [(M, M), (X-lw, M), (X-lw, M+lh), (X, M+lh), (X, bottom), (M+mw, bottom), (M+mw, bottom-mh), (M, bottom-mh)]
    else:
        p = [(M, M), (X-lw, M), (X-lw, M+lh), (X, M+lh), (X, bottom-mh), (X-mw, bottom-mh), (X-mw, bottom), (M, bottom)]
    d = rounded(p, r)
    s = ground("#FFFFFF", "#DEE8FC")+f'<defs>{shadow("n1", 14, 20, .2)}{grad("n2", GOLD, ORANGE)}{blur("n3", 50)}</defs>'
    s += f'<g filter="url(#n3)" opacity=".55">{flap(n.flip(-120, 520), 640, 520, "#9DBBF8")}{flap(n.flip(720, 460), 760, 460, "#FFD489")}</g>'
    s += f'<g filter="url(#n1)">{path(d, "#C9D8F6")}</g>'+window(n, "n4", d, M, M, X-M, bottom-M, (.5, .5))
    # an amber line runs along the step above the map
    a = [(n.flip(M+16), bottom-mh+15), (n.flip(M+mw-15), bottom-mh+15), (n.flip(M+mw-15), bottom-16)]
    s += line(f"M{a[0][0]} {a[0][1]}H{a[1][0]+(-34 if n.rtl else 34)}Q{a[1][0]} {a[1][1]} {a[1][0]} {a[1][1]+34}V{a[2][1]}", "url(#n5)", 6, 'stroke-linecap="round" fill="none"')+f'<defs>{grad("n5", ORANGE, GOLD, box=(a[0][0], a[0][1], a[2][0], a[2][1]))}</defs>'
    mx, my = n.flip(M, mw-34), bottom-mh+36
    end = 1080-104
    s += open_map(n, mx, my, mw-34, end-my, 56, k=1.12, wide=1.16, up=.62)
    tw = 1080-2*46-mw-10
    return svg(s+logo(1036, 214, NAVY))+column(n, n.flip(1080-46-tw, tw), bottom+38, tw, source(n, 29, "#21489A"), headline(n, 250, 56, 36, color=NAVY, strong=STRONG), gap=18)+foot(n, 1038, .8, INK, NAVY, x=46, w=988)


# ------------------------------------------------------------------------------------------------ planet and moon
def disc(n):
    cx, cy, R = 402, 262, 392                               # the same in all languages: the logo always hangs on the right
    s = ground("#FFFFFF", "#E2EBFD")+f'<defs>{grad("d1", GOLD, ORANGE)}{grad("d2", "#5F8DF0", BLUE)}{shadow("d3", 12, 18, .22)}{blur("d4", 60)}</defs>'
    s += f'<g filter="url(#d4)" opacity=".5">{flap(620, 420, 640, "#A9C4FA")}{flap(-160, 800, 460, "#FFD995")}</g>'
    ring = lambda r, stroke, w, extra="": f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{stroke}" stroke-width="{w}" {extra}/>'

    def arc(r, a, b, stroke, w, extra=""):
        x0, y0, x1, y1 = cx+r*cos(radians(a)), cy+r*sin(radians(a)), cx+r*cos(radians(b)), cy+r*sin(radians(b))
        return line(f"M{x0:.1f} {y0:.1f}A{r} {r} 0 {int(b-a > 180)} 1 {x1:.1f} {y1:.1f}", stroke, w, f'fill="none" stroke-linecap="round" {extra}')
    top = 1080-100-n.tall-n.low
    q = 124
    mx, my = 890, min(506, top-22-76-q)
    orbit = ((mx-cx)**2+(my-cy)**2)**.5
    s += ring(R+70, "#C6D6F7", 1.6)+ring(orbit, "#C6D6F7", 1.6, 'stroke-dasharray="3 9" stroke-linecap="round"')
    s += arc(R+36, -8, 118, "url(#d2)", 5)+arc(R+16, 18, 150, "url(#d1)", 16)
    for r, a, c, z in ((R+36, 122, BLUE, 8), (R+70, 62, ORANGE, 9), (orbit, 47, BLUE, 6), (R+70, -14, "#9DBBF8", 7)):
        s += dot(round(cx+r*cos(radians(a)), 1), round(cy+r*sin(radians(a)), 1), z, c)
    a = crop(n, 2*R, 2*R, (.54, .54))
    s += f'<defs>{clip("d5", f"""<circle cx="{cx}" cy="{cy}" r="{R}"/>""")}</defs><g clip-path="url(#d5)">{image(a, cx-R, cy-R, 2*R, 2*R)}</g>'
    s += f'<g filter="url(#d3)"><circle cx="{mx}" cy="{my}" r="{q}" fill="{WHITE}"/></g><circle cx="{mx}" cy="{my}" r="{q-9}" fill="{SEA}"/>'
    c = chart(n, mx-q+30, my-q+30, 2*q-60, 2*q-66, 50)
    s += locator(n, c, (mx-q+9, my-q+9, 2*q-18, 2*q-18), LIGHT, q-9)+stick(n, c, 50, NAVY, WHITE)
    s += names(n, mx, my+q+76, 260, NAVY, "#48639B", 1.1)
    return svg(s+logo(1028, 200, NAVY))+column(n, 48, top, 984, source(n, 29, "#21489A"), headline(n, 268, 62, 38, color=NAVY, strong=STRONG), gap=19)+foot(n, 1036, .82, INK, NAVY, x=48, w=984)


# ------------------------------------------------------------------------------------------------ newspaper
def press(n):
    M = 48
    s = rect(0, 0, 1080, 1080, "#FBFCFF")
    s += rect(M, 146, 1080-2*M, 5, NAVY)+rect(M, 156, 1080-2*M, 1.6, NAVY)
    ty = 188
    y0 = ty+n.tall+n.low+26
    y1, side = 1000, 236
    mx, px, pw = n.flip(M, side), n.flip(M+side+18, 1080-2*M-side-18), 1080-2*M-side-18
    s += image(crop(n, pw, y1-y0, (.5, .5)), px, y0, pw, y1-y0)
    s += rect(mx, y0, side, y1-y0, "#E9F0FE")
    c = chart(n, mx+16, y0+22, side-32, y1-y0-136, 58)
    s += locator(n, c, (mx, y0, side, y1-y0-84), LIGHT, 0)+stick(n, c, 58, NAVY, WHITE)
    s += rect(mx, y1-84, side, 84, NAVY)+rect(mx, y1-84, side, 5, AMBER)+names(n, mx+side/2, y1-20, side-24, WHITE, "#AFC5F2", 1.0)
    s += rect(M, 1016, 1080-2*M, 1.6, NAVY)
    top = (f'<div class="a" style="left:{M}px;top:84px;height:44px;display:flex;align-items:center;gap:16px;direction:ltr;color:{NAVY};font:700 24px/1 Modam;white-space:nowrap">'
           f'<span>{n.t["site"]}</span><i style="width:3px;height:24px;background:{ORANGE};transform:skewX(-23deg)"></i><span style="font-weight:400">{n.t["handle"]}</span></div>')
    return (svg(s+logo(1032, 210, NAVY))+top+column(n, M, ty, 1080-2*M, source(n, 29, "#21489A"), headline(n, 270, 66, 40, color=NAVY, strong=STRONG), gap=18)
            + foot(n, 1047, .74, INK, NAVY, x=M, w=1080-2*M))


# ------------------------------------------------------------------------------------------------ the arch of Herat
def portal(x0, x1, base, spring, apex):
    """a Timurid arch: upright sides, a tight curve at the shoulder, an almost straight line to the tip"""
    m, w = (x0+x1)/2, (x1-x0)/2
    h = spring-apex
    q = lambda s: (f"C{m+s*w:.1f} {spring-.36*h:.1f} {m+s*w*.94:.1f} {spring-.56*h:.1f} {m+s*w*.76:.1f} {spring-.67*h:.1f}", f"C{m+s*w*.52:.1f} {spring-.82*h:.1f} {m+s*w*.24:.1f} {spring-.915*h:.1f} {m:.1f} {apex:.1f}")
    a, b = q(-1)
    right = (f"C{m+w*.24:.1f} {spring-.915*h:.1f} {m+w*.52:.1f} {spring-.82*h:.1f} {m+w*.76:.1f} {spring-.67*h:.1f}C{m+w*.94:.1f} {spring-.56*h:.1f} {m+w:.1f} {spring-.36*h:.1f} {m+w:.1f} {spring:.1f}")
    return f"M{x0} {base}V{spring}{a}{b}{right}V{base}Z"


def girih(x, y, w, h, a=54):
    """a net of eight-pointed stars and crosses, as on the tiles of Herat"""
    out = ""
    for j in range(int(h/(2*a))+2):
        for i in range(int(w/(2*a))+2):
            u, v = x+i*2*a, y+j*2*a
            pts = [(u+a*(1 if k % 2 == 0 else .7654)*cos(k*pi/8), v+a*(1 if k % 2 == 0 else .7654)*sin(k*pi/8)) for k in range(16)]
            out += "M"+"L".join(f"{p:.1f} {q:.1f}" for p, q in pts)+"Z"
    return out


def arch(n):
    base = 1080-150-n.tall-n.low-108
    x0, x1, spring, apex = 100, 980, 366, 66
    d = portal(x0, x1, base, spring, apex)
    s = ground("#FFFFFF", "#E4ECFD")+f'<defs>{grad("h1", GOLD, ORANGE)}{shadow("h2", 12, 18, .25)}{grad("h3", (0, "#fff"), (.62, "#fff"), (1, "#000"), box=(0, 0, 0, base+40))}{mask("h4", rect(0, 0, 1080, 1080, "url(#h3)"))}{clip("h5", path(d, "#000"))}</defs>'
    s += f'<g mask="url(#h4)" opacity=".8">{line(girih(0, 0, 1080, base), "#CBDAF8", 1.6)}</g>'
    s += line(portal(x0-26, x1+26, base+13, spring+4, apex-22), "#7EA2EE", 2)+line(portal(x0-14, x1+14, base+14, spring+2, apex-12), "url(#h1)", 7, 'stroke-linejoin="miter"')
    s += path(portal(x0-5, x1+5, base+5, spring, apex-5), WHITE)
    s += f'<g clip-path="url(#h5)">{image(crop(n, x1-x0, base-apex, (.5, .58)), x0, apex, x1-x0, base-apex)}</g>'
    q, mx, my = 104, 540, base+8
    s += f'<g filter="url(#h2)"><circle cx="{mx}" cy="{my}" r="{q}" fill="{WHITE}"/></g><circle cx="{mx}" cy="{my}" r="{q-8}" fill="{SEA}"/><circle cx="{mx}" cy="{my}" r="{q-3.5}" fill="none" stroke="url(#h1)" stroke-width="3"/>'
    c = chart(n, mx-q+26, my-q+26, 2*q-52, 2*q-58, 46)
    s += locator(n, c, (mx-q+8, my-q+8, 2*q-16, 2*q-16), LIGHT, q-8)+stick(n, c, 46, NAVY, WHITE)
    if n.spot:
        s += txt(n.flip(840), base+70, n.spot, 32, NAVY, 700, fit=300)+txt(n.flip(240), base+70, n.area, 28, "#3F5C97", 400, fit=300)
        s += line(f"M{540+124} {base+60}h40M{540-124} {base+60}h-40", ORANGE, 3, 'stroke-linecap="round"')
    top = base+130
    return (svg(s+logo(1036, 180, NAVY))+column(n, 60, top, 960, source(n, 28, "#21489A"), headline(n, 246, 54, 36, color=NAVY, strong=STRONG, center=True), gap=18, center=True)
            + centre_foot(n, 1038, .8, INK, NAVY, STRONG))


# ------------------------------------------------------------------------------------------------ a pile of prints and a stamp
def stamp(x, y, w, h, r=5.5, step=17.4):
    """a sheet with the perforated edge of a postage stamp"""
    nx, ny = round(w/step), round(h/step)
    d = f"M{x} {y}"
    for i in range(nx):
        a = w/nx
        d += f"h{(a-2*r)/2:.2f}a{r} {r} 0 0 0 {2*r} 0h{(a-2*r)/2:.2f}"
    for i in range(ny):
        a = h/ny
        d += f"v{(a-2*r)/2:.2f}a{r} {r} 0 0 0 0 {2*r}v{(a-2*r)/2:.2f}"
    for i in range(nx):
        a = w/nx
        d += f"h{-(a-2*r)/2:.2f}a{r} {r} 0 0 0 {-2*r} 0h{-(a-2*r)/2:.2f}"
    for i in range(ny):
        a = h/ny
        d += f"v{-(a-2*r)/2:.2f}a{r} {r} 0 0 0 0 {-2*r}v{-(a-2*r)/2:.2f}"
    return d+"Z"


def stack(n):
    top = 1080-100-n.tall-n.low
    x, y, w = 74, 152, 932
    h = top-46-y
    t = 1 if n.rtl else -1
    s = ground("#F8FAFF", "#DEE8FC")+f'<defs>{shadow("k1", 10, 16, .22)}{grad("k2", GOLD, ORANGE, to=(1, 0))}{grad("k3", "#3668DA", DEEP, to=(1, 0))}{shadow("k4", 8, 9, .34)}</defs>'
    s += f'<g filter="url(#k1)" transform="rotate({-3.4*t} 540 {y+h/2})">{rect(x+6, y, w-12, h, "url(#k3)", 10)}</g>'
    s += f'<g filter="url(#k1)" transform="rotate({2.3*t} 540 {y+h/2})">{rect(x, y, w, h, "url(#k2)", 10)}</g>'
    s += f'<g filter="url(#k1)">{rect(x, y, w, h, WHITE, 8)}</g>'+image(crop(n, w-28, h-28, (.56 if n.rtl else .44, .5)), x+14, y+14, w-28, h-28)
    sw, sh = 238, 282
    mx, my = n.flip(38, sw), y+h-sh+34
    s += f'<g transform="rotate({-5*t} {mx+sw/2} {my+sh/2})"><g filter="url(#k4)">{path(stamp(mx, my, sw, sh), WHITE)}</g>{rect(mx+15, my+15, sw-30, sh-30, SEA)}'
    c = chart(n, mx+32, my+30, sw-64, sh-138 if n.spot else sh-116, 50)
    s += locator(n, c, (mx+15, my+15, sw-30, sh-30-76), LIGHT, 0)+stick(n, c, 50, NAVY, WHITE)
    s += rect(mx+15, my+sh-91, sw-30, 76, NAVY)+names(n, mx+sw/2, my+sh-34, sw-48, AMBER, WHITE, .98)+"</g>"
    return svg(s+logo(1032, 190, NAVY))+column(n, 52, top, 976, source(n, 29, "#21489A"), headline(n, 262, 60, 38, color=NAVY, strong=STRONG), gap=18)+foot(n, 1036, .82, INK, NAVY, x=52, w=976)


LOOKS = {"sheet": sheet, "melt": melt, "torn": torn, "notch": notch, "disc": disc, "press": press, "arch": arch, "stack": stack}
