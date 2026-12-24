"""Brand blue: every ring is frosted glass; only under the lens do the three dates take on their colours."""
from common import *
from engine import *
import texture as tx

CX, CY = 540, 1168
R = {"lunar": (966, 778), "solar": (778, 624), "greg": (624, 478)}
STEP = {"lunar": 24, "solar": 29, "greg": 36}
LENS = (540-262, CY-966-26, 524, 966-478+46, 84)                        # x, y, w, h, corner
AXIS = 6
FLAP = kit.FLAP


def box(b):
    bx, by, w, h, c = b
    qx, qy = abs(X-bx-w/2)-w/2+c, abs(Y-by-h/2)-h/2+c
    return (np.sqrt(np.maximum(qx, 0)**2+np.maximum(qy, 0)**2)+np.minimum(np.maximum(qx, qy), 0)-c).astype(f32)


def content(lang):
    t = kit.T[lang]
    rtl = t["dir"] == "rtl"
    way = -1 if rtl else 1
    d1, g1 = kit.grad([(0, "#5C93FF"), (1, "#2A62E6")])
    d2, g2 = kit.grad([(0, "#FFB42A"), (1, "#FF7E00")], 0, 0, 1, 1)
    d3, g3 = kit.grad([(0, "#8FB6FF"), (1, "#3F78F2")])
    flip = "" if rtl else "transform:scaleX(-1);"
    ground = page(lang, f'''<div class="a" style="inset:0;background:linear-gradient(165deg,#2F68EC 0%,#1B49C2 38%,#0F2F92 72%,#0A2068 100%)"></div><div class="a" style="inset:0;{flip}">
{kit.flap(900, d1, "left:470px;top:-330px;opacity:.55;filter:drop-shadow(0 26px 50px #04123a66)", g1)}{kit.flap(620, d2, "left:-300px;top:250px;filter:drop-shadow(0 26px 46px #04123a77)", g2)}{kit.flap(560, d3, "left:690px;top:560px;opacity:.5;filter:drop-shadow(0 26px 50px #04123a66)", g3)}</div>''')
    digits, ticks = "", ""
    for kind, (ro, ri) in R.items():
        for k in (-1, 1):
            n = near(kind, k)
            if n is None:
                continue
            px = {"lunar": 98, "solar": 86, "greg": 80}[kind]
            digits += on_ring(CX, CY, (ro+ri)/2-8, way*k*STEP[kind], 240, 160, kit.ink(kit.digits(n, lang, kind), f"font:900 {px}px/1 Modam;color:#fff;direction:ltr"))
        for j in range(-70, 71):
            a = radians(j*STEP[kind]/24)
            if abs(a) > 1.5:
                continue
            h = j % 24
            ln, wd = (22, 4) if h == 12 else (14, 2.8) if h % 6 == 0 else (8, 2)
            r1, r2 = ro-12, ro-12-ln
            ticks += f'<line x1="{CX+r1*sin(a):.2f}" y1="{CY-r1*cos(a):.2f}" x2="{CX+r2*sin(a):.2f}" y2="{CY-r2*cos(a):.2f}" stroke="#fff" stroke-width="{wd}" stroke-linecap="round"/>'
    p1 = page(lang, digits)
    p2 = page(lang, f'<svg class="a" width="{W}" height="{W}" style="left:0;top:0">{ticks}</svg>')
    rows = ""
    for kind, rm in (("lunar", 864), ("solar", 688), ("greg", 526)):
        i = kit.info(lang, kind)
        px = {"lunar": 172, "solar": 140, "greg": 124}[kind]
        mpx = {"lunar": 52, "solar": 47, "greg": 43}[kind]*(1 if rtl else .84)
        look = {"lunar": "background:linear-gradient(180deg,#FFE08A 18%,#FFA414 82%);-webkit-background-clip:text;color:transparent", "solar": "color:#2450B0", "greg": "color:#fff"}[kind]
        c1, c2, c3 = {"lunar": ("#fff", "#B4C8F7", "#FFC043"), "solar": (kit.NAVY, "#4F6BA3", "#FF8A00"), "greg": ("#fff", "#FFF0D6", "#fff")}[kind]
        x = CX+(AXIS if rtl else -AXIS)
        num = f'<div style="position:absolute;top:0;height:220px;display:flex;align-items:center;{"left" if rtl else "right"}:{x+10 if rtl else W-x+10}px;font:900 {px}px/1.1 Modam;direction:ltr;{look}">{i["day"]}</div>'
        ip = mpx*.60
        txt = f'''<div style="position:absolute;top:0;height:220px;display:flex;flex-direction:column;justify-content:center;{"right" if rtl else "left"}:{W-x+12 if rtl else x+12}px;white-space:nowrap">
<div style="display:flex;align-items:center;gap:{ip*.32:.0f}px;font:700 {mpx*.54:.0f}px/1.25 Modam;color:{c2}">{kit.icon(kit.ICONS[kind], round(ip), c3)}{i["label"]}</div>
<div style="font:900 {mpx:.0f}px/1.16 Modam;color:{c1}">{kit.fit(212, i["month"])}</div>
<div style="font:700 {mpx*.62:.0f}px/1.25 Modam;color:{c2};direction:ltr;text-align:{"right" if rtl else "left"}">{i["year"]}</div></div>'''
        rows += f'<div class="a" style="left:0;width:{W}px;top:{CY-rm-110:.1f}px;height:220px">{num}{txt}</div>'
    p3 = page(lang, rows)
    short = "".join(f'<div class="a c" style="left:0;top:{n*110}px;width:300px;height:110px;font:900 {(46 if n == kit.TODAY["week"] else 34) if rtl else (38 if n == kit.TODAY["week"] else 28)}px/1 Modam;color:#fff"><span>{d}</span></div>' for n, d in enumerate(t["week_short"]))
    p4 = page(lang, short)
    p5 = page(lang, f'<div class="a c" style="left:0;right:0;top:{826 if rtl else 838}px;height:190px;font:900 {144 if rtl else 98}px/1.2 Modam;color:#fff"><span>{weekday(lang)}</span></div>')
    ui = f'''<div class="a" style="left:0;right:0;top:26px;display:grid;place-items:center">{kit.logo(286)}<div style="font:400 {25 if rtl else 19}px/1.5 Modam;color:#E6EEFF;margin-top:3px;white-space:nowrap">{t["org"]}</div></div>
<div class="a" style="left:0;right:0;bottom:25px;display:flex;justify-content:center">{kit.contacts(lang, "#fff", 24, 19, "#ffffff55")}</div>'''
    return way, layers([ground, p1, p2, p3, p4, p5, page(lang, ui)])


