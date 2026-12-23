"""The page: positions, texts and colours. Elements with data-glass are drawn by glass.py."""
import json
from html import escape
from itertools import count
from pathlib import Path

A = Path(__file__).resolve().parent
TITLE = 'د افغانیو پر وړاندې د نن ورځې بهرنیو اسعارو <span style="color:#2450B0">پېر</span> او <span style="color:#E56400">پلور</span>'
ORG, SITE, HANDLE = "د هندوکش غږ نشراتي اداره", "hindukushpa.com", "@hindukush_o"
NAVY, OR1, OR2 = "#021E45", "#FF8A00", "#FFB71A"
FONT_FILES = {400: "Modam-Regular.ttf", 700: "Modam-Bold.ttf", 900: "Modam-Black.ttf"}

# margin, gap, top, header height, column-title height, height of all rows, price-column width
M, G, TOP, HEAD, HD, BODY, CW = 46, 16, 44, 292, 78, 750, 212
T, HT = TOP+HEAD+G, HD+BODY+12
BX = M+CW+G
NX = BX+CW+G
NW = 1080-M-NX

# ---- look of the glass ----
CALM = .18                                              # 0 .. 1: how white the backdrop is
BLUE = dict(ramp=((13, 40, 112), (38, 82, 178)), light=(112, 168, 255), deep=(.30, .38, .62))
AMBER = dict(ramp=((238, 104, 0), (255, 146, 22)), light=(255, 206, 92), deep=(.84, .50, .22), shc=(.95, .62, .32))
STYLES = {
    "top": dict(a=.34), "name": dict(a=.40, blur=9, bend=98, disp=.015), "foot": dict(a=.34, bezel=24, bend=58, disp=.01, drop=14),
    "buy": dict(bezel=30, bend=90, blur=7, **BLUE), "sell": dict(bezel=30, bend=90, blur=7, **AMBER),
    "day": dict(bezel=26, bend=70, blur=6, drop=12, **BLUE), "track": None,
    "bead": dict(bezel=17, bend=26, blur=3, drop=7, shadow=.4, caustic=0, **{**AMBER, "shc": (.10, .10, .22)}),
}

_ids = count(1)
FLAP = "M283 220V166C284 134 295 114 318 98L491-6V46C490 71 481 82 462 96Z"            # banner shape from the logo


def _grad(stops, x1=0, y1=0, x2=0, y2=1):
    i = f"g{next(_ids)}"
    inner = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f"url(#{i})", f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{inner}</linearGradient>'


def _glass(style): return f'data-glass="{style}"'


def _icon(name, size, color="#fff"):
    s = (A/"assets/icons"/f"{name}.svg").read_text(encoding="utf-8")
    s = s[s.index(">")+1:s.rindex("</svg>")]
    return f'<svg width="{size}" height="{size}" viewBox="0 0 256 256" fill="{color}" style="flex:none;display:block">{s}</svg>'


def _head(icon, label, size=36, gap=11, bg=("#2B53AB", "#122368"), fg="#fff"):
    """column title: icon on a rounded tile + label"""
    t = size+6
    return (f'<span style="display:flex;align-items:center;gap:{gap}px"><span style="flex:none;width:{t}px;height:{t}px;border-radius:{t*.3:.0f}px;display:grid;'
            f'place-items:center;background:linear-gradient(150deg,{bg[0]},{bg[1]});box-shadow:0 3px 8px {bg[1]}40">{_icon(icon, round(t*.62), fg)}</span><span>{label}</span></span>')


def _logo(w):
    L = json.loads((A/"assets/logo.json").read_text(encoding="utf-8"))
    fill, g = _grad([(0, OR1), (1, OR2)])
    return (f'<svg width="{w}" height="{1680*w/5110:.1f}" viewBox="60 40 5110 1680" style="display:block"><defs>{g}</defs>'
            f'<g transform="{L["tr"]}"><path fill="{NAVY}" d="{L["letters"]}"/><path fill="{fill}" d="{L["he"]}"/></g></svg>')


def _qr(size):
    import segno
    m = [list(r) for r in segno.make(("https://"+SITE).upper(), error="l", micro=False).matrix]
    d = "".join(f"M{x} {y}h1v1h-1z" for y, r in enumerate(m) for x, v in enumerate(r) if v)
    return f'<svg width="{size}" height="{size}" viewBox="0 0 {len(m)} {len(m)}" shape-rendering="crispEdges" style="display:block"><path fill="{NAVY}" d="{d}"/></svg>'


