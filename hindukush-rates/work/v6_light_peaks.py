"""Light 1: snow ridges and sun; every currency is a string of glass drops."""
from light import *
X, Y0, P, H = 48, 456, 77, 67; SW, BW = 190, 180; hd = lambda l, w, t: f'<div class="a" style="left:{l}px;width:{w}px;top:{Y0-50}px;display:flex;justify-content:center;font:700 26px/44px Modam;color:{NAVY}">{th(t, 29, 8)}</div>'
def row(i, r):
    y = Y0+i*P; L = X+SW+BW+16
    return f"""<div class="a" {gl("row", f"r{i}")} style="right:{X}px;top:{y}px;width:{H}px;height:{H}px;border-radius:50%;display:grid;place-items:center">{flag(r["flag"], 52)}</div>
<div class="a" {gl("row", f"r{i}")} style="left:{L}px;right:{X+H+5}px;top:{y}px;height:{H}px;border-radius:35px;color:{NAVY}"><div class="a" style="right:26px;font:700 31px/{H-2}px Modam;white-space:nowrap">{r["name"]}</div><div class="a n" style="left:26px;width:86px;text-align:center;font:400 25px/{H}px Modam;opacity:.75">{r["qty"]}</div></div>
<div class="a n" {gl("row")} style="left:{X+SW+8}px;top:{y}px;width:{BW}px;height:{H}px;border-radius:35px;text-align:center;font:700 37px/{H}px Modam;color:{NAVY}">{r["buy"]}</div>
<div class="a n" {gl("sell")} style="left:{X}px;top:{y}px;width:{SW}px;height:{H}px;border-radius:35px;text-align:center;font:900 37px/{H}px Modam;color:#fff">{r["sell"]}</div>"""
fg = f"""{brand(280, X+6, 38)}{day(X, 46)}
<div class="a" {gl("row")} style="left:{X}px;right:{X}px;top:332px;height:70px;border-radius:35px;text-align:center;color:{NAVY};font:900 36px/61px Modam">{TITLE}</div>{hd(X, SW, SELL)}{hd(X+SW+8, BW, BUY)}{hd(X+SW+BW+20, 130, QTY)}<div class="a" style="right:{X+H+31}px;top:{Y0-50}px;font:700 26px/44px Modam;color:{NAVY}">{th(CUR, 29, 8)}</div>
{"".join(row(i, r) for i, r in enumerate(RATES))}{foot(18, 80)}"""
if __name__ == "__main__": render("6-light-peaks", "", photo("peaks"), fg, {"body": 1, "calm": 0.2, "row": sty(blur=7, bezel=23, bend=74, a=.44, disp=.06, k=26, drop=8), "sell": orange(), "day": sty(blur=8, a=.32, disp=.06), "foot": sty(blur=8, a=.42, disp=.06)})
