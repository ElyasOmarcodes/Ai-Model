"""7  A wall of glazed tile as in the great mosques of Herat and Mazar; the three dates stand in lit pointed niches."""
import mosaic
import texture as tx
from kit import *


def wall():
    f = CACHE/"tiles.jpg"
    if not f.exists():
        big = mosaic.wall(4320, 150, grout="#E9A23C", star="#1746A8", ground="#0A2560", quad="#2A66DA", gap=6, shift=(0, 0))
        img = cv2.resize(big, (2160, 2160), interpolation=cv2.INTER_AREA)
        tx.write(f, img)
    return uri(f)


def arch(x, y, w, h, s):
    """pointed arch: x centre, y apex, w width, h height in all, s height of the curved part"""
    a, b = x-w/2, x+w/2
    return (f"M{a:.1f},{y+h:.1f}V{y+s:.1f}C{a:.1f},{y+s*.52:.1f} {x-w*.33:.1f},{y+s*.27:.1f} {x},{y}"
            f"C{x+w*.33:.1f},{y+s*.27:.1f} {b:.1f},{y+s*.52:.1f} {b:.1f},{y+s:.1f}V{y+h:.1f}Z")


def cartouche(x, y, w, h):
    """long Timurid panel with a small point at both ends"""
    a, b, m, k = x-w/2, x+w/2, y+h/2, h*.5
    return (f"M{a+k*1.5:.1f},{y}H{b-k*1.5:.1f}C{b-k*.95:.1f},{y} {b-k*1.0:.1f},{y+h*.2:.1f} {b-k*.62:.1f},{y+h*.24:.1f}C{b-k*.25:.1f},{y+h*.28:.1f} {b-k*.2:.1f},{m-h*.08:.1f} {b:.1f},{m}"
            f"C{b-k*.2:.1f},{m+h*.08:.1f} {b-k*.25:.1f},{y+h*.72:.1f} {b-k*.62:.1f},{y+h*.76:.1f}C{b-k*1.0:.1f},{y+h*.8:.1f} {b-k*.95:.1f},{y+h} {b-k*1.5:.1f},{y+h}H{a+k*1.5:.1f}"
            f"C{a+k*.95:.1f},{y+h} {a+k*1.0:.1f},{y+h*.8:.1f} {a+k*.62:.1f},{y+h*.76:.1f}C{a+k*.25:.1f},{y+h*.72:.1f} {a+k*.2:.1f},{m+h*.08:.1f} {a:.1f},{m}"
            f"C{a+k*.2:.1f},{m-h*.08:.1f} {a+k*.25:.1f},{y+h*.28:.1f} {a+k*.62:.1f},{y+h*.24:.1f}C{a+k*1.0:.1f},{y+h*.2:.1f} {a+k*.95:.1f},{y} {a+k*1.5:.1f},{y}Z")


GOLD = [(0, "#FFE3A1"), (.32, "#F2AE3C"), (.55, "#C87A17"), (.78, "#FFD27A"), (1, "#E89B2C")]


def niche(x, y, w, h, s, kind):
    """frame and recess of one arch"""
    gold, d1 = grad(GOLD, 0, 0, 1, 1)
    light = kind != "lunar"
    fill, d2 = grad([(0, "#FFFFFF"), (.5, "#EFF4FF"), (1, "#C9D9FA")] if light else [(0, "#FFAE1C"), (.45, "#FB8A08"), (1, "#E55A00")])
    i = f"n{kind}"
    dark = "#1B3F92" if light else "#8E3500"
    return f"""<defs>{d1}{d2}
<radialGradient id="{i}g" cx=".5" cy=".42" r=".62"><stop offset="0" stop-color="{'#fff' if light else '#FFC95A'}" stop-opacity="{.95 if light else .55}"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<clipPath id="{i}c"><path d="{arch(x, y, w, h, s)}"/></clipPath>
<filter id="{i}s" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="16"/></filter></defs>
<path d="{arch(x, y-34, w+52, h+34, s+22)}" fill="#00102E" opacity=".55" filter="url(#{i}s)" transform="translate(0 10)"/>
<path d="{arch(x, y-30, w+46, h+30, s+20)}" fill="{gold}"/>
<path d="{arch(x, y-25.5, w+39, h+30, s+17)}" fill="#0A2766"/>
<path d="{arch(x, y-12, w+19, h+30, s+8)}" fill="none" stroke="{gold}" stroke-width="1.6"/>
<path d="{arch(x, y-6, w+9, h+30, s+4)}" fill="{gold}"/>
<g clip-path="url(#{i}c)"><path d="{arch(x, y, w, h, s)}" fill="{fill}"/><path d="{arch(x, y, w, h, s)}" fill="url(#{i}g)"/>
<path d="M{x-w},{y-60}H{x+w}V{y+h+60}H{x-w}Z{arch(x+7, y+13, w-10, h+80, s)}" fill="{dark}" fill-rule="evenodd" opacity=".62" filter="url(#{i}s)"/></g>"""


