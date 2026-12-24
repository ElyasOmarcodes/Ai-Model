"""The line drawings of the date cards, computed once from real data -> standalone/date_card/assets/drawings.json
map    contour lines of the high Hindu Kush around Noshaq and Tirich Mir (needs work/cache/elevation.npy, made by work/peaks.py)
moon   the seas on the near side of the Moon in two depths (assets/data/moon.jpg, from the CGI Moon Kit of NASA)
earth  land as seen from above Kabul, with meridians and parallels (Natural Earth, 1:110m land)
python tools/drawings.py ne_110m_land.geojson      needs contourpy besides numpy and opencv"""
import json
import sys
from pathlib import Path

import contourpy
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
RES = 30.77                                                 # metres per point of the elevation map


def d(points, closed=False, nd=1, eps=.12):
    """polyline -> short path data (relative steps), thinned to eps"""
    q = np.asarray(points, np.float32)
    q = cv2.approxPolyDP(q.reshape(-1, 1, 2), eps, False).reshape(-1, 2).astype(float)
    k = 10**nd
    q = np.round(q*k).astype(int)
    f = (lambda v: f"{v/k:g}".replace("0.", ".", 1) if abs(v) < k else f"{v/k:g}")
    s, last = f"M{f(q[0][0])} {f(q[0][1])}l", q[0]
    for p in q[1:]:
        a, b = f(p[0]-last[0]), f(p[1]-last[1])
        s += (a if s[-1] == "l" or a[0] == "-" else " "+a)+(b if b[0] == "-" else " "+b)
        last = p
    return s+("z" if closed else "")


def heights(cx, cy, km, n, sigma):
    """square window, km wide, around the map point cx, cy, as n x n soft heights"""
    h = np.load(ROOT/"work/cache/elevation.npy")
    w = km*1000/RES
    m = np.float32([[w/n, 0, cx-w/2], [0, w/n, cy-w/2]])
    h = cv2.warpAffine(cv2.GaussianBlur(h, (0, 0), max(.8, w/n*.6)), m, (n, n), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    return cv2.GaussianBlur(h, (0, 0), sigma)


def contours(cx=1700, cy=2450, km=30, step=150, sigma=5.4, index=1050, shortest=70):
    n = 800
    h = heights(cx, cy, km, n, sigma)
    g = contourpy.contour_generator(z=h)
    fine, bold = "", ""
    for lv in range(int(h.min()//step+1)*step, int(h.max()), step):
        for p in g.lines(lv):
            q = p*1080/(n-1)
            if np.hypot(*np.diff(q, axis=0).T).sum() < shortest:
                continue
            part = d(q, bool(np.allclose(q[0], q[-1])))
            if lv % index:
                fine += part
            else:
                bold += part
    return {"fine": fine, "bold": bold}


def moon(n=900, sigma=9, shares=(.15, .34)):
    """near side as it is seen from the Earth, radius 100 around 0, 0: outlines of the dark seas in two depths"""
    v = (np.arange(n, dtype=np.float32)+.5)/n*2-1
    x, y = np.meshgrid(v, v)
    r = np.hypot(x, y)
    z = np.sqrt(np.clip(1-r*r, 1e-4, 1))
    lon, lat = np.arctan2(x, z), np.arcsin(np.clip(-y, -1, 1))
    tex = cv2.imread(str(ROOT/"assets/data/moon.jpg"), 0).astype(np.float32)/255
    H, W = tex.shape
    span = np.radians(W/4096*360)
    im = cv2.remap(tex, ((lon/span+.5)*W-.5).astype(np.float32), ((.5-lat/np.pi)*H-.5).astype(np.float32), cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    im = cv2.GaussianBlur(im, (0, 0), sigma)
    out = []
    for lv in np.quantile(im[r < .96], shares):
        g = contourpy.contour_generator(z=np.where(r > .985, 1, im), fill_type="OuterOffset")
        s = ""
        for pts, off in zip(*g.filled(-1, lv)):
            for a, b in zip(off[:-1], off[1:]):
                q = (pts[a:b]/(n-1)*2-1)*100
                if abs(cv2.contourArea(q.astype(np.float32))) > 14:
                    s += d(q, True, 1, .1)
        out.append(s)
    return {"seas": out}


def earth(src, lat0=34.5, lon0=69.2):
    """land seen from above Kabul, radius 100 around 0, 0 (orthographic)"""
    a, b = np.radians(lat0), np.radians(lon0)
    n, m = 940, 1.04
    v = ((np.arange(n)+.5)/n*2-1)*m
    X, Y = np.meshgrid(v, -v)
    r = np.hypot(X, Y)
    out = np.maximum(r/.9985, 1)                            # beyond the rim the coast simply runs on; the card cuts it with a circle
    X, Y = X/out, Y/out
    z = np.sqrt(np.clip(1-X*X-Y*Y, 0, 1))
    lat = np.arcsin(np.clip(z*np.sin(a)+Y*np.cos(a), -1, 1))
    lon = b+np.arctan2(X, z*np.cos(a)-Y*np.sin(a))
    k = 8                                                   # land mask, 8 points per degree
    mask = np.zeros((180*k, 360*k), np.uint8)
    for f in json.loads(Path(src).read_text())["features"]:
        q = f["geometry"]
        for poly in ([q["coordinates"]] if q["type"] == "Polygon" else q["coordinates"]):
            cv2.fillPoly(mask, [np.round((np.array(c)*[1, -1]+[180, 90])*k).astype(np.int32) for c in poly], 255)
    lon = (np.degrees(lon)+180) % 360
    im = cv2.remap(np.hstack([mask, mask[:, :8]]).astype(np.float32)/255, (lon*k).astype(np.float32), ((90-np.degrees(lat))*k).astype(np.float32), cv2.INTER_LINEAR)
    im = cv2.GaussianBlur(im.astype(np.float32), (0, 0), 3.2)
    s = ""
    g = contourpy.contour_generator(z=im, fill_type="OuterOffset")
    for pts, off in zip(*g.filled(.5, 9)):
        for i, j in zip(off[:-1], off[1:]):
            q = (pts[i:j]/(n-1)*2-1)*100*m
            if abs(cv2.contourArea(q.astype(np.float32))) > 10:
                s += d(q, True, 1, .12)
    # meridians and parallels every 30 degrees
    grid = ""
    for la, lo in [(np.linspace(-89, 89, 120), np.full(120, m)) for m in range(-180, 180, 30)]+[(np.full(240, p), np.linspace(-180, 180, 240)) for p in range(-60, 90, 30)]:
        la, lo = np.radians(la), np.radians(lo)-b
        x, y, w = np.cos(la)*np.sin(lo), np.cos(a)*np.sin(la)-np.sin(a)*np.cos(la)*np.cos(lo), np.sin(a)*np.sin(la)+np.cos(a)*np.cos(la)*np.cos(lo)
        on = w > 0
        i = 0
        while i < len(on):
            if on[i]:
                j = i
                while j < len(on) and on[j]:
                    j += 1
                if j-i > 2:
                    grid += d(np.stack([x[i:j], -y[i:j]], 1)*100, False, 1, .1)
                i = j
            i += 1
    return {"land": s, "grid": grid}


if __name__ == "__main__":
    out = ROOT/"standalone/date_card/assets/drawings.json"
    data = json.loads(out.read_text()) if out.exists() else {}
    data["map"] = contours()
    data["moon"] = moon()
    if len(sys.argv) > 1:
        data["earth"] = earth(sys.argv[1])
    out.write_text(json.dumps(data, separators=(",", ":")))
    print({k: len(json.dumps(v)) for k, v in data.items()})
