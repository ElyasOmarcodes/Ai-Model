"""Cut-tile mosaic (moaraq) from the classic construction: strapwork grows out of the edge midpoints of a tiling of
octagons and squares, which gives the eight-pointed star of Herat's tilework. Six-pointed stars are avoided on purpose."""
import cv2
import numpy as np

import texture as tx


def _polys(a, w, h):
    """octagons and squares with edge a covering w x h; returns vertex arrays"""
    d = a*(1+2**.5)
    ring = lambda n, r, t0: r*np.array([[np.cos(t), np.sin(t)] for t in t0+np.arange(n)*2*np.pi/n])
    out = []
    for j in range(-1, int(h/d)+2):
        for i in range(-1, int(w/d)+2):
            c = np.array([i*d, j*d])
            out += [c+ring(8, a/2/np.sin(np.pi/8), np.pi/8), c+d/2+ring(4, a/2**.5, 0)]
    return out


def _star(p, theta):
    """points of the star inside polygon p: edge midpoint, inner point, edge midpoint, ..."""
    n, c = len(p), p.mean(0)
    mid = [(p[i]+p[(i+1) % n])/2 for i in range(n)]
    out = []
    for i in range(n):
        v = p[(i+1) % n]
        half = np.linalg.norm(p[(i+1) % n]-p[i])/2
        ang = np.pi*(n-2)/n/2                               # half of the inner angle
        s = half*np.sin(theta)/np.sin(np.pi-theta-ang)      # from the corner along the bisector
        out += [mid[i], v+(c-v)/np.linalg.norm(c-v)*s]
    return np.array(out), mid


def wall(n, a, theta=np.radians(66), gap=5., seed=2, star="#1B4CB0", quad="#FF9A12", ground="#0A2766", core="#EAF1FF", dark="#0B2A6E", heart="#FFB52A",
         grout="#020D2B", shift=(0, 0)):
    """n x n pixels of glazed tile, RGB float32"""
    r = np.random.default_rng(seed)
    big = n
    img = np.zeros((big, big, 3), np.float32)+tx.rgb(grout)
    height = np.zeros((big, big), np.float32)
    corners = {}
    jobs = []
    for p in _polys(a, big+4*a, big+4*a):
        p = p-2*a+np.array(shift)
        k = len(p)
        st, mid = _star(p, theta)
        if (st.max(0) < -2*a).any() or (st.min(0) > big+2*a).any():        # a margin, so that the edges get their ground pieces
            continue
        jobs.append((st, {8: star, 4: quad}[k], k))
        if k == 8:                                          # a rosette inside the great star
            c = p.mean(0)
            for f, th, col in ((.60, 74, dark), (.44, 62, core), (.25, 70, heart)):
                s2, _ = _star(c+(p-c)*f, np.radians(th))
                jobs.append((s2, col, 1))
        for i in range(k):                                  # the pieces that grow round every corner of the tiling
            v = p[(i+1) % k]
            key = tuple(np.round(v/2).astype(int))
            corners.setdefault(key, [v, []])[1] += [mid[i], st[2*i+1], mid[(i+1) % k]]
    for v, pts in corners.values():
        pts = np.array(pts)
        if len(pts) < 9:
            continue
        o = np.argsort(np.arctan2(pts[:, 1]-v[1], pts[:, 0]-v[0]))
        jobs.insert(0, (pts[o], ground, 0))

    def draw(poly, colour):
        nonlocal img, height
        x0, y0 = np.maximum(np.floor(poly.min(0)).astype(int)-4, 0)
        x1, y1 = np.minimum(np.ceil(poly.max(0)).astype(int)+5, big)
        if x1-x0 < 3 or y1-y0 < 3:
            return
        m = np.zeros((y1-y0, x1-x0), np.uint8)
        cv2.fillPoly(m, [np.round((poly-(x0, y0))*16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        d = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5)
        k = np.clip(d-gap/2, 0, 1)*(m/255.)
        c = tx.rgb(colour)*r.uniform(.90, 1.08)
        c = c*(1+np.array([r.uniform(-.03, .03), 0, r.uniform(-.04, .04)]))
        tilt = r.uniform(-1, 1, 2)
        yy, xx = np.mgrid[0:y1-y0, 0:x1-x0].astype(np.float32)
        sheen = 1+.10*(tilt[0]*(xx/(x1-x0)-.5)+tilt[1]*(yy/(y1-y0)-.5))
        tile = np.clip(c, 0, 255)[None, None]*sheen[..., None]
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1]*(1-k[..., None])+tile*k[..., None]
        hh = np.minimum(d, 11.)/11
        height[y0:y1, x0:x1] = np.where(k > 0, np.sqrt(1-(1-hh)**2), height[y0:y1, x0:x1])
    for poly, colour, nested in jobs:
        if nested == 1:                                     # its own joint, cut into the tile below
            x0, y0 = np.maximum(np.floor(poly.min(0)).astype(int)-9, 0)
            x1, y1 = np.minimum(np.ceil(poly.max(0)).astype(int)+10, big)
            if x1-x0 < 3 or y1-y0 < 3:
                continue
            joint = np.zeros((y1-y0, x1-x0), np.uint8)
            q = np.round((poly-(x0, y0))*16).astype(np.int32)
            cv2.polylines(joint, [q], True, 255, max(1, round(gap)), cv2.LINE_AA, 4)
            cv2.fillPoly(joint, [q], 255, cv2.LINE_AA, 4)
            j = joint[..., None]/255.
            img[y0:y1, x0:x1] = img[y0:y1, x0:x1]*(1-j)+tx.rgb(grout)*j
            height[y0:y1, x0:x1] *= 1-j[..., 0]
        draw(poly, colour)
    h = cv2.GaussianBlur(height, (0, 0), 1.6)+.10*tx.fbm(big, big, 46, 3, 5)
    gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3)/8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)/8
    lam = np.clip(-(gx*.60+gy*.80)*2.4, -1, 1)
    img = img*(1+.42*np.minimum(lam, 0))[..., None]
    img = img+(255-img)*(np.clip(lam, 0, 1)**1.35*.50)[..., None]
    glaze = np.clip(tx.fbm(big, big, 9, 4, 8)-.55, 0, 1)*.16*(height > .5)
    return img+(255-img)*glaze[..., None]
