"""Dark designs: the photo and the deep blue of the brand."""
from math import cos, pi, radians, sin

import numpy as np

from ..designs import scene
from ..draw import AMBER, GOLD, NAVY, ORANGE, WHITE, _said, clip, column, contour, foot, grad, he, headline, line, mask, path, rect, shadow, source, svg, txt
from ..photo import bgr, ease, mix, picture
from .tools import CLOTH, DARK, DEEP, NIGHT, big, both, centre_foot, chart, crop, grade, image, laid, locator, logo, names, open_map, ramp, rounded, shade, start, stick

# a skyline of mountains, 0 .. 1
RIDGE = (.62, .64, .70, .78, .74, .80, .92, 1.0, .90, .84, .88, .79, .66, .60, .64, .55, .47, .50, .43, .38, .41, .35, .29, .31, .26, .22, .24, .19, .16, .17, .13, .11)


def said(n, size, ink=AMBER, sign=AMBER, weight=700, gap=16, high=1.75):
    """who says it, beside the plain amber letter of the logo"""
    return _said(n, he(size*high, sign), size, gap, f"max-width:100%;color:{ink};font-weight:{weight}")


# ------------------------------------------------------------------------------------------------ the card of today, every part refined
def own(n):
    top, ty = start(n, 122)
    s = f'<defs>{grad("o1", "#000", "#fff", box=(0, top-40, 0, top+150))}{mask("o2", rect(0, 0, 1080, 1080, "url(#o1)"))}{grad("o3", (0, "#C9DAFF", .75), (1, "#C9DAFF", .1), box=(0, top-260, 0, top-90))}</defs>'
    s += f'<g mask="url(#o2)">{big(-330, top+30, 1720, "#062A5E", """opacity=".62" """)}</g>'
    r, cx, cy = 78, n.flip(1062), top-170
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#o3)" stroke-width="3.5"/>'
    ex, y1 = n.flip(1036), ty+51+17
    hatch = "".join(f"M{n.flip(700+i*21)} 1010l{42 if n.rtl else -42} -70" for i in range(15))
    s += f'<defs>{grad("o4", (0, "#000"), (.4, "#fff"), (1, "#fff"), box=(n.flip(660), 0, n.flip(1040), 0))}{mask("o5", rect(0, 0, 1080, 1080, "url(#o4)"))}</defs><g mask="url(#o5)">{line(hatch, "#1D55B8", 2, """opacity=".5" """)}</g>'
    s += line(f"M{ex} {top-34}V{1080-92}", "#C9D8FA", 2, 'stroke-dasharray="7 7" opacity=".85"')
    s += line(f"M{n.flip(1062)} {y1}H{n.flip(1050)}M{n.flip(1022)} {y1}H{n.flip(560)}", "#C9D8FA", 2, 'stroke-dasharray="7 7" opacity=".85"')
    s += open_map(n, n.flip(40, 262), top-66, 262, 1080-104-top+66, 60, NIGHT, AMBER, "#DCE7FF", WHITE, NAVY, 1.12)
    return (picture(scene(n, top-86, (.5, .5)))+svg(s+logo(1024, 196))+column(n, n.flip(336, 676), ty, 676, said(n, 30, AMBER, AMBER, 400), headline(n, 280, 58, 37), gap=34)
            + centre_foot(n, 1034, .8, "#1B459F"))


# ------------------------------------------------------------------------------------------------ the sister of the date card: a cloth sewn round a white line
def panel(x, y, w, h, r=26):
    return f"M{x} {y}H{x+w}V{y+h-r}A{r} {r} 0 0 1 {x+w-r} {y+h}H{x+r}A{r} {r} 0 0 1 {x} {y+h-r}Z"


