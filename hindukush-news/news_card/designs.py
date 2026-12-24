"""The news cards. Every photo can be put in as it is: nothing is cut out of it by hand or by machine.
plate    a royal blue plate with an amber edge; the source on an amber label; the map grows out of the plate
card     a white card lying on the photo, with the map as a picture of its own"""
import numpy as np

from .draw import (AMBER, CLEAR, FIRE, FOG, GOLD, MIST, NAVY, ORANGE, ROYAL, WHITE, clip, column, contour, dot, foot, grad, headline, line, logo, mask, path, pin,
                   rect, shadow, source, svg, tag, terrain, txt)
from .maps import DATA, Map
from .photo import bgr, ease, mix, picture

INK, STRONG = "#0B2A5C", "#E56F00"                          # on the white card: the tiles of the icons, the key phrase


def scene(n, top, mid=(.48, .52)):
    """The photo behind a card whose upper edge stands at the height top: sharp down to there; beside and below the card it sinks into navy"""
    p, s = n.pic, n.pic.scale
    a = p.lay(0, 0, 1080, max(top-10, min(1080*p.h/p.w, top+130)), mid)
    x, y = p.grid()
    bright = float(np.clip((np.percentile(a[round(40*s):round(115*s), round(850*s):round(1020*s)].mean(2), 75)-.2)*1.5, 0, .8))
    k = round(330*s)                                        # the shade behind the logo, the deeper the brighter it is there
    a[:k] = mix(a[:k], a[:k]*bgr("#3A5690"), ease(1-np.hypot((x-965)/640, (y[:k]+10)/330), 0, 1)*bright)
    a[:k] = mix(a[:k], a[:k]*bgr("#8E9FC8"), (1-ease(y[:k], 0, 230))*.35)
    k = round((top-180)*s)                                  # the photo turns blue before it ends, so that no other colour is left in the shade
    y, b = y[k:], a[k:]
    t = ease(y, top-180, top+40)*.8
    b = mix(b, b*bgr("#7E9FE2"), t)
    b = mix(b, b.mean(2, keepdims=True)*bgr("#93B4FF"), t*t)
    a[k:] = mix(b, bgr(NAVY), ease(y, top-50, top+150)*.985)
    return a


def locator(n, m, win, look, r=0, veil=""):
    """The region among its neighbours, raised like a model, the place of the news in amber.
    win: the window x, y, w, h it fills, r: its round corners; look: the colours of the neighbours, the region, the borders, the provinces, the rim, and its shadow;
    veil: the name of a mask for the neighbours alone"""
    around, main, border, inner, rim, lift = look
    s = f'<defs>{clip("gw", rect(*win, "#000", r))}{shadow("gs", 3, 5, lift)}{clip("gr", path(m.path(), "#000"))}</defs><g clip-path="url(#gw)">'
    borders = m.borders(*win)
    if n.region in DATA["around"]:
        near = terrain(m, around, "ga", win, DATA["around"][n.region]["shape"], n.pic.scale, 1.1)+line(borders, border, .9, 'stroke-linejoin="round"')
        s += f'<g mask="url(#{veil})">{near}</g>' if veil else near
    s += f'<g filter="url(#gs)">{path(m.path(), main[1])}</g>'+terrain(m, main, "gm", win, scale=n.pic.scale)
    s += f'<g clip-path="url(#gr)">{line(m.parts() or borders, inner, .8, """stroke-linejoin="round" """)}</g>'+line(m.path(), rim, 1.5, 'stroke-linejoin="round"')
    if m.part:
        fire = terrain(m, FIRE, "gp", win, m.part, n.pic.scale)+line(m.path(m.part), rim, 1.3, 'stroke-linejoin="round"')
        s += f'<g clip-path="url(#gr)">{fire}</g>{line(m.path(), rim, 1.5)}' if m.beyond() else fire
    return s+"</g>"


def names(n, x, y, w, first, second):
    """the place of the news and below it the region; without a place the region alone. y: the baseline of the last line"""
    if not n.spot:
        return txt(x, y-6, n.area, 27, second, 700, fit=w)
    return txt(x, y-31, n.spot, 27, first, 700, fit=w)+txt(x, y, n.area, 20, second, 400, fit=w)


def quiet(top, much):
    """the contour lines of the mountains on the navy ground, coming up softly below the height top"""
    return (f'<defs>{grad("qg", "#000", "#fff", box=(0, top, 0, top+170))}{mask("qm", rect(0, 0, 1080, 1080, "url(#qg)"))}</defs>'
            f'<g mask="url(#qm)" opacity="{much}">{contour("#0A2C5F", "#0C3168", 1)}</g>')


