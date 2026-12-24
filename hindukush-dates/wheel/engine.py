"""A small studio renderer for the wheel cards (numpy + OpenCV).

Everything is seen from straight above. Discs are computed from their polar coordinates, glass and raised letters from a
signed distance field; all of them mirror the same soft lamps, so the parts belong together.
Pictures are RGB float32, 0 .. 255, N x N pixels; positions and sizes are layout pixels (1080 x 1080).
CARD_SCALE=1 in the environment draws quick small pictures; the default is 2 (2160 x 2160)."""
import os
from concurrent.futures import ThreadPoolExecutor
from math import cos, pi, radians, sin, tan

import cv2
import numpy as np

S = int(os.environ.get("CARD_SCALE") or 2)
N = 1080*S
f32 = np.float32
_y, _x = np.mgrid[0:N, 0:N].astype(f32)
X, Y = (_x+.5)/S, (_y+.5)/S


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        c = [int(c[i:i+2], 16) for i in (0, 2, 4)]
    return np.array(c, f32)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def step(a, b, x):
    return smooth((x-a)/(b-a))


def blur(im, r):
    """r in layout pixels; wide blurs are done on a smaller picture"""
    s = r*S
    if s < .35:
        return im
    k = max(1, int(s/6))
    if k == 1:
        return cv2.GaussianBlur(im, (0, 0), s)
    h, w = im.shape[:2]
    small = cv2.resize(im, (max(2, round(w/k)), max(2, round(h/k))), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(small, (0, 0), s/k), (w, h), interpolation=cv2.INTER_CUBIC)


