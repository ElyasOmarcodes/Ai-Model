"""1  Three glass columns: the sister of the approved rate card (same backdrop, header, day card, footer)."""
from kit import *
from kit import layout as RL

M, G, TOP, HEAD, FOOT = 46, 16, 40, 212, 92
T0, H0 = TOP+HEAD+G+14, 632
SIDE, MID = 302, 352
CALM = .18
STYLES = {**{k: RL.STYLES[k] for k in ("day", "track", "bead", "foot", "top")},
          "solar": dict(a=.40, blur=9, bend=98, disp=.015), "lunar": dict(bezel=32, bend=96, blur=7, drop=22, **RL.BLUE), "greg": dict(bezel=32, bend=96, blur=7, **RL.AMBER)}
LOOK = {"solar": (NAVY, "#2450B0", ("#2B53AB", "#122368"), "#fff", "#021E4530", "#2450B0"),
        "lunar": ("url", "#fff", ("#FFC24A", "#FF8A00"), "#fff", "#ffffff50", "#fff"),
        "greg": ("#fff", "#fff", ("#fff", "#FFF1DC"), "#F07A00", "#ffffff70", "#fff")}


def backdrop(rtl):
    """the rate card's banner shapes, placed for a square card: the orange one passes behind the solar number, never behind small text"""
    white, blue, orange = [(0, "#FFFFFF"), (1, "#C9D9F8")], [(0, "#6F9BF2"), (.5, "#2B53AB"), (1, "#173A8C")], [(0, "#FFC53D"), (.5, "#FF9408"), (1, "#F27400")]
    out = '<div class="a" style="inset:0;background:radial-gradient(800px 700px at 100% 0,#ffffff 0,transparent 70%),linear-gradient(160deg,#EAF1FF,#C4D6F7)"></div>'
    for w, x, y, stops in ((900, 420, -330, white), (820, -290, 330, blue), (560, 640, 262, orange), (760, 420, 700, white), (400, -150, 860, orange)):
        fill, d = grad(stops, *((1, 0, 0, 1) if stops is orange else (0, 0, 1, 1)))
        out += flap(w, fill, f"left:{x}px;top:{y}px;filter:drop-shadow(0 26px 46px #1b3f8a44)", d)
    return out if rtl else f'<div class="a" style="inset:0;transform:scaleX(-1)">{out}</div>'


def column(lang, kind, x, w, top, h):
    i = info(lang, kind)
    col, mon, tl, fg, line, mark = LOOK[kind]
    big = 252 if kind == "lunar" else 196
    paint = "background:linear-gradient(180deg,#FFD25E 18%,#FF9A0A 82%);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 8px 14px #0a1c5080)" if col == "url" else f"color:{col}"
    if kind == "greg":
        paint += ";filter:drop-shadow(0 7px 12px #a8480066)"
    mpx = 42 if kind == "lunar" else 38
    return f"""<div class="a" {g(kind)} style="left:{x}px;top:{top}px;width:{w}px;height:{h}px;border-radius:52px;color:{mon if kind != "solar" else NAVY};overflow:hidden;isolation:isolate">
  <div class="a" style="left:{w/2-w*.60:.0f}px;bottom:{-w*.42:.0f}px;opacity:{.11 if kind != "solar" else .08}">{icon(ICONS[kind], round(w*1.2), mark)}</div>
  <div class="a c" style="left:0;right:0;top:26px;height:58px"><div style="display:flex;align-items:center;gap:13px;font:900 {31 if lang != "en" else 27}px/1 Modam;white-space:nowrap">{tile(kind, 50, tl, fg)}<span>{i["label"]}</span></div></div>
  <i class="a" style="left:30px;right:30px;top:102px;height:1.5px;background:linear-gradient(90deg,transparent,{line} 16%,{line} 84%,transparent)"></i>
  <div class="a c" style="left:0;right:0;top:112px;height:{h-300}px;font:900 {big}px/1.24 Modam;direction:ltr">{ink(i["day"], paint)}</div>
  <div class="a" style="left:0;right:0;bottom:40px;text-align:center"><div style="font:900 {mpx}px/1.5 Modam;color:{mon}">{fit(w-44, i["month"])}</div>
    <div style="font:700 {40 if kind == "lunar" else 36}px/1.35 Modam;opacity:.82;direction:ltr">{i["year"]}</div></div></div>"""


def page(lang):
    L = RL.LANGS[lang]
    rtl = L["dir"] == "rtl"
    x3 = M+SIDE+G+MID+G
    cols = column(lang, "solar", x3, SIDE, T0, H0) + column(lang, "greg", M, SIDE, T0, H0) + column(lang, "lunar", M+SIDE+G, MID, T0-14, H0+28)
    fg = f"""<div class="a" {g("top")} style="left:{M}px;right:{M}px;top:{TOP}px;height:{HEAD}px;border-radius:58px">
  <div class="a" style="inset-inline-start:42px;top:32px">{RL._logo(322)}</div><div class="a" style="inset-inline-start:42px;top:144px;font:400 {L["org_px"]}px/37px Modam;white-space:nowrap">{L["org"]}</div>{RL._today(L, TODAY["week"], "")}</div>
{cols}
<div class="a" style="left:0;right:0;bottom:32px;display:flex;justify-content:center"><div {g("foot")} style="height:{FOOT}px;border-radius:46px;padding:0 42px 0 30px;display:flex;align-items:center;gap:22px;direction:ltr">
  <div style="background:#fff;border-radius:18px;padding:7px">{qr(58, L["site"])}</div>{contacts(lang, NAVY, 28, 22, "#021E4530", 26)}</div></div>"""
    return html(lang, backdrop(rtl), fg)
