"""Version 3: the rates as a home screen of glass widgets; the dollar leads."""
from common import *
M, G = 46, 18; CW = (1080-2*M-2*G)/3; HY, HH = 212, 262; CY = HY+HH+G; CH = 226
i1, g1 = grad([(0, "#3F72DE"), (.5, "#2348A6"), (1, "#0C1D57")], 0, 0, 1, 1); i2, g2 = grad([(0, "#FFC02E"), (.45, "#FF8A00"), (1, "#C44600")], 1, 0, 0, 1); i3, g3 = grad([(0, "#17357F"), (1, "#081640")], 0, 0, 1, 1)
sh = "filter:drop-shadow(0 30px 60px #000a28aa)"
bg = f"""<div class="a" style="inset:0;background:radial-gradient(900px 900px at 0 0,#0f3f92 0,transparent 70%),radial-gradient(900px 700px at 100% 100%,#0a2c6b,transparent 70%),{DEEP}"></div>
{flap(1000, f'url(#{i3})', 'left:280px;top:-420px;'+sh, g3)}{flap(980, f'url(#{i1})', 'left:-330px;top:180px;'+sh, g1)}{flap(700, f'url(#{i1})', 'left:640px;top:420px;'+sh, g1)}
{flap(620, f'url(#{i3})', 'left:300px;top:820px;'+sh, g3)}{flap(420, f'url(#{i2})', 'left:-330px;top:1190px;'+sh, g2)}{flap(420, f'url(#{i2})', 'left:850px;top:1215px;'+sh, g2)}"""
css = f""".t{{position:absolute;border-radius:38px;color:#fff}}.lb{{font:400 20px/1 Modam;opacity:.86}}.b{{font:900 41px/1 Modam;color:#fff}}.sl{{font:900 41px/1 Modam;color:#FFC647}}"""
def tile(i, r):
    c, w = i % 3, i//3; x = 1080-M-CW-c*(CW+G); y = CY+w*(CH+G); fs = 35 if len(r["buy"]) > 5 else 41
    return (f'<div class="t" {gl("tile")} style="left:{x:.1f}px;top:{y}px;width:{CW:.1f}px;height:{CH}px;padding:20px 24px"><div style="display:flex;align-items:center;gap:13px">{flag(r["flag"], 54)}<div style="flex:1"><div style="font:700 {23 if len(r["name"]) > 14 else 26}px/1.25 Modam;white-space:nowrap">{r["name"]}</div><div style="font:400 18px/1.2 Modam;opacity:.8">اندازه: {r["qty"]}</div></div></div>'
            f'<div style="height:1.500px;background:#ffffff2b;margin:14px 0 15px"></div><div style="display:grid;grid-template-columns:1fr 1fr;row-gap:12px;text-align:center"><div class="lb">پېر</div><div class="lb">پلور</div><div class="b n" style="font-size:{fs}px">{r["buy"]}</div><div class="sl n" style="font-size:{fs}px">{r["sell"]}</div></div></div>')
u = RATES[0]
fg = f"""<div class="a" style="right:{M+4}px;top:44px">{logo(262, flap=False)}</div><div class="a" style="right:{M+4}px;top:137px;color:#fff;font:400 23px/1.4 Modam">{ORG}</div>
<div class="a" {gl("day")} style="left:{M}px;top:56px;height:88px;min-width:240px;border-radius:44px;padding:0 38px;text-align:center;color:#fff;font:900 40px/{84 if not DATE else 52}px Modam">{DAY}{f'<div style="font:700 22px/20px Modam">{DATE}</div>' if DATE else ''}</div>
<div class="t" {gl("hero")} style="left:{M}px;right:{M}px;top:{HY}px;height:{HH}px;border-radius:52px;padding:30px 40px">
 <div style="font:700 28px/1.4 Modam">{TITLE}</div>
 <div style="display:flex;align-items:center;margin-top:24px;gap:24px">{flag(u["flag"], 112, "box-shadow:0 0 0 5px #ffffff55")}<div style="font:900 42px/1.3 Modam;flex:1">{u["name"]}</div>
 <div style="text-align:center;margin-left:34px"><div class="lb" style="font-size:25px;opacity:1">پېر</div><div class="n" style="font:900 78px/1.2 Modam">{u["buy"]}</div></div><div style="text-align:center"><div class="lb" style="font-size:25px;opacity:1">پلور</div><div class="n" style="font:900 78px/1.2 Modam">{u["sell"]}</div></div></div></div>
{"".join(tile(i, r) for i, r in enumerate(RATES[1:]))}
<div class="a" style="left:{M+4}px;right:{M+4}px;top:{CY+3*(CH+G)+8}px;height:88px;display:flex;align-items:center;justify-content:center;gap:22px;direction:ltr;color:#fff"><div style="background:#fff;border-radius:15px;padding:8px">{qr(62, NAVY)}</div><div style="font:700 28px Modam">{SITE}</div><i style="width:2px;height:36px;background:#fff5"></i><div style="font:400 25px Modam">{HANDLE}</div>{social(25, "#FFC24A", 13)}</div>"""
T = (3, 20, 56)
styles = {"tile": dict(blur=12, bezel=28, bend=74, tint=T, a=.42, sheen=.12, shadow=.32, drop=11, disp=.10), "hero": dict(blur=14, bezel=34, bend=70, tint=(250, 128, 0), a=.95, sheen=.20, shadow=.36, drop=16, disp=.08),
          "day": dict(blur=9, bezel=24, bend=56, tint=(190, 210, 246), a=.20, shadow=.3, drop=10, disp=.1)}
if __name__ == "__main__": render("3-widgets", css, bg, fg, styles)
