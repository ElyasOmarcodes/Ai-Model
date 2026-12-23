"""2  Night: the real Moon as it stands this evening, inside a ring of all the month's phases."""
import datetime as dt

import moon
import texture as tx
from kit import *

CX, CY, R, RING = 322, 512, 214, 283
DARK = dict(ramp=((9, 28, 74), (34, 70, 150)), light=(120, 170, 255), deep=(.22, .30, .55), shadow=.55, shc=(.05, .08, .20), caustic=.18, sheen=.12)
STYLES = {"chip": dict(bezel=26, bend=70, blur=9, drop=16, **DARK), "foot": dict(bezel=20, bend=50, blur=9, drop=12, **DARK)}


def sky():
    f = CACHE/"night.jpg"
    n = W*S
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)/n
    img = tx.ramp(np.clip(y*.75+x*.25, 0, 1), [(0, "#020B22"), (.45, "#03163A"), (1, "#06245C")])
    cloud = tx.fbm(n, n, 3, 7, 11)*np.clip(1.25-abs(y-x*.55-.30)*2.1, 0, 1)
    img += (tx.rgb("#3F78E8")-img)*(np.clip(cloud-.42, 0, 1)**1.25*.78)[..., None]
    img = tx.glow(img, CX*S, CY*S, 640*S, "#4F86F0", .34)
    img = tx.glow(img, 900*S, 930*S, 420*S, "#2B62D8", .42)
    img = tx.glow(img, 120*S, 1000*S, 420*S, "#2B62D8", .30)
    keep = np.clip(np.hypot((x*W-CX), (y*W-CY))/RING*1.1-1.05, 0, 1)
    for a, b, c, d in ((650, 1040, 225, 800), (230, 850, 1000, 1060), (40, 350, 70, 120), (720, 1035, 40, 150)):       # no stars behind words
        keep *= 1-((x*W > a) & (x*W < b) & (y*W > c) & (y*W < d))
    img = tx.stars(img, 1500, 5, cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 12))
    tx.write(f, tx.grain(img, 1.6))
    return uri(f)


def ring(e0):
    """30 evenings of the lunar month; today is ringed in orange"""
    from math import cos, pi, sin
    d0, (y, m, d) = TODAY["lunar"][0], TODAY["greg"][::-1]
    out = ""
    for k in range(30):
        a = 2*pi*k/30
        x, yy = CX+RING*sin(a), CY-RING*cos(a)
        when = moon.evening((y, m, d))+dt.timedelta(days=k+1-d0)
        now = k+1 == d0
        r = 21 if now else 13
        if now:
            out += f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="31" fill="{OR1}" opacity=".22"/><circle cx="{x:.1f}" cy="{yy:.1f}" r="28" fill="#061c4a" stroke="url(#ringo)" stroke-width="4"/>'
        out += moon.glyph(round(x, 1), round(yy, 1), r, moon.elongation(when), "#FFF4DF" if k+1 <= d0 else "#C9D8F8", "#ffffff24", f'opacity="{1 if k+1 <= d0 else .55}"')
    _, h = grad([(0, OR2), (1, OR1)])
    h = h.replace(h.split('"')[1], "ringo")
    return f'<svg class="a" width="{W}" height="{W}" viewBox="0 0 {W} {W}" style="left:0;top:0"><defs>{h}</defs><circle cx="{CX}" cy="{CY}" r="{RING}" fill="none" stroke="#ffffff1f" stroke-width="1.5"/>{out}</svg>'


def chip(lang, kind, x, w):
    i = info(lang, kind)
    bg = ("#FFC24A", "#FF8A00") if kind == "solar" else ("#6FA0FF", "#2B53AB")
    return f"""<div class="a" {g("chip")} style="left:{x}px;top:838px;width:{w}px;height:128px;border-radius:44px;display:flex;align-items:center;gap:20px;padding:0 28px;color:#fff;white-space:nowrap">
  {tile(kind, 68, bg)}<div style="flex:1"><div style="font:400 24px/1.3 Modam;color:#BFD2FA">{i["label"]}</div><div style="font:900 {33 if lang != "en" else 29}px/1.35 Modam">{i["month"]} <span style="direction:ltr;unicode-bidi:isolate">{i["year"]}</span></div></div>
  <div style="font:900 76px/1 Modam;direction:ltr;padding-bottom:4px">{i["day"]}</div></div>"""


def page(lang):
    t, l = T[lang], info(lang, "lunar")
    e = moon.elongation(moon.evening(TODAY["greg"][::-1]))
    rtl = t["dir"] == "rtl"
    D = 2*R
    amber = "background:linear-gradient(180deg,#FFDC7A 15%,#FFA414 85%);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 10px 26px #ff8a0055)"
    bg = f"""<img class="a" src="{sky()}" style="inset:0;width:100%;height:100%">
<div class="a" style="left:{CX-R-120}px;top:{CY-R-120}px;width:{D+240}px;height:{D+240}px;border-radius:50%;background:radial-gradient(closest-side,#dfe9ff66 58%,#7fa8ff33 72%,transparent 100%)"></div>
<img class="a" src="{moon.picture(D*S, e)}" style="left:{CX-R}px;top:{CY-R}px;width:{D}px">{ring(e)}"""
    x0, w0 = 640, W-640-52
    fg = f"""<div class="a" style="inset-inline-start:52px;top:46px">{logo(300)}</div>
<div class="a" style="inset-inline-end:52px;top:78px;font:400 {27 if rtl else 21}px/1.3 Modam;color:#DCE7FF;white-space:nowrap">{t["org"]}</div>
<div class="a" style="left:{x0}px;width:{w0}px;top:226px;text-align:center;color:#fff">
  <div style="font:900 {68 if rtl else 51}px/1.25 Modam;letter-spacing:{0 if rtl else 1}px;white-space:nowrap">{t["week"][TODAY["week"]]}</div>
  <div style="width:112px;height:7px;border-radius:4px;margin:12px auto 0;background:linear-gradient(90deg,{OR1},{OR2})"></div>
  <div style="font:900 306px/1.17 Modam;direction:ltr;margin-top:6px"><span style="{amber};display:inline-block">{l["day"]}</span></div>
  <div style="font:900 {47 if rtl else 52}px/1.3 Modam;white-space:nowrap;margin-top:-22px">{l["month"]}</div>
  <div style="font:400 36px/1.45 Modam;color:#BFD2FA"><span style="direction:ltr;unicode-bidi:isolate">{l["year"]}</span> · {l["label"]}</div></div>
{chip(lang, "solar", 548, 480)}{chip(lang, "greg", 52, 480)}
<div class="a" style="left:0;right:0;bottom:34px;display:flex;justify-content:center">{contacts(lang, "#E6EEFF", 25, 20, "#ffffff40")}</div>"""
    return html(lang, bg, fg, ink="#fff")
