"""4  The wheel: three stacked calendar discs turn past a glass lens; yesterday and tomorrow stand at its sides."""
import datetime as dt
from math import cos, radians, sin

from kit import *

CX, CY = 540, 1122
R = {"lunar": (908, 734), "solar": (734, 582), "greg": (582, 430)}      # outer, inner radius of each disc
STEP = {"lunar": 18.1, "solar": 22.8, "greg": 30.8}                     # degrees from one day to the next
LENS = 376
STYLES = {"lens": dict(a=.05, blur=.9, crisp=.7, bezel=40, bend=92, disp=.05, sat=1.0, depth=.30, deep=(.45, .58, .92), shadow=.50, drop=20, shc=(.10, .16, .36), caustic=.35, sheen=.14, bloom=.9)}
FACE = {"lunar": ("#FFFFFF", "#9DB8F0", "#FFC043"), "solar": (NAVY, "#7C93BE", "#2450B0"), "greg": ("#FFFFFF", "#FFE3BC", "#fff")}


def solar_length(m, y):
    return 31 if m <= 6 else 30 if m < 12 or (y*8+29) % 33 < 8 else 29


def near(kind, k):
    """day number k days from today, None when the length of a lunar month would have to be guessed"""
    d, m, y = TODAY[kind]
    if kind == "greg":
        return (dt.date(y, m, d)+dt.timedelta(days=k)).day
    n = d+k
    if kind == "lunar":
        return n if 1 <= n <= 29 else None
    if n < 1:
        return n+solar_length(*((m-1, y) if m > 1 else (12, y-1)))
    return n-solar_length(m, y) if n > solar_length(m, y) else n


def disc(r, stops, shadow, n):
    sheen = "conic-gradient(from 0deg,#ffffff00 0deg,#ffffff24 16deg,#ffffff00 40deg,#00000000 300deg,#ffffff1c 336deg,#ffffff00 360deg)"
    return (f'<div class="a" style="left:{CX-r}px;top:{CY-r}px;width:{2*r}px;height:{2*r}px;border-radius:50%;background:{sheen},radial-gradient(circle at 50% 50%,{stops});'
            f'box-shadow:{shadow},inset 0 2.5px 1px #ffffff{n},inset 0 -3px 3px #00103020"></div>')


def marks(lang):
    """ticks and neighbouring days"""
    way = -1 if T[lang]["dir"] == "rtl" else 1                          # time runs with the reading direction
    ticks, nums = "", ""
    for kind, (ro, ri) in R.items():
        ink, soft, _ = FACE[kind]
        st = STEP[kind]
        for j in range(-26, 27):
            a = radians(j*st/6)
            long = j % 6 == 0
            r1, r2 = ro-9, ro-(27 if long else 18)
            if abs(j*st/6) < 88 and (j or kind == "lunar"):            # the lower two middle ticks would touch the words in the lens
                ticks += f'<line x1="{CX+r1*sin(a):.1f}" y1="{CY-r1*cos(a):.1f}" x2="{CX+r2*sin(a):.1f}" y2="{CY-r2*cos(a):.1f}" stroke="{ink}" stroke-width="{4 if long else 2.2}" stroke-opacity="{.75 if long else .32}" stroke-linecap="round"/>'
        rm = (ro+ri)/2-9
        for k in (-3, -2, -1, 1, 2, 3):
            n = near(kind, k)
            deg = way*k*st
            if n is None or abs(deg) > 84:
                continue
            x, y = CX+rm*sin(radians(deg)), CY-rm*cos(radians(deg))
            op = {1: .80, 2: .46, 3: .25}[abs(k)]
            px = 90 if kind == "lunar" else 82
            nums += (f'<div class="a c" style="left:{x-90:.1f}px;top:{y-70:.1f}px;width:180px;height:140px;transform:rotate({deg:.2f}deg);font:900 {px}px/1 Modam;color:{ink};opacity:{op};direction:ltr">'
                     f'<span>{digits(n, lang, kind)}</span></div>')
    return f'<svg class="a" width="{W}" height="{W}" style="left:0;top:0">{ticks}</svg>{nums}'


def row(lang, kind):
    i = info(lang, kind)
    ro, ri = R[kind]
    ink, soft, hot = FACE[kind]
    top, h = CY-ro, ro-ri
    n = 142 if kind == "lunar" else 118
    en = lang == "en"
    paint = "background:linear-gradient(180deg,#FFDC7A 15%,#FFA414 85%);-webkit-background-clip:text;color:transparent" if kind == "lunar" else f"color:{hot}"
    m = (33 if kind == "lunar" else 34)-(0 if not en else 2)
    return f"""<div class="a" style="left:{CX-LENS/2+26}px;width:{LENS-52}px;top:{top+(8 if kind != "lunar" else 14)}px;height:{h-14}px;display:flex;align-items:center;justify-content:center;gap:20px;color:{ink};white-space:nowrap">
  <div style="font:900 {n}px/1.16 Modam;direction:ltr">{fit(142, i["day"], paint)}</div>
  <div><div style="font:400 23px/1.35 Modam;color:{soft if kind != "solar" else "#5B74A6"}">{i["label"]}</div><div style="font:900 {m}px/1.32 Modam">{fit(160 if i["d"] > 9 else 230, i["month"])}</div><div style="font:700 29px/1.25 Modam;opacity:.86"><span style="direction:ltr;unicode-bidi:isolate">{i["year"]}</span></div></div></div>"""


