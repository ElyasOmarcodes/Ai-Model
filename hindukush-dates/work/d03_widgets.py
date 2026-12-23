"""3  Phone widgets on a deep blue wallpaper: every calendar is a tile with its own picture."""
import datetime as dt

import moon
from kit import *

M, G = 44, 18
CALM = None
STYLES = {
    "clear": dict(tint=(226, 236, 255), a=.17, blur=15, bezel=30, bend=96, sat=1.35, depth=.24, deep=(.30, .42, .78), shadow=.40, shc=(.06, .12, .32), caustic=.12, sheen=.13),
    "white": dict(tint=(250, 252, 255), a=.90, blur=15, bezel=30, bend=96, sat=1.3, clear=.40, depth=.22, shadow=.42, shc=(.06, .12, .32), caustic=.1),
    "night": dict(ramp=((5, 18, 52), (16, 44, 112)), light=(110, 160, 255), deep=(.25, .33, .58), bezel=34, bend=96, blur=12, shadow=.5, shc=(.05, .09, .26), caustic=.3, sheen=.08),
    "amber": dict(ramp=((246, 116, 0), (255, 158, 30)), light=(255, 214, 110), deep=(.86, .52, .22), bezel=30, bend=90, blur=12, shadow=.45, shc=(.10, .12, .30), caustic=.4),
    "track": None,
    "bead": dict(bezel=20, bend=30, blur=3, drop=8, shadow=.4, caustic=0, ramp=((238, 104, 0), (255, 146, 22)), light=(255, 206, 92), deep=(.84, .50, .22), shc=(.10, .10, .22)),
}


def wallpaper(rtl):
    blue, royal, sky, orange = [(0, "#3F7BF0"), (.6, "#1F4DB8"), (1, "#133585")], [(0, "#2C5FD0"), (1, "#0B2566")], [(0, "#9CC0FF"), (1, "#3E78E6")], [(0, "#FFC53D"), (.5, "#FF9408"), (1, "#F06C00")]
    out = '<div class="a" style="inset:0;background:linear-gradient(155deg,#2E66DC 0,#1B49AE 45%,#0B2A70 100%)"></div>'
    for w, x, y, st in ((980, 330, -420, royal), (760, -300, 150, sky), (900, 420, 250, blue), (560, 560, 640, orange), (820, -260, 560, royal), (420, 250, 380, orange)):
        fill, d = grad(st, *((1, 0, 0, 1) if st is orange else (0, 0, 1, 1)))
        out += flap(w, fill, f"left:{x}px;top:{y}px;filter:drop-shadow(0 30px 50px #04123a88)", d)
    return out if rtl else f'<div class="a" style="inset:0;transform:scaleX(-1)">{out}</div>'


def label(kind, text, color, size=25, bg=("#FFC24A", "#FF8A00"), fg="#fff"):
    return f'<div style="display:flex;align-items:center;gap:11px;font:700 {size}px/1 Modam;color:{color};white-space:nowrap">{tile(kind, 42, bg, fg)}<span>{text}</span></div>'


def week(lang):
    t, rtl = T[lang], T[lang]["dir"] == "rtl"
    out = ""
    for k, d in enumerate(t["week_short"]):
        on = k == TODAY["week"]
        bead = f'<div class="a" {g("bead")} style="inset:-3px;border-radius:50%"></div>' if on else ""
        out += (f'<div style="position:relative;width:58px;height:58px;display:grid;place-items:center;font:{"900" if on else "700"} {28 if rtl else 23}px/1 Modam;color:{"#fff" if on else "#ffffffb0"}">'
                f'{bead}<span style="position:relative;top:-2px">{d}</span></div>')
    return out


