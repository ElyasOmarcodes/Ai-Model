"""The date cards. Each one grows out of a piece of the logo or out of the first card of the organisation:
stroke   the connecting stroke of the weekday becomes the banner of the lunar date
tail     the same; in English the line is the tail of the Y
level    the same with level banners: both lower corners alike
plate    the first card, developed: the weekday on its plate, lines to three cards
peaks    the peaks of the Hindu Kush, drawn with the banner of the logo"""
from math import cos, radians

from .draw import (AMBER, GOLD, MIDDLE, NAVY, ORANGE, PALE, SLOPE, STROKE, TAB, WHITE, badge, banner, clip, contour, dot, earth, foot, fringe, grad, ground,
                   halves, head, label, letters, line, month_bar, moon, panel, panel_edge, path, rect, scaled, shadow, slanted, snap, sun, svg, txt, week_bar,
                   week_edge, word)
from .draw import ribbon as slope
from .lettering import weekday

KINDS = ("solar", "lunar", "greg")                          # in reading order
CLOTH_MAP = ("#FFC54A", "#FFD070", 1.2, 'opacity=".5"')     # contour lines on amber
SOFT = 'opacity=".2"'                                    # the same, quieter: for the cloth of the stroke card


# size of the weekday with its three banners on the stroke card. 27 px is the thickness of the stroke, so n/27 keeps it a whole
# number of pixels: 20/27 is smaller, 24/27 larger
STROKE_SIZE = 22/27
LEVEL = (572, 482, 504, 14)                                 # level banners: lower end of the banner, of the two beside it, middle of the Moon, all below the weekday; whole group lower


# ------------------------------------------------------------------------------------------------ 1
def stroke_group(inner, down=0):
    """the weekday with its banners is drawn at 27/27 and made as large as STROKE_SIZE says; down = so many pixels lower"""
    return scaled(inner, STROKE_SIZE, 540, 341+down/(1-STROKE_SIZE))


