"""Render every version from data.json (PNG + JPG + preview):  python3 build.py [1 2 3 4 5]"""
import subprocess, sys, pathlib
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
R = pathlib.Path(__file__).resolve().parent; O = R/"output"
V = {"1": ("v1_glass_dark", "1-glass-dark"), "2": ("v2_glass_light", "2-glass-light"), "3": ("v3_widgets", "3-widgets"), "4": ("v4_broadcast", "4-broadcast"), "5": ("v5_press", "5-press")}
miss = [w for w in ("Regular", "Bold", "Black") if not (R/"fonts"/f"Modam-{w}.ttf").exists()]
if miss: sys.exit("Missing fonts/Modam-"+", ".join(miss)+".ttf  (licensed font, not stored in this repository)")
def one(k):
    s, n = V[k]; subprocess.run([sys.executable, str(R/"work"/f"{s}.py")], check=True); Image.open(O/f"{n}.png").convert("RGB").save(O/f"{n}.jpg", quality=94, subsampling=0); print("ok", n, flush=True)
pick = sys.argv[1:] or list(V)
with ThreadPoolExecutor(3) as p: list(p.map(one, pick))
if len(pick) == 5:
    w, h, g = 760, 950, 50; S = Image.new("RGB", (w*3+g*4, h*2+g*3), (232, 236, 244))
    for i, (_, n) in enumerate(V.values()):
        r, c = divmod(i, 3); S.paste(Image.open(O/f"{n}.png").convert("RGB").resize((w, h), Image.LANCZOS), (g+c*(w+g)+(r and (w+g)//2), g+r*(h+g)))
    S.save(O/"preview.jpg", quality=92)
