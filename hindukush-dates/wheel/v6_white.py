"""White porcelain hanging from above: only today's glass has colour; the weekday ring turns around the logo."""
from common import *
from engine import *

CX, CY = 540, -100
R = {"lunar": (1016, 832), "solar": (832, 680), "greg": (680, 534), "week": (534, 366)}
STEP = {"lunar": 25, "solar": 27, "greg": 31.5}
A = radians(17)
LENS = (1042, 530)
AXIS = 13


def content(lang):
    t = kit.T[lang]
    rtl = t["dir"] == "rtl"
    way = -1 if rtl else 1
    digits, ticks = "", ""
    for kind in ("lunar", "solar", "greg"):
        ro, ri = R[kind]
        for k in (-1, 1):
            n = near(kind, k)
            if n is None:
                continue
            px = {"lunar": 100, "solar": 88, "greg": 80}[kind]
            digits += on_ring(CX, CY, (ro+ri)/2-8, way*k*STEP[kind], 240, 160, kit.ink(kit.digits(n, lang, kind), f"font:900 {px}px/1 Modam;color:#fff;direction:ltr"), down=True)
        for j in range(-70, 71):
            a = radians(j*STEP[kind]/24)
            h = j % 24
            ln, wd = (22, 4) if h == 12 else (14, 2.8) if h % 6 == 0 else (8, 2)
            r1, r2 = ro-12, ro-12-ln
            ticks += f'<line x1="{CX+r1*sin(a):.2f}" y1="{CY+r1*cos(a):.2f}" x2="{CX+r2*sin(a):.2f}" y2="{CY+r2*cos(a):.2f}" stroke="#fff" stroke-width="{wd}" stroke-linecap="round"/>'
    p1 = page(lang, digits)
    p2 = page(lang, f'<svg class="a" width="{W}" height="{W}" style="left:0;top:0">{ticks}</svg>')
    rows = ""
    for kind, rm in (("lunar", 918), ("solar", 752), ("greg", 603)):
        i = kit.info(lang, kind)
        px = {"lunar": 184, "solar": 150, "greg": 118}[kind]
        mpx = {"lunar": 54, "solar": 49, "greg": 43}[kind]*(1 if rtl else .84)
        room = (rm-20)*tan(A)-34
        big = (rm-px*.36)*tan(A)-46
        x = CX+(AXIS if rtl else -AXIS)
        num = f'<div style="position:absolute;top:0;height:220px;display:flex;align-items:center;{"left" if rtl else "right"}:{x+10 if rtl else W-x+10}px;font:900 {px}px/1.1 Modam;direction:ltr;color:#fff">{kit.fit(f"{big:.0f}", i["day"])}</div>'
        ip = mpx*.60
        txt = f'''<div style="position:absolute;top:0;height:220px;display:flex;flex-direction:column;justify-content:center;{"right" if rtl else "left"}:{W-x+12 if rtl else x+12}px;white-space:nowrap">
<div style="display:flex;align-items:center;gap:{ip*.32:.0f}px;font:700 {mpx*.54:.0f}px/1.25 Modam;color:#FFF1D8">{kit.icon(kit.ICONS[kind], round(ip), "#fff")}{i["label"]}</div>
<div style="font:900 {mpx:.0f}px/1.16 Modam;color:#fff">{kit.fit(room, i["month"])}</div>
<div style="font:700 {mpx*.62:.0f}px/1.25 Modam;color:#FFF1D8;direction:ltr;text-align:{"right" if rtl else "left"}">{i["year"]}</div></div>'''
        rows += f'<div class="a" style="left:0;width:{W}px;top:{CY+rm-110:.1f}px;height:220px">{num}{txt}</div>'
    p3 = page(lang, rows)
    names = "".join(f'<div class="a c" style="left:0;top:{n*150}px;width:640px;height:150px;font:900 {(114 if k == 0 else 52) if rtl else (76 if k == 0 else 34)}px/1.2 Modam;color:#fff"><span>{weekday(lang, k)}</span></div>' for n, k in enumerate(range(-2, 3)))
    p4 = page(lang, names)
    ui = f'''<div class="a" style="left:0;right:0;top:34px;display:grid;place-items:center">{kit.logo(330, kit.NAVY)}<div style="font:400 {29 if rtl else 21}px/1.5 Modam;color:{kit.NAVY};margin-top:4px;white-space:nowrap">{t["org"]}</div></div>
<div class="a" style="left:0;right:0;bottom:34px;display:flex;justify-content:center">{kit.contacts(lang, kit.NAVY, 26, 21, "#021E4530")}</div>'''
    return way, layers([p1, p2, p3, p4, page(lang, ui)])


