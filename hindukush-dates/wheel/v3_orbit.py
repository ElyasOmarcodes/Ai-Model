"""Night: the rings are orbits of glass around the Earth; the Sun rises over the limb at today's place."""
from common import *
from engine import *
import texture as tx

CX, CY = 540, 1306
EARTH = 512
R = {"lunar": (1118, 940), "solar": (928, 778), "greg": (766, 626)}
A = radians(16.2)
LENS = (1134, 612)
STEP = {"lunar": 22.5, "solar": 23.5, "greg": 25.5}
AXIS = 13


def content(lang):
    t = kit.T[lang]
    rtl = t["dir"] == "rtl"
    way = -1 if rtl else 1
    digits, ticks, moons = "", "", ""
    for kind, (ro, ri) in R.items():
        for k in (-1, 1):
            n = near(kind, k)
            if n is None:
                continue
            px = {"lunar": 92, "solar": 80, "greg": 74}[kind]
            digits += on_ring(CX, CY, (ro+ri)/2-(10 if kind != "lunar" else 14), way*k*STEP[kind], 240, 160, kit.ink(kit.digits(n, lang, kind), f"font:900 {px}px/1 Modam;color:#fff;direction:ltr"))
        for j in range(-70, 71):
            a = radians(j*STEP[kind]/24)
            h = j % 24
            ln, wd = (20, 3.4) if h == 12 else (12, 2.4) if h % 6 == 0 else (7, 1.7)
            r1, r2 = ro-10, ro-10-ln
            ticks += f'<line x1="{CX+r1*sin(a):.2f}" y1="{CY-r1*cos(a):.2f}" x2="{CX+r2*sin(a):.2f}" y2="{CY-r2*cos(a):.2f}" stroke="#fff" stroke-opacity="{.9 if h == 12 else .6}" stroke-width="{wd}" stroke-linecap="round"/>'
    p1 = page(lang, digits+f'<svg class="a" width="{W}" height="{W}" style="left:0;top:0">{ticks}</svg>')
    rows = ""
    for kind, rm in (("lunar", 1019), ("solar", 843), ("greg", 677)):
        i = kit.info(lang, kind)
        px = {"lunar": 166, "solar": 138, "greg": 116}[kind]
        mpx = {"lunar": 52, "solar": 47, "greg": 42}[kind]*(1 if rtl else .84)
        look = {"lunar": "background:linear-gradient(180deg,#FFE9A8 18%,#FFA414 82%);-webkit-background-clip:text;color:transparent", "solar": "color:#fff", "greg": "color:#fff"}[kind]
        c1, c2 = {"lunar": ("#fff", "#B4C8F7"), "solar": ("#fff", "#FFF3DA"), "greg": ("#fff", "#C9DAFF")}[kind]
        room = (rm-20)*tan(A)-30
        big = (rm-px*.36)*tan(A)-46
        x = CX+(AXIS if rtl else -AXIS)
        num = f'<div style="position:absolute;top:0;height:220px;display:flex;align-items:center;{"left" if rtl else "right"}:{x+10 if rtl else W-x+10}px;font:900 {px}px/1.1 Modam;direction:ltr">{kit.fit(f"{big:.0f}", i["day"], look)}</div>'
        ip = mpx*.60
        txt = f'''<div style="position:absolute;top:0;height:220px;display:flex;flex-direction:column;justify-content:center;{"right" if rtl else "left"}:{W-x+12 if rtl else x+12}px;white-space:nowrap">
<div style="display:flex;align-items:center;gap:{ip*.32:.0f}px;font:700 {mpx*.54:.0f}px/1.25 Modam;color:{c2}">{kit.icon(kit.ICONS[kind], round(ip), {"lunar": "#FFC043", "solar": "#fff", "greg": "#fff"}[kind])}{i["label"]}</div>
<div style="font:900 {mpx:.0f}px/1.16 Modam;color:{c1}">{kit.fit(room, i["month"])}</div>
<div style="font:700 {mpx*.62:.0f}px/1.25 Modam;color:{c2};direction:ltr;text-align:{"right" if rtl else "left"}">{i["year"]}</div></div>'''
        rows += f'<div class="a" style="left:0;width:{W}px;top:{CY-rm-110:.1f}px;height:220px">{num}{txt}</div>'
    p2 = page(lang, rows)
    names = "".join(f'<div class="a c" style="left:0;top:{n*90}px;width:500px;height:90px;font:700 {(31 if rtl else 23)}px/1 Modam;color:#fff"><span>{weekday(lang, k)}</span></div>' for n, k in enumerate(range(-3, 4)))
    p3 = page(lang, names)
    p4 = page(lang, f'<div class="a c" style="left:0;right:0;top:{822 if rtl else 836}px;height:190px;font:900 {146 if rtl else 98}px/1.2 Modam;color:#fff"><span>{weekday(lang)}</span></div>')
    ui = f'''<div class="a" style="{"right" if rtl else "left"}:44px;top:36px">{kit.logo(246)}</div><div class="a" style="{"left" if rtl else "right"}:46px;top:56px;font:400 {28 if rtl else 20}px/1.4 Modam;color:#D5E1FC;white-space:nowrap">{t["org"]}</div>
<div class="a" style="left:0;right:0;bottom:26px;display:flex;justify-content:center">{kit.contacts(lang, "#fff", 24, 19, "#ffffff50")}</div>'''
    return way, layers([p1, p2, p3, p4, page(lang, ui)])


