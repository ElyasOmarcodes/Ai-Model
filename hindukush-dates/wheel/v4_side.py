"""The wheel turned on its side: its axle lies beyond the edge of the card, one bar of glass crosses all three discs.
Yesterday stands above the bar, tomorrow below it; the week runs in a glass slider at the foot."""
from common import *
from engine import *

CY = 402
OUT = 1290                                                              # the axle, measured from the far edge of the card
R = {"greg": (1272, 914), "lunar": (914, 586), "solar": (586, 200)}      # from the outside in
BAR = (36, 226, 1008, 352, 66)                                          # x, y, w, h, corner
PANEL = (36, 712, 1008, 336, 66)
GAP = 238                                                               # neighbours stand this far above and below
SL = (72, 890, 936, 66, 33)                                             # groove of the week


def box(b, x=0, y=0):
    bx, by, w, h, c = b
    qx, qy = abs(X-bx-w/2-x)-w/2+c, abs(Y-by-h/2-y)-h/2+c
    return (np.sqrt(np.maximum(qx, 0)**2+np.maximum(qy, 0)**2)+np.minimum(np.maximum(qx, qy), 0)-c).astype(f32)


def make(lang):
    t = kit.T[lang]
    rtl = t["dir"] == "rtl"
    cx = OUT if rtl else W-OUT
    side = 1 if rtl else -1
    col = {"solar": 540+side*334, "lunar": 540, "greg": 540-side*334}
    digits, ticks = "", ""
    for kind, (ro, ri) in R.items():
        r0 = abs(cx-col[kind])
        a0 = np.degrees(np.arcsin(min(.95, GAP/r0)))
        for k in (-1, 1):
            n = near(kind, k)
            if n is None:
                continue
            px = {"lunar": 100, "solar": 80, "greg": 90}[kind]
            a = radians(a0)*k
            digits += at(cx-side*r0*cos(a), CY+r0*sin(a), 260, 160, kit.ink(kit.digits(n, lang, kind), f"font:900 {px}px/1 Modam;color:#fff;direction:ltr"), -side*a0*k)
        st = {"greg": 12.6, "lunar": 18.4, "solar": 34}[kind]/24
        for j in range(-110, 111):
            a = radians(j*st)
            if abs(a) > 1.45:
                continue
            h = j % 24
            ln, wd = (24, 4.2) if h == 12 else (15, 3) if h % 6 == 0 else (9, 2)
            r1, r2 = ro-11, ro-11-ln
            ticks += f'<line x1="{cx-side*r1*cos(a):.2f}" y1="{CY+r1*sin(a):.2f}" x2="{cx-side*r2*cos(a):.2f}" y2="{CY+r2*sin(a):.2f}" stroke="#fff" stroke-width="{wd}" stroke-linecap="round"/>'
    p1 = page(lang, digits)
    p2 = page(lang, f'<svg class="a" width="{W}" height="{W}" style="left:0;top:0">{ticks}</svg>')
    cells = ""
    for kind in ("solar", "lunar", "greg"):
        i = kit.info(lang, kind)
        a = {"lunar": 210, "solar": 186, "greg": 182}[kind]
        b = (52 if rtl else 44)
        look = {"lunar": "background:linear-gradient(180deg,#FFE08A 18%,#FFA414 82%);-webkit-background-clip:text;color:transparent", "solar": "color:#2450B0", "greg": "color:#fff"}[kind]
        c1, c2, c3 = {"lunar": ("#fff", "#B4C8F7", "#FFC043"), "solar": (kit.NAVY, "#4F6BA3", "#FF8A00"), "greg": ("#fff", "#FFF0D6", "#fff")}[kind]
        room = {"lunar": 286, "solar": 270, "greg": 262}[kind]
        cells += f'''<div class="a" style="left:{col[kind]-180:.0f}px;width:360px;top:{BAR[1]}px;height:{BAR[3]}px;display:flex;flex-direction:column;align-items:center;justify-content:center;white-space:nowrap">
<div style="display:flex;align-items:center;gap:11px;font:700 31px/1.2 Modam;color:{c2}">{kit.icon(kit.ICONS[kind], 34, c3)}{i["label"]}</div>
<div style="height:{178}px;display:flex;align-items:center;font:900 {a}px/1 Modam;direction:ltr"><span data-ink="1" style="display:inline-block;{look};padding:0 4px">{i["day"]}</span></div>
<div style="font:900 {b}px/1.2 Modam;color:{c1}">{kit.fit(room, i["month"])}</div><div style="font:700 34px/1.25 Modam;color:{c2};direction:ltr">{i["year"]}</div></div>'''
    p3 = page(lang, cells)
    today = kit.TODAY["week"]
    names, hot, big = "", "", 196
    small = (SL[2]-big)/6
    for j, d in enumerate(t["week"]):
        cw = big if j == today else small
        x = small*(j if j <= today else j-1)+(big if j > today else 0)+cw/2
        x = SL[0]+SL[2]-x if rtl else SL[0]+x
        s = f'<div class="a c" style="left:{x-cw/2:.1f}px;top:{SL[1]}px;width:{cw:.1f}px;height:{SL[3]}px;font:{900 if j == today else 700} {(36 if j == today else 26) if rtl else (22 if j == today else 15)}px/1 Modam;color:{"#fff" if j == today else "#3B5AA0"};white-space:nowrap"><span>{d}</span></div>'
        if j == today:
            hot, bx = s, x
        else:
            names += s
    p4 = page(lang, hot)
    p5 = page(lang, f'<div class="a c" style="left:0;right:0;top:{704 if rtl else 712}px;height:176px;font:900 {131 if rtl else 94}px/1.2 Modam;color:#fff"><span>{weekday(lang)}</span></div>')
    s_, e_ = ("right", "left") if rtl else ("left", "right")
    ui = f'''<div class="a" style="{s_}:40px;top:25px">{kit.logo(192, kit.NAVY)}</div>
<div class="a" style="{e_}:{98 if rtl else 112}px;top:46px;font:400 {25 if rtl else 16}px/1.4 Modam;color:#fff;white-space:nowrap">{t["org"]}</div>{names}
<div class="a" style="left:0;right:0;top:986px;display:flex;justify-content:center">{kit.contacts(lang, kit.NAVY, 24, 19, "#021E4530")}</div>'''
    dig, tick, cells, hot, word, ui = layers([p1, p2, p3, p4, p5, page(lang, ui)])

    w = Wheel(cx, CY)
    w.t = np.arctan2(Y-CY, side*(cx-X))                                 # 0 = towards the card, positive = downwards
    img = ramp(np.clip(Y/W, 0, 1), [(0, "#FFFFFF"), (1, "#D3DFF8")])
    ray = w.rays([(-27, .55, 10), (24, .40, 9), (-52, .3, 12), (47, .32, 12), (0, .16, 7)], .07, 2)
    looks = {"lunar": ([(0, "#04143C"), (.55, "#0B2768"), (1, "#143A94")], "#5F8DF7", .60), "solar": ([(0, "#E3EAF9"), (.5, "#F1F5FD"), (1, "#FFFFFF")], "#FFFFFF", .9),
             "greg": ([(0, "#E25600"), (.5, "#FC7A02"), (1, "#FF9C16")], "#FFD27A", .72)}
    for kind, (ro, ri) in R.items():
        stops, hi, power = looks[kind]
        img = w.under(img, ro, .46, .32, 30)
        k = w.cover(ro)[..., None]
        face = ramp(np.clip((w.r-ri+20)/(ro-ri+20), 0, 1)**1.2, stops)
        face = mix(face, hi, np.clip(ray*power, 0, .85))
        img = img*(1-k)+face*k
        img = w.lip(img, ro, 5)
        paint = {"lunar": "#F4F7FF", "solar": "#12306F", "greg": "#FFF8EC"}[kind]
        zone = w.cover(ro, ri)
        calm = np.clip((abs(abs(Y-BAR[1]-BAR[3]/2)-BAR[3]/2+14)-22)/5, 0, 1)      # no scale marks under the shoulder of the bar
        if kind == "solar":
            calm = calm*np.clip((Y-112)/6, 0, 1)*(Y < PANEL[1])                         # nor behind the logo or beside the panel
        img = engrave(img, tick[..., 3]/255*zone*calm, paint, .62, .5, .7)
        img = engrave(img, dig[..., 3]/255*zone, paint, .92, .6, 1.3)
    # head and foot: panes of milky glass
    img = glass(img, box(BAR), 34, 62, 1.10, (540, CY), a=.06, shadow=.62, drop=26, contact=.34, inside=cells, sheen=.10)
    img = glass(img, box(PANEL), 28, 60, 1., tint="#F9FBFF", a=.965, blur_=16, sat=1.3, shadow=.50, drop=24, contact=.26, sheen=0, edge=.13, body=.2)
    # the week: a groove with a bead of blue glass
    d = box(SL)
    k = np.clip(.5-d*S, 0, 1)
    img = mix(img, "#C9D7F6", k*.62)
    img = shade(img, k*np.clip(blur(shift(1-k, 0, 3.5), 3.5), 0, 1)*.42, "#1C3F92")
    img = mix(img, "#ffffff", np.exp(-((d-1)/1.1)**2)*np.clip((Y-SL[1]-SL[3]/2)/20, 0, 1)*.9)
    img = over(img, ui)
    b = (bx-big/2+4, SL[1]-9, big-8, SL[3]+18, (SL[3]+18)/2)
    img = glass(img, box(b), 17, 14, 1., stain=("#FF7A00", "#FFB01E"), a=0, shadow=.50, drop=10, shc="#5A2A00", deep="#A33A00", edge=.55, sheen=0, glow="#FFE9B0", body=.45, contact=.26, inside=hot)
    img = enamel(img, word[..., 3]/255, [(0, "#4C86FF"), (.5, "#2559DA"), (1, "#1238A4")], 742, 856, "#BFD6FF", "#071D6B", "#0B2A78", lift=9, soft=1.6)
    return done(grain(img, 1.))