def stroke_parts(day, tail=False, level=False):
    """All pieces of the stroke card, each at its place. stroke() lays them one on another; the film (film.py) moves every one of them"""
    y, size = 336 if day.rtl else 350, snap(133)            # baseline of the weekday (Latin words stand above it); its size
    end, low_end = (y+LEVEL[0], y+LEVEL[1]) if level else (948, 920)                        # lower ends of the banner and of the two beside it
    ribbon = panel if level else slope                      # shape of the banners
    x0, a, b, x1 = 52, 388, 692, 1028                       # weekday from x0 to x1, banner from a to b
    w, thick = b-a, STROKE*size
    top = y-thick
    left, right, side, side_top, side_h = 64, 728, 288, y+28, low_end-y-28
    low = (0, side_top, 0, side_top+side_h)
    p = {"measures": dict(y=y, end=end, x0=x0, a=a, b=b, x1=x1, thick=thick, top=top)}
    s = shadow("sh", 12, 14, .5)+shadow("sl", 3, 3, .5)
    s += grad("cloth", ORANGE, GOLD, box=(0, y, 0, end))
    s += grad("hem", (0, "#FFB02E"), (.35, "#FF9A12"), (1, "#E87400"), box=(0, top-4, 0, y+3))
    s += grad("fold", (0, "#8A3A00", .42), (1, "#8A3A00", 0), box=(0, y+3, 0, y+20))
    s += grad("side", (0, "#2C55BE", 0), (.35, "#2C55BE", .12), (1, "#2C55BE", .62), box=low)
    s += grad("side_edge", (0, "#6F97F0", 0), (.3, "#6F97F0", .1), (1, "#6F97F0", 1), box=low)
    p["defs"] = f'<defs>{s}{grad("to_right", (0, NAVY, 0), (1, NAVY, .55), to=(1, 0))}{grad("to_left", (0, NAVY, .55), (1, NAVY, 0), to=(1, 0))}</defs>'
    p["ground"] = lambda plain=True: ground([(270, 572, 205, 245), (810, 572, 205, 245), (540, 80, 300, 110)],
                                            quiet=("#05234D", "#072853"), inside=("#092D62", "#0B336C"), fill="#03224B", plain=plain)

    # the three ribbons: place and size, lower edge with its threads (colours of past days, coming days, today)
    p["ribbons"] = {kind: ((x, side_top, side, side_h), (PALE, "#2B58B8", AMBER)) for x, kind in zip(day.cols((left, right)), ("solar", "greg"))}
    p["ribbons"]["lunar"] = ((a, y, w, end-y+13), (GOLD, "#8FA6DC99", WHITE))

    # two quiet banners that only show towards their lower edge
    p["sides"] = {kind: path(ribbon(*box), "url(#side)")+line(ribbon(*box), "url(#side_edge)") for kind, (box, _) in p["ribbons"].items() if kind != "lunar"}

    # the weekday. Its connecting stroke runs behind the cloth; Latin letters do not join, they stand on a line
    drawn = tail and not day.rtl
    p["line"] = "" if day.rtl else path(slanted(x0, top, x1-x0-thick*TAB, thick), WHITE)
    if drawn:
        p["line"] = "".join(path(d, WHITE, f'fill-rule="evenodd" transform="translate({x:.2f} {at:.2f})"') for x, at, d in weekday(day.name, x0, x1, top, thick))
    p["name"] = halves(day, x0, a, b, x1, y, size) if day.rtl else "" if drawn else word(day, x0, x1, top-24, 118)

    # the cloth: white lining, amber, map, hem with its fold and seam. It throws a little shadow on the stroke at both sides
    cloth, lining = ribbon(a, top-4, w, end-top+4), path(ribbon(a, y, w, end-y+13), WHITE)
    p["cloth"] = lambda shade=True: (
        clip("cl", path(cloth, "#000"))+(f'<g filter="url(#sh)">{lining}</g>' if shade else lining)+f'<g filter="url(#sl)">{path(cloth, "url(#cloth)")}</g>'
        f'<g clip-path="url(#cl)">{contour(*CLOTH_MAP[:3], SOFT)}{rect(a, top-4, w, thick+7, "url(#hem)")}{rect(a, y+3, w, 17, "url(#fold)")}</g>'
        + line(f"M{a} {y+14}H{b}", "#7A3500", 2, 'stroke-dasharray="9 6" opacity=".8"'))
    p["shades"] = rect(a-10, top, 10, thick, "url(#to_right)")+rect(b, top, 10, thick, "url(#to_left)")

    # the dates
    p["texts"] = {}
    for kind, x in zip(KINDS, day.cols((left+side/2, 540, right+side/2))):
        i, main, small = day[kind], kind == "lunar", 39 if day.rtl else 32
        ink, room = (NAVY, 264) if main else (WHITE, 244)
        p["texts"][kind] = {
            "x": x, "label": txt(x, y+94, i["label"], small, NAVY, 700) if main else label(x, y+94, i["label"], small, AMBER, badge(day, kind, back="#12336F"), 46),
            "day": lambda n, x=x, main=main, ink=ink: txt(x, y+290, n, 236 if main else 210, ink, fit=262 if main else 230),
            "month": txt(x, y+370, i["month"], 55 if day.rtl else 45, ink, fit=room), "year": txt(x, y+434, i["year"], 43, ink, 700)}
    p["moon"] = (540, y+LEVEL[2], 40) if level else (a+58, 848, 40)                             # place and radius of the badge with the Moon of that night
    return p


