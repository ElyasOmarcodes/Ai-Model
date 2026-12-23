"""The high Hindu Kush (Noshaq, Tirich Mir) as it looks from above the Wakhan valley, computed from real elevations.
Run once: python work/peaks.py [picture.webp]  ->  assets/data/peaks.webp (the sky is transparent)
Elevations: Terrain Tiles on AWS (Mapzen; SRTM, public domain, US Geological Survey). They have one point every 30 m,
so ridges and valleys are real; the small gullies between them are added by code, running down the real slopes."""
import math
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

import texture as tx

ROOT = Path(__file__).resolve().parent.parent
Z, X0, Y0, NX, NY = 12, 2859, 1594, 13, 15                  # tiles: 71.3 .. 72.4 E, 36.0 .. 37.0 N
RES = 30.77                                                 # metres per pixel


def elevations():
    f = ROOT/"work/cache/elevation.npy"
    if f.exists():
        return np.load(f)

    def tile(p):
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{X0+p[0]}/{Y0+p[1]}.png"
        im = cv2.imdecode(np.frombuffer(urllib.request.urlopen(url, timeout=60).read(), np.uint8), 1).astype(np.float32)
        return p, im[..., 2]*256+im[..., 1]+im[..., 0]/256-32768
    h = np.zeros((NY*256, NX*256), np.float32)
    with ThreadPoolExecutor(12) as ex:
        for (x, y), im in ex.map(tile, [(x, y) for y in range(NY) for x in range(NX)]):
            h[y*256:y*256+256, x*256:x*256+256] = im
    np.save(f, h)
    return h