def week(lang):
    out = ""
    for k, d in enumerate(T[lang]["week_short"]):
        on = k == TODAY["week"]
        look = f"background:linear-gradient(150deg,{OR2},#FF7A00);color:#fff;box-shadow:0 6px 14px #ff7a0055" if on else "background:#2450B014;color:#4A66A0"
        out += f'<span style="width:54px;height:54px;border-radius:50%;display:grid;place-items:center;font:{900 if on else 700} {25 if lang != "en" else 21}px/1 Modam;padding-bottom:4px;{look}">{d}</span>'
    return out


def page(lang):
    t = T[lang]
    rtl = t["dir"] == "rtl"
    pale, d1 = grad([(0, "#FFFFFF"), (1, "#D3E0FA")])
    pal2, d2 = grad([(0, "#FFE3B8"), (1, "#FFD08A")], 1, 0, 0, 1)
    shapes = flap(760, pale, "left:560px;top:-420px;filter:drop-shadow(0 20px 40px #1b3f8a22)", d1) + flap(420, pal2, "left:-190px;top:-120px;opacity:.75;filter:drop-shadow(0 20px 40px #1b3f8a22)", d2)
    top, bot = CY-R["lunar"][0]-24, CY-R["greg"][1]+20
    bg = f"""<div class="a" style="inset:0;background:linear-gradient(180deg,#FBFCFF 0,#E3ECFC 40%,#C9D9F6 100%)"></div>
<div class="a" style="inset:0;{'' if rtl else 'transform:scaleX(-1)'}">{shapes}</div>
{disc(908, "#0B2566 79%,#1A45AA 88%,#2A5FD6 99.6%,#0F2F7E 100%", "0 -6px 60px #14307a55", "66")}
<div class="a" style="left:{CX-LENS/2}px;top:{top}px;width:{LENS}px;height:176px;border-radius:74px 74px 0 0;background:linear-gradient(180deg,#1E3F96 34%,#1E3F9600)"></div>
{disc(734, "#E3EBFA 78%,#FFFFFF 92%,#F3F7FF 100%", "0 0 34px #00103888,0 0 6px #00103855", "ff")}
{disc(582, "#EE6E00 72%,#FF8E0E 86%,#FFB02E 99.4%,#E87400 100%", "0 0 30px #5a2c0066,0 0 6px #5a2c0044", "88")}
{disc(430, "#DCE6F9 0,#F4F8FF 62%,#FFFFFF 96%,#EAF1FE 100%", "0 0 34px #6b340077,0 0 6px #6b340055", "ff")}
<div class="a" style="left:{CX-404}px;top:{CY-404}px;width:808px;height:808px;border-radius:50%;border:2px solid #2450B026"></div>
{marks(lang)}"""
    fg = f"""<div class="a" style="left:0;right:0;top:30px;display:grid;place-items:center">{logo(262, NAVY)}<div style="font:400 {24 if rtl else 20}px/1.5 Modam;color:{NAVY};margin-top:3px;white-space:nowrap">{t["org"]}</div></div>
<div class="a" {g("lens")} style="left:{CX-LENS/2}px;top:{top}px;width:{LENS}px;height:{bot-top}px;border-radius:74px"></div>
{row(lang, "lunar")}{row(lang, "solar")}{row(lang, "greg")}
<svg class="a" width="60" height="40" viewBox="0 0 60 40" style="left:{CX-30}px;top:{top-17}px;filter:drop-shadow(0 5px 7px #7a3a0066)"><path d="M12 3h36c6 0 9 6 5.500 10.500L35 34c-3 3.400-7 3.400-10 0L6.500 13.500C3 9 6 3 12 3z" fill="#FF8A00"/><path d="M12 3h36c6 0 9 6 5.500 10.500L52 15H8L6.500 13.500C3 9 6 3 12 3z" fill="#FFB71A"/></svg>
<div class="a" style="left:0;right:0;top:{742 if rtl else 760}px;text-align:center"><div style="font:900 {116 if rtl else 64}px/1.3 Modam;color:{NAVY};white-space:nowrap;letter-spacing:{0 if rtl else 1}px">{t["week"][TODAY["week"]]}</div>
  <div style="display:flex;justify-content:center;gap:8px;margin-top:{20 if rtl else 34}px">{week(lang)}</div></div>
<div class="a" style="left:0;right:0;bottom:34px;display:flex;justify-content:center">{contacts(lang, NAVY, 25, 20, "#021E4530")}</div>"""
    return html(lang, bg, fg)
