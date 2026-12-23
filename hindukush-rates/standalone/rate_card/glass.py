"""Liquid glass, computed per pixel from the outlines of the panes: refraction, frosting, inner light, rim, shadow."""
import cv2
import numpy as np

S = 2                                                   # device pixels per layout pixel
LUM = np.array([.299, .587, .114], np.float32)


def _rgb(c): return np.array(c, np.float32)
def _smooth(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def _blur(im, r, **k): return cv2.GaussianBlur(im, (0, 0), max(.5, r), **k)


def _distance(x, y, s):
    """signed distance to a rounded box, negative inside"""
    r, hw, hh = s["r"]*S, s["w"]*S/2, s["h"]*S/2
    qx, qy = abs(x-(s["x"]*S+hw))-hw+r, abs(y-(s["y"]*S+hh))-hh+r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+np.minimum(np.maximum(qx, qy), 0)-r


def _window(img, s, m):
    """pixel grid around one pane"""
    x0, y0 = max(0, int(s["x"]*S)-m), max(0, int(s["y"]*S)-m)
    x1, y1 = min(img.shape[1], int((s["x"]+s["w"])*S)+m), min(img.shape[0], int((s["y"]+s["h"])*S)+m)
    y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    return x0, y0, x1, y1, x+.5, y+.5


def pane(img, s, blur=8, bezel=34, bend=120, crisp=.38, disp=.035, tint=(250, 252, 255), a=.36, clear=.9, sat=1.6,
         ramp=None, light=None, deep=(.42, .58, .94), depth=.42, bloom=.6, sheen=.10, shadow=.36, drop=18,
         shc=(.30, .46, .86), caustic=.5):
    """
    blur/crisp  frosting of the centre / how sharp the bevel stays
    bezel/bend  width of the bevel / how strongly it bends the backdrop
    tint, a     colour and strength of the frost (clear glass)
    ramp, light dark and light tone of coloured glass, and the light that gathers at its far edge
    """
    x0, y0, x1, y1, x, y = _window(img, s, int(drop*S*3.4)+8)
    H, W = img.shape[:2]
    d = _distance(x, y, s)
    cov, inside, roi = np.clip(.5-d, 0, 1), np.clip(-d, 0, None)/S, img[y0:y1, x0:x1].copy()
    ds = _blur(d, 1.6)
    gx, gy = cv2.Sobel(ds, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(ds, cv2.CV_32F, 0, 1, ksize=3)
    n = np.hypot(gx, gy)+1e-4
    gx, gy = gx/n, gy/n
    ax = gx*.62+gy*.785                                 # -1 faces the lamp (top left), +1 faces away
    lit, far = np.clip(-ax, 0, 1), np.clip(ax, 0, 1)

    # shadow on the surface below, and the light the pane focuses into it
    core = np.clip(.5-(d+drop*S*.28), 0, 1)
    sh = _blur(np.roll(core, int(drop*S*.74), 0), drop*S*.78)*shadow
    roi *= 1-(sh*(1-cov))[..., None]*(1-_rgb(shc))
    if caustic:
        c = np.exp(-((d+5*S)/(4.5*S))**2)*far**1.5
        c = _blur(np.roll(np.roll(c, int(drop*S*.62), 0), int(drop*S*.30), 1), 4.5*S)*caustic*(1-cov)
        roi += (_rgb(light or (255, 255, 255))-roi)*np.clip(c, 0, 1)[..., None]

    # refraction through the bevel; each colour channel bends a little differently
    q = int(blur*S*3)+4
    X0, Y0 = max(0, x0-q), max(0, y0-q)
    part = img[Y0:min(H, y1+q), X0:min(W, x1+q)]
    soft, sharp = _blur(part, blur*S), _blur(part, blur*S*crisp)
    u = _smooth(1-inside/bezel)
    slope, w = u*u/np.sqrt(1.12-u*u)/2.89, np.clip(u*1.15, 0, 1)
    out = np.empty_like(roi)
    for i, f in enumerate((1-disp, 1, 1+disp)):
        qx = (x-.5-X0-gx*slope*bend*S*f).astype(np.float32)
        qy = (y-.5-Y0-gy*slope*bend*S*f).astype(np.float32)
        A, B = (cv2.remap(t[..., i], qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) for t in (soft, sharp))
        out[..., i] = A*(1-w)+B*w

    lum = (out @ LUM)[..., None]
    if ramp:                                            # coloured glass: what lies behind only changes its tone
        t = _smooth((lum-150)/100)
        out = _rgb(ramp[0])*(1-t)+_rgb(ramp[1])*t
    else:
        k = (a*(1-clear*u))[..., None]
        out = (lum+(out-lum)*sat)*(1-k)+_rgb(tint)*k

    # thickness: a wide soft shade, then the light coming out on the far side
    wd = min(17., min(s["w"], s["h"])*.20)
    e = np.exp(-inside/(wd*.6))
    shade = depth*e*((.30+.55*lit) if ramp else (.10+.90*_smooth(ax*.75+.25)))
    if not ramp:                                        # warm light keeps its hue; a blue shade over orange turns brown
        warm = np.clip((out[..., :1]-out[..., 2:])/45, 0, 1)
        out *= 1-shade[..., None]*(1-(_rgb(deep)*(1-warm)+_rgb((1, .82, .55))*warm))
    else:
        out *= 1-shade[..., None]*(1-_rgb(deep))
        out += (_rgb(light)-out)*(np.exp(-inside/(wd*1.25))*(.10+.90*_smooth(ax*.9+.12))*.72)[..., None]

    # one rim of light whose width and strength follow the lamp, and the glow around it
    p = np.clip(.16+.95*lit**2+.62*far**3, 0, 1)
    wl = .75+1.05*p
    line = _smooth(1.35-abs(inside*S-1-.25*wl)/(wl*S*.62))*p
    glow = _blur(line*cov, 5.5*S)*2.1*bloom+u**3*(.26*lit**1.3+.05)
    ty = np.clip((y-s["y"]*S)/(s["h"]*S), 0, 1)
    out += (255-out)*np.clip(line+glow+sheen*(1-_smooth(ty*1.7)), 0, 1)[..., None]
    img[y0:y1, x0:x1] = roi*(1-cov[..., None])+np.clip(out, 0, 255)*cov[..., None]


def track(img, s, tint=(255, 255, 255), a=.12):
    """flat translucent strip; the bead is a pane of its own that lies on top of it"""
    x0, y0, x1, y1, x, y = _window(img, s, 4)
    k = (np.clip(.5-_distance(x, y, s), 0, 1)*a)[..., None]
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1]*(1-k)+_rgb(tint)*k


def _calm(img, v, white=(249, 251, 255)):
    """lift the backdrop towards white so it never competes with the figures"""
    top = img.max(2, keepdims=True)
    img = img*(1+.85*(np.maximum(top, 246)/np.maximum(top, 1)-1))
    lum, chroma = img @ LUM/255, (img.max(2)-img.min(2))/255
    k = np.clip(v+(1-v)*(.42*(1-lum)+.30*chroma), 0, .94)[..., None]
    return img*(1-k)+_rgb(white)*k


def compose(back, front, shapes, styles, calm):
    """back/front as decoded by OpenCV (BGR / BGRA); returns the finished BGR picture"""
    img = _calm(back[..., 2::-1].astype(np.float32), calm)
    img += np.random.default_rng(1).normal(0, 1.3, img.shape[:2]).astype(np.float32)[..., None]        # against banding
    for s in shapes:                                    # page order: later panes bend the earlier ones
        st = styles[s["style"]]
        track(img, s) if st is None else pane(img, s, **st)
    a = front[..., 3:].astype(np.float32)/255
    img = img*(1-a)+front[..., 2::-1]*a
    return np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]
