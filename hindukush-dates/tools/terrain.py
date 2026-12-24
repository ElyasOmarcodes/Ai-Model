"""The mountains of the film: heights of the Hindu Kush around Noshaq and Tirich Mir -> standalone/date_card/assets/terrain.png
Two maps lie one above the other in the picture, 16 bits per point (red = high byte, green = low byte):
near   34 km across, a point every 60 m, once in detail and once as smooth as the contour lines of the card
far    the land around it, a point every 240 m
terrain.json holds their places, and the contour line of 5700 m round Noshaq, which becomes the stroke of the weekday
python tools/terrain.py      needs numpy, opencv, contourpy and work/cache/elevation.npy (made by work/peaks.py)"""
import json
from pathlib import Path

import contourpy
import cv2
import numpy as np
from drawings import heights

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT/"standalone/date_card/assets"
RES, MIDDLE = 30.77, (1700, 2450)                           # metres per point of the elevation map; the point in the middle of the card
LOW, HIGH = 1500, 7800                                      # metres at 0 and at 65535


def cut(h, x, y, step, nx, ny, sigma):
    """nx x ny heights every `step` metres, the first one x metres east and y metres south of the middle; sigma in metres"""
    soft = cv2.GaussianBlur(h, (0, 0), sigma/RES)
    k = step/RES
    m = np.float32([[k, 0, MIDDLE[0]+x/RES], [0, k, MIDDLE[1]+y/RES]])
    return cv2.warpAffine(soft, m, (nx, ny), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)


def packed(h):
    v = np.clip(np.round((h-LOW)/(HIGH-LOW)*65535), 0, 65535).astype(np.uint16)
    return np.dstack([np.zeros_like(v, np.uint8), (v & 255).astype(np.uint8), (v >> 8).astype(np.uint8)])       # b g r


def route(level=5700, start=(279, 290), stop=(946, 338), n=420):
    """the part of one contour line between two places of the card, as n points at equal distances"""
    h = heights(*MIDDLE, 30, 800, 5.4)                      # the same heights as the lines of the card
    lines = [p*1080/799 for p in contourpy.contour_generator(z=h).lines(level)]
    far = lambda p, at: np.hypot(*(p-at).T)
    p = min(lines, key=lambda p: far(p, start).min()+far(p, stop).min())
    i, j = far(p, start).argmin(), far(p, stop).argmin()
    p = p[i:j+1] if i < j else p[j:i+1][::-1]
    way = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    at = np.linspace(0, way[-1], n)
    return np.round(np.stack([np.interp(at, way, p[:, k]) for k in (0, 1)], 1), 1).tolist()


if __name__ == "__main__":
    h = np.load(ROOT/"work/cache/elevation.npy")
    near = dict(x=-17040, y=-21000, step=60, nx=569, ny=601)
    far = dict(x=-52080, y=-75000, step=240, nx=425, ny=471)
    parts = [cut(h, **near, sigma=52), cut(h, **near, sigma=207), cut(h, **far, sigma=230)]
    wide = max(p.shape[1] for p in parts)
    sheet = np.vstack([cv2.copyMakeBorder(packed(p), 0, 0, 0, wide-p.shape[1], cv2.BORDER_CONSTANT) for p in parts])
    cv2.imwrite(str(OUT/"terrain.png"), sheet, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    (OUT/"terrain.json").write_text(json.dumps({"low": LOW, "high": HIGH, "near": near, "far": far, "level": 5700, "route": route()}, separators=(",", ":")))
    print(sheet.shape, (OUT/"terrain.png").stat().st_size)
