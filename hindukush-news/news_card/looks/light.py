"""Light designs: white and pale blue, open space, the large shapes of the logo in orange and blue."""
import cv2
import numpy as np

from ..draw import AMBER, GOLD, NAVY, ORANGE, WHITE, clip, column, foot, grad, he, headline, line, path, rect, shadow, source, svg
from ..maps import DATA, Map
from .tools import (BLUE, DARK, DEEP, INK, LIGHT, SEA, STRONG, blur, box, chart, crop, flap, globe, ground, icons, image, locator, logo, names, open_map, rounded, sail, shade,
                    stick, window)


# ------------------------------------------------------------------------------------------------ tiles, like the widgets of a phone
def bento(n):
    m, g, r, side = 36, 16, 34, 292
    W = 1080-2*m
    foot_h, head_h = 70, max(n.tall+n.low, 150)+70
    ph = W-foot_h-head_h-2*g
    px, sx = n.flip(m+side+g, W-side-g), n.flip(m, side)
    said = 178
    mh = ph-said-g
    y1, y2 = m+ph+g, m+ph+g+head_h+g
    s = ground("#F4F8FF", "#D6E2FB")+f'<defs>{blur("t5", 40)}</defs><g filter="url(#t5)" opacity=".8">{flap(n.flip(-260, 620), 560, 620, "#7FA5F3")}{flap(n.flip(620, 640), 700, 640, "#FFC257")}</g>'
    s += f'<defs>{shadow("t1", 10, 16, .13)}{grad("t2", GOLD, ORANGE)}{grad("t3", BLUE, DEEP)}{shadow("t4", 3, 5, .2)}</defs>'
    s += f'<g filter="url(#t1)">{path(box(px, m, W-side-g, ph, r), "#C9D7F5")}{path(box(sx, m, side, mh, r), SEA)}{path(box(sx, m+mh+g, side, said, r), "url(#t2)")}{path(box(m, y1, W, head_h, r), WHITE)}</g>'
    s += window(n, "w1", box(px, m, W-side-g, ph, r), px, m, W-side-g, ph, (.48, .52), shade)
    c = chart(n, sx+18, m+16, side-36, mh-(80 if n.spot else 50)-34, 56)
    s += locator(n, c, (sx, m, side, mh), LIGHT, r-4)+stick(n, c, 56, NAVY, WHITE)
    low = 80 if n.spot else 50
    s += f'<g filter="url(#t4)">{path(box(sx+12, m+mh-low-12, side-24, low, 22), WHITE)}</g>'+names(n, sx+side/2, m+mh-29, side-50, NAVY, "#48639B", 1.08)
    s += f'<defs>{clip("t6", path(box(sx, m+mh+g, side, said, r), "#000"))}</defs><g clip-path="url(#t6)"><g opacity=".16" transform="translate({sx+side*.42} {m+mh+g+said*.32})">{he(190, "#B24A00")}</g></g>'
    side_, at = ("right", 1080-sx-side) if n.rtl else ("left", sx)
    said_ = (f'<div class="a" style="{side_}:{at}px;top:{m+mh+g}px;width:{side}px;height:{said}px;padding:20px 24px;display:flex;flex-direction:column;justify-content:space-between;direction:{n.t["dir"]};color:{NAVY}">'
             f'{he(44, NAVY)}<div data-wrap="{said-20-44-20-12}" style="font:700 29px/1.32 Modam">{n.source}</div></div>')
    k = foot_h
    tile = lambda inner, look: f'<div style="height:{k}px;border-radius:24px;display:flex;align-items:center;justify-content:center;gap:14px;padding:0 26px;white-space:nowrap;box-shadow:0 8px 20px rgba(16,42,100,.13);{look}">{inner}</div>'
    row = (tile(f'{globe(1.05, WHITE)}<span style="font:700 27px/1 Modam">{n.t["site"]}</span>', f"background:linear-gradient(180deg,{BLUE},{DEEP});color:{WHITE}")
           + tile(f'<span style="font:700 26px/1 Modam">{n.t["handle"]}</span>', f"background:{WHITE};color:{NAVY};flex:1")
           + tile(icons(1.12, None, NAVY, 14), f"background:{WHITE}"))
    return (svg(s+logo(px+W-side-g-34, 196, dark=.4))+said_+column(n, m+40, y1+35+(head_h-70-n.tall-n.low)/2+min(14, n.low*.35), W-80, headline(n, 250, 58, 38, color=NAVY, strong=STRONG))
            + f'<div class="a" style="left:{m}px;top:{y2}px;width:{W}px;display:flex;gap:{g}px;direction:ltr">{row}</div>')


