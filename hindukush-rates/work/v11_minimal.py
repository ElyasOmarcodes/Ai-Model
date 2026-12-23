"""Version 11: minimal. White, hairlines, light icons, one touch of orange."""
from common import *
X, Y0, P = 84, 448, 71; COL = "58px 1fr 120px 178px 178px"; G = "#7C8CA8"
rows = "".join(f'<div class="r" style="top:{Y0+i*P}px;{"border-top:1.500px solid #E4E9F2" if i else ""}">{flag(r["flag"], 42)}<div style="font:400 30px Modam;padding-right:14px;white-space:nowrap">{r["name"]}</div><div class="n e" style="font:400 24px Modam;color:{G}">{r["qty"]}</div><div class="n e" style="font:400 35px Modam">{r["buy"]}</div><div class="n e" style="font:700 35px Modam">{r["sell"]}</div></div>' for i, r in enumerate(RATES))
h = lambda t: f'<div style="display:flex;justify-content:flex-end;align-items:center;gap:9px">{ic(t[0], 29, NAVY, "light")}{t[1]}</div>'
css = f".r{{position:absolute;left:{X}px;right:{X}px;height:{P}px;display:grid;grid-template-columns:{COL};align-items:center;color:{NAVY}}}.e{{text-align:left}}"
fg = f"""<div class="a" style="right:{X}px;top:82px">{logo(236, NAVY, flap=False)}</div>
<div class="a" style="left:{X}px;top:82px;height:78px;color:{NAVY};direction:rtl">{daybox(36, 40, 23, "light", OR1)}</div>
<div class="a" style="right:{X}px;top:236px;font:400 38px/1.5 Modam;color:{NAVY}">د افغانیو پر وړاندې د نن ورځې</div><div class="a" style="right:{X}px;top:288px;font:900 38px/1.5 Modam;color:{NAVY}">د بهرنیو اسعارو پېر او پلور</div>
<div class="r" style="top:{Y0-66}px;height:50px;font:400 24px Modam"><i></i><div style="padding-right:14px;display:flex;align-items:center;gap:9px">{ic("coins", 29, NAVY, "light")}اسعار</div>{h(QTY)}{h(BUY)}{h(SELL)}</div>
<div class="a" style="left:{X}px;right:{X}px;top:{Y0-6}px;height:2.500px;background:{NAVY}"></div><div class="a" style="left:{X}px;width:140px;top:{Y0-8}px;height:6px;background:{OR1};border-radius:3px"></div>{rows}
<div class="a" style="left:{X}px;right:{X}px;bottom:52px;height:76px;display:flex;align-items:center;gap:20px;direction:ltr;color:{NAVY}">{qr(74, NAVY, compact=True)}<div style="font:700 26px/1.45 Modam">{SITE}<div style="font:400 22px/1.3 Modam;color:{G}">{HANDLE}</div></div><div style="flex:1"></div>{social(25, NAVY, 20)}</div>"""
if __name__ == "__main__": render("11-minimal", css, '<div class="a" style="inset:0;background:#fff"></div>', fg)