def stroke(day, tail=False, level=False):
    """The banner is a cloth sewn round the connecting stroke of the weekday, lined with white and cut below like the banner of the
    logo. The threads of every fringe are the days of its month: past days are bright, today's thread is longer.
    Latin letters do not join: the weekday stands on a line, or (tail) is lettering whose Y runs out into that line.
    level: the banners end in a level edge with two equal corners, and the Moon stands in the middle below the year"""
    p, edge = stroke_parts(day, tail, level), dict(edge=panel_edge, inset=20) if level else {}
    back = {kind: fringe(day, kind, *box, *tones, **edge) for kind, (box, tones) in p["ribbons"].items()}
    s = p["defs"]+"".join(p["sides"][k]+back[k] for k in ("solar", "greg"))+p["line"]+p["cloth"]()+back["lunar"]
    front, labels = p["shades"], ""
    for kind, i in p["texts"].items():
        if kind == "lunar":
            front += i["label"]
        else:
            labels += i["label"]
        front += i["day"](day[kind]["day"])+i["month"]+i["year"]
    front += badge(day, "lunar", *p["moon"])
    return svg(p["ground"]()+week_edge(day, 7))+head(day, y=42, base=None, w=226)+stroke_group(svg(s)+p["name"]+svg(front)+labels, LEVEL[3] if level else 0)+foot(day, 1022, .86)


