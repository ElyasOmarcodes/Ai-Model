"""Six flat date cards, 1080 x 1080. Each one grows out of a piece of the present card or of the logo."""
from common import (AMBER, EM, NAVY, ORDER, ROYAL, STROKE, WHITE, T, banner, brand, cols, foot, grad, ground, halves, info, letters, logo,
                    path, rect, ribbon, rtl, slanted, svg, txt, week, word)


def d1(lang):
    """the present card, put in order: exact middle lines, larger dates, months that can be read"""
    r, w, gap = rtl(lang), 300, 36
    xs = [54+j*(w+gap) for j in range(3)]
    mid = [x+w/2 for x in xs]
    px, py, pw, ph, cy, ch = 240, 214, 600, 142, 444, 430
    s = (grad("plate", "#1D3A8C", "#0F2466")+grad("pill", x1=1, x2=0, y2=0)
         + '<filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#000A24" flood-opacity=".42"/></filter>')
    s += f'<path d="M{px} {py+ph/2}H{mid[0]}V{cy}M{px+pw} {py+ph/2}H{mid[2]}V{cy}M{mid[1]} {py+ph}V{cy}" fill="none" stroke="#fff" stroke-width="2"/>'
    s += f'<g filter="url(#sh)">{rect(px, py, pw, ph, "url(#plate)", 20)}</g>'
    for i, (x, y, dy) in enumerate(((492, py, -26), (456, py+ph-20, -8))):
        s += f'<clipPath id="tab{i}">{slanted(x, y, 124, 20, "#000")}</clipPath>'+slanted(x, y, 124, 20, "url(#pill)")
        s += f'<g clip-path="url(#tab{i})">{letters(x+14, y+dy, 220, "#fff", .22)}</g>'
    for kind, x in zip(ORDER, cols(lang, xs)):
        i, hot, c = info(lang, kind), kind == "lunar", x+w/2
        s += f'<g filter="url(#sh)">{rect(x, cy, w, ch, "url(#plate)", 26)}</g><clipPath id="c{kind}">{rect(x, cy, w, ch, "#000", 26)}</clipPath>'
        s += f'<g clip-path="url(#c{kind})">{rect(x, cy+ch-78, w, 78, "url(#pill)" if hot else "#31508F")}</g><circle cx="{c}" cy="{cy}" r="7" fill="#fff"/>'
        s += rect(c-82, cy+30, 164, 50, "url(#pill)", 8)+txt(c, cy+65, i["label"], 30 if r else 24, NAVY, 700, fit=150)
        s += txt(c, cy+246, i["day"], 212 if hot else 180, AMBER if hot else WHITE)
        s += txt(c, cy+313, i["month"], 46 if r else 39, fit=262)+txt(c, cy+ch-27, i["year"], 38, NAVY if hot else WHITE, 700)
    return ground(True)+brand(lang)+svg(s)+word(lang, 316 if r else 280, 764 if r else 800, py+99, 92 if r else 76)+svg(week(lang, 932))+foot(lang)


def d2(lang):
    """the connecting stroke of the weekday turns into the banner that carries the lunar date"""
    r, size, base = rtl(lang), 134, 372
    x0, a, b, x1 = 56, 396, 684, 1024
    t = STROKE*size
    s = grad("flap")+path(ribbon(a, base-t, b-a, 628), "url(#flap)")
    if r:
        head = halves(lang, x0, a, b, x1, base, size)
    else:                                                   # Latin letters do not join: the word stands on the stroke
        s = rect(x0, base-t, x1-x0, t, WHITE)+s
        head = word(lang, x0, x1, base-t-26, 118)
    for kind, c in zip(ORDER, cols(lang, [(x0+a)/2, 540, (b+x1)/2])):
        i, hot = info(lang, kind), kind == "lunar"
        fg = NAVY if hot else WHITE
        s += txt(c, 464, i["label"], 36 if r else 30, NAVY if hot else AMBER, 700)+txt(c, 658, i["day"], 236 if hot else 210, fg, fit=246 if hot else 310)
        s += txt(c, 736, i["month"], 50 if r else 42, fg, fit=240 if hot else 300)+txt(c, 800, i["year"], 40, fg, 700)
    return ground(True)+brand(lang)+svg(s)+head+foot(lang, 1036)


def d3(lang):
    """the peaks of the Hindukush, drawn with the banner of the logo"""
    r = rtl(lang)
    s = grad("flap")+"".join(path(banner(x, y, w, 1200), "#052552") for x, y, w in ((-190, 396, 372), (166, 330, 372), (560, 330, 372), (900, 396, 372)))
    s += path(banner(-16, 484, 372, 1200), ROYAL)+path(banner(708, 484, 372, 1200), ROYAL)+path(banner(344, 372, 392, 1200), "url(#flap)")
    for kind, c in zip(ORDER, cols(lang, [178, 540, 902])):
        i, hot = info(lang, kind), kind == "lunar"
        fg = NAVY if hot else WHITE
        s += txt(c, 644 if hot else 676, i["label"], 36 if r else 30, NAVY if hot else AMBER, 700)+txt(c, 850, i["day"], 244 if hot else 206, fg, fit=320)
        s += txt(c, 919, i["month"], 50 if r else 42, fg, fit=300)+txt(c, 979, i["year"], 38, fg, 700)
    s += rect(0, 1002, 1080, 78, NAVY)
    return ground()+svg(s)+brand(lang)+word(lang, 160 if r else 110, 920 if r else 970, 318, 140 if r else 124)+foot(lang, 1041)


