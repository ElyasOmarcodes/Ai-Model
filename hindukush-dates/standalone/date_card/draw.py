"""The pieces the date cards are drawn with.

Texts stand on an exact baseline and are centred by their drawn shape, not by the box around the type.
Ornaments are shapes of the logo (slanted banner, round dots, letters) or real data: the map of the Hindu Kush,
the phase of the Moon, the Earth above Kabul, the days of the month. All positions are pixels of a 1080 x 1080 card."""
import json
from html import escape
from math import cos, radians
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _read(name):
    return json.loads((HERE/"assets"/name).read_text(encoding="utf-8"))


LOGO, REAL, SOCIAL = _read("logo.json"), _read("drawings.json"), _read("social.json")
FONTS = {400: "Modam-Regular.ttf", 700: "Modam-Bold.ttf", 900: "Modam-Black.ttf"}

# colours of the organisation
NAVY, ROYAL, AMBER, WHITE = "#021E45", "#14307A", "#FFB200", "#FFFFFF"
ORANGE, GOLD = "#FF8A00", "#FFB71A"                         # the two ends of the orange in the logo
PALE, MIST = "#A9BCE6", "#7F95C8"                           # past days; hairlines


# ------------------------------------------------------------------------------------------------ simple shapes
def svg(inner):
    """one layer over the whole card"""
    return f'<svg class="a" width="1080" height="1080" viewBox="0 0 1080 1080" style="left:0;top:0">{inner}</svg>'


def scaled(inner, k, x, y):
    """layers drawn k times as large; the point (x, y) stays where it is"""
    return f'<div class="a" style="left:0;top:0;width:1080px;height:1080px;transform-origin:{x}px {y}px;transform:scale({k:.6f})">{inner}</div>'