def make(lang):
    way, (dig, tick, rows, names, ui) = content(lang)
    w = Wheel(CX, CY, down=True)
    img = ramp(np.clip(Y/W, 0, 1), [(0, "#E9EFFB"), (1, "#F9FBFF")])
    ray = w.rays([(-34, .6, 13), (30, .45, 11), (-66, .4, 14), (62, .4, 14)], .05, 3)
    for kind, (ro, ri) in R.items():
        # light falls from above: every step throws a long soft shade downwards
        d = np.maximum(w.r-ro, 0)
        img = shade(img, np.clip(.30*np.exp(-d/4)+.24*np.exp(-d/22)+.12*np.exp(-d/70), 0, 1), "#1F3F8E")
        k = w.cover(ro)[..., None]
        face = ramp(np.clip((w.r-ri)/(ro-ri), 0, 1), [(0, "#FFFFFF"), (.6, "#F6F9FF"), (1, "#E8EEFB")])
        face = mix(face, "#ffffff", np.clip(ray, 0, .8))
        img = img*(1-k)+face*k
        img = w.lip(img, ro, 6, .9, .25)
        zone = w.cover(ro, ri)
        if kind != "week":
            fade = np.interp(abs(np.degrees(w.t)), [0, 28, 36, 60, 75], [.86, .86, .8, .5, .35]).astype(f32)
            img = engrave(img, tick[..., 3]/255*zone*(abs(w.t) > A), "#8AA3D8", .8, .35, .7)
            img = engrave(img, dig[..., 3]/255*zone, "#1D3E86", fade, .5, 1.3)
    ro, ri = R["week"]
    rc = (ro+ri)/2-4
    side = np.zeros((N, N), f32)
    off = 47 if lang != "en" else 44
    for n, q in enumerate(range(-2, 3)):
        if abs(q) == 1:
            side = bend(names[..., 3], (0, n*150, 640, 150), w, rc, way*off*q, side)
    img = engrave(img, side/255, "#6E8AC6", .85, .4, 1.)
    hub = R["week"][1]
    d = np.maximum(w.r-hub, 0)
    img = shade(img, np.clip(.30*np.exp(-d/4)+.24*np.exp(-d/22)+.10*np.exp(-d/60), 0, 1), "#1F3F8E")
    k = w.cover(hub)[..., None]
    img = img*(1-k)+ramp(np.clip(Y/290, 0, 1), [(0, "#FFFFFF"), (1, "#EDF2FD")])*k
    img = w.lip(img, hub, 6, .9, .25)
    c = 48
    qx, qy = (abs(w.t)-A)*w.r+c, abs(w.r-(LENS[0]+LENS[1])/2)-(LENS[0]-LENS[1])/2+c
    d = np.sqrt(np.maximum(qx, 0)**2+np.maximum(qy, 0)**2)+np.minimum(np.maximum(qx, qy), 0)-c
    d = np.where(abs(w.t) > 1.2, 400, d).astype(f32)
    img = glass(img, d, 34, 50, 1.10, (CX, CY+(LENS[0]+LENS[1])/2), a=0, stain=("#E85400", "#FF9A14"), shadow=.55, drop=28, shc="#8A3A00", contact=.30, inside=rows, sheen=.12, edge=.45, deep="#A83A00", body=.55, glow="#FFE2A0", caustic=.9)
    m = bend(names[..., 3], (0, 2*150, 640, 150), w, rc, 0)/255
    img = enamel(img, m, [(0, "#3F78F5"), (.5, "#1F50CC"), (1, "#0E2F92")], 300, 420, "#BFD6FF", "#071D6B", "#0B2A78", lift=8, soft=1.5)
    return done(grain(over(img, ui), 1.))