# ------------------------------------------------------------------------------------------------ a great curve with the bands of the brand
def arc(n):
    cx, cy, R = n.flip(872), 1648, 1140
    ring = lambda r, fill, extra="": f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" {extra}/>'
    a = shade(crop(n, 1080, 930, (.42 if n.rtl else .58, .41)))
    s = f'<defs>{grad("a1", GOLD, ORANGE, "#F47A00", box=(0, 500, 0, 960))}{grad("a2", "#2C5CC8", DEEP, box=(0, 520, 0, 1000))}{grad("a3", WHITE, "#E8EFFD", box=(0, 640, 0, 1080))}{shadow("a4", -8, 18, .3)}{shadow("a5", 8, 12, .35)}</defs>'
    s += image(a, 0, 0, 1080, 930)
    s += f'<g filter="url(#a4)">{ring(R, "url(#a1)")}</g>{ring(R-30, WHITE)}{ring(R-38, "url(#a2)")}'
    ticks = ""
    for i in range(-150, 151):                              # a fine scale on the blue band, like the wheel of the dates
        t = np.radians(i*.7-90)
        long = 20 if i % 5 == 0 else 11
        x0, y0, x1, y1 = cx+(R-44)*np.cos(t), cy+(R-44)*np.sin(t), cx+(R-44-long)*np.cos(t), cy+(R-44-long)*np.sin(t)
        if -20 < x0 < 1100 and y0 < 1100:
            ticks += f"M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}"
    s += line(ticks, "#BFD2FF", 2, 'opacity=".55" stroke-linecap="round"')+ring(R-88, "url(#a3)")+ring(R-104, "none", 'stroke="#D3DFF6" stroke-width="1.6"')
    q, mx, my = 120, n.flip(206), 0
    my = cy-((R-44)**2-(mx-cx)**2)**.5+4
    s += f'<g filter="url(#a5)"><circle cx="{mx}" cy="{my:.1f}" r="{q}" fill="{WHITE}"/></g><circle cx="{mx}" cy="{my:.1f}" r="{q-9}" fill="{SEA}"/>'
    c = chart(n, mx-q+30, my-q+30, 2*q-60, 2*q-66, 50)
    s += locator(n, c, (mx-q+9, my-q+9, 2*q-18, 2*q-18), LIGHT, q-9)+stick(n, c, 50, NAVY, WHITE)
    s += names(n, mx, my+q+70, 250, NAVY, "#48639B", 1.08)
    y = 966-n.tall-n.low
    return svg(s+logo(1024, 196, dark=.4))+column(n, n.flip(366, 664), y, 664, source(n, 29, "#21489A"), headline(n, 262, 58, 38, color=NAVY, strong=STRONG), gap=20)+foot(n, 1038, .8, INK, NAVY, x=52, w=976)


# ------------------------------------------------------------------------------------------------ the photo on banners that hang from above
def flags(n):
    g, lone = 14, 226
    w = (992-lone-3*g)/3
    y = 972-n.tall-n.low
    long = min(570, y-w*.6-26)
    ends = [(44+lone+g+(w+g)*i, w, h) for i, h in enumerate((long-52, long, long-104))]                # the same in all languages: the logo always hangs on the right
    a = shade(crop(n, 992-lone-g, long+150, (.5, .5)))
    x0 = 44+lone+g
    s = ground("#FFFFFF", "#E1EAFC")+f'<defs>{grad("f1", GOLD, ORANGE)}{grad("f2", BLUE, DEEP)}{shadow("f3", 14, 18, .22)}{blur("f4", 60)}</defs>'
    s += f'<g filter="url(#f4)" opacity=".5">{path(sail(-200, 560, 620, 240, 90), "#8FB0F5")}{path(sail(640, 700, 700, 160, 90), "#FFD48A")}</g>'
    flag = lambda x, y, w, h: rounded([(x, -30), (x+w, -30), (x+w, h+y), (x, h+.6*w+y)], (0, 0, 46, 0))
    whole = "".join(flag(x, 0, w, h) for x, w, h in ends)
    s += f'<g filter="url(#f3)">{path("".join(flag(x, 10, w, h) for x, w, h in ends), "url(#f1)")}</g>'
    s += f'<defs><clipPath id="f5">{path(whole, "#000")}</clipPath></defs><g clip-path="url(#f5)">{image(a, x0, 0, 992-lone-g, long+150)}</g>'+line(whole, "#0B2A5C", 1.2, 'opacity=".22"')
    mx, mh = 44, 398
    s += f'<g filter="url(#f3)">{path(flag(mx, 10, lone, mh), "url(#f1)")}</g>{path(flag(mx, 0, lone, mh), "url(#f2)")}<defs><clipPath id="f6">{path(flag(mx, 0, lone, mh), "#000")}</clipPath></defs>'
    c = chart(n, mx+16, 60, lone-32, 206, 52)
    s += f'<g clip-path="url(#f6)">{locator(n, c, (mx, -30, lone, 380), DARK, 0, "")}<defs>{grad("f7", (0, "#1B3F95", 0), (1, "#1B3F95", 1), box=(0, 272, 0, 332))}</defs>{rect(mx, 272, lone, 300, "url(#f7)")}</g>'
    s += stick(n, c, 52, WHITE, NAVY)+names(n, mx+lone/2, 398, lone-34, AMBER, WHITE, 1.15)
    return svg(s+logo(1024, 196, dark=.4))+column(n, 44, y, 992, source(n, 29, "#21489A"), headline(n, 258, 60, 38, color=NAVY, strong=STRONG), gap=18)+foot(n, 1032, .82, INK, NAVY, x=46, w=988)


