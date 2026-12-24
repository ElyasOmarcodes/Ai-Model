"""A blue dial: the calendar discs run below a brushed plate and show through long arched slots with polished edges;
a thick glass sits on today's place of every slot."""
from common import *
from engine import *

CX, CY = 540, 2290
#             y of the upper edge at the middle, height, half width of the glass, corner of the glass
SLOT = {"week": (170, 174, 304, 62), "lunar": (390, 186, 304, 62), "solar": (622, 150, 256, 54), "greg": (818, 150, 256, 54)}
NAVY2 = "#0B2459"


def ring(kind):
    y, h = SLOT[kind][:2]
    return CY-y, CY-y-h


def strips(lang):
    """straight strips of type, one above the other; each is bent around its ring later"""
    rtl = kit.T[lang]["dir"] == "rtl"
    pages, box = [""], {}
    y = 0

    def put(key, w, h, inner):
        nonlocal y
        if y+h > W:
            pages.append("")
            y = 0
        pages[-1] += f'<div class="a" style="left:0;top:{y}px;width:{w}px;height:{h}px;display:flex;align-items:center;justify-content:center;white-space:nowrap">{inner}</div>'
        box[key] = (len(pages)-1, (0, y, w, h))
        y += h
    put(("week", 0), 760, 176, f'<span style="font:900 {132 if rtl else 89}px/1.2 Modam;color:#fff">{weekday(lang)}</span>')
    for kind in ("lunar", "solar", "greg"):
        i = kit.info(lang, kind)
        a, b, c = {"lunar": (172, 66, 36), "solar": (136, 56, 31), "greg": (128, 56, 31)}[kind]
        if not rtl:
            b, c = b*.88, c*.9
        hot = {"lunar": "#F57A00", "solar": "#1E49B0", "greg": "#1E49B0"}[kind]
        room, big = {"lunar": (296, 190), "solar": (256, 152), "greg": (256, 152)}[kind]
        put((kind, 0), 760, SLOT[kind][1], f'<div style="display:flex;align-items:center;gap:{a*.15:.0f}px"><span style="font:900 {a}px/1.1 Modam;direction:ltr;color:{hot}">{kit.fit(big, i["day"])}</span>'
            f'<div><div style="font:900 {b:.0f}px/1.16 Modam;color:{NAVY2}">{kit.fit(room, i["month"])}</div>'
            f'<div style="display:flex;align-items:center;gap:{c*.3:.0f}px;font:700 {c:.0f}px/1.3 Modam;color:#4E689C">{kit.icon(kit.ICONS[kind], round(c*1.05), "#F57A00")}{i["label"]}<span style="direction:ltr">{i["year"]}</span></div></div></div>')
    for kind in SLOT:
        for k in (-1, 1):
            if kind == "week":
                s, px = weekday(lang, k), 52 if rtl else 32
            else:
                n = near(kind, k)
                if n is None:
                    continue
                s, px = kit.digits(n, lang, kind), {"lunar": 104, "solar": 88, "greg": 84}[kind]
            put((kind, k), 420, 130, f'<span style="font:900 {px}px/1.2 Modam;color:#fff;{"direction:ltr" if kind != "week" else ""}">{s}</span>')
    return [page(lang, p) for p in pages], box


