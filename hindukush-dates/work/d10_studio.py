"""10  News studio: three slabs of lit glass on a polished floor, weekday on a slanted bar, ticker at the bottom."""
from kit import *

SK = 17                                                     # slant of the brand's banner, degrees


FIT_K = .5                                                  # month names are measured after the scaling
K = 2                                                       # slabs are laid out this much larger and scaled back: sharp text in 3-D


def slab(lang, kind, x, y, w, h, turn):
    """one standing panel in perspective, with thickness and light edge; second value: its reflection on the floor"""
    i = info(lang, kind)
    rtl = lang != "en"
    mid = kind == "lunar"
    face = {"solar": "linear-gradient(165deg,#FFFFFF 0%,#E6EEFF 50%,#B4CBFC 100%)", "greg": "linear-gradient(195deg,#FFFFFF 0%,#E6EEFF 50%,#B4CBFC 100%)",
            "lunar": "linear-gradient(180deg,#FFB724 0%,#FF920E 46%,#EF6500 100%)"}[kind]
    side = "#C65400" if mid else "#5E86DE"
    c1, c2 = ("#fff", "#fff") if mid else (NAVY, "#1B4CB0")
    px = (250 if mid else 176)*K
    r = f"border-radius:{22*K}px"
    deep = "".join(f'<div class="a" style="inset:0;{r};background:{side};transform:translateZ({-k*2*K}px)"></div>' for k in range(16, 0, -1))
    body = f"""<div class="a" style="inset:0;{r};overflow:hidden;background:{face};box-shadow:inset 0 0 0 {2.5*K}px {'#FFE3A0' if mid else '#ffffff'},inset 0 {-60*K}px {90*K}px {'#c8480055' if mid else '#2450b030'}">
<div class="a" style="left:-30%;top:-20%;width:78%;height:150%;transform:skewX(-{SK}deg);background:linear-gradient(90deg,#ffffff00,#ffffff{'33' if mid else '8c'} 80%,#ffffff00)"></div>
<div class="a" style="inset:0;display:flex;flex-direction:column;align-items:center;text-align:center;color:{c1};padding-top:{(34 if mid else 28)*K}px">
 <div style="display:inline-flex;align-items:center;gap:{10*K}px;font:700 {((31 if mid else 27) if rtl else (26 if mid else 22))*K}px/1 Modam;color:{c2};white-space:nowrap">{icon(ICONS[kind], (36 if mid else 32)*K, '#fff' if mid else '#F47A00')}{i["label"]}</div>
 <div class="c" style="height:{px*.86:.0f}px;font:900 {px}px/{px*.86:.0f}px Modam;direction:ltr;margin-top:{(22 if mid else 18)*K}px;{f'text-shadow:0 {6*K}px {18*K}px #9a3a0066' if mid else ''}">{ink(i["day"])}</div>
 <div style="font:900 {(50 if mid else 42)*K}px/1.25 Modam;margin-top:{(20 if mid else 15)*K}px">{fit((w-36)*K*FIT_K, i["month"])}</div>
 <div style="font:700 {(40 if mid else 35)*K}px/1.2 Modam;color:{c2}">{i["year"]}</div></div></div>"""
    t = f"left:{x-w*K/2}px;width:{w*K}px;height:{h*K}px;transform-style:preserve-3d;"
    z = f"scale3d({1/K},{1/K},{1/K})"
    o = h*(K-1)/2                                           # scaling happens round the centre
    return (f'<div class="a" style="{t}top:{y-o}px;transform:{z} rotateY({turn}deg)">{deep}{body}</div>',
            f'<div class="a" style="{t}top:{y+h+6-o}px;transform:{z} rotateY({turn}deg) scaleY(-1)">{deep}{body}</div>')


