"""python work/pack.py RENDER_DIR -> blocks/<scene>.webp (cut to its content) and blocks/blocks.json (where the solid part lies)"""
import json, pathlib, sys
import cv2, numpy as np
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).resolve().parent.parent / "blocks"
out.mkdir(exist_ok=True); info = {}
def box(m): y, x = np.where(m); return x.min(), y.min(), x.max() + 1, y.max() + 1
for f in sorted(src.glob("*.png")):
    a = cv2.imread(str(f), -1); al = a[..., 3].astype(np.float32); h, w = al.shape
    solid = box(al > 235)                                              # pieces only, without the shadow
    # the soft shadow must reach nothing at the border of the picture
    def ramp(n): t = np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / (n * .16), 0, 1); return t * t * (3 - 2 * t)
    edge = np.minimum(ramp(h)[:, None], ramp(w)[None]); inside = np.zeros((h, w), bool); inside[solid[1]:solid[3], solid[0]:solid[2]] = True
    al = np.where(al > 235, al, np.clip(al - 3, 0, None) * edge)
    a[..., 3] = al.astype(np.uint8); x0, y0, x1, y1 = box(a[..., 3] > 2); a = a[y0:y1, x0:x1]
    cv2.imwrite(str(out / f"{f.stem}.webp"), a, [cv2.IMWRITE_WEBP_QUALITY, 92])
    info[f.stem] = dict(w=int(x1 - x0), h=int(y1 - y0), solid=[int(solid[0] - x0), int(solid[1] - y0), int(solid[2] - x0), int(solid[3] - y0)])
(out / "blocks.json").write_text(json.dumps(info, indent=1)); print(len(info), "scenes")