def make(lang):
    way, (img, dig, tick, rows, short, word, ui) = content(lang)
    img = img[..., :3]
    w = Wheel(CX, CY)
    far = np.maximum(abs(Y-600)-560, 0)
    # colours that only the lens shows
    real = ramp(np.clip(Y/600, 0, 1), [(0, "#0C2B74"), (1, "#0C2B74")])
    looks = {"lunar": [(0, "#04143C"), (.5, "#0B2768"), (1, "#1A47B4")], "solar": [(0, "#D7E2F8"), (.5, "#F0F4FE"), (1, "#FFFFFF")], "greg": [(0, "#F06400"), (.5, "#FF8205"), (1, "#FFA31E")]}
    for kind, (ro, ri) in R.items():
        k = w.cover(ro)[..., None] if kind != "lunar" else np.ones((N, N, 1), f32)
        real = w.under(real, ro, .42, .28, 22)
        real = real*(1-k)+ramp(np.clip((w.r-ri)/(ro-ri), 0, 1), looks[kind])*k
        real = w.lip(real, ro, 5) if kind != "lunar" else real
        paint = {"lunar": "#F4F7FF", "solar": "#12306F", "greg": "#FFF8EC"}[kind]
        real = engrave(real, tick[..., 3]/255*w.cover(ro, ri), paint, .62, .5, .7)
    # frosted rings, each a pane lying on the one before
    for n, (kind, (ro, ri)) in enumerate(R.items()):
        img = glass(img, (w.r-ro).astype(f32), 20, 34, 1., (CX, CY), blur_=9, a=(.09, .20, .12)[n], tint="#DDE9FF" if n != 2 else "#FFFFFF", sat=1.15, shadow=.62, drop=19, contact=.44, shc="#030F38",
                    edge=.30, deep="#0A2A86", body=.12, sheen=0, rim=.95, caustic=0)
    m = tick[..., 3]/255
    img = mix(img, "#ffffff", m*.60*w.cover(R["lunar"][0], R["greg"][1]))
    fade = np.interp(abs(np.degrees(w.t)), [0, 30, 38, 60, 74], [.96, .96, .9, .66, .5]).astype(f32)
    img = engrave(img, dig[..., 3]/255, "#ffffff", fade, .30, 1.3)
    hub = R["greg"][1]
    img = glass(img, (w.r-hub).astype(f32), 26, 40, 1., (CX, CY), blur_=16, a=.16, tint="#EAF1FF", sat=1.2, shadow=.66, drop=21, contact=.46, shc="#030F38", edge=.30, deep="#0A2A86", body=.2, sheen=0, caustic=0)
    # the lens
    img = glass(img, box(LENS), 34, 62, 1.06, (540, LENS[1]+LENS[3]/2), a=.05, behind=real, inside=rows, shadow=.62, drop=26, shc="#030F38", contact=.42, sheen=.11, edge=.30, body=.22, caustic=.5)
    # the week: beads of glass along the rim of the hub
    r0 = 419
    today = kit.TODAY["week"]
    for j in range(7):
        on = j == today
        a = way*(j-3)*11.7
        x, y = CX+r0*sin(radians(a)), CY-r0*cos(radians(a))
        rad = 36 if on else 25
        d = np.sqrt((X-x)**2+(Y-y)**2)-rad
        t = np.zeros((N, N, 4), f32)
        t[..., :3] = 255
        t[..., 3] = bend(short[..., 3], (0, j*110, 300, 110), w, r0+(2 if on else 1), a)*(1 if on else .92)
        if on:
            img = glass(img, d, 15, 14, 1., stain=("#FF7400", "#FFB01E"), a=0, shadow=.55, drop=10, shc="#030F38", deep="#A33A00", edge=.5, sheen=0, glow="#FFE9B0", body=.5, contact=.38, inside=t)
        else:
            img = glass(img, d, 11, 12, 1., a=.16, shadow=.34, drop=6, shc="#030F38", deep="#0A2A86", edge=.3, sheen=0, body=.22, contact=.22, inside=t, caustic=.3)
    # the word: thick frosted letters
    m = word[..., 3]/255
    img = shade(img, np.clip(blur(shift(m, 0, 10), 12)*.42, 0, .8)*(1-m), "#04103A")
    img = enamel(img, m, [(0, "#FFFFFF"), (.5, "#F0F5FF"), (1, "#B9CEFB")], 860, 984, "#FFFFFF", "#3A63C4", "#04103A", lift=8)
    return done(grain(over(img, ui), 1.))