# ------------------------------------------------------------------------------------------------ a framed photo with bright corners
def corners(n):
    x, w = 58, 964
    room = max(185, n.tall+n.low)
    h = 1080-218-room-182
    y, cut = 214, 74
    s = ground("#FFFFFF", "#EDF2FE")+f'<defs>{grad("c1", GOLD, ORANGE, to=(1, 0))}{grad("c2", "#2F63D8", DEEP)}{shadow("c3", 10, 18, .2)}{grad("c4", BLUE, "#1A3F98", to=(1, 0))}</defs>'
    s += path("M0 0H232L0 400Z", "url(#c2)")+path("M262 0H292L0 503V452Z", "#A9C3FA")+path("M306 0H314L0 541V527Z", ORANGE)
    s += dots(n)
    f = lambda d, c: rounded([(x-d+c, y-d), (x+w+d, y-d), (x+w+d, y+h+d-c), (x+w+d-c, y+h+d), (x-d, y+h+d), (x-d, y-d+c)], (10, 8, 10, 10, 8, 10))
    s += f'<g filter="url(#c3)">{path(f(13, cut+8), WHITE)}</g>{path(f(13, cut+8), "none", f"""stroke="{BLUE}" stroke-width="3" """)}'
    s += window(n, "c5", f(0, cut), x, y, w, h, (.5, .5))
    L = 250
    s += path(rounded([(x-26, y+cut+116), (x-26, y+cut-14), (x+cut-14, y-26), (x+L, y-26), (x+L-34, y-6), (x+cut-4, y-6), (x-6, y+cut-4), (x-6, y+cut+96)], (0, 16, 16, 0, 0, 10, 10, 0)), "url(#c1)")
    X, Y = x+w, y+h
    s += path(rounded([(X+26, Y-cut-116), (X+26, Y-cut+14), (X-cut+14, Y+26), (X-L, Y+26), (X-L+34, Y+6), (X-cut+4, Y+6), (X+6, Y-cut+4), (X+6, Y-cut-96)], (0, 16, 16, 0, 0, 10, 10, 0)), "url(#c1)")
    mw, top = 236, Y+56
    ty = top+(room-n.tall-n.low)/2
    mx = n.flip(48, mw)
    s += open_map(n, mx, top-10, mw, 1080-84-top, 50)
    s += path("M0 1080V1060A44 44 0 0 1 44 1016H1080V1080Z", "url(#c4)")+path("M1080 1080H964L1002 1016H1080Z", "url(#c1)")+path("M946 1080H952L990 1016H984Z", "url(#c1)")
    tx, tw = n.flip(48+mw+40, 984-mw-40), 984-mw-40
    s += rect(n.flip(1080-48-9, 9), ty+2, 9, n.tall+n.low-6, "url(#c8)", 4.5)+f'<defs>{grad("c8", GOLD, ORANGE)}</defs>'
    return (svg(s+logo(1024, 214, NAVY))+column(n, tx if n.rtl else tx+32, ty, tw-32, source(n, 28, "#21489A"), headline(n, 226, 54, 35, color=NAVY, strong=STRONG), gap=16)
            + foot(n, 1048, .8, "rgba(255,255,255,.16)", WHITE, x=48, w=878))


def dots(n, x=150, y=18, w=640, fill="#C3D4F6", step=8.6, r=2.5):
    """the lands of the world as a screen of dots"""
    m = Map("world", x, y, w, 190)
    img = np.zeros((1080, 1080), np.uint8)
    cv2.fillPoly(img, [np.int32(p) for p in m.points(DATA["regions"]["world"]) if len(p) > 2], 1)
    out = ""
    for j in range(int(190/step)+1):
        for i in range(int(w/step)+1):
            u, v = x+i*step, y+j*step
            if img[min(1079, int(v)), min(1079, int(u))]:
                out += f"M{u-r:.1f} {v:.1f}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0"
    return path(out, fill)


LOOKS = {"bento": bento, "arc": arc, "flags": flags, "corners": corners}
