"""What all wheel cards share: the days around today, pages of flat type, type bent along a ring."""
import datetime as dt
import sys
from math import cos, degrees, pi, radians, sin, tan
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/"work"), str(HERE)]
import kit                                                              # noqa: E402
import moon                                                             # noqa: E402
from engine import N, S, X, Y, f32, rgb                                 # noqa: E402

kit.S = S
W = kit.W
KINDS = kit.KINDS


def solar_length(m, y):
    return 31 if m <= 6 else 30 if m < 12 or (y*8+29) % 33 < 8 else 29


def near(kind, k):
    """day number k days from today; None when the length of a lunar month would have to be guessed"""
    d, m, y = kit.TODAY[kind]
    if kind == "greg":
        return (dt.date(y, m, d)+dt.timedelta(days=k)).day
    n = d+k
    if kind == "lunar":
        return n if 1 <= n <= 29 else None
    if n < 1:
        return n+solar_length(*((m-1, y) if m > 1 else (12, y-1)))
    return n-solar_length(m, y) if n > solar_length(m, y) else n


def date(k=0):
    d, m, y = kit.TODAY["greg"]
    return dt.date(y, m, d)+dt.timedelta(days=k)


def phase(k=0):
    d = date(k)
    return moon.elongation(moon.evening((d.year, d.month, d.day)))


def weekday(lang, k=0, short=False):
    return kit.T[lang]["week_short" if short else "week"][(kit.TODAY["week"]+k) % 7]


def page(lang, body, css="", ink="#000"):
    return kit.html(lang, "", body, css, ink)


def layers(pages):
    """[html] -> [RGBA float32]"""
    out = []
    for im in kit.shots(pages):
        alpha = im[..., 3:] if im.shape[2] == 4 else np.full(im.shape[:2]+(1,), 255, f32)
        out.append(np.dstack([im[..., 2::-1], alpha]))
    return out


def at(x, y, w, h, inner, deg=0., style=""):
    """a box centred on (x, y), turned by deg"""
    return f'<div class="a c" style="left:{x-w/2:.2f}px;top:{y-h/2:.2f}px;width:{w}px;height:{h}px;transform:rotate({deg:.3f}deg);{style}">{inner}</div>'


def on_ring(cx, cy, r, deg, w, h, inner, style="", down=False):
    a = radians(deg)
    return at(cx+r*sin(a), cy+r*cos(a)*(1 if down else -1), w, h, inner, -deg if down else deg, style)


def bend(layer, box, wheel, r, deg, out=None):
    """wrap a straight strip of type (box = x, y, w, h on its page) around the ring of radius r, centred on the angle deg"""
    bx, by, bw, bh = box
    if out is None:
        out = np.zeros((N, N)+layer.shape[2:], f32)
    c = 8
    t, rr = wheel.t[::c, ::c], wheel.r[::c, ::c]
    d = (t-radians(deg)+pi) % (2*pi)-pi
    m = (abs(d)*r < bw/2+8) & (abs(rr-r) < bh/2+8)
    if not m.any():
        return out
    ys, xs = np.where(m)
    y0, y1, x0, x1 = max(0, ys.min()*c-c), min(N, ys.max()*c+2*c), max(0, xs.min()*c-c), min(N, xs.max()*c+2*c)
    d = (wheel.t[y0:y1, x0:x1]-radians(deg)+pi) % (2*pi)-pi
    u, v = d*r+bw/2, (wheel.r[y0:y1, x0:x1]-r+bh/2 if wheel.down else r+bh/2-wheel.r[y0:y1, x0:x1])
    px, py = ((bx+u)*S-.5).astype(f32), ((by+v)*S-.5).astype(f32)
    got = cv2.remap(layer, px, py, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    ok = ((u >= 0) & (u <= bw) & (v >= 0) & (v <= bh))
    got = np.clip(got, 0, 255)*(ok[..., None] if got.ndim == 3 else ok)
    out[y0:y1, x0:x1] = np.maximum(out[y0:y1, x0:x1], got)
    return out


def ink_width(layer, box):
    """width of what is really drawn in a strip of type"""
    x, y, w, h = (round(v*S) for v in box)
    c = np.where(layer[y:y+h, x:x+w].max(0) > 40)[0]
    return (c[-1]-c[0]+1)/S if len(c) else 0


def spread(layer, boxes, r, start, gap):
    """angles of names set one after the other along a ring of radius r with equal gaps; start = distance of the first from the middle"""
    out = []
    for b in boxes:
        w = ink_width(layer, b)
        out.append(degrees((start+w/2)/r))
        start += w+gap
    return out


def save(name, img, folder=None):
    folder = Path(folder or HERE/"output")
    folder.mkdir(exist_ok=True, parents=True)
    cv2.imwrite(str(folder/f"{name}.png"), img, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    cv2.imwrite(str(folder/f"{name}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 95])
