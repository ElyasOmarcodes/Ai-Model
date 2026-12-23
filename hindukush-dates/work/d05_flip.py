"""5  The desk classic: a glossy flip calendar in the brand's orange, every date on real flaps."""
from kit import *

X, Y, BW, BH = 48, 186, 984, 736                                  # body
PAD, IN = 34, 24


def card(w, h, text, px, color="#fff", r=15, ls=0, fitw=None, dy=0):
    """one split flap: two halves, a hinge with its pins, light from above"""
    body = fit(fitw, text) if fitw else ink(text)
    half = f"font:900 {px}px/{h}px Modam;letter-spacing:{ls}px;color:{color};direction:inherit;text-align:center;height:{h}px;position:absolute;left:0;right:0;white-space:nowrap"
    pin = f"position:absolute;top:{h/2-h*.08:.1f}px;width:{max(5, min(11, w*.03)):.1f}px;height:{h*.16:.1f}px;background:linear-gradient(90deg,#02081a,#4A63A8 45%,#0a1838);box-shadow:0 0 0 1px #01061488"
    return f"""<div style="position:relative;flex:none;width:{w}px;height:{h}px;border-radius:{r}px;box-shadow:0 9px 16px #0008,0 2px 3px #000a">
  <div style="position:absolute;left:0;right:0;top:0;height:{h/2}px;overflow:hidden;border-radius:{r}px {r}px 4px 4px;background:linear-gradient(180deg,#2F4C95 0,#203875 38%,#172A5C 100%);box-shadow:inset 0 1.5px 0 #ffffff55"><div style="{half};top:{dy}px">{body}</div>
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,#ffffff0d,#00000000 45%,#0000002b 100%)"></div></div>
  <div style="position:absolute;left:0;right:0;bottom:0;height:{h/2}px;overflow:hidden;border-radius:4px 4px {r}px {r}px;background:linear-gradient(180deg,#152654 0,#1B3069 30%,#16295A 100%);box-shadow:inset 0 -1.5px 0 #ffffff22"><div style="{half};top:{-h/2+dy}px">{body}</div>
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,#00000052,#00000000 16%)"></div></div>
  <div style="position:absolute;left:0;right:0;top:{h/2-1.25}px;height:2.500px;background:#030917"></div><div style="position:absolute;left:0;right:0;top:{h/2+1.25}px;height:1px;background:#ffffff26"></div>
  <i style="{pin};left:0;border-radius:0 3px 3px 0"></i><i style="{pin};right:0;border-radius:3px 0 0 3px"></i></div>"""


def plate(w, h, text, px, color="#fff", r=14, fitw=None):
    """month and year: one piece, so no hinge runs through small letters"""
    return (f'<div style="width:{w}px;height:{h}px;border-radius:{r}px;display:grid;place-items:center;font:900 {px}px/1 Modam;color:{color};padding-bottom:5px;white-space:nowrap;'
            f'background:linear-gradient(180deg,#29448A,#1A2F68 55%,#16295A);box-shadow:0 7px 13px #0008,inset 0 1.5px 0 #ffffff4d,inset 0 -1.5px 0 #ffffff1c">{fit(fitw or w-30, text)}</div>')


def group(lang, kind, w, dh, px):
    i = info(lang, kind)
    d = i["day"].rjust(2)
    hot = "#FFB92E" if kind == "lunar" else "#fff"
    cw = (w-10)/2
    days = "".join(card(cw, dh, c.strip() or "&nbsp;", px, hot, 18, dy=0) for c in d)
    mh, yh = 86, 70
    return f"""<div style="width:{w}px"><div style="height:46px;display:flex;align-items:center;justify-content:center;gap:10px;font:700 {25 if lang != "en" else 22}px/1 Modam;color:{'#FFC95C' if kind == 'lunar' else '#C9D7F5'};padding-bottom:8px;white-space:nowrap">{icon(ICONS[kind], 28, OR2 if kind == "lunar" else "#8FAEEE")}{i["label"]}</div>
  <div style="display:flex;gap:10px;direction:ltr">{days}</div><div style="height:12px"></div>{plate(w, mh, i["month"], 44 if kind == "lunar" else 42, hot)}
  <div style="height:10px"></div>{plate(w, yh, i["year"], 41 if kind == "lunar" else 38)}</div>"""