def step(x, a, b):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def shadows(h, az, el):
    """1 where the low sun reaches the ground"""
    q = cv2.resize(h, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    m = np.float32([[1, 0, -math.sin(math.radians(az))], [0, 1, math.cos(math.radians(az))]])
    cur, top = q.copy(), np.full_like(q, -1e4)
    for _ in range(240):
        cur = cv2.warpAffine(cur, m, q.shape[::-1], flags=cv2.INTER_LINEAR, borderValue=-1e4)-2*RES*math.tan(math.radians(el))
        top = np.maximum(top, cur)
    return cv2.resize(np.clip((q-top)/22+.5, 0, 1), h.shape[::-1], interpolation=cv2.INTER_LINEAR)


def gullies(x, y, sx, sy, cell, seed):
    """cosine stripes across the slope (sx, sy), blended between jittered cells: the look of water-cut rock.
    x, y and cell in metres; returns the value (-1 .. 1) and its two derivatives per metre."""
    r = np.random.default_rng(seed).random((256, 256, 2), np.float32)*.5
    px, py = x/cell, y/cell
    ix, iy = np.floor(px), np.floor(py)
    fx, fy = px-ix, py-iy
    ix, iy = ix.astype(np.int32), iy.astype(np.int32)
    v, g, wt = (np.zeros_like(px) for _ in range(3))
    for i in range(-1, 3):
        for j in range(-1, 3):
            o = r[(iy+j) & 255, (ix+i) & 255]
            qx, qy = fx-i+o[..., 0], fy-j+o[..., 1]
            w = np.exp(-2*(qx*qx+qy*qy))
            a = 2*math.pi*(qy*sx-qx*sy)
            v += w*np.cos(a)
            g -= w*np.sin(a)
            wt += w
    g *= 2*math.pi/cell/wt
    return v/wt, -g*sy, g*sx


def ground(h, x, y, dist, px):
    """height in metres, slope and rib value at map points x, y (metres); px = size of a picture point in metres"""
    def at(m):
        return cv2.remap(m, (x/RES).astype(np.float32), (y/RES).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    soft, wide = cv2.GaussianBlur(h, (0, 0), 1.3), cv2.GaussianBlur(h, (0, 0), 3.2)
    z = at(soft)
    gx, gy = (at(cv2.Sobel(soft, cv2.CV_32F, *o, ksize=3)/8/RES) for o in ((1, 0), (0, 1)))
    wx, wy = (at(cv2.Sobel(wide, cv2.CV_32F, *o, ksize=3)/8/RES) for o in ((1, 0), (0, 1)))
    rib = np.zeros_like(z)
    for cell, force in ((760., .34), (370., .30), (180., .24), (88., .18), (43., .13)):
        s = np.hypot(wx, wy)+1e-4
        keep = step(s, .12, .55)*step(cell/px, 3, 7)         # flat ground stays smooth; nothing finer than the picture
        k = np.minimum(1., .35+s)/s
        v, vx, vy = gullies(x, y, wx*k, wy*k, cell, int(cell))
        a = force*cell/6.2832*keep
        z, gx, gy, rib = z+v*a, gx+vx*a, gy+vy*a, rib+v*force*keep
        wx, wy = wx+vx*a*.8, wy+vy*a*.8                     # small gullies join the larger ones
    return z, gx, gy, rib


def view(h, lat, lon, alt, az, fov, w, rows, horizon, lift, near, far, sun, el, steps=3600):
    n = 2**Z
    r = math.radians(lat)
    cx, cy = ((lon+180)/360*n-X0)*256*RES, ((1-math.asinh(math.tan(r))/math.pi)/2*n-Y0)*256*RES
    a = np.radians(az+np.linspace(-fov/2, fov/2, w)).astype(np.float32)
    d = (near*(far/near)**np.linspace(0, 1, steps)).astype(np.float32)
    lit = shadows(h, sun, el)
    b, e = math.radians(sun), math.radians(el)
    rough = tx.fbm(*h.shape, 260, 4, 3)
    crest = np.clip((h-cv2.GaussianBlur(h, (0, 0), 16))/240, -1, 1)

    def strip(k):
        """a few columns of the picture: march outwards, then colour what is seen"""
        c = slice(k, min(k+240, w))
        x, y = cx+np.outer(d, np.sin(a[c])), cy-np.outer(d, np.cos(a[c]))
        z, gx, gy, rib = ground(h, x, y, d, d[:, None]*math.radians(fov)/w)
        row = horizon-np.degrees(np.arctan2((z-alt-d[:, None]**2/1.48e7)*lift, d[:, None]))*w/fov
        top = np.minimum.accumulate(row, 0)
        yy = np.arange(rows, dtype=np.float32)
        hit = np.stack([np.searchsorted(-top[:, i], -yy) for i in range(row.shape[1])], 1)
        m = (hit < steps).astype(np.float32)
        j, i = np.clip(hit, 1, steps-1), np.arange(row.shape[1])[None].repeat(rows, 0)
        t = np.clip((row[j-1, i]-yy[:, None])/np.maximum(row[j-1, i]-row[j, i], 1e-3), 0, 1)
        pick = lambda q: q[j-1, i]*(1-t)+q[j, i]*t
        x, y, z, gx, gy, rib = (pick(q) for q in (x, y, z, gx, gy, rib))
        dist = d[j]
        at = lambda q: cv2.remap(q, (x/RES).astype(np.float32), (y/RES).astype(np.float32), cv2.INTER_LINEAR)
        gx, gy = gx*1.25, gy*1.25
        k = np.sqrt(gx*gx+gy*gy+1)
        lam = np.clip(1.12*(-gx*math.sin(b)*math.cos(e)+gy*math.cos(b)*math.cos(e)+math.sin(e))/k, 0, 1)*at(lit)
        rg, cr = at(rough)-.5, at(crest)
        snow = step(z+rg*1300, 3100, 4300)*(1-step(np.hypot(gx, gy)+rib*.95+rg*.35, 1.06, 1.34))
        s = snow[..., None]
        sky = np.clip(.44+.56/k+.16*cr+.10*rib, 0, 1.15)
        shade = tx.ramp(sky, [(.3, "#14357F"), (.62, "#3C6DD6"), (.85, "#7FA5F5"), (1.1, "#BFD3FC")])*s+tx.ramp(sky, [(.3, "#081D50"), (.7, "#1B3F92"), (1.1, "#3E66C0")])*(1-s)
        glow = tx.ramp(lam, [(0, "#F7892A"), (.26, "#FFB765"), (.55, "#FFE0B4"), (.9, "#FFFAF0")])*s+tx.ramp(lam, [(0, "#7E3A26"), (.32, "#C46A32"), (.65, "#E8964C"), (1, "#F8C07C")])*(1-s)
        q = step(lam, .03, .36)[..., None]
        col = shade*(1-q)+glow*q
        f = np.clip((1-np.exp(-np.clip(dist-near, 0, None)/68e3))+.55*step(-z, -3300, -2300), 0, .86)[..., None]
        return c, col*(1-f)+tx.rgb("#C9D8FB")*f, m
    col, mask = np.zeros((rows, w, 3), np.float32), np.zeros((rows, w), np.float32)
    with ThreadPoolExecutor(4) as ex:
        for c, p, m in ex.map(strip, range(0, w, 240)):
            col[:, c], mask[:, c] = p, m
    return col, cv2.GaussianBlur(mask, (0, 0), .8)


if __name__ == "__main__":
    n, k = 2160, 2 if len(sys.argv) < 2 else 1              # final picture: computed at twice the size, then averaged
    col, a = view(elevations(), 36.86, 71.70, 6300, 168, 42, k*n, 1760*k, 620*k, 2.0, 16e3, 95e3, 80, 14, 1800*k)
    col, a = (cv2.resize(i, (n, 1760), interpolation=cv2.INTER_AREA) for i in (np.clip(col, 0, 255).astype(np.float32), a))
    # a sea of cloud hides the ground close to the viewer
    y = np.arange(1760, dtype=np.float32)[:, None]
    w1, w2 = tx.fbm(1760, n, 5, 6, 31, aspect=1.), tx.fbm(1760, n, 16, 5, 32)
    fog = step(y+(w1-.5)*330+(w2-.5)*110, 830, 1130)[..., None]
    light = tx.ramp(np.clip(.25+.55*w1+.35*w2, 0, 1), [(0, "#C9D9FA"), (.5, "#E6EEFD"), (1, "#FFFFFF")])
    col = col*(1-fog)+light*fog
    out = np.dstack([col, np.maximum(a, fog[..., 0])*255])
    cv2.imwrite(sys.argv[1] if len(sys.argv) > 1 else str(ROOT/"assets/data/peaks.webp"),
                np.clip(out, 0, 255).round().astype(np.uint8)[..., [2, 1, 0, 3]], [cv2.IMWRITE_WEBP_QUALITY, 93])