# ------------------------------------------------------------------------------------------------ 1
def plate(n):
    x0, w, tile, r = 44, 992, 244, 30
    body = max(n.tall, 158)                                 # the map needs so much, even if the headline is short
    h = 66+body+max(n.low+24, 40)
    y0 = 1080-108-h
    tx, tw = n.flip(x0+tile+50, w-tile-50-36), w-tile-50-36
    mx, c = n.flip(x0, tile), n.flip(x0+tile+10)            # the side of the map; the line beside it
    m = Map(n.region, mx+26, y0+20, tile-52, h-40-(78 if n.spot else 44), n.at, 48, n.land).nearer()
    over = min(60, max(0, mx+26-m.box[0] if c < mx else m.box[0]+m.box[2]-mx-tile+26))      # so far a map that came nearer goes beyond its place there
    s = f'<defs>{shadow("p1", 16, 22, .5)}{grad("p2", ORANGE, GOLD, to=(1, 0))}{grad("p3", "#2450B4", "#14307A")}{grad("p4", (0, "#A9C4FF", .8), (.25, "#8FB2FF", .14), (1, "#8FB2FF", 0))}'
    s += clip("p5", rect(x0, y0, w, h, "#000", r))
    s += grad("p6", (0, "#fff"), (1, "#000"), box=(n.flip(x0+tile-24-over), 0, n.flip(x0+tile+4), 0))                       # the map ends softly before the line,
    s += grad("p7", (0, "#fff"), (1, "#2a2a2a"), box=(0, y0+h-112, 0, y0+h-78))             # behind the names,
    s += grad("p8", (0, "#000"), (.06, "#000"), (.4, "#fff"), box=(n.flip(x0+tile), 0, n.flip(x0+w), 0))
    s += grad("p9", (0, "#fff"), (.55, "#eee"), (.8, "#777"), (.96, "#000"), box=(n.flip(x0), 0, c, 0))                     # and its neighbours sooner than the region
    s += "".join(mask(f"{k}m", rect(x0, y0, w, h, f"url(#{k})")) for k in ("p6", "p7", "p8", "p9"))+"</defs>"
    s += f'<g filter="url(#p1)">{rect(x0, y0+9, w, h, "url(#p2)", r)}</g>{rect(x0, y0, w, h, "url(#p3)", r)}'
    s += f'<g clip-path="url(#p5)"><g mask="url(#p8m)">{contour("#3A68CE", "#3F6FD6", 1, """opacity=".18" """)}</g></g>'
    s += f'<g clip-path="url(#p5)"><g mask="url(#p6m)"><g mask="url(#p7m)">{locator(n, m, (min(mx, c), y0, tile+10, h), (MIST, ROYAL, "#4A76D8", "#2D5CC4", "#E3ECFF", .55), veil="p9m")}</g></g></g>'
    s += rect(x0+.75, y0+.75, w-1.5, h-1.5, "none", r-.6, 'stroke="url(#p4)" stroke-width="1.5"')
    s += (pin(*m.at(*n.at), 48, WHITE, NAVY) if n.at else "")+names(n, mx+tile/2, y0+h-28, tile-40, AMBER, WHITE)
    s += line(f"M{c} {y0+36}V{y0+h-36}", "#7FA3EE", 1.5, 'opacity=".55"')+"".join(dot(c, v, 4.6, "#1C409B", 'stroke="#C9DAFF" stroke-width="2"') for v in (y0+34, y0+h-34))
    return (picture(scene(n, y0))+svg(quiet(y0-20, .5)+s+logo(1024, 196))+tag(n, n.flip(x0+w-30), y0-33)
            + column(n, tx, y0+66+(body-n.tall)/2, tw, headline(n, 236, 48, 34))+foot(n, 1029, .82, x=x0+6, w=w-12))


# ------------------------------------------------------------------------------------------------ 2
def card(n):
    x0, w, r, gap, tile = 44, 992, 32, 24, 224
    body = 4+n.tall+max(n.low, 14)+16                       # from the inner edge to the line above the addresses
    h = max(body+49, 244)+2*gap
    y0 = 1080-46-h
    tx, tw = n.flip(x0+gap+tile+30, w-2*gap-tile-30-6), w-2*gap-tile-30-6
    mx, my, mh = n.flip(x0+gap, tile), y0+gap, h-2*gap
    s = f'<defs>{shadow("k1", 16, 24, .42)}{grad("k2", ORANGE, GOLD, to=(1, 0))}{grad("k3", WHITE, "#F6F9FF")}{shadow("k4", 3, 5, .25)}</defs>'
    s += f'<g filter="url(#k1)">{rect(x0, y0+8, w, h, "url(#k2)", r)}</g>{rect(x0, y0, w, h, "url(#k3)", r)}{rect(mx, my, tile, mh, "#B9CDF4", 20)}'
    low = 76 if n.spot else 48                              # the label with the names
    m = Map(n.region, mx+20, my+10, tile-40, mh-low-26, n.at, 46, n.land).nearer()
    s += locator(n, m, (mx, my, tile, mh), (FOG, CLEAR, WHITE, "#6E95E4", WHITE, .34), 20)+(pin(*m.at(*n.at), 46, NAVY, WHITE) if n.at else "")
    s += f'<g filter="url(#k4)">{rect(mx+10, my+mh-low-10, tile-20, low, WHITE, 13)}</g>'+names(n, mx+tile/2, my+mh-25, tile-44, NAVY, "#48639B" if n.spot else NAVY)
    fy = y0+h-gap-15
    s += line(f"M{tx} {fy-34}H{tx+tw}", "#D5E0F5", 1.5)
    text = column(n, tx, y0+gap+4+(h-2*gap-49-body)/2, tw, source(n, 27, "#21489A"), headline(n, 224, 46, 33, color=NAVY, strong=STRONG), gap=18)
    return picture(scene(n, y0))+svg(quiet(y0+60, .5)+s+logo(1024, 196))+text+foot(n, fy, .78, INK, NAVY, x=tx, w=tw)


DESIGNS = {"plate": plate, "card": card}
