"""Real mountains for the maps: elevation -> news_card/assets/relief/REGION.webp

    python tools/build_relief.py FOLDER_FOR_THE_TILES
    python tools/build_relief.py FOLDER_FOR_THE_TILES large      -> news_card/assets/large/: twice as large, for maps that fill the card

The tiles come from the public Terrain Tiles (AWS open data; for these zoom levels SRTM, GMTED2010 and ETOPO1, public domain).
Each picture has the projection of its map: light and shade of the slopes, the light from the upper left; flat land is a middle grey (128).
REGION-high.webp, half as large, holds the heights: 0 = sea, 255 = 6000 m and more. The land around a region is on the picture, too.
relief.json tells where the picture lies in the units of news_card/maps.py. Needs numpy and opencv."""
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from math import floor, pi
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from news_card.maps import CENTRE, atlas, project  # noqa: E402

LARGE = "large" in sys.argv[2:]
DATA = atlas(LARGE)
TILES, OUT = Path(sys.argv[1]), Path(__file__).resolve().parents[1]/"news_card"/"assets"/("large" if LARGE else "relief")
URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{}/{}/{}.png"
WIDE = 3000 if LARGE else 1500                              # width of a picture
MORE = .7, .6, .7, 1.15                                     # so much is seen to the left, above, to the right and below a region, in parts of its longer side
ZOOM = {"afghanistan": 7, "middle_east": 6, "asia": 4, "europe": 5, "africa": 4, "america": 4, "world": 4}
if LARGE:
    ZOOM = {**ZOOM, "afghanistan": 8, "asia": 5, "africa": 5, "america": 5, "world": 5}
STRONG = {"afghanistan": .2, "middle_east": .145, "asia": .145, "europe": .125, "africa": .135, "america": .15, "world": .135}     # spread of light and shade on a card


def tile(z, x, y):
    file = TILES/f"{z}-{x}-{y}.png"
    if not file.exists():
        file.write_bytes(urllib.request.urlopen(URL.format(z, x % 2**z, y), timeout=60).read())
    p = cv2.imread(str(file)).astype(np.float32)
    return p[..., 2]*256+p[..., 1]+p[..., 0]/256-32768


def degrees(x, y, centre):
    """the way back from the map to longitude and latitude; y runs down"""
    y = -y
    if centre is None:                                      # Equal Earth
        a, b, c, d = 1.340264, -.081106, .000893, .003796
        t = y/a
        for _ in range(12):
            t = t-(d*t**9+c*t**7+b*t**3+a*t-y)/(9*d*t**8+7*c*t**6+3*b*t**2+a)
        lon = np.sqrt(3)*x*(9*d*t**8+7*c*t**6+3*b*t**2+a)/(2*np.cos(t))
        return np.degrees(lon), np.degrees(np.arcsin(np.clip(2*np.sin(t)/np.sqrt(3), -1, 1)))
    l0, p0 = np.radians(centre)
    r = np.maximum(np.hypot(x, y), 1e-9)
    c = 2*np.arcsin(np.clip(r/2, 0, 1))
    lat = np.arcsin(np.clip(np.cos(c)*np.sin(p0)+y*np.sin(c)*np.cos(p0)/r, -1, 1))
    return np.degrees(l0+np.arctan2(x*np.sin(c), r*np.cos(p0)*np.cos(c)-y*np.sin(p0)*np.sin(c))), np.degrees(lat)


def mask(rings, centre, x0, y0, step, size):
    out = np.zeros(size, np.uint8)
    for r in rings:
        cv2.polylines(out, p := [np.int32([[(a-x0)/step, (b-y0)/step] for a, b in (project(r[i], r[i+1], centre) for i in range(0, len(r), 2))])], True, 255)
        cv2.fillPoly(out, p, 255)
    return out


def shade(gx, gy):
    """light and shade of slopes: .5 on flat land. The light comes from the north-west, a little also from both its sides"""
    out = np.zeros_like(gx)
    for turn, much in ((315, .62), (270, .19), (0, .19)):
        a = np.radians(turn)
        light = np.array([np.sin(a), -np.cos(a), 1.0])/np.sqrt(2)
        out += much*(-gx*light[0]-gy*light[1]+light[2])/np.sqrt(gx*gx+gy*gy+1)
    rest = 1/np.sqrt(2)
    return np.where(out > rest, .5+(out-rest)/(1-rest)*.5, .5-(rest-out)/rest*.5).astype(np.float32)


