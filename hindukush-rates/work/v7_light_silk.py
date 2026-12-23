"""Light 2: silk folds; two columns of glass cards."""
from light import *
M, G = 48, 18; CW, CH, Y0 = (1080-2*M-G)/2, 172, 288
def card(i, r):
    x = 1080-M-CW-(i % 2)*(CW+G); y = Y0+(i//2)*(CH+15); f = 37 if len(r["buy"]) > 5 else 41
    pane = lambda s, l, h, v, col: f'<div class="a" {gl(s)} style="left:{l}px;bottom:16px;width:{(CW-32-12)/2:.1f}px;height:70px;border-radius:26px;display:flex;align-items:center;justify-content:space-between;padding:0 17px 0 20px;color:{col}"><span style="display:flex;flex-direction:column;align-items:center;gap:1px;font:700 18px/1.15 Modam">{ic(h[0], 29, "currentColor", "fill")}{h[1]}</span><span class="n" style="font:900 {f}px/70px Modam">{v}</span></div>'
    return f"""<div class="a" {gl("card")} style="left:{x}px;top:{y}px;width:{CW}px;height:{CH}px;border-radius:40px;color:{NAVY}"><div class="a" style="right:22px;top:16px">{flag(r["flag"], 58, "box-shadow:0 0 0 3px #fffc,0 4px 10px #0b2a6a44")}</div>
<div class="a" style="right:96px;top:14px;font:700 31px/60px Modam;white-space:nowrap">{r["name"]}</div><div class="a" style="left:22px;top:16px;height:56px;display:flex;align-items:center;gap:7px;font:700 22px Modam;opacity:.8">{ic("stack", 26, "currentColor", "fill")}<span style="font-weight:400">اندازه</span><span class="n">{r["qty"]}</span></div>
{pane("buy", 16+(CW-32-12)/2+12, BUY, r["buy"], NAVY)}{pane("sell", 16, SELL, r["sell"], "#fff")}</div>"""
fg = f"""{brand(290, M+6, 44)}{day(M, 54)}<div class="a" style="left:0;right:0;top:204px;text-align:center;color:{NAVY};font:900 38px/1.5 Modam">{TITLE}</div>{"".join(card(i, r) for i, r in enumerate(RATES))}{foot(22, 88)}"""
if __name__ == "__main__": render("7-light-silk", "", photo("silk"), fg, {"body": 1, "calm": 0.24, "card": sty(blur=9, bezel=34, bend=112, a=.42, disp=.06, drop=13), "buy": sty(blur=4, bezel=16, bend=30, a=.46, shadow=.18, drop=4), "sell": orange(bezel=16, shadow=.20, drop=4), "day": sty(blur=8, a=.32, disp=.06), "foot": sty(blur=9, a=.42, disp=.06)})
