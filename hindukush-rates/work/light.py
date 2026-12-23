"""Shared pieces of the light series."""
from common import *
import glass
ink = NAVY; WT = (248, 251, 255); SC = (.30, .46, .86)                    # paper white, blue-tinted shadow
sty = lambda **k: {**dict(blur=14, bezel=26, bend=70, tint=WT, a=.60, sat=1.45, shadow=.30, drop=14, sheen=.12, disp=.10, rim=1.25, shc=SC, edge=.80, line=.42), **k}
orange = lambda **k: sty(**{**dict(blur=5, bezel=22, bend=40, tint=(255, 132, 0), a=.92, sat=1.2, shadow=.30, drop=8, sheen=.20, edge=.06, line=.34, linec=(.93, .62, .30), rim=1.5, shc=(.95, .62, .30)), **k})
navy = lambda **k: sty(**{**dict(blur=6, bezel=22, bend=40, tint=(18, 52, 128), a=.90, sat=1.2, shadow=.34, drop=9, sheen=.20, edge=.12, line=.20, rim=1.5), **k})
def photo(n):
    import subprocess, sys
    p = HTML/f"bg-{n}.png"
    if not p.exists(): subprocess.run([sys.executable, str(R/"work/backgrounds.py"), n], check=True)
    return f'<img src="{p.as_uri()}" style="position:absolute;inset:0;width:1080px;height:1350px">'
def date(px, style=""): return f'<div style="font:700 {px}px/1.1 Modam;{style}">{DATE}</div>' if DATE else ""
def brand(w, right=56, top=48): return f'<div class="a" style="right:{right}px;top:{top}px">{logo(w, ink, flap=False)}</div><div class="a" style="right:{right}px;top:{top+w*.36:.0f}px;color:{ink};font:400 {w*.083:.1f}px/1.4 Modam">{ORG}</div>'
def day(left=56, top=58, h=92, w=240, color=NAVY, s="day"): return f'<div class="a" {gl(s)} style="left:{left}px;top:{top}px;height:{h}px;min-width:{w}px;border-radius:{h/2}px;padding:0 38px;text-align:center;color:{color};font:900 40px/{h-4 if not DATE else h*.60:.0f}px Modam">{DAY}{date(22)}</div>'
def foot(bottom=28, h=92, s="foot"): return f'<div class="a" style="left:0;right:0;bottom:{bottom}px;display:flex;justify-content:center"><div {gl(s)} style="height:{h}px;border-radius:{h/2}px;padding:0 40px 0 26px;display:flex;align-items:center;gap:20px;direction:ltr;color:{ink}"><div style="background:#fff;border-radius:14px;padding:5px">{qr(h-20, NAVY, compact=True)}</div><div style="font:700 28px Modam">{SITE}</div><i style="width:2px;height:36px;background:#021E4533"></i><div style="font:400 25px Modam">{HANDLE}</div>{social(25, NAVY, 13)}</div></div>'