def shift(im, dx, dy):
    m = np.float32([[1, 0, dx*S], [0, 1, dy*S]])
    return cv2.warpAffine(im, m, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


_POOL = ThreadPoolExecutor()


def bands(fn, h, w, rows=48):
    """fn(slice, out) for narrow bands of rows, side by side: stays in the cache and uses every core"""
    out = np.empty((h, w, 3), f32)

    def job(y):
        q = slice(y, min(h, y+rows))
        fn(q, out[q])
    list(_POOL.map(job, range(0, h, rows)))
    return out


def mix(img, colour, k):
    """blend towards a colour (or picture) by the field k"""
    pic = isinstance(colour, np.ndarray) and colour.ndim == 3
    c = colour if pic else rgb(colour)
    field = isinstance(k, np.ndarray)

    def job(q, out):
        np.subtract(c[q] if pic else c, img[q], out=out)
        out *= k[q][..., None] if field else k
        out += img[q]
    return bands(job, *img.shape[:2])


def shade(img, k, tint="#0A1E4A"):
    """multiply towards a dark tint: k = 0 nothing, 1 full shadow"""
    c = rgb(tint)/255-1

    def job(q, out):
        np.multiply(k[q][..., None], c, out=out)
        out += 1
        out *= img[q]
    return bands(job, *img.shape[:2])


def ramp(t, stops):
    p = [s[0] for s in stops]
    c = np.array([rgb(s[1]) for s in stops])
    lut = np.stack([np.interp(np.linspace(0, 1, 1024), p, c[:, i]) for i in range(3)], 1).astype(f32)

    def job(q, out):
        np.take(lut, np.clip(t[q]*1023, 0, 1023).astype(np.int32), axis=0, out=out)
    return bands(job, *t.shape)


def lay(img, top, k):
    """the picture top on img wherever the field k (H x W) says so"""
    def job(q, out):
        a = k[q][..., None]
        np.subtract(top[q], img[q], out=out)
        out *= a
        out += img[q]
    return bands(job, *img.shape[:2])


# ---------------------------------------------------------------- the studio
def _studio():
    """what a mirror sees, by the tilt of its surface: texture over (nx, ny)"""
    n = 1024
    v = (np.arange(n, dtype=f32)+.5)/n*2-1
    nx, ny = np.meshgrid(v, v)
    q = nx*nx+ny*ny
    nz = np.sqrt(np.clip(1-q, 0, 1))
    r = np.dstack([2*nz*nx, 2*nz*ny, 2*nz*nz-1])

    def lamp(c, up, w, h, soft, power):
        c = np.array(c, f32)/np.linalg.norm(c)
        a = np.cross(np.array(up, f32), c)
        a /= np.linalg.norm(a)
        b = np.cross(c, a)
        z = np.clip(r @ c, .02, None)
        u, k = (r @ a)/z, (r @ b)/z
        return power*(r @ c > .02)*smooth((w-abs(u))/soft+.5)*smooth((h-abs(k))/soft+.5)
    e = .10+.20*np.clip(-r[..., 1]*.8+.35, 0, 1)+.08*np.clip(r[..., 2], 0, 1)
    e += lamp((-.62, -.70, .42), (0, 1, 0), .62, .34, .10, .95)          # big window, upper left
    e += lamp((.80, -.52, .30), (0, 1, 0), .17, .75, .08, .62)          # strip light on the right
    e += lamp((.15, .95, .25), (0, 0, 1), .80, .16, .20, .30)           # bounce from below
    return np.clip(e, 0, 1.25).astype(f32)


STUDIO = _studio()
_SOFT = {}


def gloss(nx, ny, rough=0.):
    """brightness mirrored by a surface with this tilt"""
    if rough not in _SOFT:
        _SOFT[rough] = cv2.GaussianBlur(STUDIO, (0, 0), rough*512) if rough else STUDIO
    k = STUDIO.shape[0]/2
    return cv2.remap(_SOFT[rough], (nx*k+k-.5).astype(f32), (ny*k+k-.5).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


GOLD = ((0, "#6B2A00"), (.22, "#C45A00"), (.45, "#FF9214"), (.68, "#FFC24A"), (.86, "#FFE9B4"), (1, "#FFFFFF"))
SILVER = ((0, "#5E7299"), (.25, "#A3B4D2"), (.5, "#D9E2F2"), (.75, "#F6F9FF"), (1, "#FFFFFF"))
STEEL = ((0, "#020C26"), (.25, "#0C2560"), (.5, "#2A56B8"), (.75, "#86A9F2"), (1, "#FFFFFF"))


# ---------------------------------------------------------------- the wheel
class Wheel:
    """polar coordinates around the axle: r in layout pixels, t clockwise from the top in radians"""

    def __init__(self, cx, cy, down=False):
        """down = the wheel hangs from above: angles count from the lowest point, positive to the right"""
        self.cx, self.cy, self.down = cx, cy, down
        dx, dy = X-cx, Y-cy
        self.r = np.sqrt(dx*dx+dy*dy)
        self.t = np.arctan2(dx, dy if down else -dy)
        q = np.maximum(self.r, 1e-3)
        self.ux, self.uy = dx/q, dy/q

    def cover(self, ro, ri=None):
        k = np.clip((ro-self.r)*S+.5, 0, 1)
        return k if ri is None else k*np.clip((self.r-ri)*S+.5, 0, 1)

    def rays(self, lobes, streaks=.05, seed=1, grooves=0.):
        """light on a brushed disc: broad beams that turn with the angle, broken up by fine scratches"""
        s = np.zeros_like(self.t)
        for deg, power, width in lobes:
            s += power*np.exp((np.cos(self.t-radians(deg))-1)/(1-cos(radians(width))))
        g = np.random.default_rng(seed)
        if streaks:
            n = 9000
            v = g.normal(0, 1, n).astype(f32)
            v = np.convolve(np.r_[v[-8:], v, v[:8]], np.hanning(7)/np.hanning(7).sum(), "same")[8:-8]+.5*np.convolve(np.r_[v[-40:], v, v[:40]], np.ones(31)/31*3, "same")[40:-40]
            p = (self.t/(2*pi)+.5)*(n-1)
            i = p.astype(np.int32)
            w = p-i
            s += (v[i]*(1-w)+v[np.minimum(i+1, n-1)]*w).astype(f32)*streaks*(.25+s)
        if grooves:
            v = np.convolve(g.normal(0, 1, 6000), np.hanning(5)/np.hanning(5).sum(), "same").astype(f32)
            s += v[np.clip(self.r*3, 0, 5999).astype(np.int32)]*grooves
        return s

    def under(self, img, ro, near=.42, far=.26, reach=30, lean=.35, tint="#071A44"):
        """the shade a disc of radius ro throws on what lies below; a little longer on the side away from the lamp"""
        d = np.maximum(self.r-ro, 0)
        k = near*np.exp(-d/5)+far*np.exp(-d/(reach*(1+lean*np.sin(self.t))))
        return shade(img, np.clip(k, 0, 1), tint)

    def rim(self, img, ro, width, stops, amount=1., tilt=72, inner=False):
        """polished edge of a disc: a rounded band that mirrors the studio"""
        u = (ro-self.r)/width if not inner else (self.r-ro)/width
        k = np.clip(u*width*S+.5, 0, 1)*np.clip((1-u)*width*S+.5, 0, 1)
        a = np.sin(radians(tilt)*(1-2*np.clip(u, 0, 1)))*(1 if not inner else -1)
        return mix(img, ramp(gloss(self.ux*a, self.uy*a), stops), k*amount)

    def lip(self, img, ro, width=4., light=.75, dark=.35):
        """the rounded shoulder where the top of a disc turns down to its edge"""
        u = np.clip((ro-self.r)/width, 0, 1)
        k = self.cover(ro)*(1-u)**1.4
        a = np.sin(radians(70)*(1-u))
        g = gloss(self.ux*a, self.uy*a, .04)
        img = shade(img, k*dark*np.clip(1-g*1.5, 0, 1))
        return mix(img, "#ffffff", np.clip(k*light*np.clip(g-.30, 0, 1)*1.5, 0, 1))


def engrave(img, mask, paint, k=1., depth=.5, size=.9, light="#ffffff"):
    """letters sunk a little into the surface and filled with colour: shade under the edge towards the lamp, a fine light opposite"""
    out = mix(img, paint, mask*k)
    lo = np.clip(mask-shift(mask, size*.45, size*.95), 0, 1)              # inside, along the upper left edge
    hi = np.clip(shift(mask, size*.40, size*.85)-mask, 0, 1)              # outside, along the lower right edge
    out = shade(out, blur(lo, size*.35)*depth*mask*k, "#04122F")
    return mix(out, light, blur(hi, size*.2)*depth*.8*k)


def distance(mask):
    """signed distance to the outline in layout pixels, negative inside; the soft edge of the mask is kept"""
    m = np.clip(mask, 0, 1)
    ins = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    out = cv2.distanceTransform((m <= .5).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    d = np.where(m > .5, .5-ins, out-.5)
    edge = (m > .02) & (m < .98)
    d[edge] = (.5-m)[edge]
    return d.astype(f32)/S


def grad(h):
    return cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3)*S/8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)*S/8


def swell(mask, flat=0.):
    """height of a shape blown up like a cushion (Poisson equation); flat = 0 .. 1 levels the top"""
    h, w = mask.shape
    lv = [mask.astype(f32)]
    while min(lv[-1].shape) > 60 and len(lv) < 5:
        a = lv[-1]
        lv.append(cv2.resize(a, (a.shape[1]//2, a.shape[0]//2), interpolation=cv2.INTER_AREA))
    u = np.zeros_like(lv[-1])
    K = np.array([[0, .25, 0], [.25, 0, .25], [0, .25, 0]], f32)
    for i in range(len(lv)-1, -1, -1):
        m = lv[i]
        if u.shape != m.shape:
            u = cv2.resize(u, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_LINEAR)*4
        for _ in range((500, 160, 70, 40, 24)[len(lv)-1-i]):
            u = (cv2.filter2D(u, -1, K, borderType=cv2.BORDER_CONSTANT)+.25)*m
    u = np.sqrt(np.maximum(u, 0))/S
    if flat:
        u = u/(1+flat*u/np.percentile(u[mask > .5], 90)*2)
    return u*1.


def window(d, m):
    """slices around the part of a distance field that is nearer than m"""
    ys, xs = np.where(d[::8, ::8] < m)
    return slice(max(0, ys.min()*8-8), min(d.shape[0], ys.max()*8+16)), slice(max(0, xs.min()*8-8), min(d.shape[1], xs.max()*8+16))


def glass(img, d, bezel=26., bend=60., mag=1.04, centre=None, blur_=0., disp=.05, tint="#ffffff", a=.06, sat=1.08, rim=1., edge=.30, deep="#1B3C8C",
          shadow=.42, drop=20., shc="#0B2050", caustic=.55, sheen=.10, body=.16, glow="#ffffff", inside=None, contact=.30, stain=None, behind=None):
    """a thick pane of clear glass lying above the picture; d = signed distance to its outline (layout pixels)
    inside = RGBA type that stays sharp under the glass; stain = (dark, light) colours the glass itself;
    behind = another picture to be seen through the pane instead of what lies below it"""
    m = drop*2.6+bezel
    ys, xs = window(d, m)
    dd, roi = d[ys, xs], img[ys, xs]
    x, y = X[ys, xs], Y[ys, xs]
    gx, gy = grad(blur(dd, .8))
    n = np.sqrt(gx*gx+gy*gy)+1e-4
    gx, gy = gx/n, gy/n
    cov = np.clip(.5-dd*S, 0, 1)
    ins = np.maximum(-dd, 0)
    u = np.clip(ins/bezel, 0, 1)
    ax = gx*.55+gy*.83                                   # -1 towards the lamp, +1 away from it

    # shade below the pane, and the light it gathers inside that shade
    core = np.clip(.5-(dd+drop*.15)*S, 0, 1)
    sh = shadow*(.62*blur(shift(core, drop*.18, drop*.80), drop*.62)+.38*blur(shift(core, 0, drop*.22), drop*.20))+contact*np.exp(-np.maximum(dd, 0)/4.5)
    base = shade(roi, np.clip(sh*(1-cov), 0, 1), shc)
    if caustic:
        far = np.clip(ax, 0, 1)
        c = np.exp(-((dd-1.5)/3.2)**2)*far**1.4*.7+np.exp(-((dd-drop*.55)/(drop*.30))**2)*far**2.2*.55
        base = mix(base, glow, np.clip(blur(c, 1.6)*caustic*(1-cov), 0, .9))

    # refraction: rounded shoulder (squircle) and a weak dome over the middle
    q = 1-u
    slope = np.minimum(q**3/np.maximum(1-q**4, .02)**.75, 3.2)/3.2
    cx, cy = centre or ((xs.start+xs.stop)/2/S, (ys.start+ys.stop)/2/S)
    out = np.empty_like(roi)
    src = img if behind is None else behind
    src = blur(src, blur_) if blur_ else src
    near_, wide = step(.10, .34, slope), step(.40, .95, slope)
    soft_ = [blur(src, 1.6), blur(src, 5.)] if blur_ < 5 else []
    for i, f in enumerate((1-disp, 1, 1+disp)):
        px = ((cx+(x-cx)/mag-gx*slope*bend*f)*S-.5).astype(f32)
        py = ((cy+(y-cy)/mag-gy*slope*bend*f)*S-.5).astype(f32)
        c = cv2.remap(src[..., i], px, py, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        for pic, k in zip(soft_, (near_, wide)):
            c += (cv2.remap(pic[..., i], px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)-c)*k
        out[..., i] = c
    lum = out.mean(2, keepdims=True)
    if stain:
        t = smooth((lum[..., 0]-40)/200)[..., None]
        out = rgb(stain[0])*(1-t)+rgb(stain[1])*t
    else:
        out = lum+(out-lum)*sat
    out = mix(out, tint, a*(1-.6*q))

    # thickness: colour gathers along the edge, light leaves at the far side
    e = np.exp(-ins/(bezel*.42))
    out = shade(out, np.clip(edge*e*(.35+.65*np.clip(.5-ax*.7, 0, 1)), 0, 1), deep)
    out = mix(out, glow, np.clip(body*np.exp(-ins/(bezel*.8))*np.clip(ax*.9+.15, 0, 1)*1.6, 0, 1))
    if inside is not None:
        out = over(out, inside[ys, xs])
    # what the shoulder mirrors
    ti = np.minimum(slope*3.2, 2.6)
    nz = 1/np.sqrt(1+ti*ti)
    k = ti*nz
    fr = .05+.95*(1-nz)**3
    g1 = gloss(gx*k, gy*k)
    g2 = gloss(-gx*k*.9, -gy*k*.9, .03)
    out = mix(out, "#ffffff", np.clip(rim*(fr*np.clip(g1-.18, 0, 1)*1.5+.35*fr*np.clip(g2-.2, 0, 1)), 0, 1))
    line = np.exp(-((ins-.9)/.75)**2)*(.30+.70*np.clip(-ax, 0, 1)**1.5+.45*np.clip(ax, 0, 1)**3)
    # a second, softer line where the shoulder meets the flat top
    line += np.exp(-((ins-bezel*.62)/(bezel*.10))**2)*(.05+.22*np.clip(-ax, 0, 1)**2+.10*np.clip(ax, 0, 1)**2)
    out = mix(out, "#ffffff", np.clip(line*rim*.9, 0, 1))
    if sheen:                                            # soft window reflected by the flat top
        w = (x-cx)*.80+(y-cy)*.60
        L = max(xs.stop-xs.start, ys.stop-ys.start)/S-2*m
        s = step(-.62*L, -.30*L, w)*(1-step(-.12*L, -.105*L, w))
        out = mix(out, "#ffffff", s*sheen*np.clip(u*1.4-.2, 0, 1))
    res = img.copy()
    res[ys, xs] = base*(1-cov[..., None])+np.clip(out, 0, 255)*cov[..., None]
    return res


def enamel(img, mask, stops, y0, y1, light, dark, cast, round_=.35, k=1., soft=1.8, lift=12., rough=.15, spark=1.1):
    """raised letters with a soft satin skin; stops = colours from y0 to y1 (layout pixels), cast = colour of their shade"""
    ys, xs = window(1-mask*2., .5)
    pad = int(lift*S*4)
    ys = slice(max(0, ys.start-pad), min(mask.shape[0], ys.stop+pad))
    xs = slice(max(0, xs.start-pad), min(mask.shape[1], xs.stop+pad))
    m, roi = mask[ys, xs], img[ys, xs]
    h = swell(m, round_)
    gx, gy = grad(blur(h, soft))
    nz = 1/np.sqrt(1+(gx*gx+gy*gy)*k*k)
    nx, ny = -gx*k*nz, -gy*k*nz
    sh = blur(shift(m, lift*.16, lift), lift*.85)*.30+blur(shift(m, 1, lift*.3), 2.2)*.30
    b = shade(roi, np.clip(sh*(1-m), 0, 1), cast)
    y = Y[ys, xs]
    c = ramp(np.clip((y-y0)/(y1-y0), 0, 1), stops)
    lam = np.clip(-(nx*.5+ny*.75)*1.1, -1, 1)
    c = mix(c, light, np.clip(lam, 0, 1)**1.3*.75)
    c = shade(c, np.clip(-lam, 0, 1)*.55, dark)
    c = mix(c, "#ffffff", np.clip((gloss(nx, ny, rough)-.55)*spark, 0, .8))
    res = img.copy()
    res[ys, xs] = b*(1-m[..., None])+np.clip(c, 0, 255)*m[..., None]
    return res


def grain(img, s=1.2, seed=3):
    return img+np.random.default_rng(seed).normal(0, s, img.shape[:2]).astype(f32)[..., None]


def over(img, layer, k=1.):
    """RGBA page (0 .. 255) on the picture"""
    def job(q, out):
        a = layer[q][..., 3:]*(k/255)
        np.subtract(layer[q][..., :3], img[q], out=out)
        out *= a
        out += img[q]
    return bands(job, *img.shape[:2])


def done(img):
    return np.clip(img, 0, 255).round().astype(np.uint8)[..., ::-1]