SOCIAL = (
    '<path d="M14 8h3V4h-3c-3 0-5 2-5 5v2H6v4h3v7h4v-7h3l1-4h-4V9c0-.6.4-1 1-1z"/>',
    '<path d="M17.500 3h3.300l-7.200 8.200L22 21h-6.600l-5.200-6.400L4.300 21H1l7.700-8.800L.8 3h6.800l4.700 5.900zm-1.200 16h1.800L6.900 4.900H5z"/>',
    '<path d="M22.500 7.200a2.800 2.800 0 0 0-2-2C18.800 4.700 12 4.700 12 4.700s-6.800 0-8.500.5a2.800 2.800 0 0 0-2 2A29 29 0 0 0 1 12c0 1.600.2 3.200.5 4.800a2.800 2.800 0 0 0 2 2c1.700.5 8.500.5 8.500.5s6.800 0 8.500-.5a2.800 2.800 0 0 0 2-2c.3-1.600.5-3.200.5-4.800s-.2-3.200-.5-4.800zM9.800 15.200V8.800l5.700 3.200z"/>',
    '<path d="M21.900 3.300 1.700 11.100c-1 .4-1 1 0 1.300l5 1.600 1.900 6c.2.700.4.900.9.900s.7-.2 1-.5l2.500-2.400 5.100 3.800c.9.500 1.600.2 1.800-.9l3.300-15.900c.3-1.300-.5-1.900-1.300-1.700zM8 13.700 18.600 7c.5-.3.9-.1.5.2l-8.600 7.800-.3 3.500z"/>')


def _backdrop():
    white, blue, orange = [(0, "#FFFFFF"), (1, "#C9D9F8")], [(0, "#6F9BF2"), (.5, "#2B53AB"), (1, "#173A8C")], [(0, "#FFC53D"), (.5, "#FF9408"), (1, "#F27400")]
    out = '<div class="a" style="inset:0;background:radial-gradient(800px 700px at 100% 0,#ffffff 0,transparent 70%),linear-gradient(160deg,#EAF1FF,#C4D6F7)"></div>'
    for w, x, y, stops in ((900, 420, -330, white), (820, -270, 430, blue), (520, 640, 520, orange), (620, 360, 900, white), (330, -90, 1060, orange)):
        fill, g = _grad(stops, *((1, 0, 0, 1) if stops is orange else (0, 0, 1, 1)))
        out += (f'<svg class="a" width="{w}" height="{w*226/208:.1f}" viewBox="283 -6 208 226" style="left:{x}px;top:{y}px;filter:drop-shadow(0 26px 46px #1b3f8a44)">'
                f'<defs>{g}</defs><path d="{FLAP}" fill="{fill}"/></svg>')
    return out


def _calendar(now, s):
    """little desk calendar; the lit dot is today"""
    top, g = _grad([(0, OR2), (1, "#FF7E00")])
    paper, h = _grad([(0, "#FFFFFF"), (1, "#E3EBFB")])
    dots = "".join(f'<circle cx="{54-k%4*14}" cy="{40+k//4*13}" r="{4.6 if k == now else 3.6}" fill="{"#FF7E00" if k == now else "#C3D0E8"}"/>' for k in range(7))
    rings = "".join(f'<circle cx="{x+3}" cy="15.5" r="4.2" fill="#C65A00" opacity=".55"/><rect x="{x}" width="6" height="17" rx="3" fill="{paper}"/>' for x in (18.5, 41.5))
    return (f'<svg width="{s}" height="{s*70/66:.1f}" viewBox="0 0 66 70" style="flex:none;display:block;filter:drop-shadow(0 5px 8px #00113055)"><defs>{g}{h}'
            f'<clipPath id="cal"><rect x="1" y="6" width="64" height="62" rx="17"/></clipPath></defs><g clip-path="url(#cal)"><path d="M0 0h66v70H0z" fill="{paper}"/>'
            f'<path d="M0 0h66v27H0z" fill="{top}"/></g>{rings}{dots}</svg>')


def _today(week, now, date):
    letters = ""
    for k, d in enumerate(week):
        on = k == now
        bead = f'<div class="a" {_glass("bead")} style="inset:-3px;border-radius:50%"></div>' if on else ""
        letters += (f'<div style="position:relative;width:50px;height:50px;display:grid;place-items:center;font:{"900 25" if on else "700 23"}px/1 Modam;color:{"#fff" if on else "#ffffffb8"}">'
                    f'{bead}<span style="position:relative;top:-2px">{d[0]}</span></div>')
    below = f'<div style="font:700 23px/1 Modam;margin-top:9px">{escape(date)}</div>' if date else ""
    return (f'<div class="a" {_glass("day")} style="left:24px;top:24px;width:384px;height:164px;border-radius:36px;color:#fff">'
            f'<div style="height:98px;display:flex;align-items:center;justify-content:center;gap:18px;padding-top:6px">{_calendar(now, 62)}'
            f'<div style="font:900 {42 if date else 52}px/1.1 Modam;white-space:nowrap">{week[now]}{below}</div></div>'
            f'<div class="a" {_glass("track")} style="left:13px;right:13px;bottom:13px;height:50px;border-radius:25px;display:flex;justify-content:space-between;padding:0 5px">{letters}</div></div>')


