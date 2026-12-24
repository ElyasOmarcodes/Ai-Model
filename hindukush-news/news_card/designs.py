"""The news cards. Every photo can be put in as it is: nothing is cut out of it by hand or by machine.
plate    the plate of the date card: headline on royal blue with an amber edge, the source on an amber label
card     a white card lying on the photo, like the card of a place on a map
ridge    the photo sinks into the mountains of the Hindu Kush, layer by layer
relief   the real mountains of the region as a model, the place of the news in amber
ribbon   the place hangs from the upper edge on a blue cloth, beside the banner of the logo
border   an amber frame out of which the banner of the logo grows
frame    a framed photo, the source on its edge; on navy (frame) or on a light ground (day)
strips   every line of the headline on its own strip; the photo stays as bright as it is (strips, strips-day)"""
from html import escape

import numpy as np

from .draw import (AMBER, BLUE, DEEP, FIRE, GOLD, NAVY, ORANGE, PALER, SHEET, SOFT, WHITE, clip, column, contour, dot, foot, grad, ground, headline, label, line,
                   logo, path, pin, rect, shadow, skyline, source, svg, tag, terrain, txt)
from .maps import Map
from .photo import bgr, ease, mix, picture, soft

BASE, FOOT = 966, 1030                                      # where the headline ends, where the addresses stand
INK, STRONG = "#0B2A5C", "#E56F00"                          # on a light ground: chips and quiet texts, the key phrase


# ------------------------------------------------------------------------------------------------ parts of several designs
def land(n, m, colours=BLUE, place=FIRE, rim="#9DBBFF", name="g", inner=None):
    """the relief of a map with the province or country of the news in another colour"""
    s = terrain(m, colours, name, scale=n.pic.scale)
    if inner and n.region == "afghanistan":
        s += line(m.parts(), inner, .9, 'stroke-linejoin="round" opacity=".55"')
    if n.at and (part := m.part(n.at)):
        s += terrain(m, place, name+"p", part, n.pic.scale)
    return s+(line(m.path(), rim, 1.2, 'stroke-linejoin="round" opacity=".8"') if rim else "")


def region(n, h, ink=WHITE, sub=AMBER, size=27, gap=15, day=False, name="rg", extra=""):
    """the map of the region, h high, with its pin; beside it the name of the region and of the place"""
    tall = h*.5
    m = Map(n.region, 0, 0, 900, h, n.at, tall)
    ends = [m.box[0], m.box[0]+m.box[2]]+([m.at(*n.at)[0]-.35*tall, m.at(*n.at)[0]+.35*tall] if n.at else [])
    m.dx, w = m.dx-min(ends), max(ends)-min(ends)
    s = land(n, m, DEEP if day else BLUE, rim=None if day else "#9DBBFF", name=name)
    s += pin(*m.at(*n.at), tall, NAVY if day else WHITE, WHITE if day else NAVY) if n.at else ""
    under = f'<div style="font:400 {size*.84:.1f}px/1 Modam;margin-top:{size*.3:.1f}px;color:{sub}">{escape(n.spot)}</div>' if n.spot else ""
    return (f'<div style="flex:none;display:flex;align-items:center;gap:{gap}px;direction:ltr;color:{ink};white-space:nowrap;{extra}">'
            f'<svg width="{w:.1f}" height="{h}" viewBox="0 0 {w:.1f} {h}" style="overflow:visible;flex:none">{s}</svg>'
            f'<div style="direction:{n.t["dir"]}"><div style="font:700 {size}px/1 Modam">{escape(n.area)}</div>{under}</div></div>')


def spot(n, x, y, h, **look):
    """such a map at a fixed place; x = its left edge, y = its upper edge"""
    return f'<div class="a" style="left:{x}px;top:{y}px">{region(n, h, **look)}</div>'


def place(n, x, y, day=False):
    """region and place on a label of their own"""
    return (f'<div class="a" style="left:{x}px;top:{y}px;height:76px;padding:0 24px 0 13px;display:flex;align-items:center;border-radius:18px;background:{WHITE if day else NAVY};'
            f'box-shadow:0 8px 18px rgba(0,10,32,.3){"" if day else ",inset 0 0 0 1.5px rgba(143,178,255,.3)"}">{region(n, 58, NAVY if day else WHITE, "#B65A00" if day else AMBER, 24, 13, day)}</div>')