def cloth(n):
    top, ty = start(n, 112)
    Y, thick, w = top-62, 22, 262
    a = n.flip(58, w)
    end = min(1080-92, max(Y+330, 1080-112-20))
    s = f'<defs><radialGradient id="q0" gradientUnits="userSpaceOnUse" cx="540" cy="{Y}" r="820"><stop offset="0" stop-color="#05306E"/><stop offset=".6" stop-color="{NAVY}"/><stop offset="1" stop-color="#011531"/></radialGradient></defs>'
    s += rect(0, Y, 1080, 1080-Y, "url(#q0)")+f'<g clip-path="url(#q9)">{contour("#08295A", "#0B3068", 1)}{big(-190, Y+90, 1500, "#04254F")}</g><defs>{clip("q9", rect(0, Y, 1080, 1080-Y, "#000"))}</defs>'
    s += image(shade(crop(n, 1080, Y+4, (.5, .5))), 0, 0, 1080, Y+4)
    s += f'<defs>{shadow("q1", 12, 14, .5)}{shadow("q2", 3, 4, .45)}{grad("q3", ORANGE, GOLD, box=(0, Y, 0, end))}{grad("q4", (0, "#FFB02E"), (.35, "#FF9A12"), (1, "#E87400"), box=(0, Y-5, 0, Y+thick+4))}'
    s += f'{grad("q5", (0, "#8A3A00", .42), (1, "#8A3A00", 0), box=(0, Y+thick+4, 0, Y+thick+22))}{clip("q6", path(panel(a, Y-5, w, end-Y+5), "#000"))}</defs>'
    s += f'<g filter="url(#q2)">{rect(-20, Y, 1120, thick, WHITE)}</g>'
    s += f'<g filter="url(#q1)">{path(panel(a, Y+4, w, end-Y+6), WHITE)}</g><g filter="url(#q2)">{path(panel(a, Y-5, w, end-Y+5), "url(#q3)")}</g>'
    y0 = Y+thick+24
    c = chart(n, a+22, y0, w-44, end-y0-(118 if n.spot else 88), 58)
    s += f'<g clip-path="url(#q6)">{locator(n, c, (a, y0-10, w, end-y0+10), CLOTH, 0)}<defs>{grad("q7", (0, "#FFAE1C", 0), (1, "#FFAE1C", 1), box=(0, end-116, 0, end-86))}</defs>{rect(a, end-116, w, 118, "url(#q7)")}'
    s += f'{rect(a, Y-5, w, thick+9, "url(#q4)")}{rect(a, Y+thick+4, w, 18, "url(#q5)")}</g>'+line(f"M{a} {Y+thick+15}H{a+w}", "#7A3500", 2, 'stroke-dasharray="9 6" opacity=".8"')
    s += stick(n, c, 58, NAVY, WHITE)+names(n, a+w/2, end-26, w-34, NAVY, NAVY, 1.22)
    return (svg(s+logo(1024, 196, dark=.4))+column(n, n.flip(362, 672), ty+6, 672, source(n, 30, AMBER), headline(n, 270, 58, 37), gap=22)+centre_foot(n, 1040, .8, "#16377C"))