def build(region):
    centre, z = CENTRE.get(region), ZOOM[region]
    flat = [project(r[i], r[i+1], centre) for r in DATA["regions"][region] for i in range(0, len(r), 2)]
    (x0, x1), (y0, y1) = [(min(v), max(v)) for v in zip(*flat)]
    a, b, c, d = (m*max(x1-x0, y1-y0) for m in (MORE if region in DATA["around"] else [.01]*4))
    step, inner = (a+x1-x0+c)/WIDE, x1-x0
    x0, y0 = x0-a, y0-b
    high = round((y1+d-y0)/step)
    v, u = np.mgrid[0:high, 0:WIDE]
    lon, lat = degrees(x0+(u+.5)*step, y0+(v+.5)*step, centre)
    n = 2**z
    px = (lon+180)/360*n*256
    py = (1-np.arcsinh(np.tan(np.radians(np.clip(lat, -85, 85))))/pi)/2*n*256
    tx, ty = range(floor(px.min()/256), floor(px.max()/256)+1), range(max(0, floor(py.min()/256)), min(n-1, floor(py.max()/256))+1)
    with ThreadPoolExecutor(16) as pool:
        rows = list(pool.map(lambda t: tile(z, *t), [(x, y) for y in ty for x in tx]))
    big = np.vstack([np.hstack(rows[i*len(tx):(i+1)*len(tx)]) for i in range(len(ty))])
    much = step/(360/(n*256)*pi/180)                        # tile pixels per pixel of the picture: smooth before a reduction
    big = cv2.GaussianBlur(np.maximum(big, 0), (0, 0), max(.6, much*.45))
    h = cv2.remap(big, (px-tx[0]*256-.5).astype(np.float32), (py-ty[0]*256-.5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    region_only = mask(DATA["regions"][region], centre, x0, y0, step, h.shape)
    k = 400*step/inner                                      # a region is about 400 pixels wide on a card; there the relief shall be equally strong on all maps
    small = lambda a: cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    dy, dx = (g/(step*6371000) for g in np.gradient(h))
    low, top = .5, 200.
    for _ in range(18):                                     # how much the heights have to be raised for that
        steep = (low*top)**.5
        v = shade(dx*steep, dy*steep)
        low, top = (steep, top) if small(v)[small(region_only) > 200].std()*2 < STRONG[region] else (low, steep)
    land = mask(DATA["around"][region]["shape"] if region in DATA["around"] else DATA["regions"][region], centre, x0, y0, step, h.shape)
    v = .5+(v-.5)*cv2.GaussianBlur(cv2.dilate(land, np.ones((5, 5), np.uint8)), (0, 0), 1.2)/255.
    OUT.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUT/f"{region}.webp"), cv2.cvtColor((v.clip(0, 1)*255).astype(np.uint8), cv2.COLOR_GRAY2BGR), [cv2.IMWRITE_WEBP_QUALITY, 70 if LARGE else 74])
    low = cv2.resize((h/6000).clip(0, 1)*(land > 0), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(OUT/f"{region}-high.webp"), cv2.cvtColor((low*255).astype(np.uint8), cv2.COLOR_GRAY2BGR), [cv2.IMWRITE_WEBP_QUALITY, 80])
    print(region, v.shape, len(rows), "tiles", round(h.max()), "m, raised", round(steep, 1), (OUT/f"{region}.webp").stat().st_size//1024, "KB", flush=True)
    return {"x": x0, "y": y0, "step": step}


if __name__ == "__main__":
    TILES.mkdir(parents=True, exist_ok=True)
    names = [n for n in sys.argv[2:] if n != "large"] or list(ZOOM)
    with ThreadPoolExecutor(2 if LARGE else 3) as pool:
        data = dict(zip(names, pool.map(build, names)))
    old = json.loads((OUT/"relief.json").read_text()) if (OUT/"relief.json").exists() else {}
    (OUT/"relief.json").write_text(json.dumps({**old, **data}, indent=1))
