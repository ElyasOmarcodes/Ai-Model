"""Version 13: the economy page of a printed newspaper. Masthead, double rules, two columns, an engraved Hindu Kush."""
from common import *
import numpy as np
X, I, PAPER = 60, "#0B2146", "#F8F6F0"; W = 1080-2*X; CW = (W-56)/2; Y0, P = 640, 112
def engraving(w, h):
    """ridge lines, front to back, each hiding the one behind"""
    rng = np.random.default_rng(11); xs = np.linspace(0, w, 420); o = ""; peaks = [(.16, .62, .10), (.36, 1.0, .13), (.55, .72, .09), (.74, .90, .12), (.93, .55, .10)]
    rough = sum(np.interp(xs/w, np.linspace(0, 1, n), rng.uniform(-1, 1, n))*a for n, a in ((22, .10), (50, .06), (120, .028)))
    env = np.max([a*np.clip(1-abs(xs/w-c)/s, 0, 1)**1.15 for c, a, s in peaks], 0)+rough*.8*np.clip(np.max([a*np.clip(1-abs(xs/w-c)/(s*1.5), 0, 1) for c, a, s in peaks], 0)*1.6, .12, 1)
    N = 30
    for j in range(N):
        t = j/(N-1); base = h*(.62+.38*t); amp = h*.60*(1-t)**1.25; y = base-amp*np.interp(xs+rng.uniform(-3, 3)+t*46*np.sin(xs/w*9), xs, env)-1.6*np.sin(xs/19+j)*t
        pts = "L".join(f"{a:.1f} {b:.1f}" for a, b in zip(xs, y)); o += f'<path d="M{pts}L{w} {h+6}L0 {h+6}Z" fill="{PAPER}"/><path d="M{pts}" fill="none" stroke="{I}" stroke-width="{1.1+1.5*(1-t):.2f}" stroke-linejoin="round"/>'
    return f'<svg class="a" width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="left:{X}px;top:392px"><circle cx="{w*.255:.0f}" cy="{h*.36:.0f}" r="{h*.21:.0f}" fill="{OR1}"/>{o}</svg>'
def entry(i, r):
    c, w = divmod(i, 5); L = 1080-X-CW if c == 0 else X; y = Y0+w*P
    v = lambda t, k, col: f'<div style="display:flex;align-items:baseline;gap:9px"><span style="display:flex;align-items:center;gap:5px;font:400 20px Modam;color:{col}">{ic(t[0], 21, col, "fill")}{t[1]}</span><span class="n" style="font:900 36px/1.2 Modam;color:{col}">{r[k]}</span></div>'
    return f"""<div class="a" style="left:{L}px;width:{CW}px;top:{y}px;height:{P}px;color:{I};{"border-top:1.500px solid #0B214655" if w else ""}"><div style="display:flex;align-items:center;gap:13px;margin-top:12px">{flag(r["flag"], 38, "box-shadow:0 0 0 1.500px "+I)}<span style="font:700 28px/1.3 Modam;flex:1;white-space:nowrap">{r["name"]}</span><span style="font:400 20px Modam;opacity:.8">اندازه <b class="n">{r["qty"]}</b></span></div><div style="display:flex;justify-content:space-between;margin-top:2px;padding-right:51px">{v(BUY, "buy", I)}{v(SELL, "sell", "#C95200")}</div></div>"""
rule = lambda y, h=2: f'<div class="a" style="left:{X}px;right:{X}px;top:{y}px;height:{h}px;background:{I}"></div>'
bg = f'<div class="a" style="inset:0;background:{PAPER}"></div>{engraving(W, 176)}'
fg = f"""<div class="a" style="left:0;right:0;top:40px;display:flex;justify-content:center">{logo(430, I, flap=False)}</div>
{rule(200, 5)}{rule(209)}<div class="a" style="left:{X}px;right:{X}px;top:211px;height:58px;display:grid;grid-template-columns:1fr 1.3fr 1fr;align-items:center;color:{I};font:700 24px Modam"><div style="display:flex;align-items:center;gap:9px">{ic("calendar-dots", 28, I, "bold")}{DAY}{" · "+DATE if DATE else ""}</div><div style="text-align:center">{ORG}</div><div style="display:flex;align-items:center;gap:9px;direction:ltr">{ic("newspaper", 28, I, "bold")}اقتصاد</div></div>{rule(269)}
<div class="a" style="left:0;right:0;top:284px;text-align:center;color:{I};font:900 66px/1.45 Modam;white-space:nowrap">د نن ورځې د اسعارو نرخونه</div>
{rule(568, 2)}<div class="a" style="left:0;right:0;top:571px;text-align:center;color:{I};font:700 28px/54px Modam">{TITLE}</div>{rule(626, 4)}
{"".join(entry(i, r) for i, r in enumerate(RATES))}<div class="a" style="left:539px;width:1.500px;top:{Y0+8}px;height:{5*P-8}px;background:{I}"></div>
{rule(Y0+5*P+10, 2)}{rule(Y0+5*P+15, 5)}<div class="a" style="left:{X}px;right:{X}px;bottom:26px;height:92px;display:flex;align-items:center;gap:20px;direction:ltr;color:{I}">{qr(88, I, compact=True)}<div style="font:900 30px Modam">{SITE}</div><div style="flex:1"></div><div style="font:700 25px Modam">{HANDLE}</div>{social(26, I, 14)}</div>"""
if __name__ == "__main__": render("13-newspaper", "", bg, fg)