# ------------------------------------------------------------------------------------------------ 2
def plate(day):
    """Behind each number stands its measure of time: the Sun with twelve rays for the months, the Moon as it looks on that night,
    the Earth. The bar under the month has a piece for each of its days, the bar below shows the week."""
    px, py, pw, ph = 240, 212, 600, 144                     # the plate
    boxes = [(54, 452, 300, 424), (376, 430, 328, 468), (726, 452, 300, 424)]
    s = ground([(540, 172, 330, 60)])
    s += "<defs>"+shadow("sh", 14, 16, .55)+shadow("sl", 4, 5, .45)+grad("plate", "#2347A6", "#0E2260")+grad("card", "#1F3F98", "#0D205A")
    s += grad("pill", ORANGE, GOLD, to=(-1, 0))+grad("edge", (0, "#8FB0FF", .75), (.5, "#8FB0FF", .12), (1, "#8FB0FF", 0))
    s += grad("edge_main", (0, GOLD, .95), (.6, GOLD, .55), (1, GOLD))+clip("pl", rect(px, py, pw, ph, "#000", 24))
    s += grad("down", (0, "#fff"), (1, "#000"), box=(0, 674, 0, 714))                        # Sun, Moon and Earth fade before the month begins
    s += f'<mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1080">{rect(0, 0, 1080, 1080, "url(#down)")}</mask></defs>'

    # lines from the plate to the cards
    y, bend = py+ph/2, 24
    for (x, top, w, _), x0, way in ((boxes[0], px, 1), (boxes[2], px+pw, -1)):
        x += w/2
        s += line(f"M{x0} {y}H{x+way*bend}Q{x} {y} {x} {y+bend}V{top-20}", WHITE, 2.5)
    s += line(f"M540 {py+ph}V{boxes[1][1]-20}", WHITE, 2.5)

    # the plate: amber lip below, map, two tabs with the letters of the logo
    s += f'<g filter="url(#sh)">{rect(px, py+9, pw, ph, "url(#pill)", 24)}</g><g filter="url(#sl)">{rect(px, py, pw, ph, "url(#plate)", 24)}</g>'
    s += '<g clip-path="url(#pl)">'+contour("#4A72D8", "#5C84E8", 1, 'opacity=".42"')
    for name, x, y, up in (("tab0", 490, py, 27), ("tab1", 453, py+ph-20, 8)):
        tab = slanted(x, y, 128, 20)
        s += clip(name, path(tab, "#000"))+path(tab, "url(#pill)")
        s += f'<g clip-path="url(#{name})">'+letters(x+14, y-up, 220, WHITE, 'opacity=".25"', flap=False)+"</g>"
    s += "</g>"+rect(px+.75, py+.75, pw-1.5, ph-1.5, "none", 23.25, 'stroke="url(#edge)" stroke-width="1.5"')

    labels = ""
    for kind, (x, y, w, h) in zip(KINDS, day.cols(boxes)):
        i, main, mid = day[kind], kind == "lunar", x+w/2
        strip = 84 if main else 72
        s += clip("c"+kind, rect(x, y, w, h, "#000", 28))+f'<g filter="url(#sh)">{rect(x, y, w, h, "url(#card)", 28)}</g><g clip-path="url(#c{kind})"><g mask="url(#fade)">'
        if kind == "solar":
            s += sun(mid, 597, 117, "#2A4FB2", day.dates[kind][1], "#3F69D2", 62, (8, 24), 'opacity=".62"')
        elif main:
            s += moon(mid, 596, 134, day.phase, ("#2A4FB4", "#2447A6", "#1D3D96"), ("#132C73", "#11296D", "#0F2667"), 'opacity=".75"')
        else:
            s += earth(mid, 604, 126, "#23459F", "#2F56BA", "#2F56BA", 'opacity=".75"')
        s += "</g>"+rect(x, y+h-strip, w, strip, "url(#pill)" if main else "#2C4C98")
        s += path(f"M{x} {y+h}L{x+strip*.7:.1f} {y+h-strip}h{w*.34:.1f}l{-strip*.7:.1f} {strip}z", WHITE, f'opacity="{.16 if main else .07}"')+"</g>"
        s += rect(x+.75, y+.75, w-1.5, h-1.5, "none", 27.25, 'stroke="url(#{})" stroke-width="{}"'.format(*(("edge_main", 2.5) if main else ("edge", 1.5))))

        # the amber tab with the name of the calendar, hanging on the line from the plate
        tw, th = ((206, 58) if main else (178, 52)) if day.rtl else ((222, 56) if main else (194, 50))
        s += f'<g filter="url(#sl)">{rect(mid-tw/2, y-th/2, tw, th, "url(#pill)", 12)}</g>'+dot(mid, y-th/2-3, 8, WHITE)+dot(mid, y-th/2-3, 3.6, NAVY)
        small = (32 if main else 29) if day.rtl else (26 if main else 24)
        labels += label(mid, y+MIDDLE[day.rtl]*small, i["label"], small, NAVY, badge(day, kind), 40 if main else 36, 9)

        s += txt(mid, 672, i["day"], 236 if main else 200, AMBER if main else WHITE, fit=w-40)
        s += txt(mid, 740, i["month"], (50 if main else 46) if day.rtl else (43 if main else 39), fit=w-36)
        s += month_bar(day, kind, x+30, 780, w-60, AMBER if main else PALE, "#2F55B5", WHITE if main else AMBER, 13)
        s += txt(mid, y+h-strip/2+14, i["year"], 42 if main else 38, NAVY if main else WHITE, 700)
    s += week_bar(day, 54, 926, 972, 44, 25 if day.rtl else 24, "#17367E", AMBER, PALE, NAVY)
    name = word(day, 296, 784, py+100, 98) if day.rtl else word(day, 280, 800, py+100, 82)
    return svg(s)+head(day)+name+labels+foot(day)


# ------------------------------------------------------------------------------------------------ 3
def _snow(x, y, depth, *shards, m=.92, r=11):
    """snow on the summit x, y; shards: (width, rise). Every shard runs down to the left with the slope m and is cut upright, its
    lower corner rounded (r), like the letters of the logo; the last cut ends on the edge of the mountain"""
    d, a, low, k = f"M{x} {y}V{y+depth}", x, y+depth, r/(1+m*m)**.5
    for w, rise in shards:
        a, low = a-w, low+w*m
        d += f"L{a+k:.1f} {low-k*m:.1f}Q{a} {low:.1f} {a} {low-r:.1f}V{low-rise:.1f}"
        low -= rise
    return d+f"L{a} {y+(x-a)*SLOPE:.1f}Z"