def titles(n, x=56, w=968, base=BASE, beside=False):
    """source and headline, ending at the height base; beside: the map of the region stands at the other end of the line of the source"""
    first = source(n, 29)
    if beside:
        first = (f'<div style="width:100%;height:{29*1.42:.1f}px;display:flex;align-items:center;justify-content:space-between;gap:34px">{first}'
                 f'{region(n, 80, size=25, extra="transform:translateY(-9px);")}</div>')
    return column(n, x, base-n.tall, w, first, headline(n, 300, 50, 36))


def words(n, x, y, w, size=48, **how):
    """the headline alone, from the height y down"""
    return column(n, x, y, w, headline(n, 250, size, 34, **how))


def photo(n, top, begin=190, end=60, deep=.97, blue=True, mid=(.48, .52)):
    """The whole photo over the upper part of the card, down to the texts, which begin at the height top. Below it grows blue and then navy.
    begin, end: the navy starts that much above and is complete that much below top; mid: where the part that matters should stand"""
    p = n.pic
    a = p.lay(0, 0, 1080, max(top-30, min(1080*p.h/p.w, top+120)), mid)
    x, y = p.grid()
    behind = a[round(50*p.scale):round(110*p.scale), round(850*p.scale):round(990*p.scale)]  # the brighter it is there, the deeper the blue behind the logo
    a = mix(a, a*bgr("#2A529C"), ease(600-np.hypot((x-1080)*.8, y*1.5), 0, 580)*float(np.clip((np.percentile(behind, 80)-.22)*1.7, 0, .88)))
    a = mix(a, soft(a, 14*p.scale), ease(y, top-90, top+60))
    if blue:                                                # the photo turns blue before it ends, so that no other colour is left in the shade
        t = ease(y, top-begin-190, top)*.85
        a = mix(a, a*bgr("#7E9FE2"), t)
        a = mix(a, a.mean(2, keepdims=True)*bgr("#93B4FF"), t*t)
    return mix(a, np.broadcast_to(bgr(NAVY), a.shape), ease(y, top-begin, top+end)*deep)


def quiet(top, much=1.0):
    """the contour lines of the mountains, coming up softly below the height top"""
    return (f'<defs><linearGradient id="qg" gradientUnits="userSpaceOnUse" x1="0" y1="{top}" x2="0" y2="{top+170}"><stop offset="0" stop-color="#000"/>'
            f'<stop offset="1" stop-color="#fff"/></linearGradient><mask id="qm" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1080">'
            f'{rect(0, 0, 1080, 1080, "url(#qg)")}</mask></defs><g mask="url(#qm)" opacity="{much}">{contour("#0A2C5F", "#0C3168", 1)}</g>')


# ------------------------------------------------------------------------------------------------ 1
def plate(n):
    x0, w, tile = 44, 992, 196
    h = max(n.tall, 128)+66+44
    y0 = 1080-108-h
    tx, tw = n.flip(x0+tile+62, w-tile-62-36), w-tile-62-36
    mx = n.flip(x0+26, tile)
    s = f'<defs>{shadow("p1", 16, 22, .5)}{grad("p2", ORANGE, GOLD, to=(1, 0))}{grad("p3", "#2450B4", "#14307A")}{grad("p4", (0, "#8FB2FF", .75), (.3, "#8FB2FF", .1), (1, "#8FB2FF", 0))}'
    s += clip("p5", rect(x0, y0, w, h, "#000", 30))+"</defs>"
    s += f'<g filter="url(#p1)">{rect(x0, y0+9, w, h, "url(#p2)", 30)}</g>{rect(x0, y0, w, h, "url(#p3)", 30)}'
    s += f'<g clip-path="url(#p5)">{contour("#3A68CE", "#3F6FD6", 1.1, """opacity=".32" """)}</g>'
    s += rect(x0+.75, y0+.75, w-1.5, h-1.5, "none", 29.4, 'stroke="url(#p4)" stroke-width="1.5"')
    m = Map(n.region, mx, y0+22, tile, h-44-(66 if n.spot else 40), n.at, 50)
    s += land(n, m, SOFT, rim=None)
    s += pin(*m.at(*n.at), 50, WHITE, NAVY) if n.at else ""
    s += txt(mx+tile/2, y0+h-(55 if n.spot else 30), n.area, 25, WHITE, 700, fit=tile)+(txt(mx+tile/2, y0+h-25, n.spot, 21, AMBER, 400, fit=tile) if n.spot else "")
    c = n.flip(x0+26+tile+18)
    s += line(f"M{c} {y0+36}V{y0+h-36}", "#7FA3EE", 1.5, 'opacity=".55"')+"".join(dot(c, v, 4.6, "#1C409B", 'stroke="#C9DAFF" stroke-width="2"') for v in (y0+34, y0+h-34))
    return (picture(photo(n, y0, 90, 90))+svg(quiet(y0-20)+s+logo(1024, 196)[0])+tag(n, n.flip(x0+w-30), y0-31)
            + words(n, tx, y0+66, tw)+foot(n, 1027))