def words(lang, kind, x, y, w, big):
    i = info(lang, kind)
    rtl = lang != "en"
    mid = kind == "lunar"
    ink1, ink2 = ("#fff", "#fff") if mid else (NAVY, "#1B4CB0")
    sh = "text-shadow:0 5px 16px #9a3a0066" if mid else ""
    px = big
    return f"""<div class="a" style="left:{x-w/2}px;width:{w}px;top:{y}px;text-align:center;color:{ink1};{sh}">
  <div style="display:grid;justify-items:center;gap:{8 if mid else 6}px;font:700 {(30 if mid else 25) if rtl else (25 if mid else 21)}px/1.1 Modam;color:{ink2};white-space:nowrap">{icon(ICONS[kind], 46 if mid else 36, "#fff" if mid else "#F47A00")}{i["label"]}</div>
  <div class="c" style="height:{px*.86:.0f}px;font:900 {px}px/{px*.86:.0f}px Modam;direction:ltr;margin-top:{16 if mid else 12}px">{ink(i["day"])}</div>
  <div style="font:900 {47 if mid else 38}px/1.25 Modam;margin-top:{14 if mid else 10}px">{fit(w-(34 if mid else 26), i["month"])}</div>
  <div style="font:700 {38 if mid else 32}px/1.2 Modam;color:{ink2}">{i["year"]}</div></div>"""


def page(lang):
    t = T[lang]
    rtl = t["dir"] == "rtl"
    gold, d0 = grad(GOLD, 0, 0, 1, 0)
    band, d1 = grad([(0, "#0D2E78"), (1, "#061B4A")])
    B = 936                                                 # floor of the niches
    bg = f"""<div class="a" style="inset:0;background:url('{wall()}') 0 0/1080px 1080px"></div>
<div class="a" style="inset:0;background:radial-gradient(75% 70% at 50% 46%,#03143a00 30%,#020d2bcc 100%)"></div>
<svg class="a" width="1080" height="1080" style="left:0;top:0"><defs>{d0}{d1}<filter id="sh" x="-20%" y="-60%" width="140%" height="240%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#000B24" flood-opacity=".7"/></filter></defs>
{niche(886, 440, 252, B-440, 178, "solar")}{niche(194, 440, 252, B-440, 178, "greg")}{niche(540, 366, 336, B-366, 226, "lunar")}
<rect x="0" y="{B-2}" width="1080" height="200" fill="{band}"/><rect x="0" y="{B-2}" width="1080" height="5" fill="{gold}"/><rect x="0" y="{B+9}" width="1080" height="1.6" fill="{gold}"/>
<g filter="url(#sh)"><path d="{cartouche(540, 180, 640, 132)}" fill="{gold}"/><path d="{cartouche(540, 185, 628, 122)}" fill="{band}"/></g><path d="{cartouche(540, 191, 614, 110)}" fill="none" stroke="{gold}" stroke-width="1.6"/>
</svg>
<div class="a" style="left:0;right:0;top:0;height:152px;background:linear-gradient(180deg,#0D2E78,#061B4A)"></div><div class="a" style="left:0;right:0;top:152px;height:5px;background:linear-gradient(90deg,#F2AE3C,#FFE3A1 30%,#C87A17 50%,#FFD27A 70%,#E89B2C)"></div>"""
    fg = f"""<div class="a" style="inset-inline-start:54px;top:26px">{logo(300)}</div>
<div class="a" style="inset-inline-end:56px;top:62px;font:400 {29 if rtl else 21.5}px/1.3 Modam;color:#fff;white-space:nowrap">{t["org"]}</div>
<div class="a c" style="left:240px;width:600px;top:180px;height:132px;font:900 {72 if rtl else 56}px/132px Modam;color:#fff;letter-spacing:{0 if rtl else 4}px">{t["week"][TODAY["week"]]}</div>
{words(lang, "solar", 886, 548, 252, 150)}{words(lang, "greg", 194, 548, 252, 150)}{words(lang, "lunar", 540, 486, 336, 212)}
<div class="a" style="left:0;right:0;bottom:52px;display:flex;justify-content:center">{contacts(lang, "#fff", 28, 24, "#F2AE3C99")}</div>"""
    return html(lang, bg, fg)