def _rows(rows, cell, color, inset):
    """all three panes use this grid, so a name and its prices always share one line"""
    P = BODY/len(rows)
    return "".join(f'<div class="a" style="left:0;right:0;top:{HD+i*P:.2f}px;height:{P:.2f}px"><div class="a" style="left:{inset}px;right:{inset}px;top:-1px;height:1.5px;'
                   f'background:linear-gradient(90deg,transparent,{color} 14%,{color} 86%,transparent)"></div>{cell(r, P)}</div>' for i, r in enumerate(rows))


def _price(v, P):
    """the decimal points of a column stand exactly under each other"""
    whole, frac = v.split(".")
    size = min(41, 41*3/max(3, len(whole), len(frac)))
    return (f'<div style="direction:ltr;display:grid;grid-template-columns:1fr auto 1fr;padding-left:6px;font:900 {size:.1f}px/{P:.2f}px Modam">'
            f'<span style="text-align:right">{whole}</span><span>.</span><span>{frac}</span></div>')


def _name(r, P):
    f = min(54, P-14)
    src = A/"assets/flags"/f'{r["flag"]}.svg'
    if not src.exists():
        raise FileNotFoundError(f"Flag not found: {src}")
    return (f'<img class="a" src="{src.as_uri()}" style="right:26px;top:{(P-f)/2:.2f}px;width:{f}px;height:{f}px;border-radius:50%;box-shadow:0 0 0 3px #fffd,0 5px 12px #0b2a6a40">'
            f'<div class="a" style="right:98px;font:700 32px/{P-2:.2f}px Modam;white-space:nowrap">{escape(r["name"])}</div>'
            f'<div class="a" style="left:22px;width:120px;direction:ltr;text-align:center;font:400 26px/{P:.2f}px Modam;opacity:.8">{escape(str(r["qty"]))}</div>')


def _column(x, key, head, rows):
    return (f'<div class="a" {_glass(key)} style="left:{x}px;top:{T}px;width:{CW}px;height:{HT}px;border-radius:48px;color:#fff"><div style="height:{HD}px;display:grid;place-items:center;'
            f'font:900 30px Modam">{head}</div>{_rows(rows, lambda r, P: _price(r[key], P), "#ffffff5c", 18)}</div>')


def page(rows, week, now, date=""):
    fonts = "".join(f"@font-face{{font-family:Modam;src:url('{(A/'fonts'/f).as_uri()}');font-weight:{w}}}" for w, f in FONT_FILES.items())
    social = "".join(f'<svg width="26" height="26" viewBox="0 0 24 24" fill="{NAVY}">{p}</svg>' for p in SOCIAL)
    fg = f"""
<div class="a" {_glass("top")} style="left:{M}px;right:{M}px;top:{TOP}px;height:{HEAD}px;border-radius:58px">
  <div class="a" style="right:42px;top:32px">{_logo(322)}</div><div class="a" style="right:42px;top:144px;font:400 26.5px/1.4 Modam">{ORG}</div>{_today(week, now, date)}
  <div class="a" style="left:0;right:0;top:209px;font:900 38px/1.5 Modam;text-align:center;white-space:nowrap">{TITLE}</div></div>
<div class="a" {_glass("name")} style="left:{NX}px;width:{NW}px;top:{T}px;height:{HT}px;border-radius:48px">
  <div class="a" style="right:26px;height:{HD}px;display:grid;place-items:center;font:900 30px Modam">{_head("coins-fill", "اسعار")}</div>
  <div class="a" style="left:22px;width:120px;height:{HD}px;display:flex;align-items:center;justify-content:center;font:700 25px Modam;white-space:nowrap">{_head("stack-fill", "اندازه", 28, 8, ("#8FA6CF", "#6480B4"))}</div>
  {_rows(rows, _name, "#021E452e", 24)}</div>
{_column(BX, "buy", _head("shopping-cart-simple-fill", "پېر", bg=("#fff", "#E3ECFF"), fg="#1B3F94"), rows)}
{_column(M, "sell", _head("tag-fill", "پلور", bg=("#fff", "#FFF1DC"), fg="#F07A00"), rows)}
<div class="a" style="left:0;right:0;bottom:44px;display:flex;justify-content:center"><div {_glass("foot")} style="height:92px;border-radius:46px;padding:0 42px 0 30px;display:flex;align-items:center;gap:22px;direction:ltr">
  <div style="background:#fff;border-radius:18px;padding:7px">{_qr(58)}</div>
  <div style="display:flex;align-items:center;gap:11px;font:700 29px Modam">{_icon("globe-simple-duotone", 31, NAVY)}{SITE}</div><i style="width:2px;height:36px;background:#021E4530;border-radius:1px"></i>
  <div style="font:400 26px Modam">{HANDLE}</div><div style="display:flex;gap:15px">{social}</div></div></div>"""
    return f"""<!doctype html><meta charset="utf-8"><style>{fonts}
*{{box-sizing:border-box;margin:0;padding:0}} html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{font-family:Modam;direction:rtl;color:{NAVY};-webkit-font-smoothing:antialiased}}
#bg,#fg{{position:absolute;inset:0;overflow:hidden}} .a{{position:absolute}}</style><div id="bg">{_backdrop()}</div><div id="fg">{fg}</div>"""