# ------------------------------------------------------------------------------------------------ 2
def card(n):
    x0, w, gap, tile = 44, 992, 28, 204
    h = max(n.tall, 160)+2*gap+72
    y0 = 1080-44-h
    tx, tw = n.flip(x0+gap+tile+gap, w-3*gap-tile), w-3*gap-tile
    mx = n.flip(x0+gap, tile)
    s = f'<defs>{shadow("k1", 14, 22, .4)}</defs><g filter="url(#k1)">{rect(x0, y0, w, h, WHITE, 32)}</g>{rect(mx, y0+gap, tile, h-2*gap, "#E7EEFB", 20)}'
    m = Map(n.region, mx+16, y0+gap+14, tile-32, h-2*gap-(96 if n.spot else 74), n.at, 48)
    s += land(n, m, PALER, FIRE, None)+(pin(*m.at(*n.at), 48, NAVY, WHITE) if n.at else "")
    s += txt(mx+tile/2, y0+h-gap-(50 if n.spot else 24), n.area, 25, NAVY, 700, fit=tile-24)
    s += txt(mx+tile/2, y0+h-gap-19, n.spot, 21, "#48639B", 400, fit=tile-24) if n.spot else ""
    text = column(n, tx, y0+gap+4, tw, source(n, 28, "#21489A"), headline(n, 300, 46, 34, color=NAVY, strong=STRONG), gap=22)
    return (picture(photo(n, y0, 60, 190))+svg(s+logo(1024, 196)[0])+text
            + foot(n, y0+h-gap-17, .74, INK, NAVY, x=tx, w=tw, place="flex-end" if n.rtl else "flex-start"))


# ------------------------------------------------------------------------------------------------ 3
def ridge(n):
    top = BASE-n.tall-52
    s = ("<defs>"+grad("r1", (0, "#6F97EA", .62), (1, "#2B57B4", .12), box=(0, top-76, 0, top+110))
         + grad("r2", (0, "#214FA9", .94), (1, "#123478", .6), box=(0, top-24, 0, top+160))
         + grad("r3", (0, "#0B2F6B", 1), (.6, NAVY, 1), box=(0, top+14, 0, top+220))+"</defs>")
    s += path(skyline("far", -20, top-76, 1120, 1.5), "url(#r1)")+path(skyline("middle", -20, top-62, 1120, 1.5), "url(#r2)")
    s += path(skyline("near", -20, top-62, 1120, .5), "url(#r3)")
    return picture(photo(n, top, 150, 150))+svg(s+logo(1024, 196)[0])+titles(n, beside=True)+foot(n, FOOT)


# ------------------------------------------------------------------------------------------------ 4
def relief(n):
    top = BASE-n.tall
    w, h = 430, 316
    x0 = n.flip(34, w)
    m = Map(n.region, x0, top-26-h, w, h)
    s = f'<defs>{shadow("m1", 16, 16, .55)}</defs><g filter="url(#m1)"><g transform="translate(0 9)">{path(m.path(), "#071F52")}{line(m.path(), "#071F52", 2)}</g></g>'
    s += land(n, m, rim="#BCD1FF", inner="#0C2C6C")
    s += pin(*m.at(*n.at), 74, WHITE, NAVY) if n.at else ""
    near = [x for r in m.rings for x, y in (m.at(r[i], r[i+1]) for i in range(0, len(r), 2)) if top-100 < y] or [m.box[0], m.box[0]+m.box[2]]
    side, e = ("left", max(near)+30) if n.rtl else ("right", min(near)-30)                  # the names stand beside the lower part of the map
    s += txt(e, top-62 if n.spot else top-34, n.area, 31, WHITE, 700, side)+(txt(e, top-26, n.spot, 26, AMBER, 400, side) if n.spot else "")
    return picture(photo(n, top-40, 170, 70, mid=(n.flip(.62*1080)/1080, .42)))+svg(quiet(top)+s+logo(1024, 196)[0])+titles(n)+foot(n, FOOT)