def peaks(day):
    """Three peaks for three dates; behind them rise the Sun, the Moon as it looks on that night, and the Earth. The bar at the foot
    of each peak has a piece for every day of its month."""
    s = ground([(540, 172, 330, 60), (540, 290, 520, 110)], y=1400)
    s += "<defs>"+shadow("sh", 0, 16, .5)+shadow("sl", 3, 4, .4)+grad("amber", ORANGE, GOLD, box=(0, 372, 0, 1000))
    s += grad("royal", "#2A52BC", "#0E2263", box=(0, 484, 0, 1000))+grad("far", "#0F3A7C", "#062350", box=(0, 380, 0, 720))+"</defs>"

    for x, y, w in ((-226, 446, 372), (140, 392, 330), (566, 396, 372), (890, 446, 372)):          # farther ranges
        s += f'<g filter="url(#sl)">{path(banner(x, y, w, 1200), "url(#far)")}</g>'
        s += path(_snow(x+w, y, 46, (52, 40), (44, 34), (38, 30)), "#285DAE", 'opacity=".75"')

    left = dict(zip(KINDS, day.cols((-16, 344, 708))))
    for kind in ("solar", "greg", "lunar"):                 # the middle peak stands in front
        main = kind == "lunar"
        x, y, w = left[kind], 372 if main else 476, 392 if main else 372
        top, shape = x+w, banner(x, y, w, 1200)
        sx, sy = x+w*.3, y+w*.7*SLOPE-40                    # where Sun, Moon and Earth stand behind the slope
        if kind == "solar":
            s += sun(sx, sy, 76, AMBER, day.dates[kind][1], WHITE)
        elif main:
            s += moon(sx, sy-6-18*(1+cos(radians(day.phase))), 60, day.phase)               # a crescent stands free in the sky
        else:
            s += earth(sx, sy, 58)
        s += clip("k"+kind, path(shape, "#000"))
        s += f'<g filter="url(#sh)">{path(shape, "url(#amber)" if main else "url(#royal)")}</g><g clip-path="url(#k{kind})">'
        s += contour(*CLOTH_MAP) if main else contour("#4A72D8", "#5C84E8", 1, 'opacity=".3"')
        facet = f"M{top} {y}l-46 150l22 64l-38 126l22 80l-34 140V1080H{top}Z"                     # the side away from the light
        s += path(facet, "#7A2F00", 'opacity=".16"') if main else path(facet, "#020F38", 'opacity=".34"')
        snow = _snow(top, y, 74, (62, 58), (54, 44), (58, 50), (46, 40)) if main else _snow(top, y, 62, (56, 54), (48, 42), (40, 34))
        s += f'<g filter="url(#sl)">{path(snow, WHITE if main else "#DDE7FF")}</g></g>'

    for kind, x in zip(KINDS, day.cols((170, 540, 894))):
        i, main = day[kind], kind == "lunar"
        ink = NAVY if main else WHITE
        s += txt(x, 634 if main else 661, i["label"], 36 if day.rtl else 30, NAVY if main else AMBER, 700)
        s += txt(x, 824, i["day"], 236 if main else 196, ink, fit=310)
        s += txt(x, 887, i["month"], 50 if day.rtl else 42, ink, fit=300)+txt(x, 943, i["year"], 38, ink, 700)
        s += month_bar(day, kind, x-140, 979, 280, *((NAVY, "#FFC95C", WHITE) if main else (PALE, "#24489E", AMBER)), 14)
    s += rect(0, 1002, 1080, 78, NAVY)+rect(0, 1002, 1080, 1.5, "#1D4390")+week_edge(day)
    name = word(day, 160, 920, 314, 136) if day.rtl else word(day, 110, 970, 314, 122)
    return svg(s)+head(day)+name+foot(day, 1038)


DESIGNS = {"stroke": stroke, "tail": lambda day: stroke(day, True), "level": lambda day: stroke(day, level=True), "plate": plate, "peaks": peaks}