def rect(x, y, w, h, fill, r=0, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="{fill}" {extra}/>'


def path(d, fill="none", extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def line(d, color, w=1.5, extra=""):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w:g}" {extra}/>'


def dot(x, y, r, fill):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"/>'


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


# ------------------------------------------------------------------------------------------------ shapes of the logo
FLAP = "M283 220V166C284 134 295 114 318 98L491-6V46C490 71 481 82 462 96Z"            # the banner, as in the logo
SLOPE = 104/173                                             # its slope
TAB = .42                                                   # slant of the small tabs on the plate of the first card


def _flap(x, y, w, h):
    """points of the banner -> points of the card, when the banner is w wide and h high; low = moves with the lower edge"""
    s = w/208
    longer = h-226*s
    return lambda a, b, low=0: f"{x+(a-283)*s:.2f} {y+(b+6)*s+(longer if low else 0):.2f}"


def banner(x, y, w, h):
    """the banner of the logo: same curves and slope, only its upright sides are longer"""
    p = _flap(x, y, w, h)
    return (f"M{p(283, 220, 1)}L{p(283, 166)}C{p(284, 134)} {p(295, 114)} {p(318, 98)}L{p(491, -6)}"
            f"L{p(491, 46, 1)}C{p(490, 71, 1)} {p(481, 82, 1)} {p(462, 96, 1)}Z")


def ribbon(x, y, w, h):
    """straight above, below cut like the banner of the logo"""
    p = _flap(x, y, w, h)
    return f"M{x} {y}H{x+w}L{p(491, 46, 1)}C{p(490, 71, 1)} {p(481, 82, 1)} {p(462, 96, 1)}L{p(283, 220, 1)}Z"


def ribbon_edge(x, y, w, h):
    """the lower edge of that ribbon as a function: position across -> height"""
    s = w/208
    low = y+h-226*s
    at = lambda a, b: (x+(a-283)*s, low+(b+6)*s)
    (x0, y0), corner, *bend = at(283, 220), at(462, 96), at(481, 82), at(490, 71), at(491, 46)
    q = [corner, *bend]
    curve = [tuple(sum(k*p[i] for k, p in zip(((1-t)**3, 3*(1-t)**2*t, 3*(1-t)*t*t, t**3), q)) for i in (0, 1)) for t in (n/40 for n in range(41))]

    def height(v):
        if v <= corner[0]:
            return y0+(v-x0)/(corner[0]-x0)*(corner[1]-y0)
        for (a, b), (c, d) in zip(curve, curve[1:]):
            if v <= c:
                return b+(v-a)/(c-a)*(d-b)
        return curve[-1][1]
    return height


def panel(x, y, w, h, r=20):
    """straight above, below a level edge with two equal corners"""
    return f"M{x} {y}H{x+w}V{y+h-r}A{r} {r} 0 0 1 {x+w-r} {y+h}H{x+r}A{r} {r} 0 0 1 {x} {y+h-r}Z"


def panel_edge(x, y, w, h):
    """the lower edge of that panel between its corners as a function: position across -> height"""
    return lambda v: y+h


def slanted(x, y, w, h, k=TAB):
    """a slanted tab whose lower edge runs from x to x+w"""
    return f"M{x+h*k:.1f} {y}H{x+w+h*k:.1f}L{x+w:.1f} {y+h}H{x}Z"


def letters(x, y, w, fill, extra="", flap=True):
    """the logo in one colour, as a drawing; x, y = upper left corner of its letters, w = their width"""
    k, u = w/5110, 5110/323
    f = f'<g transform="translate({60-318*u:.1f} {40-87*u:.1f}) scale({u:.4f})"><path d="{FLAP}"/></g>' if flap else ""
    return (f'<g transform="translate({x-60*k:.2f} {y-40*k:.2f}) scale({k:.5f})" fill="{fill}" {extra}>{f}'
            f'<g transform="{LOGO["tr"]}"><path d="{LOGO["letters"]}"/><path d="{LOGO["he"]}"/></g></g>')


# ------------------------------------------------------------------------------------------------ texts
def is_rtl(s):
    return any("\u0620" <= c <= "\u06d3" and not c.isdigit() for c in s)


def txt(x, y, s, size, color=WHITE, weight=900, fit=None):
    """a text on the baseline y with the middle of its drawn shape at x; fit = greatest width, longer texts are set smaller"""
    more = f' data-fit="{fit}"' if fit else ""
    return (f'<text x="{x:g}" y="{y:g}" text-anchor="middle" data-ink=""{more} style="direction:{"rtl" if is_rtl(s) else "ltr"};'
            f'font-family:Modam;font-size:{size}px;font-weight:{weight};fill:{color};white-space:pre">{escape(s)}</text>')


MIDDLE = {True: .24, False: .33}                            # height of the visual middle of a text above its baseline, in em: rtl, Latin


def label(x, y, s, size, color, icon, side, gap=11):
    """icon and text as one group on the baseline y, centred on x; the middle of the icon stands at the visual middle of the text"""
    rtl = is_rtl(s)
    pic = (f'<svg width="{side}" height="{side}" viewBox="-100 -100 200 200" style="flex:none;overflow:visible;margin-top:{(.63-2*MIDDLE[rtl])*size:.1f}px">'
           f'{icon}</svg>')
    return (f'<div class="a" style="left:{x-250}px;width:500px;top:{y-.815*size:.2f}px;height:{size}px;display:flex;justify-content:center;align-items:center;'
            f'gap:{gap}px;direction:{"rtl" if rtl else "ltr"};font:700 {size}px/1 Modam;color:{color};white-space:nowrap">{pic}<span>{escape(s)}</span></div>')


# where the connecting stroke of a weekday is drawn out
SPLIT = {"شنبه": ("ش", "نبه"), "یکشنبه": ("یکش", "نبه"), "دوشنبه": ("دوش", "نبه"), "سه‌شنبه": ("سه‌ش", "نبه"),
         "چهارشنبه": ("چهارش", "نبه"), "پنجشنبه": ("پنجش", "نبه"), "جمعه": ("جم", "عه")}
STROKE = .203                                               # thickness of that stroke in Modam Black, in em
CAPS = dict(A=647, D=667, E=551, F=515, H=669, I=269, M=899, N=704, O=698, R=623, S=588, T=508, U=651, W=895, Y=613)   # widths, 1/1000 em


def snap(size):
    """the nearest size at which the connecting stroke is a whole number of pixels thick: the drawn stroke and the letters meet without a step"""
    return round(size*STROKE)/STROKE


def _line(x0, x1, y, size, color, inner, way, edges):
    return (f'<div class="a" data-word="{edges}" style="left:{x0}px;width:{x1-x0}px;top:{y-.815*size:.2f}px;display:flex;align-items:baseline;'
            f'font:900 {size}px/1 Modam;color:{color};white-space:nowrap;direction:{way}">{inner}</div>')


def _stroke(size, color, margin="0 -1px"):
    return f'<i style="flex:1;display:block;height:{STROKE*size:.2f}px;background:{color};margin:{margin}"></i>'


def word(day, x0, x1, y, size, color=WHITE):
    """the weekday from x0 to x1: its connecting stroke takes up the exact rest. Latin capitals do not join: they are only
    spaced, and never wider than still reads as one word"""
    d = day.name
    if d in SPLIT:
        (a, b), size = SPLIT[d], snap(size)
        return _line(x0, x1, y, size, color, f"<span>{a}&zwj;</span>{_stroke(size, color)}<span>&zwj;{b}</span>", "rtl", "lr")
    em = sum(CAPS[c] for c in d)/1000
    size = min(size, (x1-x0)/(em+.03*(len(d)-1)))
    space = min((x1-x0-em*size)/(len(d)-1), .13*size)
    return _line(x0, x1, y, size, color, f'<span style="letter-spacing:{space:.2f}px;margin-right:{-space:.2f}px">{d}</span>', "ltr;justify-content:center", "")


def halves(day, x0, a, b, x1, y, size, color=WHITE):
    """the weekday in two halves, x0 to a and b to x1, whose stroke runs into whatever stands between a and b"""
    (p, q), size = SPLIT[day.name], snap(size)
    return (_line(b, x1, y, size, color, f"<span>{p}&zwj;</span>{_stroke(size, color, '0 -1px 0 0')}", "rtl", "r")
            + _line(x0, a, y, size, color, f"{_stroke(size, color, '0 0 0 -1px')}<span>&zwj;{q}</span>", "rtl", "l"))


def halves_line(x0, x1, y, size, color=WHITE):
    """only the connecting stroke of that weekday, from x0 to x1"""
    size = snap(size)
    return _line(x0, x1, y, size, color, '<b style="width:0;visibility:hidden">\u0646</b>'+_stroke(size, color, "0"), "rtl", "")    # the letter sets the baseline


# ------------------------------------------------------------------------------------------------ real things
def contour(fine, bold, w=1.1, extra=""):
    """the map of Noshaq and Tirich Mir, 30 km across: a line every 150 m, a stronger one every 1050 m"""
    return (f'<g fill="none" stroke-linejoin="round" {extra}><path d="{REAL["map"]["fine"]}" stroke="{fine}" stroke-width="{w}"/>'
            f'<path d="{REAL["map"]["bold"]}" stroke="{bold}" stroke-width="{w*1.9:.2f}"/></g>')


LIT, DARK = ("#FFF4DA", "#EADBB4", "#D2BF90"), ("#15346F", "#112D63", "#0E2857")


def moon_face(tone, r=100):
    """the near side of the Moon, radius 100 around 0, 0. tone = land, shallow seas, deep seas"""
    deep, shallow = REAL["moon"]["seas"]
    return dot(0, 0, r, tone[0])+path(shallow, tone[1])+path(deep, tone[2])


def moon(x, y, r, phase, lit=LIT, dark=DARK, extra="", least=30):
    """phase in degrees: 0 new, 90 first quarter (right side lit, as seen from Kabul), 180 full, 270 last quarter.
    lit = land, shallow seas, deep seas; dark = the same on the night side, faint as in earthshine.
    least: the crescent is never drawn thinner than at this angle, so that it can be seen"""
    phase = min(max(phase % 360, least), 360-least)
    k = cos(radians(phase))                                 # +1 new .. -1 full
    side = 1 if phase < 180 else 0
    day = f"M0 -100A100 100 0 0 {side} 0 100A{abs(k)*100:.2f} 100 0 0 {side if k < 0 else 1-side} 0 -100Z"
    name = f"m{round(x)}{round(y)}{round(r)}"
    return (f'<g transform="translate({x:g} {y:g}) scale({r/100:.4f})" fill-rule="evenodd" {extra}>{clip(name, path(day, "#000"))}'
            f'{moon_face(dark)}<g clip-path="url(#{name})">{moon_face(lit, 101)}</g></g>')


def sun(x, y, r, fill, month, now, disc=57, ray=(10, 27), extra=""):
    """a disc and twelve rays, one for each month like the hours of a clock; the present month in the colour `now`"""
    w, h = ray
    rays = "".join(rect(-w/2, -100, w, h, now if n == month % 12 else fill, w/2, f'transform="rotate({n*30})"') for n in range(12))
    return f'<g transform="translate({x:g} {y:g}) scale({r/100:.4f})" {extra}>{dot(0, 0, disc, fill)}{rays}</g>'


def earth(x, y, r, sea="#1D44A0", land="#BFD0F7", grid="#4568C4", extra=""):
    """the Earth as it looks from high above Kabul"""
    e = REAL["earth"]
    return (f'<g transform="translate({x:g} {y:g}) scale({r/100:.4f})" fill-rule="evenodd" {extra}>{clip("rim", dot(0, 0, 100, "#000"))}'
            f'<g clip-path="url(#rim)">{dot(0, 0, 101, sea)}{line(e["grid"], grid, 1)}{path(e["land"], land)}</g></g>')


def badge(day, kind, x=0, y=0, r=100, back=NAVY):
    """round badge of a calendar: the Sun, today's Moon or the Earth"""
    pic = {"solar": lambda: sun(0, 0, 80, AMBER, day.dates["solar"][1], WHITE, 52, (13, 28)),
           "lunar": lambda: moon(0, 0, 76, day.phase, least=40),
           "greg": lambda: earth(0, 0, 78, "#2A56BE", "#D5E1FF", "#5C80DA")}[kind]()
    return f'<g transform="translate({x:g} {y:g}) scale({r/100:.4f})">{dot(0, 0, 100, back)}{pic}</g>'


# ------------------------------------------------------------------------------------------------ the course of time
def _tone(i, now, past, rest, today):
    return today if i == now else past if i < now else rest


def month_bar(day, kind, x, y, w, past, rest, today, h=16, gap=3.4, grow=5):
    """the month as a row of slanted pieces, one for each of its days, standing on y; today's piece is taller"""
    now, n = day.dates[kind][0]-1, day.length(kind)
    k = h/SLOPE*TAB
    step = (w-k+gap)/n
    s = ""
    for i in range(n):
        x0, g = x+(n-1-i if day.rtl else i)*step, grow if i == now else 0
        e = k*g/h
        s += path(f"M{x0-e:.2f} {y+g:g}L{x0+k+e:.2f} {y-h-g:g}h{step-gap:.2f}L{x0+step-gap-e:.2f} {y+g:g}z", _tone(i, now, past, rest, today))
    return s


def threads(day, kind, x, y, w, h, thick=4.4, inset=3, gap=5, edge=ribbon_edge):
    """upper ends of the threads along the lower edge of a ribbon, one for each day of the month: (x, height left, height right)"""
    n, edge = day.length(kind), edge(x, y, w, h)
    step = (w-2*inset-thick)/(n-1)
    places = [x+inset+(n-1-i if day.rtl else i)*step for i in range(n)]
    return [(x0, edge(x0)+gap, edge(x0+thick)+gap) for x0 in places]


def fringe(day, kind, x, y, w, h, past, rest, today, size=17, grow=12, thick=4.4, inset=3, edge=ribbon_edge):
    """the fringe of a ribbon: one thread for each day of the month; today's thread is longer"""
    now, s = day.dates[kind][0]-1, ""
    for i, (x0, a, b) in enumerate(threads(day, kind, x, y, w, h, thick, inset, edge=edge)):
        long = size+(grow if i == now else 0)
        s += path(f"M{x0:.2f} {a:.2f}L{x0+thick:.2f} {b:.2f}V{a+long:.2f}h{-thick}z", _tone(i, now, past, rest, today))
    return s


def week_bar(day, x, y, w, h, size, fill, today, ink, ink_today, gap=5, grow=5):
    """the week as seven slanted pieces with the names of the days; today's piece is taller, Friday, the day of rest, is amber"""
    k = h/SLOPE*TAB
    step = (w-k+gap)/7
    s = ""
    for i, name in enumerate(day.t["week_bar"]):
        on = i == day.week
        x0, g = x+(6-i if day.rtl else i)*step, grow if on else 0
        e = k*g/h
        s += path(f"M{x0-e:.2f} {y+h+g:g}L{x0+k+e:.2f} {y-g:g}h{step-gap:.2f}L{x0+step-gap-e:.2f} {y+h+g:g}z", today if on else fill)
        s += txt(round(x0+(step-gap+k)/2, 2), y+h/2+size*(.27 if day.rtl else .33), name, size, ink_today if on else AMBER if i == 6 else ink,
                 900 if on else 700, round(step-gap-k-2))
    return s


def week_edge(day, h=9, rest="#1B4192", today=AMBER, gap=5):
    """the lower edge of the card as a strip of seven parts, one for each day of the week"""
    s, k = "", h*.75
    for i in range(7):
        j = 6-i if day.rtl else i
        x0, x1 = j*1080/7+(gap/2 if j else -20), (j+1)*1080/7-(gap/2 if j < 6 else -20)
        s += path(f"M{x0+k/2:.1f} {1080-h}H{x1+k/2:.1f}L{x1-k/2:.1f} 1080H{x0-k/2:.1f}Z", today if i == day.week else rest)
    return s


# ------------------------------------------------------------------------------------------------ ground, head and foot of every card
def ground(calm, x=-190, y=560, w=1500, quiet=("#0A2C5C", "#0D3368"), inside=("#123E7F", "#1A4E99"), fill="#052857", plain=True):
    """navy, the map of the mountains, and the letters of the logo (from x, y, w wide) as a window through which the map is seen
    more clearly. calm: ellipses (x, y, rx, ry) behind the texts, where the lines step back; quiet, inside: colours of the lines
    outside and inside the letters; fill: colour of the letters; plain=False leaves out the navy itself"""
    whole = 'maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1080"'
    soft = "".join(f'<ellipse cx="{a}" cy="{b}" rx="{c}" ry="{d}" fill="url(#calm)"/>' for a, b, c, d in calm)
    return (f'<defs><radialGradient id="gr" gradientUnits="userSpaceOnUse" cx="540" cy="430" r="820"><stop offset="0" stop-color="#04285A"/>'
            f'<stop offset=".55" stop-color="{NAVY}"/><stop offset="1" stop-color="#011531"/></radialGradient>'
            f'<radialGradient id="calm"><stop offset="0" stop-opacity=".8"/><stop offset=".55" stop-opacity=".66"/><stop offset="1" stop-opacity="0"/></radialGradient>'
            f'<mask id="ln" {whole}>{rect(0, 0, 1080, 1080, "#fff")}{soft}</mask><mask id="lt" {whole}>{letters(x, y, w, "#fff")}</mask></defs>'
            f'{rect(0, 0, 1080, 1080, "url(#gr)") if plain else ""}<g mask="url(#ln)">{contour(*quiet, 1)}</g>{letters(x, y, w, fill)}'
            f'<g mask="url(#ln)"><g mask="url(#lt)">{contour(*inside, 1)}</g></g>')


def logo(y=44, w=236, parts=("flap", "letters", "he")):
    """the logo in the middle of the upper edge, or only some of its parts: the banner, the white letters, the amber letter.
    y = upper edge of its letters, w = their width"""
    k, u = w/5110, 5110/323
    shape = {"flap": f'<g transform="translate({60-318*u:.1f} {40-87*u:.1f}) scale({u:.4f})">{path(FLAP, "url(#lg)")}</g>',
             "letters": f'<g transform="{LOGO["tr"]}">{path(LOGO["letters"], WHITE)}</g>',
             "he": f'<g transform="{LOGO["tr"]}">{path(LOGO["he"], "url(#lg)")}</g>'}
    return (f'<defs>{grad("lg", ORANGE, GOLD)}</defs><g transform="translate({540-2335*k:.2f} {y-40*k:.2f}) scale({k:.5f})">'
            f'{"".join(shape[i] for i in parts)}</g>')


def head(day, y=44, base=174, w=236):
    """the logo hangs by its banner from the upper edge, exactly in the middle (y = upper edge of its letters); below it, on the
    baseline base, the name of the organisation between two hairlines; base=None leaves it out. w = width of the letters"""
    if base is None:
        return svg(logo(y, w))
    size, h = (29, 12) if day.rtl else (23, 11)
    wide = 30+h*.75

    def ticks(turn):
        inner = "".join(path(f"M{n*10} {h}l{h*.75:.1f} -{h}h5l-{h*.75:.1f} {h}z", AMBER, f'opacity="{(.4, .7, 1)[::turn][n]}"') for n in range(3))
        return f'<svg width="{wide:.1f}" height="{h}" viewBox="0 0 {wide:.1f} {h}" style="flex:none;display:block">{inner}</svg>'

    rule = lambda way: f'<i style="flex:1;height:1.5px;background:linear-gradient({way},{MIST}00,{MIST}e6)"></i>'
    name = f'<span style="font:400 {size}px/1 Modam;color:#fff;white-space:nowrap;margin:0 8px;direction:{day.t["dir"]}">{day.t["org"]}</span>'
    return svg(logo(y, w))+(f'<div class="a" style="left:56px;width:968px;top:{base-.815*size-20:.2f}px;height:{size+40}px;display:flex;align-items:center;gap:16px;direction:ltr">'
                      f'{rule("90deg")}{ticks(1)}{name}{ticks(-1)}{rule("270deg")}</div>')


def foot(day, y=1036, k=1):
    """site | handle | icons, always left to right, around the height y, k times as large"""
    def chip(icon):
        return (f'<span data-part="chip" style="width:38px;height:38px;border-radius:11px;background:#16377C;display:grid;place-items:center">'
                f'<svg width="20" height="20" viewBox="0 0 24 24" fill="#fff">{icon}</svg></span>')
    globe = '<g fill="none" stroke="#fff" stroke-width="2"><circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4.4" ry="10"/><path d="M2 12h20"/></g>'
    small = "" if k == 1 else f"transform:scale({k});"
    return (f'<div class="a" style="{small}left:0;width:1080px;top:{y-30}px;height:60px;display:flex;justify-content:center;align-items:center;gap:20px;direction:ltr;color:#fff;white-space:nowrap">'
            f'<span style="display:flex;align-items:center;gap:14px;font:700 26px/1 Modam">{chip(globe)}<span data-part="site">{day.t["site"]}</span></span>'
            f'<i data-part="bar" style="width:3px;height:30px;background:{AMBER};transform:skewX(-23deg)"></i>'
            f'<span style="display:flex;align-items:center;gap:8px;font:400 24px/1 Modam"><span data-part="handle" style="margin-right:8px">{day.t["handle"]}</span>{"".join(chip(path(d, WHITE)) for d in SOCIAL.values())}</span></div>')