def page(lang):
    t = T[lang]
    rtl = t["dir"] == "rtl"
    F = 838                                                 # where the slabs meet the floor
    a = [slab(lang, "solar", 866, F-412, 296, 412, -24), slab(lang, "greg", 214, F-412, 296, 412, 24), slab(lang, "lunar", 540, F-500, 356, 500, 0)]
    beams = "".join(f'<div class="a" style="left:{x}px;top:-120px;width:{w}px;height:1100px;transform:skewX(-{SK}deg);background:linear-gradient(180deg,{c}{o},{c}00 78%)"></div>'
                    for x, w, c, o in ((-60, 210, "#3E7BFF", "4a"), (210, 90, "#6FA0FF", "38"), (420, 330, "#2C63E6", "55"), (820, 60, "#8FB4FF", "44"), (920, 260, "#2F68EA", "4c")))
    bg = f"""<div class="a" style="inset:0;background:radial-gradient(70% 60% at 50% 38%,#2358D8 0,#12388F 45%,#051C4C 100%)"></div>
<div class="a" style="inset:0;overflow:hidden">{beams}</div>
<svg class="a" width="1080" height="840" style="left:0;top:0;opacity:.5"><defs><pattern id="dt" width="15" height="15" patternUnits="userSpaceOnUse"><circle cx="7.5" cy="7.5" r="1.5" fill="#9CC0FF"/></pattern><radialGradient id="dm" cx=".5" cy=".45" r=".6"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><mask id="dk"><rect width="1080" height="840" fill="url(#dm)"/></mask></defs><rect width="1080" height="840" fill="url(#dt)" mask="url(#dk)"/></svg>
<img class="a" src="{uri(ROOT/'assets/data/peaks.webp')}" style="left:-150px;top:-92px;width:1380px;mix-blend-mode:luminosity;opacity:.42;-webkit-mask-image:linear-gradient(180deg,#000 44%,#0000 72%)">
<div class="a" style="left:0;right:0;top:{F-34}px;bottom:0;background:linear-gradient(180deg,#0A2B78 0,#061E55 34%,#03133A 100%)"></div>
<div class="a" style="left:0;right:0;top:{F-36}px;height:3px;background:linear-gradient(90deg,#6FA0FF00,#A9C8FF 50%,#6FA0FF00)"></div>
<div class="a" style="left:40px;right:40px;top:{F-30}px;height:150px;background:radial-gradient(50% 100% at 50% 0,#3E7BFF88,#3E7BFF00)"></div>
<div class="a" style="left:0;top:0;width:1080px;height:1080px;-webkit-mask-image:linear-gradient(180deg,#0000 {F}px,#000b {F+2}px,#0006 {F+34}px,#0002 {F+62}px,#0000 {F+84}px);filter:blur(2px) saturate(1.3)"><div class="a" style="inset:0;perspective:1500px;perspective-origin:50% 46%">{a[0][1]}{a[1][1]}{a[2][1]}</div></div>
<div class="a" style="left:{540-230}px;width:460px;top:{F-10}px;height:36px;background:radial-gradient(closest-side,#000B24cc,#000B2400)"></div>
<div class="a" style="left:{214-180}px;width:360px;top:{F-12}px;height:30px;background:radial-gradient(closest-side,#000B24bb,#000B2400)"></div><div class="a" style="left:{866-180}px;width:360px;top:{F-12}px;height:30px;background:radial-gradient(closest-side,#000B24bb,#000B2400)"></div>
<div class="a" style="inset:0;perspective:1500px;perspective-origin:50% 46%">{a[0][0]}{a[1][0]}{a[2][0]}</div>"""
    sk = f"transform:skewX(-{SK}deg)"
    fg = f"""<div class="a" style="inset-inline-start:54px;top:30px">{logo(286)}</div>
<div class="a" style="inset-inline-end:56px;top:62px;font:400 {29 if rtl else 21.5}px/1.3 Modam;color:#fff;white-space:nowrap">{t["org"]}</div>
<div class="a" style="left:170px;width:740px;top:172px;height:118px;{sk};background:linear-gradient(180deg,#FFFFFF,#DCE7FF);box-shadow:0 18px 40px #00103a99;border-radius:8px"></div>
<div class="a" style="left:118px;width:40px;top:172px;height:118px;{sk};background:linear-gradient(180deg,{OR2},{OR1});border-radius:8px"></div><div class="a" style="left:92px;width:14px;top:172px;height:118px;{sk};background:linear-gradient(180deg,{OR2},{OR1});opacity:.65;border-radius:5px"></div>
<div class="a" style="left:922px;width:40px;top:172px;height:118px;{sk};background:linear-gradient(180deg,{OR2},{OR1});border-radius:8px"></div><div class="a" style="left:974px;width:14px;top:172px;height:118px;{sk};background:linear-gradient(180deg,{OR2},{OR1});opacity:.65;border-radius:5px"></div>
<div class="a c" style="left:170px;width:740px;top:172px;height:118px;font:900 {82 if rtl else 66}px/118px Modam;color:{NAVY};letter-spacing:{0 if rtl else 5}px">{t["week"][TODAY["week"]]}</div>
<div class="a" style="left:0;right:0;bottom:0;height:84px;background:linear-gradient(180deg,#fff,#E3EBFB)"></div>
<div class="a" style="left:0;right:0;bottom:0;height:84px;display:flex;align-items:center;justify-content:center">{contacts(lang, NAVY, 28, 24, "#021E4533")}</div>"""
    return html(lang, bg, fg)