def month_grid(lang):
    """the Gregorian month, weeks from Saturday to Friday"""
    d, m, y = TODAY["greg"]
    first = dt.date(y, m, 1)
    lead = (first.weekday()+2) % 7
    days = ((dt.date(y+m//12, m % 12+1, 1))-first).days
    rows = -(-(lead+days)//7)
    ch = min(28, 168/rows)
    out = "".join(f'<span style="font:700 15px/{ch}px Modam;color:{"#E56400" if k == 6 else "#5C76A8"}">{c}</span>' for k, c in enumerate(T[lang]["week_short"]))
    for k in range(rows*7):
        n = k-lead+1
        if not 1 <= n <= days:
            out += "<span></span>"
            continue
        on = n == d
        st = f"color:#fff;background:linear-gradient(150deg,{OR2},#FF7A00);border-radius:50%;width:{ch+1:.0f}px;height:{ch+1:.0f}px;margin:-.5px auto;box-shadow:0 3px 8px #ff7a0066" if on else f"color:{'#E56400' if k % 7 == 6 else NAVY}"
        out += f'<span style="font:{"900" if on else "700"} 15.5px/{ch}px Modam;{st}">{n}</span>'
    return f'<div style="display:grid;grid-template-columns:repeat(7,30px);text-align:center;row-gap:0">{out}</div>'


def page(lang):
    t = T[lang]
    rtl = t["dir"] == "rtl"
    L, SO, GR = (info(lang, k) for k in ("lunar", "solar", "greg"))
    e = moon.elongation(moon.evening(TODAY["greg"][::-1]))
    big, small = 484, 1080-2*M-G-484
    xb, xs = (1080-M-big, M) if rtl else (M, M+big+G)
    y1, h1, y2, h2 = 186, 168, 372, 556
    hs = (h2-G)//2
    amber = "background:linear-gradient(180deg,#FFDC7A 15%,#FFA414 85%);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 8px 20px #00081e88)"
    halo = "".join(f'<div class="a" style="inset-inline-end:{45-r}px;top:{23-r}px;width:{2*r}px;height:{2*r}px;border-radius:50%;background:rgba(255,236,170,{o})"></div>' for r, o in ((210, .10), (158, .13), (112, .20)))
    sun = f'{halo}<div class="a" style="inset-inline-end:-22px;top:-44px;width:134px;height:134px;border-radius:50%;background:radial-gradient(circle at 40% 36%,#fff 0,#FFF6D6 45%,#FFE08A 100%);box-shadow:0 0 50px #fff3c4cc"></div>'
    fg = f"""<div class="a" style="inset-inline-start:{M+8}px;top:42px">{logo(330)}</div>
<div class="a" style="inset-inline-end:{M+10}px;top:88px;font:400 {29 if rtl else 21.5}px/1.3 Modam;color:#E6EEFF;white-space:nowrap">{t["org"]}</div>
<div class="a" {g("clear")} style="left:{M}px;right:{M}px;top:{y1}px;height:{h1}px;border-radius:50px;display:flex;align-items:center;justify-content:space-between;padding:0 34px;color:#fff">
  <div style="font:900 {74 if rtl else 57}px/1.2 Modam;white-space:nowrap;padding-bottom:6px">{t["week"][TODAY["week"]]}</div>
  <div {g("track")} style="width:470px;height:74px;border-radius:37px;display:flex;justify-content:space-between;align-items:center;padding:0 12px">{week(lang)}</div></div>
<div class="a" {g("night")} style="left:{xb}px;top:{y2}px;width:{big}px;height:{h2}px;border-radius:56px;color:#fff;overflow:hidden">
  <img class="a" src="{moon.picture(632, e)}" style="inset-inline-end:-84px;top:-80px;width:316px;filter:drop-shadow(0 0 34px #a8c6ff77)">
  <div class="a" style="inset-inline-start:32px;top:32px">{label("lunar", L["label"], "#DCE7FF")}</div>
  <div class="a" style="inset-inline-start:34px;bottom:36px"><div style="font:900 292px/1.12 Modam;direction:ltr;margin-bottom:-38px;text-align:{"right" if rtl else "left"}"><span style="{amber};display:inline-block">{L["day"]}</span></div>
    <div style="font:900 {45 if rtl else 50}px/1.35 Modam">{fit(big-72, L["month"])}</div><div style="font:400 37px/1.3 Modam;color:#BFD2FA">{L["year"]}</div></div></div>
<div class="a" {g("amber")} style="left:{xs}px;top:{y2}px;width:{small}px;height:{hs}px;border-radius:52px;color:#fff;overflow:hidden">{sun}
  <div class="a" style="inset-inline-start:28px;top:28px">{label("solar", SO["label"], "#fff", bg=("#fff", "#FFF1DC"), fg="#F07A00")}</div>
  <div class="a" style="inset-inline-start:32px;bottom:26px"><div style="font:900 {38 if rtl else 40}px/1.3 Modam">{SO["month"]}</div><div style="font:700 31px/1.3 Modam;opacity:.9">{SO["year"]}</div></div>
  <div class="a" style="inset-inline-end:40px;bottom:2px;font:900 172px/1.12 Modam;filter:drop-shadow(0 7px 12px #a8480066)">{SO["day"]}</div></div>
<div class="a" {g("white")} style="left:{xs}px;top:{y2+hs+G}px;width:{small}px;height:{h2-hs-G}px;border-radius:52px;color:{NAVY};overflow:hidden">
  <div class="a" style="inset-inline-start:28px;top:28px">{label("greg", GR["label"], NAVY, bg=("#2B53AB", "#122368"))}</div>
  <div class="a" style="inset-inline-start:32px;bottom:26px"><div style="font:900 104px/1.08 Modam;color:{BLUE};direction:ltr;text-align:{'right' if rtl else 'left'}">{GR["day"]}</div>
    <div style="font:900 {30 if rtl else 28}px/1.35 Modam">{fit(212, f'{GR["month"]} <span style="font-weight:700;opacity:.75">{GR["year"]}</span>')}</div></div>
  <div class="a" style="inset-inline-end:26px;bottom:26px">{month_grid(lang)}</div></div>
<div class="a" style="left:0;right:0;bottom:36px;display:flex;justify-content:center"><div {g("clear")} style="height:82px;border-radius:41px;padding:0 40px;display:flex;align-items:center">{contacts(lang, "#fff", 27, 22, "#ffffff55")}</div></div>"""
    return html(lang, wallpaper(rtl), fg, ink="#fff")
