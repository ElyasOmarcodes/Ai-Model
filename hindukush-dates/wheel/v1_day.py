"""Every spoke is one whole day: weekday, Gregorian, solar and lunar date turn together past a wedge of thick glass."""
from common import *
from engine import *

CX, CY = 540, 1176
R = {"lunar": (1075, 868), "solar": (868, 690), "greg": (690, 526), "week": (526, 442)}
STEP = 24.5
A = radians(17.2)                                                       # half the opening of the glass
LENS = (1101, 521)
AXIS = 13                                                               # numbers on one side, names on the other
NOW = {"ps": "نن", "fa": "امروز", "en": "TODAY"}
GAP = 30                                                                # between two names
BEAD = {"ps": 74, "fa": 92, "en": 92}                                   # half its width


def content(lang):
    t = kit.T[lang]
    rtl = t["dir"] == "rtl"
    way = -1 if rtl else 1
    digits, ticks = "", ""
    for kind, (ro, ri) in R.items():
        if kind == "week":
            continue
        for k in (-2, -1, 1, 2):
            n = near(kind, k)
            if n is None or (abs(k) == 2 and kind != "greg"):
                continue
            px = {"lunar": 104, "solar": 92, "greg": 84}[kind]
            digits += on_ring(CX, CY, (ro+ri)/2-8, way*k*STEP, 260, 170, kit.ink(kit.digits(n, lang, kind), f"font:900 {px}px/1 Modam;color:#fff;direction:ltr"))
        for j in range(-24*2-12, 24*2+13):
            a = radians(j*STEP/24)
            h = j % 24
            ln, wd = (24, 4.2) if h == 12 else (15, 3) if h % 6 == 0 else (9, 2)
            r1, r2 = ro-11, ro-11-ln
            ticks += f'<line x1="{CX+r1*sin(a):.2f}" y1="{CY-r1*cos(a):.2f}" x2="{CX+r2*sin(a):.2f}" y2="{CY-r2*cos(a):.2f}" stroke="#fff" stroke-width="{wd}" stroke-linecap="round"/>'
    p1 = page(lang, digits)
    p2 = page(lang, f'<svg class="a" width="{W}" height="{W}" style="left:0;top:0">{ticks}</svg>')

    rows = ""
    for kind in ("lunar", "solar", "greg"):
        i = kit.info(lang, kind)
        ro, ri = R[kind]
        rm = {"lunar": 964, "solar": 759, "greg": 590}[kind]
        px = {"lunar": 186, "solar": 156, "greg": 120}[kind]
        mpx = {"lunar": 54, "solar": 50, "greg": 42}[kind]*(1 if rtl else .84)
        look = {"lunar": "background:linear-gradient(180deg,#FFE08A 18%,#FFA414 82%);-webkit-background-clip:text;color:transparent", "solar": "color:#2450B0", "greg": "color:#fff"}[kind]
        c1, c2 = {"lunar": ("#fff", "#B4C8F7"), "solar": (kit.NAVY, "#4F6BA3"), "greg": ("#fff", "#FFF0D6")}[kind]
        room = (rm-20)*tan(A)-34
        big = (rm-px*.36)*tan(A)-46                                     # the widest number that keeps clear of the slanted edge
        x = CX+(AXIS if rtl else -AXIS)
        num = f'<div style="position:absolute;top:0;height:220px;display:flex;align-items:center;{"left" if rtl else "right"}:{x+10 if rtl else W-x+10}px;font:900 {px}px/1.1 Modam;direction:ltr">{kit.fit(f"{big:.0f}", i["day"], look)}</div>'
        ip = mpx*.60
        txt = f'''<div style="position:absolute;top:0;height:220px;display:flex;flex-direction:column;justify-content:center;{"right" if rtl else "left"}:{W-x+12 if rtl else x+12}px;white-space:nowrap">
<div style="display:flex;align-items:center;gap:{ip*.32:.0f}px;font:700 {mpx*.54:.0f}px/1.25 Modam;color:{c2}">{kit.icon(kit.ICONS[kind], round(ip), {"lunar": "#FFC043", "solar": "#FF8A00", "greg": "#fff"}[kind])}{i["label"]}</div>
<div style="font:900 {mpx:.0f}px/1.16 Modam;color:{c1}">{kit.fit(room, i["month"])}</div>
<div style="font:700 {mpx*.62:.0f}px/1.25 Modam;color:{c2};direction:ltr;text-align:{"right" if rtl else "left"}">{i["year"]}</div></div>'''
        rows += f'<div class="a" style="left:0;width:{W}px;top:{CY-rm-110:.1f}px;height:220px">{num}{txt}</div>'
    p3 = page(lang, rows)

    names = "".join(f'<div class="a c" style="left:0;top:{n*120}px;width:600px;height:120px;font:{900 if k == 0 else 700} {(44 if k == 0 else 42) if rtl else (30 if k == 0 else 28)}px/1 Modam;color:#fff"><span>{NOW[lang] if k == 0 else weekday(lang, k)}</span></div>' for n, k in enumerate(range(-3, 4)))
    p4 = page(lang, names)
    word = f'<div class="a c" style="left:0;right:0;top:{784 if rtl else 800}px;height:200px;font:900 {158 if rtl else 104}px/1.2 Modam;color:#fff"><span>{weekday(lang)}</span></div>'
    p5 = page(lang, word)
    ui = f'''<div class="a" style="{"right" if rtl else "left"}:40px;top:30px">{kit.logo(206, kit.NAVY)}</div><div class="a" style="{"left" if rtl else "right"}:42px;top:42px;font:400 {24 if rtl else 17}px/1.4 Modam;color:{kit.NAVY};white-space:nowrap">{t["org"]}</div>
<div class="a" style="left:0;right:0;bottom:30px;display:flex;justify-content:center">{kit.contacts(lang, kit.NAVY, 25, 20, "#021E4530")}</div>'''
    return way, layers([p1, p2, p3, p4, p5, page(lang, ui)])