def d4(lang):
    """one board, one line for each date: a sister of the rate list"""
    r, x0, w, y, h0, h, gap = rtl(lang), 60, 960, 212, 160, 184, 6
    m = (lambda v: v) if r else (lambda v: 1080-v)
    s = grad("flap", x1=1, x2=0, y2=0)+f'<clipPath id="board">{rect(x0, y, w, h0+3*(h+gap), "#000", 22)}</clipPath><g clip-path="url(#board)">'+rect(x0, y, w, h0, ROYAL)
    for n, kind in enumerate(ORDER):
        i, hot, yy, e = info(lang, kind), kind == "lunar", y+h0+gap+n*(h+gap), h*.21
        fg, c = NAVY if hot else WHITE, yy+h/2
        s += rect(x0, yy, w, h, AMBER if hot else "#173566")
        s += path(f"M1020 {yy}V{yy+h}H{796-e}L{796+e} {yy}Z" if r else f"M60 {yy}V{yy+h}H{284-e}L{284+e} {yy}Z", "#FF8F0A" if hot else "#0F2A57")
        s += txt(m(912), c+13, i["label"], 40 if r else 32, NAVY if hot else AMBER, 700, fit=176)+txt(m(658), c+59, i["day"], 172, fg, fit=216)
        s += txt(m(376), c+19, i["month"], 60 if r else 50, fg, fit=280)+txt(m(146), c+15, i["year"], 44, fg, 700)
    return ground(True)+brand(lang)+svg(s+"</g>")+word(lang, 150 if r else 90, 930 if r else 990, y+112 if r else y+120, 126 if r else 114)+foot(lang, 1036)


def d5(lang):
    """poster: the lunar day as large as the card allows"""
    r, x0, x1, k = rtl(lang), 64, 1016, 262/5110
    near, far, e0, e1, sg = ("r", "l", x1, x0, -1) if r else ("l", "r", x0, x1, 1)
    i = info(lang, "lunar")
    top, base = 392, 790
    em = sum(EM[c] for c in i["day"])
    size = min(588, 610/em)
    room = x1-x0-em*size-36
    s = txt(e0, base-(base-top-.677*size)/2, i["day"], round(size), AMBER, at=near)
    s += txt(e1, top+30, i["label"], 42 if r else 34, AMBER, 700, far, fit=room)
    names = i["month"].split(" ") if len(i["month"]) > 8 else [i["month"]]
    big = 80 if r else 64
    for n, q in enumerate(names):
        s += txt(e1, 604+(n-(len(names)-1)/2)*big*1.08, q, big, WHITE, 900, far, fit=room)
    s += txt(e1, base, i["year"], 66, WHITE, 700, far)+rect(x0, 830, x1-x0, 3, WHITE)
    for a, kind in zip((e0, 540), ("solar", "greg")):
        i = info(lang, kind)
        at = a+sg*(sum(EM[c] for c in i["day"])*154+18)
        s += txt(a, 964, i["day"], 154, at=near)+txt(at, 910, i["month"], 50 if r else 40, at=near)+txt(at, 962, f'{i["label"]} {i["year"]}', 33 if r else 26, AMBER, 700, near)
    s += txt(e1, 146, T[lang]["org"], 31 if r else 22, WHITE, 400, far)
    left = x1-5170*k-500*k if r else x0-60*k
    return ground()+f'<div class="a" style="left:{left:.1f}px;top:-14px">{logo(262, WHITE, flap=True)}</div>'+svg(s)+word(lang, x0, x1, 318, 150 if r else 146, start=True)+foot(lang, 1036)


def d6(lang):
    """the three round dots of the logo carry the three dates, the weekday stands below them like its letters"""
    r, rad, cy = rtl(lang), 158, 376
    s = ""
    for kind, c in zip(ORDER, cols(lang, [214, 540, 866])):
        i, hot = info(lang, kind), kind == "lunar"
        fg = NAVY if hot else WHITE
        s += f'<circle cx="{c}" cy="{cy}" r="{rad}" fill="{AMBER if hot else ROYAL}"/>'+txt(c, cy-90, i["label"], 31 if r else 26, NAVY if hot else AMBER, 700)
        s += txt(c, cy+52, i["day"], 172, fg)+txt(c, cy+105, i["month"], 37 if r else 31, fg, fit=200)+txt(c, cy+rad+58, i["year"], 40, WHITE, 700)
    return ground()+brand(lang)+svg(s)+word(lang, 56, 1024, 840 if r else 858, 232)+foot(lang, 1036)


DESIGNS = [d1, d2, d3, d4, d5, d6]
