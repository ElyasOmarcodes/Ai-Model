"""Elevation of the Hindu Kush -> news_card/assets/ridge.json: how the mountains look from Ishkashim towards Noshaq

    python tools/build_ridge.py elevation.npy

elevation.npy: metres, 71.3-72.4 E (3328 columns) and 36-37 N (3840 rows, the first in the north), as made for the date cards
from the public Terrain Tiles (AWS). Needs numpy and opencv."""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

OUT = Path(__file__).resolve().parents[1]/"news_card"/"assets"/"ridge.json"
METRES, RADIUS = 30.77, 6371000*1.15                        # of one point; of the Earth, with the bending of light
VIEW = dict(lat=36.72, lon=71.62, up=2200, look=150, width=76)              # above Ishkashim, looking south-southeast
RANGES = ((800, 12000), (12000, 26000), (26000, 80000))     # near, middle and far mountains, in metres
POINTS = 700


def skylines(ground, lat, lon, up, look, width):
    row, col = (37-lat)*3840, (lon-71.3)/1.1*3328
    eye = ground[int(row), int(col)]+up
    turn = np.radians(look+np.linspace(-width/2, width/2, POINTS))
    far = np.arange(800, 80000, 40.)[:, None]
    r, c = row-np.cos(turn)*far/METRES, col+np.sin(turn)*far/METRES
    inside = (r >= 0) & (r < 3839) & (c >= 0) & (c < 3327)
    z = cv2.remap(ground, np.clip(c, 0, 3327).astype(np.float32), np.clip(r, 0, 3839).astype(np.float32), cv2.INTER_LINEAR)
    height = np.where(inside, (z-eye-far*far/(2*RADIUS))/far, -1)
    return [np.where((far >= a) & (far < b), height, -1).max(0)/np.radians(width) for a, b in RANGES]


lines = skylines(np.load(sys.argv[1]), **VIEW)
top = max(line.max() for line in lines)
data = {name: [round(float(top-v), 5) for v in line] for name, line in zip(("near", "middle", "far"), lines)}
OUT.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")   # depth below the highest summit, in widths of the picture
print({k: (min(v), max(v)) for k, v in data.items()}, OUT.stat().st_size//1024, "KB")
