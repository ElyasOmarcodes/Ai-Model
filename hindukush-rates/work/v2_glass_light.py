"""Version 2: light liquid glass. One large sheet, with a tinted lens floating over the sell column."""
from common import *
X, Y0, P = 52, 426, 73
i1, g1 = grad([(0, "#6F9BF2"), (.5, "#2B53AB"), (1, "#173A8C")], 0, 0, 1, 1); i2, g2 = grad([(0, "#FFC53D"), (.5, "#FF9408"), (1, "#F27400")], 1, 0, 0, 1); i3, g3 = grad([(0, "#FFFFFF"), (1, "#C9D9F8")], 0, 0, 1, 1)
sh = "filter:drop-shadow(0 26px 46px #1b3f8a44)"
bg = f"""<div class="a" style="inset:0;background:radial-gradient(800px 700px at 100% 0,#ffffff 0,transparent 70%),linear-gradient(160deg,#EAF1FF,#C4D6F7)"></div>
{flap(900, f'url(#{i3})', 'left:420px;top:-330px;'+sh, g3)}{flap(820, f'url(#{i1})', 'left:-270px;top:430px;'+sh, g1)}{flap(520, f'url(#{i2})', 'left:640px;top:520px;'+sh, g2)}
{flap(620, f'url(#{i3})', 'left:360px;top:900px;'+sh, g3)}{flap(330, f'url(#{i2})', 'left:-90px;top:1060px;'+sh, g2)}"""
COL = "76px 1fr 126px 186px 206px"; W = 1080-2*X
css = f""".r{{position:absolute;left:{X}px;width:{W}px;height:{P}px;display:grid;grid-template-columns:{COL};align-items:center;color:{NAVY};padding-right:26px}}
.nm{{font:700 30px/{P}px Modam;padding-right:8px;white-space:nowrap}}.q{{font:400 25px Modam;text-align:center;opacity:.72}}.v{{font:700 36px/{P}px Modam;text-align:center}}.s{{color:#fff;font-weight:900}}
.ln{{position:absolute;left:{X+226}px;right:{X+30}px;height:1.500px;background:#021E4522}}"""
rows = "".join((f'<div class="ln" style="top:{Y0+i*P-1}px"></div>' if i else "")+f'<div class="r" style="top:{Y0+i*P}px">{flag(r["flag"], 50, "box-shadow:0 0 0 3px #ffffffcc,0 4px 10px #0b2a6a44")}<div class="nm">{r["name"]}</div><div class="q n">{r["qty"]}</div><div class="v n">{r["buy"]}</div><div class="v n s">{r["sell"]}</div></div>' for i, r in enumerate(RATES))
HY = Y0-74
fg = f"""<div class="a" style="right:{X+4}px;top:48px">{logo(300, NAVY, flap=False)}</div><div class="a" style="right:{X+4}px;top:156px;color:{NAVY};font:400 25px/1.4 Modam">{ORG}</div>
<div class="a" {gl("day")} style="left:{X}px;top:58px;height:96px;min-width:250px;border-radius:48px;padding:0 40px;text-align:center;color:{NAVY};font:900 42px/{92 if not DATE else 56}px Modam">{DAY}{f'<div style="font:700 23px/22px Modam">{DATE}</div>' if DATE else ''}</div>
<div class="a" style="left:0;right:0;top:228px;text-align:center;color:{NAVY};font:900 38px/1.5 Modam">{TITLE}</div>
<div class="a" {gl("sheet")} style="left:{X}px;width:{W}px;top:{HY-20}px;height:{10*P+74+44}px;border-radius:52px"></div>
<div class="a" {gl("lens")} style="left:{X+16}px;width:190px;top:{HY-4}px;height:{10*P+74+12}px;border-radius:38px"></div>
<div class="r" style="top:{HY+4}px;height:62px;font:700 27px/62px Modam"><i></i><div style="padding-right:8px">اسعار</div><div style="text-align:center">اندازه</div><div style="text-align:center">پېر</div><div style="text-align:center;color:#fff">پلور</div></div>
<div class="ln" style="top:{Y0-3}px;height:2px;background:#021E4544"></div>{rows}
<div class="a" style="left:{X+6}px;right:{X+6}px;top:{Y0+10*P+44}px;height:92px;display:flex;align-items:center;justify-content:center"><div {gl("foot")} style="height:100px;border-radius:50px;padding:0 44px;display:flex;align-items:center;gap:22px;direction:ltr;color:{NAVY}"><div style="background:#fff;border-radius:14px;padding:7px">{qr(70, NAVY)}</div><div style="font:700 28px Modam">{SITE}</div><i style="width:2px;height:40px;background:#021E4533"></i><div style="font:400 25px Modam">{HANDLE}</div>{social(25, NAVY, 13)}</div></div>"""
Wt = (248, 251, 255); SC = (.30, .46, .86)
styles = {"calm": .20, "sheet": dict(blur=12, bezel=36, bend=120, tint=Wt, a=.50, sat=1.6, shadow=.26, drop=22, sheen=.12, disp=.14, rim=1.25, edge=.8, line=.42, shc=SC), "lens": dict(blur=5, bezel=24, bend=40, tint=(255, 134, 0), a=.90, sat=1.3, shadow=.17, drop=9, sheen=.2, edge=.06, line=.34, linec=(.93, .62, .30), rim=1.5, shc=(.95, .62, .30)),
          "day": dict(blur=8, bezel=26, bend=60, tint=Wt, a=.34, shadow=.26, drop=12, disp=.14, rim=1.25, edge=.8, line=.42, shc=SC), "foot": dict(blur=10, bezel=26, bend=64, tint=Wt, a=.44, shadow=.26, drop=12, disp=.14, rim=1.25, edge=.8, line=.42, shc=SC)}
if __name__ == "__main__": render("2-glass-light", css, bg, fg, styles)