# ------------------------------------------------------------------------------------------------ voice + Hindu Kush: a sound whose bars are the ridge
def voice(n):
    top, ty = start(n, 104)
    y = top-24
    a = laid(n, y+30, (.5, .42))
    s = f'<defs>{grad("v1", (0, "#2F64D6"), (.3, "#1C49AC"), (.62, "#113583"), (1, "#0A2258"), box=(0, y-170, 0, 1080))}{grad("v2", (0, "#9CBBFF", .62), (1, "#5C8BF0", .5), box=(0, y-230, 0, y))}{grad("v3", GOLD, ORANGE, box=(0, y-210, 0, y))}{shadow("v5", -2, 8, .35)}</defs>'
    wide, step = 14, 22.5
    m = int(1080/step)+1
    at = lambda t: float(np.interp(t*(len(RIDGE)-1), range(len(RIDGE)), RIDGE))
    rng = np.random.default_rng(4)
    beat = rng.uniform(.72, 1.0, m)
    back = front = amber = ""
    for i in range(m):
        x = n.flip(1080-(i+1)*step+(step-wide)/2, wide)                                  # the highest peaks stand at the side of the texts
        h = at(i/(m-1))
        b, f = 34+158*h*(.86+.14*sin(i*1.7)), 20+130*h*beat[i]
        bar = lambda h: f"M{x:.1f} {y+30}V{y-h+wide/2:.1f}A{wide/2} {wide/2} 0 0 1 {x+wide:.1f} {y-h+wide/2:.1f}V{y+30}Z"
        back += bar(b)
        if 5 <= i <= 9:
            amber += bar(f)
        else:
            front += bar(f)
    s += path(back, "url(#v2)")+f'<g filter="url(#v5)">{path(front, "url(#v1)")}{path(amber, "url(#v3)")}</g>'+rect(0, y+26, 1080, 1080-y, "url(#v1)")
    s += f'<defs>{clip("v6", rect(0, y+26, 1080, 1080, "#000"))}</defs><g clip-path="url(#v6)">{contour("#2A57B8", "#2F60C6", 1, """opacity=".26" """)}</g>'
    s += open_map(n, n.flip(40, 266), top+8, 266, 1080-92-top, 58, DARK, AMBER, "#DCE7FF", WHITE, NAVY, 1.12)
    return picture(a)+svg(s+logo(1024, 196, dark=.42))+column(n, n.flip(338, 698), ty+10, 698, source(n, 30, "#CFE0FF"), headline(n, 268, 58, 37), gap=20)+foot(n, 1040, .8, "#2450B4", WHITE, x=44, w=992)


# ------------------------------------------------------------------------------------------------ a sheet of the atlas: frame, degrees, crossing lines
def degrees(n):
    lon, lat = n.at
    f = lambda v, a, b: f"{abs(v):.2f}° {a if v >= 0 else b}"
    return f(lat, "N", "S"), f(lon, "E", "W")


def geo(n):
    top = 1080-118-n.tall-n.low
    a = scene(n, top-60, (.5, .5))
    e, q = 34, 276
    s = line(f"M806 {e}H{e}V{1080-e}H{1080-e}V{e}H1030", "#DCE7FF", 1.4, 'opacity=".55"')
    ticks = "".join(f"M{e+i*(1080-2*e)/40:.1f} {1080-e}v-{14 if i % 5 == 0 else 7}{f"M{e+i*(1080-2*e)/40:.1f} {e}v{14 if i % 5 == 0 else 7}" if i < 31 else ""}M{e} {e+i*(1080-2*e)/40:.1f}h{14 if i % 5 == 0 else 7}M{1080-e} {e+i*(1080-2*e)/40:.1f}h-{14 if i % 5 == 0 else 7}" for i in range(1, 40))
    s += line(ticks, "#DCE7FF", 1.4, 'opacity=".6"')
    L, w = 54, 6
    s += line(f"M{e} {e+L}V{e}H{e+L}M{1080-e-L} {1080-e}H{1080-e}V{1080-e-L}M{e} {1080-e-L}V{1080-e}H{e+L}M{1080-e} {e+L}V{e}H{1080-e-L}", AMBER, w)
    mx, my = n.flip(e+34, q), 1080-e-34-q-44
    s += f'<defs>{shadow("y1", 10, 16, .5)}{clip("y2", rect(mx, my, q, q, "#000"))}</defs><g filter="url(#y1)">{rect(mx, my, q, q+44, "#0A2A62")}</g>{rect(mx, my, q, q, "#0B2C68")}'
    c = chart(n, mx+20, my+22, q-40, q-38, 60)
    s += locator(n, c, (mx, my, q, q), DARK, 0)
    if n.at:
        px, py = c.at(*n.at)
        s += line(f"M{mx} {py:.1f}H{mx+q}M{px:.1f} {my}V{my+q}", AMBER, 1.6, 'stroke-dasharray="6 5"')
    s += stick(n, c, 60, WHITE, NAVY)+rect(mx, my, q, q+44, "none", 0, f'stroke="{WHITE}" stroke-width="2.5"')
    s += line(f"M{mx} {my+q}h{q}", WHITE, 2.5)+txt(mx+q/2, my+q+30, both(n), 22, WHITE, 700, fit=q-22)
    if n.at:
        lat, lon = degrees(n)
        s += (f'{rect(e+24, e+24, 236, 42, NAVY, 8, """opacity=".82" """)}<text x="{e+42}" y="{e+53}" style="font-family:Modam;font-size:21px;font-weight:700;fill:{WHITE};direction:ltr">{lat}</text>'
              f'<text x="{e+150}" y="{e+53}" style="font-family:Modam;font-size:21px;font-weight:700;fill:{AMBER};direction:ltr">{lon}</text>')
    tx, tw = n.flip(e+34+q+34, 1080-2*e-68-q-34), 1080-2*e-68-q-34
    return picture(a)+svg(s+logo(1012, 190))+column(n, tx, top-6, tw, source(n, 29, AMBER), headline(n, 270, 56, 36), gap=20)+foot(n, 1080-e-46, .74, "#16377C", WHITE, x=tx, w=tw)


