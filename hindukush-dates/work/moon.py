"""The real Moon: NASA's map wrapped on a sphere and lit for the date of the card."""
import datetime as dt
from math import cos, radians, sin

import cv2
import numpy as np

import kit

MAP = kit.ROOT/"assets/data/moon.jpg"                       # near side, longitudes -91.4 .. 91.4
HEIGHT = kit.ROOT/"assets/data/moon-height.png"


def elongation(when):
    """angle Sun-Earth-Moon in degrees, 0 new, 90 first quarter, 180 full (Meeus, ch. 48; good to about half a degree)"""
    t = ((when-dt.datetime(2000, 1, 1, 12, tzinfo=dt.timezone.utc)).total_seconds()/86400)/36525
    d, m, n = (radians(a % 360) for a in (297.8501921+445267.1114034*t, 357.5291092+35999.0502909*t, 134.9633964+477198.8675055*t))
    e = d*57.29577951+6.289*sin(n)-2.1*sin(m)+1.274*sin(2*d-n)+.658*sin(2*d)+.214*sin(2*n)+.11*sin(d)
    return e % 360


def evening(date, hour=20):
    """20:00 in Kabul on that date"""
    return dt.datetime(*date, hour, tzinfo=dt.timezone(dt.timedelta(hours=4, minutes=30)))


TONES = ((0, (10, 26, 66)), (.16, (34, 58, 116)), (.40, (112, 138, 190)), (.66, (205, 214, 232)), (.86, (255, 247, 232)), (1, (255, 252, 246)))


def disc(size, e, tones=TONES, gain=1.06, night=(12, 30, 74)):
    """BGRA picture of the Moon, size pixels wide; its greys run from the brand's navy to ivory"""
    v = (np.arange(size, dtype=np.float32)+.5)/size*2-1
    x, y = np.meshgrid(v*1.012, v*1.012)
    r = np.hypot(x, y)
    z = np.sqrt(np.clip(1-r*r, 1e-4, 1))
    lon, lat = np.arctan2(x, z), np.arcsin(np.clip(-y, -1, 1))
    tex = cv2.imread(str(MAP)).astype(np.float32)/255
    H, Wd = tex.shape[:2]
    span = np.radians(Wd/4096*360)
    u, w = ((lon/span+.5)*Wd-.5).astype(np.float32), ((.5-lat/np.pi)*H-.5).astype(np.float32)
    a = cv2.remap(cv2.GaussianBlur(tex, (0, 0), max(.01, 1024/size*.35)), u, w, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    h = cv2.imread(str(HEIGHT), 0).astype(np.float32)/255
    h = cv2.GaussianBlur(h, (0, 0), 1.2)
    hx, hy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)
    k = h.shape[1]/Wd
    bx, by = cv2.remap(hx, u*k, w*k, cv2.INTER_LINEAR), cv2.remap(hy, u*k, w*k, cv2.INTER_LINEAR)
    nx, ny = x-bx*2.6*z, y-by*2.6
    n = np.sqrt(nx*nx+ny*ny+z*z)
    mu0 = np.clip((nx*sin(radians(e))-z*cos(radians(e)))/n, 0, 1)
    light = 2*mu0/(mu0+z*.85+.12)                           # Lommel-Seeliger: a full Moon is evenly bright, not a ball
    light = np.clip(light*1.02, 0, 1.25)*(1-.20*r**6)
    a = np.clip((a.mean(2)-.36)/.60, 0, 1.2)**1.05
    v = np.clip(a*light*gain, 0, 1)
    rgb = np.dstack([np.interp(v, [t[0] for t in tones], [t[1][c] for t in tones]) for c in (2, 1, 0)])
    k = np.clip(light*5, 0, 1)[..., None]                   # the unlit part melts into the night sky
    rgb = np.array(night[::-1], np.float32)*(.75+.5*a[..., None])*(1-k)+rgb*k
    alpha = np.clip((1-r)*size/2.024+.5, 0, 1)*255
    return np.dstack([np.clip(rgb, 0, 255), alpha]).round().astype(np.uint8)


def picture(size, e, **k):
    """cached PNG, returned as a file address for the page"""
    f = kit.CACHE/f"moon-{size}-{e:.1f}.png"
    cv2.imwrite(str(f), disc(size, e, **k))
    return kit.uri(f)


def glyph(cx, cy, r, e, lit="#fff", dark="#ffffff1c", extra=""):
    """small drawn phase: the lit limb is a half circle, the terminator half an ellipse"""
    c = cos(radians(e))
    right = e < 180
    s1, rx = (1 if right else 0), abs(c)*r
    s2 = (0 if c > 0 else 1) if right else (1 if c > 0 else 0)
    p = f'M{cx} {cy-r:.2f}A{r} {r} 0 0 {s1} {cx} {cy+r:.2f}A{rx:.2f} {r} 0 0 {s2} {cx} {cy-r:.2f}Z'
    return f'<g {extra}><circle cx="{cx}" cy="{cy}" r="{r}" fill="{dark}"/><path d="{p}" fill="{lit}"/></g>'
