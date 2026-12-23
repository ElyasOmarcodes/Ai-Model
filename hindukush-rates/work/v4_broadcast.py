"""Version 4: television graphics. Slanted slabs cut at the brand's angle."""
from common import *
X, Y0, P, H = 58, 424, 76, 66; K = "skewX(-18deg)"; UK = "skewX(18deg)"
i1, g1 = grad([(0, "#2B53AB"), (1, "#0B1F5E")], 0, 0, 1, 1); i2, g2 = grad([(0, OR2), (1, "#F07800")], 0, 0, 1, 1)
bg = f"""<div class="a" style="inset:0;background:radial-gradient(1000px 760px at 50% 24%,#0F3E8E 0,transparent 72%),linear-gradient({NAVY},{DEEP})"></div>
{"".join(f'<div class="a" style="left:{x}px;top:-100px;width:{w}px;height:1600px;transform:{K};background:linear-gradient(#5C8CFF{o},transparent 78%)"></div>' for x, w, o in [(-120, 210, "26"), (150, 60, "1c"), (420, 330, "1a"), (800, 90, "26"), (930, 260, "18")])}
<div class="a" style="inset:0;background:radial-gradient(circle,#9DBBFF 1.300px,transparent 1.700px) 0 0/15px 15px;opacity:.20;-webkit-mask:linear-gradient(#000,transparent 46%)"></div>
{flap(640, f'url(#{i1})', 'left:-330px;top:930px;opacity:.75', g1)}{flap(420, f'url(#{i1})', 'left:850px;top:1010px;opacity:.6', g1)}"""
gloss = "inset 0 2px 0 #ffffff59,inset 0 -3px 0 #0000002e,0 10px 20px #00081f73"
css = f""".sl{{position:absolute;height:{H}px;transform:{K};border-radius:9px;overflow:hidden;box-shadow:{gloss};display:grid;place-items:center}}.u{{transform:{UK}}}
.nv{{background:linear-gradient(#2C56B4,#173784)}}.wh{{background:linear-gradient(#fff,#DCE6FA);color:{NAVY}}}.or{{background:linear-gradient({OR2},{OR1});color:{NAVY}}}.v{{font:900 38px/{H}px Modam}}"""
FX, SW, BW = 1080-X-86, 196, 186; BX = X+SW+8; QX = BX+BW+8
def row(i, r):
    y = Y0+i*P
    return (f'<div class="a" style="left:0;top:{y}px;width:1080px;height:{H}px"><div class="sl" style="left:{FX}px;width:86px;background:linear-gradient(#fff,#DCE6FA)"><div class="u">{flag(r["flag"], 50, "box-shadow:0 0 0 2px #021E4526,0 3px 8px #021E4555")}</div></div>'
            f'<div class="sl nv" style="left:{QX}px;width:{FX-QX-8}px"></div><div class="a" style="right:{1080-FX+34}px;top:0;font:700 31px/{H}px Modam;color:#fff;white-space:nowrap;text-shadow:0 2px 4px #0006">{r["name"]}</div><div class="a n" style="left:{QX+22}px;width:90px;text-align:center;font:400 25px/{H}px Modam;color:#C9D8FF">{r["qty"]}</div>'
            f'<div class="sl wh" style="left:{BX}px;width:{BW}px"><div class="u v n">{r["buy"]}</div></div><div class="sl or" style="left:{X}px;width:{SW}px"><div class="u v n">{r["sell"]}</div></div></div>')
hd = lambda x, w, t: f'<div class="a" style="left:{x}px;width:{w}px;top:{Y0-52}px;color:#fff;font:700 25px/44px Modam">{th(t, 28, 8, bg=("#ffffff2e", "#ffffff14") if t[0] in ("coins", "stack") else None)}</div>'
fg = f"""<div class="a" style="right:{X-8}px;top:40px">{logo(330, flap=False)}</div><div class="a" style="right:{X-6}px;top:157px;color:#fff;font:400 26px/1.4 Modam">{ORG}</div>
<div class="sl or" style="left:{X+12}px;top:60px;width:300px;height:108px;border-radius:12px"><div class="u" style="font:900 {52 if not DATE else 44}px/{100 if not DATE else 56}px Modam;height:108px">{daybox(47, 50, 25)}</div></div>
<div class="sl nv" style="left:{X+318}px;top:60px;width:18px;height:108px;border-radius:5px"></div><div class="sl wh" style="left:{X+342}px;top:60px;width:9px;height:108px;border-radius:4px"></div>
<div class="sl wh" style="left:{X+44}px;right:{X}px;top:240px;height:92px;border-radius:11px"><div class="u" style="font:900 36px/86px Modam">{TITLE}</div></div><div class="sl or" style="left:{X+10}px;top:240px;width:26px;height:92px;border-radius:7px"></div>
{hd(X-8, SW, SELL)}{hd(BX-8, BW, BUY)}{hd(QX+2, 130, QTY)}<div class="a" style="right:{1080-FX+34}px;top:{Y0-52}px;color:#fff;font:700 25px/44px Modam">{th(CUR, 30, 8)}</div>
{"".join(row(i, r) for i, r in enumerate(RATES))}
<div class="a" style="left:0;right:0;bottom:0;height:128px;background:linear-gradient(90deg,{OR1},{OR2})"></div><div class="a" style="left:0;right:0;bottom:128px;height:5px;background:#fff"></div>
<div class="a" style="left:{X}px;right:{X}px;bottom:0;height:128px;display:flex;align-items:center;gap:26px;direction:ltr;color:{NAVY}"><div style="background:#fff;border-radius:12px;padding:9px">{qr(78, NAVY)}</div><div style="font:900 37px Modam">{SITE}</div><div style="flex:1"></div><div style="font:700 28px Modam">{HANDLE}</div>{social(30, NAVY, 15)}</div>"""
if __name__ == "__main__": render("4-broadcast", css, bg, fg)