# ------------------------------------------------------------------------------------------------ 5
def ribbon(n):
    top, w, h = BASE-n.tall, 210, 262
    x0 = 56
    cloth = lambda y: f"M{x0}-20H{x0+w}V{y-20}A20 20 0 0 1 {x0+w-20} {y}H{x0+20}A20 20 0 0 1 {x0} {y-20}Z"
    s = f'<defs>{shadow("b1", 10, 14, .45)}{grad("b2", "#1B459F", "#14307A")}{clip("b3", path(cloth(h), "#000"))}</defs>'
    s += f'<g filter="url(#b1)">{path(cloth(h+7), WHITE)}</g>{path(cloth(h), "url(#b2)")}<g clip-path="url(#b3)">{contour("#3A68CE", "#3F6FD6", 1.1, """opacity=".3" """)}</g>'
    m = Map(n.region, x0+20, 18, w-40, 146 if n.spot else 168, n.at, 50)
    s += land(n, m, SOFT, rim=None)+(pin(*m.at(*n.at), 50, WHITE, NAVY) if n.at else "")
    s += txt(x0+w/2, 206 if n.spot else 226, n.area, 28, WHITE, 700, fit=w-28)+(txt(x0+w/2, 240, n.spot, 23, AMBER, 400, fit=w-28) if n.spot else "")
    return picture(photo(n, top-30, 230, 60, mid=(.56, .56)))+svg(quiet(top)+s+logo(1024, 196)[0])+titles(n)+foot(n, FOOT)


# ------------------------------------------------------------------------------------------------ 6
def border(n):
    e, low, r = 20, 82, 30
    base = 1080-low-46
    top = base-n.tall
    s = f'<defs>{grad("o1", ORANGE, GOLD)}</defs>'+path(f"M0 0H1080V1080H0ZM{e+r} {e}A{r} {r} 0 0 0 {e} {e+r}V{1080-low-r}A{r} {r} 0 0 0 {e+r} {1080-low}H{1080-e-r}A{r} {r} 0 0 0 {1080-e} {1080-low-r}V{e+r}A{r} {r} 0 0 0 {1080-e-r} {e}Z", "url(#o1)", 'fill-rule="evenodd"')
    return picture(photo(n, top-30, 230, 60))+svg(quiet(top)+s+logo(1016, 196)[0])+titles(n, 60, 960, base=base, beside=True)+foot(n, 1080-low/2, .84, NAVY, NAVY, slash=WHITE)


# ------------------------------------------------------------------------------------------------ 7
def frame(n, day=False):
    p, x0, y0, w, edge = n.pic, 56, 172, 968, 10
    low = BASE-n.tall-66                                    # lower end of the amber edge
    h = low-edge-y0
    inside = picture(p.lay(x0, y0, w, h))
    s = (rect(0, 0, 1080, 1080, SHEET)+contour("#EBF0FA", "#E4EBF8", 1)) if day else ground(begin=low)
    s += (f'<defs>{shadow("f1", 16, 22, .26 if day else .5)}{grad("f2", ORANGE, GOLD, to=(1, 0))}</defs>'
          f'<g filter="url(#f1)">{rect(x0, y0+edge, w, h, "url(#f2)", 32)}</g>')
    ink = NAVY if day else WHITE
    body = svg(s)+f'<div class="a" style="inset:0;clip-path:inset({y0}px {x0}px {1080-y0-h}px {x0}px round 32px)">{inside}</div>'
    body += svg(logo(1024, 196, letters=ink)[0])+spot(n, 56, 34, 96, ink=ink, sub="#B65A00" if day else AMBER, day=day)+tag(n, n.flip(x0+w-34), low-34, 62, 28, strong=.28 if day else .4)
    if day:
        return body+words(n, 56, BASE-n.tall, 968, 50, color=NAVY, strong=STRONG)+foot(n, FOOT, .8, INK, NAVY)
    return body+words(n, 56, BASE-n.tall, 968, 50)+foot(n, FOOT)


# ------------------------------------------------------------------------------------------------ 8
def strips(n, day=False):
    base = 958
    look = dict(fill=WHITE if day else NAVY, edge=0 if day else .3, pad=26, air=16, r=16)
    head = headline(n, 340, 48, 34, 3, 1.6 if n.rtl else 1.5, NAVY if day else WHITE, STRONG if day else AMBER, strips=look)
    text = column(n, 72, base-n.tall, 936, label(n, extra="margin:0 -26px;"), head, gap=8)
    return picture(photo(n, 1010, 120, 90))+svg(logo(1024, 196)[0])+text+place(n, 46, 40, day)+foot(n, FOOT)


DESIGNS = {"plate": plate, "card": card, "ridge": ridge, "relief": relief, "ribbon": ribbon, "border": border, "frame": frame,
           "day": lambda n: frame(n, True), "strips": strips, "strips-day": lambda n: strips(n, True)}
