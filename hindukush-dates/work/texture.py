"""Procedural surfaces (numpy): noise, night sky, paper."""
import cv2
import numpy as np


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32)


def fbm(h, w, cells=4, octaves=6, seed=0, gain=.5, aspect=1.):
    """smooth fractal noise, 0 .. 1"""
    r = np.random.default_rng(seed)
    out, amp, tot = np.zeros((h, w), np.float32), 1., 0.
    for o in range(octaves):
        c = cells*2**o
        cx, cy = max(2, round(c*aspect)), max(2, round(c*h/w))
        n = r.random((cy+3, cx+3), np.float32)
        big = cv2.resize(n, (int(w*(cx+3)/cx)+1, int(h*(cy+3)/cy)+1), interpolation=cv2.INTER_CUBIC)
        out += big[int(h/cy):int(h/cy)+h, int(w/cx):int(w/cx)+w]*amp
        tot += amp
        amp *= gain
    out /= tot
    lo, hi = np.percentile(out, (.5, 99.5))
    return np.clip((out-lo)/(hi-lo), 0, 1).astype(np.float32)


def ramp(t, stops):
    """0 .. 1 field -> RGB picture through colour stops [(position, '#hex')]"""
    p = [s[0] for s in stops]
    c = np.array([rgb(s[1]) for s in stops])
    return np.dstack([np.interp(t, p, c[:, i]) for i in range(3)]).astype(np.float32)


def glow(img, x, y, r, colour, a, ry=None):
    """additive soft light, positions in pixels"""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx-x)/r)**2+((yy-y)/(ry or r))**2
    k = (np.exp(-d*2.2)*a)[..., None]
    return img+(255-img)*k*(rgb(colour)/255)


def grain(img, s=1.5, seed=3):
    return img+np.random.default_rng(seed).normal(0, s, img.shape[:2]).astype(np.float32)[..., None]


def write(path, img, q=95):
    cv2.imwrite(str(path), np.clip(img, 0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q])


def stars(img, n, seed, keep=None, power=5.):
    """few bright, many faint; keep = mask (0..1) where stars may show"""
    r = np.random.default_rng(seed)
    h, w = img.shape[:2]
    layer = np.zeros((h, w), np.float32)
    x, y, m = r.random(n)*w, r.random(n)*h, r.random(n)**power
    for a, b, c in zip(x, y, m):
        cv2.circle(layer, (int(a*16), int(b*16)), int((.9+2.6*c)*16), float(.22+.78*c), -1, cv2.LINE_AA, 4)
    layer = cv2.GaussianBlur(layer, (0, 0), .8)+.7*cv2.GaussianBlur(layer*(layer > .55), (0, 0), 7)
    if keep is not None:
        layer *= keep
    tint = np.array([.92, .96, 1.], np.float32)*255
    return img+(tint-img)*np.clip(layer, 0, 1)[..., None]
