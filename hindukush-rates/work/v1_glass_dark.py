"""Version 1: the current Hindukush table, rebuilt in dark liquid glass."""
from common import *
X, Y0, P, HR = 56, 470, 73, 63
i1, g1 = grad([(0, "#3C6BD0"), (.5, "#2347A0"), (1, "#0E1F5C")], 0, 0, 1, 1); i2, g2 = grad([(0, "#FFB92A"), (.45, "#FF8A00"), (1, "#C94A00")], 1, 0, 0, 1); i3, g3 = grad([(0, "#1B3D92"), (1, "#0A1B4C")], 0, 0, 1, 1)
bg = f"""<div class="a" style="inset:0;background:radial-gradient(900px 700px at 86% 6%,#0d3a86 0,transparent 70%),radial-gradient(900px 800px at 0 100%,#0a2c6b 0,transparent 70%),{NAVY}"></div>
{flap(1060, f'url(#{i1})', 'left:-560px;top:-130px;filter:drop-shadow(0 30px 60px #000a2888)', g1)}
{flap(760, f'url(#{i3})', 'left:690px;top:-60px;filter:drop-shadow(0 30px 60px #000a2888)', g3)}
{flap(700, f'url(#{i1})', 'left:-260px;top:900px;filter:drop-shadow(0 30px 70px #000a28aa)', g1)}
{flap(560, f'url(#{i2})', 'left:600px;top:640px;filter:drop-shadow(0 30px 60px #000a28aa)', g2)}
{flap(300, f'url(#{i3})', 'left:860px;top:1130px;filter:drop-shadow(0 24px 50px #000a28aa)', g3)}"""
COL = "1fr 130px 190px 196px"
css = f""".r{{position:absolute;left:{X}px;right:{X}px;height:{HR}px;color:#fff}}.g{{position:absolute;left:0;right:{HR+5}px;top:0;height:{HR}px;border-radius:{HR/2}px;display:grid;grid-template-columns:{COL};align-items:center}}
.nm{{font:700 29px/{HR}px Modam;padding-right:28px;white-space:nowrap}}.q{{font:400 24px Modam;text-align:center;opacity:.8}}.v{{font:700 34px/{HR}px Modam;text-align:center}}.s{{color:#FFC24A}}.fc{{position:absolute;right:0;top:0;width:{HR}px;height:{HR}px;border-radius:50%;display:grid;place-items:center}}"""
rows = "".join(f'<div class="r" style="top:{Y0+i*P}px"><div class="fc" {gl("row", f"r{i}")}>{flag(r["flag"], 45)}</div><div class="g" {gl("row", f"r{i}")}><div class="nm">{r["name"]}</div><div class="q n">{r["qty"]}</div><div class="v n">{r["buy"]}</div><div class="v n s">{r["sell"]}</div></div></div>' for i, r in enumerate(RATES))
fg = f"""<div class="a" style="left:0;right:0;top:-16px;display:flex;justify-content:center"><div style="transform:translateX(16px)">{logo(238)}</div></div>
<div class="a" style="left:0;right:0;top:153px;text-align:center;color:#fff;font:400 25px/1.4 Modam">{ORG}</div>
<div class="a" style="left:0;right:0;top:206px;display:flex;justify-content:center"><div {gl("day")} style="min-width:290px;height:72px;border-radius:36px;padding:0 44px;text-align:center;color:#fff;display:flex;align-items:center;justify-content:center;gap:14px;font:900 37px/70px Modam;text-shadow:0 1px 6px #7a320066">{ic("calendar-dots", 40)}{DAY}{f'<span style="font:700 25px Modam">{DATE}</span>' if DATE else ''}</div></div>
<div class="a" style="left:0;right:0;top:300px;text-align:center;color:#fff;font:700 34px/1.5 Modam">{TITLE}</div>
<div class="r" style="top:{Y0-P-14}px;height:66px"><div {gl("head")} class="g" style="right:0;height:66px;border-radius:33px;font:700 27px/64px Modam;color:#fff;grid-template-columns:{COL}"><div style="padding-right:98px">{th(CUR, 32, just="flex-start")}</div>{th(QTY, 28, 7)}{th(BUY, 32)}{th(SELL, 32)}</div></div>
{rows}
<div class="a" style="left:0;right:0;top:{Y0+10*P+9}px;display:flex;justify-content:center"><div {gl("foot")} style="height:104px;border-radius:32px;display:flex;align-items:center;gap:20px;padding:0 18px 0 34px;direction:ltr;color:#fff"><div style="background:#fff;border-radius:16px;padding:8px">{qr(62, NAVY)}</div><div><div style="font:700 25px/1.45 Modam">{SITE}</div><div style="display:flex;gap:14px;align-items:center;font:400 20px/1.4 Modam">{HANDLE}{social(20, "#FFC24A")}</div></div></div></div>"""
T = (3, 22, 58)
styles = {"row": dict(blur=9, bezel=19, bend=52, tint=T, a=.42, k=24, disp=.09, sheen=.10, shadow=.30, drop=9), "head": dict(blur=12, bezel=20, bend=54, tint=(196, 212, 240), a=.26, sheen=.16, shadow=.3, drop=10),
          "day": dict(blur=8, bezel=20, bend=44, tint=(255, 146, 8), a=.93, sheen=.24, shadow=.34, drop=12), "foot": dict(blur=11, bezel=22, bend=60, tint=T, a=.38, shadow=.3, drop=12)}
if __name__ == "__main__": render("1-glass-dark", css, bg, fg, styles)
