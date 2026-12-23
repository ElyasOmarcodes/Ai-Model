"""Render every version from data.json (PNG + JPG + preview):  python3 build.py [1 ... 17]"""
import subprocess, sys, pathlib
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
R = pathlib.Path(__file__).resolve().parent; O = R/"output"
V = {"1": ("v1_glass_dark", "1-glass-dark"), "2": ("v2_glass_light", "2-glass-light"), "3": ("v3_widgets", "3-widgets"), "4": ("v4_broadcast", "4-broadcast"), "5": ("v5_press", "5-press"),
     "6": ("v6_light_peaks", "6-light-peaks"), "7": ("v7_light_silk", "7-light-silk"), "8": ("v8_light_orbs", "8-light-orbs"), "9": ("v9_light_reeded", "9-light-reeded"), "10": ("v10_light_brand", "10-light-brand"),
     "11": ("v11_minimal", "11-minimal"), "12": ("v12_newsmap", "12-news-map"), "13": ("v13_newspaper", "13-newspaper"), "14": ("v14_market", "14-market"), "15": ("v15_block", "15-block"), "16": ("v16_minimal_dark", "16-minimal-dark"), "17": ("v17_light_columns", "17-light-columns")}
miss = [w for w in ("Regular", "Bold", "Black") if not (R/"fonts"/f"Modam-{w}.ttf").exists()]
if miss: sys.exit("Missing fonts/Modam-"+", ".join(miss)+".ttf  (licensed font, not stored in this repository)")
def one(k):
    s, n = V[k]; subprocess.run([sys.executable, str(R/"work"/f"{s}.py")], check=True); Image.open(O/f"{n}.png").convert("RGB").save(O/f"{n}.jpg", quality=94, subsampling=0); print("ok", n, flush=True)
pick = sys.argv[1:] or list(V)
with ThreadPoolExecutor(4) as p: list(p.map(one, pick))
for out, keys in (("preview", "1 2 3 4 5"), ("preview-light", "2 6 7 8 9 10"), ("preview-news", "11 12 13 14 15 16")):
    names = [V[k][1] for k in keys.split()]
    if not set(keys.split()) & set(pick) or not all((O/f"{n}.jpg").exists() for n in names): continue
    w, h, g = 760, 950, 50; S = Image.new("RGB", (w*3+g*4, h*2+g*3), (232, 236, 244)); last = len(names)-3
    for i, n in enumerate(names):
        r, c = divmod(i, 3); S.paste(Image.open(O/f"{n}.jpg").resize((w, h), Image.LANCZOS), (g+c*(w+g)+(r and (3-last)*(w+g)//2), g+r*(h+g)))
    S.save(O/f"{out}.jpg", quality=92)