def earth(w):
    """the night side seen from space (NASA Black Marble); Afghanistan lies under the word"""
    lat0, lon0 = radians(-14), 66.
    u, v = (X-w.cx)/EARTH, (w.cy-Y)/EARTH
    z = np.sqrt(np.clip(1-u*u-v*v, 0, 1))
    lat = np.degrees(np.arcsin(np.clip(z*sin(lat0)+v*cos(lat0), -1, 1)))
    lon = lon0+np.degrees(np.arctan2(u, z*cos(lat0)-v*sin(lat0)))
    m = cv2.imread(str(HERE/"data/earth-night.jpg")).astype(f32)[..., ::-1]
    px = ((lon+26)/184*m.shape[1]-.5).astype(f32)
    py = ((84-lat)/84*m.shape[0]-.5).astype(f32)
    c = cv2.remap(m, px, py, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    lights = smooth((c[..., 1]-62)/110)
    land = np.clip((c[..., 2]*.6+c[..., 1]*.4-24)/52, 0, 1.2)
    out = ramp(np.clip(land*.8, 0, 1), [(0, "#030F30"), (.35, "#0B2564"), (.7, "#1C46A2"), (1, "#5A88E6")])
    out = mix(out, "#FFB640", np.clip(blur(lights, 2.2)*1.1, 0, .8))
    out = mix(out, "#FFF0CC", np.clip(lights*1.2, 0, 1))
    return out*(.52+.48*z[..., None]**.4)


def make(lang):
    way, (dig, rows, names, word, ui) = content(lang)
    w = Wheel(CX, CY)
    # space
    img = ramp(np.clip(Y/900, 0, 1), [(0, "#020A24"), (.5, "#06173F"), (1, "#0B2A6E")])
    haze = tx.fbm(N, N, 3, 6, 11)
    img = mix(img, "#2B58C8", haze**2.6*.34)
    img = tx.stars(img, 900, 6)
    sx, sy = CX, CY-EARTH
    ds = np.sqrt((X-sx)**2+(Y-sy)**2)
    lit = np.exp(-(w.t/.62)**2)                                         # light of the rising Sun along the rings
    img = mix(img, "#2F6BF0", np.exp(-ds/330)*.45)
    # orbits of glass
    looks = {"lunar": ("#1C46AE", .40, "#A9C6FF"), "solar": ("#FF8A0C", .66, "#FFE0A0"), "greg": ("#2D6BF2", .62, "#CFE0FF")}
    for kind, (ro, ri) in R.items():
        col, a, edge = looks[kind]
        k = w.cover(ro, ri)
        q = np.clip((w.r-ri)/(ro-ri), 0, 1)
        img = shade(img, blur(shift(k, 0, 10), 14)*(1-k)*.45, "#01071C")
        body = a*(.62+.38*q+.25*lit*(1-q))
        if kind == "solar":
            img = mix(img, ramp(np.clip(abs(w.t)/.62, 0, 1), [(0, "#FFA21C"), (.35, "#FC8203"), (.75, "#D95600"), (1, "#B84300")]), k*.94)
        else:
            img = mix(img, col, k*np.clip(body, 0, .92))
            img = mix(img, "#04123A", k*(1-lit)*.50)
        img = mix(img, edge, k*np.exp(-(1-q)*(ro-ri)/16)*.26)
        img = mix(img, edge, k*np.exp(-q*(ro-ri)/20)*(.12+.55*lit))
        for r0, s in ((ro-1.3, .85), (ri+1.3, .60)):
            img = mix(img, "#ffffff", np.exp(-((w.r-r0)/1.05)**2)*np.clip(s*(.38+.75*lit), 0, 1))
        img = mix(img, edge, np.exp(-((w.r-ro)/6)**2)*.20*(.3+lit))
    m = dig[..., 3]/255
    img = mix(img, "#8FB4FF", np.clip(blur(m, 5)*.35, 0, 1))
    fade = np.interp(abs(np.degrees(w.t)), [0, 20, 26, 40, 52], [.95, .95, .9, .6, .4]).astype(f32)
    img = mix(img, "#ffffff", m*fade)
    # the Earth, its air and the Sun behind it
    k = w.cover(EARTH)
    e = earth(w)
    dep = np.maximum(EARTH-w.r, 0)
    e = mix(e, "#3E86FF", np.exp(-dep/26)*(.30+.55*lit))
    e = mix(e, "#BFE0FF", np.exp(-dep/7)*(.35+.65*lit))
    e = mix(e, "#FFC46A", np.exp(-dep/40)*np.exp(-(w.t/.16)**2)*.80)
    h = np.maximum(w.r-EARTH, 0)
    img = mix(img, "#3B82FF", (1-k)*np.clip(np.exp(-h/20)*(.30+.65*lit), 0, 1))
    img = mix(img, "#CFE6FF", (1-k)*np.clip(np.exp(-h/5)*(.35+.65*lit), 0, 1))
    img = img*(1-k[..., None])+e*k[..., None]
    band = np.zeros((N, N), f32)
    strip = [(0, n*90, 500, 90) for n in range(7)]
    for sgn in (-1, 1):
        side = [strip[3+sgn*j] for j in (1, 2, 3)]
        for b, a in zip(side, spread(names[..., 3], side, 568, 182, 32)):
            band = bend(names[..., 3], b, w, 568, way*sgn*a, band)
    img = mix(img, "#EAF2FF", band/255*np.interp(abs(np.degrees(w.t)), [0, 30, 40, 60], [.95, .9, .6, .35]).astype(f32))
    # glass with today's date
    c = 44
    qx, qy = (abs(w.t)-A)*w.r+c, abs(w.r-(LENS[0]+LENS[1])/2)-(LENS[0]-LENS[1])/2+c
    d = np.sqrt(np.maximum(qx, 0)**2+np.maximum(qy, 0)**2)+np.minimum(np.maximum(qx, qy), 0)-c
    d = np.where(abs(w.t) > 1.2, 400, d).astype(f32)
    img = glass(img, d, 28, 44, 1.08, (CX, CY-(LENS[0]+LENS[1])/2), a=.05, sat=1.12, shadow=.75, drop=22, shc="#01061A", contact=.5, inside=rows, sheen=.12, edge=.38, deep="#07184A", body=.30, glow="#BFD6FF", caustic=.35)
    # the Sun
    ang = np.arctan2(Y-sy, X-sx)
    up = np.clip((sy+7-Y)/14, 0, 1)*.80+.20
    star = np.exp(-ds/52)*(.55+.45*np.cos(ang*8)**8)
    img = mix(img, "#FF8A14", np.clip(np.exp(-ds/95)*.80*up, 0, .9))
    img = mix(img, "#FFC860", np.clip(np.exp(-ds/44)*1.05*up, 0, 1))
    img = mix(img, "#FFF3D0", np.clip((star*.9+np.exp(-((ds-0)/19)**2)*1.5)*up, 0, 1))
    img = mix(img, "#FFE2A8", np.clip(np.exp(-abs(Y-sy)/2.1)*np.exp(-abs(X-sx)/150)*.75, 0, 1))
    # the Moon as it looks tonight, above today's place
    q = 104
    disc = moon.disc(q*S, phase()).astype(f32)[..., [2, 1, 0, 3]]
    mx, my = 540, 92
    dm = np.sqrt((X-mx)**2+(Y-my)**2)
    img = mix(img, "#9DBDFF", np.exp(-np.maximum(dm-q/2, 0)/26)*.42)
    y0, x0 = round((my-q/2)*S), round((mx-q/2)*S)
    img[y0:y0+q*S, x0:x0+q*S] = over(img[y0:y0+q*S, x0:x0+q*S], disc)
    # a darker floor for the contact line
    img = shade(img, step(985, 1080, Y)*.62, "#020A26")
    # the word, lit from above by the Sun
    m = word[..., 3]/255
    img = shade(img, np.clip(blur(m, 16)*.75, 0, .8), "#020A26")
    img = enamel(img, m, [(0, "#FFFFFF"), (.45, "#F1F5FF"), (1, "#AFC6F8")], 852, 984, "#FFFFFF", "#23479F", "#000617", lift=8)
    return done(grain(over(img, ui), 1.2))