# ------------------------------------------------------------------------------------------------ the part that matters in its own colours, all around it blue
def lens(n):
    top, ty = start(n, 108)
    p = n.pic
    a = grade(p.lay(0, 0, 1080, max(top+30, min(1080*p.h/p.w, top+90)), (n.flip(500)/1080, .47)))
    S = p.scale
    x, y = p.grid()
    cx, cy = p.ox+p.k*(p.box[0]+p.box[2])/2, p.oy+p.k*(p.box[1]+p.box[3])/2
    R = min(300, (top-46-56)/2)
    cx, cy = min(max(cx, R+70), 1080-R-250) if n.rtl else min(max(cx, R+60), 1080-R-250), min(max(cy, R+52), top-46-R)
    g = a.mean(2, keepdims=True)
    blue = mix(np.broadcast_to(bgr("#031C40"), a.shape), bgr("#3E6FD8"), (g[..., 0]*1.05).clip(0, 1)**1.1)
    blue = mix(blue, bgr("#CFE0FF"), ((g[..., 0]-.62)/.5).clip(0, 1)*.55)
    blue = mix(blue, bgr(NAVY), np.broadcast_to(ease(y, top-240, top-20), a.shape[:2])*.97)
    d = np.hypot(x-cx, y-cy)
    a = mix(blue, a, ((R-d)*S+.5).clip(0, 1))
    s = f'<defs>{grad("l1", GOLD, ORANGE)}{shadow("l2", 0, 16, .5)}</defs><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R+6}" fill="none" stroke="{WHITE}" stroke-width="3" opacity=".9"/>'
    s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R+20}" fill="none" stroke="url(#l1)" stroke-width="12" stroke-dasharray="{2*pi*(R+20)*.32:.1f} {2*pi*(R+20)*.18:.1f}" stroke-linecap="round" transform="rotate(-38 {cx:.1f} {cy:.1f})"/>'
    t = "".join(f"M{cx+(R+38)*cos(radians(i*4)):.1f} {cy+(R+38)*sin(radians(i*4)):.1f}L{cx+(R+(52 if i % 5 == 0 else 45))*cos(radians(i*4)):.1f} {cy+(R+(52 if i % 5 == 0 else 45))*sin(radians(i*4)):.1f}" for i in range(90))
    s += line(t, "#BFD2FF", 2, 'opacity=".7"')
    s += open_map(n, n.flip(40, 266), top-14, 266, 1080-92-top+14, 58, NIGHT, AMBER, "#DCE7FF", WHITE, NAVY, 1.12)
    return picture(a)+svg(s+logo(1024, 196))+column(n, n.flip(338, 698), ty, 698, source(n, 30, AMBER), headline(n, 268, 58, 37), gap=20)+foot(n, 1038, .8, "#16377C", WHITE, x=44, w=992)


# ------------------------------------------------------------------------------------------------ a poster in two colours, everything in the middle
def duo(n):
    p = n.pic
    a = grade(p.lay(0, 0, 1080, 1080, (.5, .42)))
    x, y = p.grid()
    g = a.mean(2)
    lo, hi = np.percentile(g, 2), np.percentile(g, 98)
    g = ((g-lo)/max(hi-lo, .2)).clip(0, 1)
    tone = mix(np.broadcast_to(bgr("#02142F"), a.shape), bgr("#2B5FD0"), (g*1.6).clip(0, 1))
    tone = mix(tone, bgr("#CFDFFF"), ((g-.6)/.4).clip(0, 1)*.85)
    top = 1080-262-n.tall-n.low
    tone = mix(tone, bgr("#04204A"), np.broadcast_to(ease(y, top-330, top+20), g.shape)*.93)
    tone = mix(tone, bgr("#04204A"), np.broadcast_to(1-ease(y, 0, 210), g.shape)*.5)
    e = 36
    s = f'<defs>{grad("u1", GOLD, ORANGE)}</defs>'+line(f"M{e} {e}H{540-160}M{540+160} {e}H{1080-e}V{1080-e}H{e}V{e}", "#CFE0FF", 1.8, 'opacity=".7"')
    s += open_map(n, 540-125, 1080-e-228, 250, 162, 50, NIGHT, fill=WHITE, hole=NAVY, wide=1.35, title=False)
    s += txt(540, 1080-e-26, both(n), 26, WHITE, 700, fit=400)
    text = column(n, 90, top-30, 900, said(n, 30, AMBER, AMBER, 700), headline(n, 330, 68, 42, center=True), gap=26, center=True)
    left = f'<div class="a" style="left:{e+28}px;top:{1080-e-58}px;height:40px;display:flex;align-items:center;font:700 22px/1 Modam;color:{WHITE};direction:ltr">{n.t["site"]}</div>'
    right = f'<div class="a" style="right:{e+28}px;top:{1080-e-58}px;height:40px;display:flex;align-items:center;font:400 22px/1 Modam;color:{WHITE};direction:ltr">{n.t["handle"]}</div>'
    return picture(tone)+svg(s+logo(540+109, 218))+text+left+right


# ------------------------------------------------------------------------------------------------ the words first, the photo rises from below
def rise(n):
    y0 = 158
    end = y0+n.tall+n.low
    e = max(end+40, 430)
    lift = 96
    s = f'<defs>{grad("i1", "#2A5CCB", "#17409C", DEEP, box=(0, 0, 300, e+200))}{grad("i2", GOLD, ORANGE, to=(1, 0))}{shadow("i3", -8, 16, .35)}</defs>'
    s += rect(0, 0, 1080, 1080, "url(#i1)")+contour("#3A68CE", "#3F6FD6", 1.1, 'opacity=".28"')
    # the upper edge of the photo rises like the banner of the logo
    top = lambda d: rounded([(-40, e+lift+d), (n.flip(300), e+lift+d), (n.flip(520), e+d), (1120, e+d), (1120, 1120), (-40, 1120)] if n.rtl else [(-40, e+d), (560, e+d), (780, e+lift+d), (1120, e+lift+d), (1120, 1120), (-40, 1120)], [0, 60, 60, 0, 0, 0])
    s += f'<g filter="url(#i3)">{path(top(-12), "url(#i2)")}</g>'
    a = crop(n, 1080, 1080-e, (.5, .5))
    v = ramp(a)
    a = mix(a, bgr("#021733"), ease(np.broadcast_to(v, a.shape[:2]), .66, 1.02)*.9)
    s += f'<defs>{clip("i4", path(top(0), "#000"))}</defs><g clip-path="url(#i4)">{image(a, 0, e, 1080, 1080-e)}</g>'
    y1 = 34 if n.rtl else 128
    s += open_map(n, n.flip(40, 262), y1, 262, e+lift-32-y1, 58, DARK, AMBER, "#DCE7FF", WHITE, NAVY, 1.12)
    return svg(s+logo(1024, 196))+column(n, n.flip(336, 700), y0, 700, source(n, 30, "#CFE0FF"), headline(n, 280, 58, 37), gap=20)+foot(n, 1038, .82, "#1D4BB0", WHITE, x=48, w=984)


LOOKS = {"own": own, "cloth": cloth, "voice": voice, "geo": geo, "lens": lens, "duo": duo, "rise": rise}