def make(lang):
    t = kit.T[lang]
    rtl = t["dir"] == "rtl"
    way = -1 if rtl else 1
    pages, box = strips(lang)
    end, start = ("left", "right") if rtl else ("right", "left")
    ui = page(lang, f'''<div class="a" style="{start}:46px;top:34px">{kit.logo(262)}</div>
<div class="a" style="{end}:48px;top:56px;font:400 {29 if rtl else 21}px/1.4 Modam;color:#DCE7FF;white-space:nowrap">{t["org"]}</div>
<div class="a" style="left:0;right:0;bottom:27px;display:flex;justify-content:center">{kit.contacts(lang, "#fff", 25, 20, "#ffffff55")}</div>''')
    got = layers(pages+[ui])
    ui = got.pop()
    w = Wheel(CX, CY)

    def strip(key, deg, out=None):
        p, b = box[key]
        ro, ri = ring(key[0])
        return bend(got[p], b, w, (ro+ri)/2, deg, out)
    # brushed plate: fine scratches along the arc, broad light across it
    x = X/W
    light = .62*np.exp(-((x-.20-.05*Y/W)/.11)**2)+.42*np.exp(-((x-.79+.04*Y/W)/.075)**2)+.22*np.exp(-((x-.50)/.05)**2)+.18*np.exp(-((x-.97)/.06)**2)
    g = np.random.default_rng(5)
    v = np.convolve(g.normal(0, 1, 9000), np.hanning(5)/np.hanning(5).sum(), "same").astype(f32)
    line = v[np.clip(w.r*3, 0, 8999).astype(np.int32) % 9000]
    img = ramp(np.clip(Y/W, 0, 1), [(0, "#0C2B70"), (.55, "#082058"), (1, "#04133A")])
    img = mix(img, "#4F86FA", np.clip(light*(.62+.05*line), 0, .9))
    img = mix(img, "#C9DBFF", np.clip(light-.42, 0, 1)*.6)
    img += (line*2.2)[..., None]
    fw = 8.
    for kind in SLOT:
        ro, ri = ring(kind)
        rm, rh = (ro+ri)/2, (ro-ri)/2
        d = abs(w.r-rm)-rh
        hole = np.clip(.5-d*S, 0, 1)
        warm = kind == "week"
        q = np.clip((w.r-ri)/(ro-ri), 0, 1)
        disc = ramp(q, [(0, "#FB6A00"), (.5, "#FF8606"), (1, "#FFA71E")] if warm else [(0, "#DFE8FA"), (.5, "#F2F6FE"), (1, "#FFFFFF")])
        # hour marks along the upper edge
        q_ = (ro-10-w.r)
        step_ = np.degrees((412 if not warm else 424)/rm)/24
        j = w.t/radians(step_)
        near_ = np.round(j)
        big = np.where(near_ % 24 == 12, 2, np.where(near_ % 6 == 0, 1, 0))
        ln, wd = np.choose(big, (8, 14, 22)).astype(f32), np.choose(big, (2., 2.8, 4.)).astype(f32)
        tick = np.clip((wd/2-abs(j-near_)*radians(step_)*w.r)*S+.5, 0, 1)*np.clip(q_*S+.5, 0, 1)*np.clip((ln-q_)*S+.5, 0, 1)
        tick = tick*(abs(w.t)*w.r > SLOT[kind][2]+4)                     # none under today's glass
        disc = mix(disc, "#FFF1DA" if warm else "#4F6FB4", tick*(.75 if warm else .62))
        side = smooth((abs(X-540)-300)/330)
        disc = shade(disc, side*(.42 if warm else .34), "#8E2F00" if warm else "#17357E")
        for k in (-1, 1):
            if (kind, k) in box:
                at_ = 412 if kind != "week" else 424
                n = strip((kind, k), way*k*np.degrees(at_/rm))[..., 3]/255
                disc = engrave(disc, n, "#FFF1DA" if warm else "#27488F", .86 if warm else .72, .45, 1.)
        sh = blur(shift(1-hole, 2, 12), 8)*.55+blur(shift(1-hole, .5, 4), 2.5)*.42
        disc = shade(disc, np.clip(sh, 0, .9)*hole, "#5A1E00" if warm else "#0A1C4C")
        img = img*(1-hole[..., None])+disc*hole[..., None]
        s = np.sign(w.r-rm)
        img = shade(img, np.clip((d-fw+1)*2, 0, 1)*(np.exp(-np.maximum(d-fw, 0)/5)*.5+np.exp(-np.maximum(d-fw, 0)/16)*.28), "#010820")
        u = np.clip((d+1)/(fw+1), 0, 1)
        k = np.clip((d+1)*S+.5, 0, 1)*np.clip((fw-d)*S+.5, 0, 1)
        a = np.sin(radians(64)*(2*u-1))*s
        metal = gloss(w.ux*a, w.uy*a, .02)*(.72+.55*light)
        img = mix(img, ramp(np.clip(metal, 0, 1), GOLD), k)
    # today's glasses
    for kind, (y, h, half, c) in SLOT.items():
        rm, rh = CY-y-h/2, h/2+17
        qx, qy = abs(w.t)*w.r-half+c, abs(w.r-rm)-rh+c
        d = np.sqrt(np.maximum(qx, 0)**2+np.maximum(qy, 0)**2)+np.minimum(np.maximum(qx, qy), 0)-c
        warm = kind == "week"
        img = glass(img, d.astype(f32), 30, 30, 1.10, (CX, y+h/2), a=.05 if warm else .10, shadow=.70, drop=17, shc="#5A1E00" if warm else "#0A1E55", contact=.42,
                    inside=strip((kind, 0), 0), sheen=.13, edge=.34 if not warm else .5, deep="#2C56BE" if not warm else "#B03C00", glow="#ffffff" if not warm else "#FFE3A6", caustic=.7, body=.26)
    # the weekday stands out of its glass
    m = strip(("week", 0), 0)[..., 3]/255
    img = enamel(img, m, [(0, "#FFFFFF"), (.55, "#FFFDF8"), (1, "#FFE9C9")], 205, 345, "#FFFFFF", "#C86400", "#7E2C00", lift=8)
    return done(grain(over(img, ui), 1.))