def page(lang):
    t = T[lang]
    rtl = t["dir"] == "rtl"
    inner = BW-2*PAD-2*IN
    mid, side, gap = 334, (inner-334-2*22)/2, 22
    p1, d1 = grad([(0, "#FFFFFF"), (1, "#C6D7F8")])
    p2, d2 = grad([(0, "#BCD0F8"), (1, "#8FB0F2")])
    shapes = flap(900, p1, "left:470px;top:-380px;filter:drop-shadow(0 26px 50px #1b3f8a2e)", d1) + flap(640, p2, "left:-250px;top:420px;opacity:.6;filter:drop-shadow(0 26px 50px #1b3f8a22)", d2)
    week = f'<div style="display:grid;place-items:center">{card(inner, 178, t["week"][TODAY["week"]], 122 if rtl else 96, "#fff", 22, 0 if rtl else 9, inner-90, -3)}</div>'
    bg = f"""<div class="a" style="inset:0;background:radial-gradient(900px 700px at 50% 38%,#FFFFFF 0,#E6EEFD 55%,#BFD1F5 100%)"></div>
<div class="a" style="inset:0;{'' if rtl else 'transform:scaleX(-1)'}">{shapes}</div>
<div class="a" style="left:{X+50}px;top:{Y+BH-46}px;width:{BW-100}px;height:78px;border-radius:50%;background:#0a1c4a;filter:blur(30px);opacity:.62"></div>
<div class="a" style="left:{X+110}px;top:{Y+BH-4}px;width:{BW-220}px;height:26px;border-radius:50%;background:#07143a;filter:blur(11px);opacity:.55"></div>"""
    body = f"""<div class="a" style="left:{X+3}px;top:{Y+20}px;width:{BW-6}px;height:{BH}px;border-radius:104px;background:linear-gradient(180deg,#C65A00,#A84300 70%,#8E3500)"></div>
<div class="a" style="left:{X}px;top:{Y}px;width:{BW}px;height:{BH}px;border-radius:104px;background:linear-gradient(180deg,#FFB23A 0,#FF8E10 22%,#F87B00 62%,#DD5F00 100%);
  box-shadow:inset 0 5px 5px #ffffffb0,inset 0 22px 34px #ffd58a99,inset 0 -8px 10px #a33f00aa,inset 0 -34px 50px #c14f0088,inset 12px 0 26px #ffc56a77,inset -12px 0 26px #b9480077"></div>
<div class="a" style="left:{X+70}px;top:{Y+9}px;width:{BW-140}px;height:15px;border-radius:9px;background:linear-gradient(90deg,#fff0,#fffc 18%,#fffc 62%,#fff0);filter:blur(2px)"></div>
<div class="a" style="left:{X+PAD}px;top:{Y+PAD}px;width:{BW-2*PAD}px;height:{BH-2*PAD}px;border-radius:72px;background:linear-gradient(180deg,#030A20,#0A1A48);box-shadow:0 2px 1px #ffd08aaa,0 -2px 3px #8a340088,inset 0 16px 30px #000c,inset 0 -6px 16px #000a"></div>
<div class="a" style="left:{X+PAD+IN}px;top:{Y+PAD+IN+2}px;width:{inner}px">{week}<div style="height:14px"></div>
  <div style="display:flex;justify-content:space-between;align-items:flex-start;direction:rtl">
    <div style="direction:{t['dir']}">{group(lang, "solar", side, 216, 184)}</div><div style="direction:{t['dir']}">{group(lang, "lunar", mid, 216, 208)}</div><div style="direction:{t['dir']}">{group(lang, "greg", side, 216, 176)}</div></div></div>
<div class="a" style="left:{X+PAD}px;top:{Y+PAD}px;width:{BW-2*PAD}px;height:{BH-2*PAD}px;border-radius:72px;overflow:hidden"><div class="a" style="left:-120px;top:-260px;width:640px;height:1200px;transform:rotate(34deg);background:linear-gradient(90deg,#ffffff00,#ffffff0e 30%,#ffffff0e 62%,#ffffff00)"></div></div>"""
    fg = f"""<div class="a" style="inset-inline-start:58px;top:40px">{logo(318, NAVY)}</div>
<div class="a" style="inset-inline-end:60px;top:86px;font:400 {29 if rtl else 21.5}px/1.3 Modam;color:{NAVY};white-space:nowrap">{t["org"]}</div>
<div class="a" style="left:0;right:0;bottom:36px;display:flex;justify-content:center">{contacts(lang, NAVY, 27, 22, "#021E4533")}</div>"""
    return html(lang, bg, body+fg)