def make(lang):
    way, (dig, tick, rows, names, word, ui) = content(lang)
    w = Wheel(CX, CY)
    img = ramp(np.clip(Y/620+.10*(X/1080-.5), 0, 1), [(0, "#FFFFFF"), (.5, "#EFF4FE"), (1, "#CFDCF9")])
    img = w.under(img, R["lunar"][0], .34, .30, 40, tint="#2C52AE")
    ray = w.rays([(-31, .55, 12), (28, .42, 10), (-62, .3, 16), (60, .3, 14)], .07, 1)
    looks = {
        "lunar": ([(0, "#04143C"), (.55, "#0B2768"), (1, "#143A94")], "#5F8DF7", .60),
        "solar": ([(0, "#D3DEF6"), (.5, "#EBF1FD"), (1, "#FFFFFF")], "#FFFFFF", .9),
        "greg": ([(0, "#E25600"), (.5, "#FC7A02"), (1, "#FF9C16")], "#FFD27A", .72),
        "week": ([(0, "#143A96"), (.5, "#1F4FC0"), (1, "#2F66E0")], "#9FC0FF", .55),
    }
    for kind, (ro, ri) in R.items():
        stops, hi, power = looks[kind]
        k = w.cover(ro)[..., None]
        face = ramp(np.clip((w.r-ri+20)/(ro-ri+20), 0, 1)**1.2, stops)
        face = mix(face, hi, np.clip(ray*power, 0, .85))
        img = img*(1-k)+face*k
        img = w.lip(img, ro, 5)
        paint = {"lunar": "#F4F7FF", "solar": "#12306F", "greg": "#FFF8EC", "week": "#FFFFFF"}[kind]
        zone = w.cover(ro, ri)
        fade = np.interp(abs(np.degrees(w.t)), [0, 26, 34, 50, 62], [.95, .95, .75, .55, .4]).astype(f32)
        if kind != "week":
            img = engrave(img, tick[..., 3]/255*zone, paint, .62, .5, .7)
            img = engrave(img, dig[..., 3]/255*zone, paint, fade, .6, 1.3)
        else:
            m, dots, rm, strip = np.zeros((N, N), f32), np.zeros((N, N), f32), (ro+ri)/2, [(0, n*120, 600, 120) for n in range(7)]
            for sgn in (-1, 1):
                side = [strip[3+sgn*j] for j in (1, 2, 3)]
                at_ = spread(names[..., 3], side, rm, BEAD[lang]+16, GAP)
                for b, a in zip(side, at_):
                    m = bend(names[..., 3], b, w, rm, way*sgn*a, m)
                for b, a in zip(side[:2], at_):
                    a = radians(way*sgn*(a+degrees((ink_width(names[..., 3], b)+GAP)/2/rm)))
                    dots = np.maximum(dots, np.clip((3.6-np.hypot(X-CX-rm*sin(a), Y-CY+rm*cos(a)))*S+.5, 0, 1))
            img = engrave(img, m/255*zone, paint, fade*.95, .5, .9)
            img = mix(img, "#FFB71A", dots*fade)
        img = w.under(img, ri, .46, .30, 26)
    # hub
    ro = R["week"][1]
    k = w.cover(ro)[..., None]
    img = img*(1-k)+ramp(np.clip((Y-730)/350, 0, 1), [(0, "#FFFFFF"), (1, "#DCE6FA")])*k
    img = w.lip(img, ro, 5)
    # the glass with today's date
    c = 46
    qx, qy = (abs(w.t)-A)*w.r+c, abs(w.r-(LENS[0]+LENS[1])/2)-(LENS[0]-LENS[1])/2+c
    d = np.sqrt(np.maximum(qx, 0)**2+np.maximum(qy, 0)**2)+np.minimum(np.maximum(qx, qy), 0)-c
    d = np.where(abs(w.t) > 1.2, 400, d).astype(f32)
    img = glass(img, d, 30, 46, 1.10, (CX, CY-(LENS[0]+LENS[1])/2), a=.07, shadow=.62, drop=24, inside=rows, sheen=.12, contact=.34)
    # today's bead on the week ring
    r0, half = sum(R["week"])/2, BEAD[lang]
    q = np.abs(np.where(abs(w.t) > 1.2, 9, w.t))*r0
    d = np.sqrt(np.maximum(q-half+33, 0)**2+(w.r-r0)**2)-33
    img = glass(img, d.astype(f32), 15, 12, 1., (CX, CY-r0), stain=("#FF7A00", "#FFB01E"), a=0, shadow=.55, drop=9, shc="#04143C", deep="#A33A00", edge=.55, sheen=0, glow="#FFE9B0", body=.42, contact=.35,
                inside=np.dstack([np.full((N, N, 3), 255, f32), bend(names[..., 3], (0, 3*120, 600, 120), w, r0, 0)]))
    img = enamel(img, word[..., 3]/255, [(0, "#4C86FF"), (.5, "#2559DA"), (1, "#1238A4")], 822, 972, "#BFD6FF", "#071D6B", "#0B2A78")
    return done(grain(over(img, ui), 1.))
