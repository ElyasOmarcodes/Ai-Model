"""The round earth with its real mountains, seen from space: the place of the news stands near the horizon."""
from math import asin, atan2, ceil, cos, hypot, radians, sin, sqrt

import cv2
import numpy as np

from ..draw import AMBER, FIRE, GOLD, NAVY, ORANGE, WHITE, _relief, _slopes, clip, column, foot, grad, headline, pin, shadow, source, svg
from ..maps import CENTRE, Map, atlas
from ..photo import bgr, ease, mix, uri
from .tools import INK, STRONG, badge, both, crop, image, logo, shade, trail

VIEW = {"afghanistan": ("world", "asia", "middle_east"), "middle_east": ("world", "asia", "middle_east"), "world": ("world",)}      # whose mountains are used, the finest last
# colours by night and by day: the land around, the sea from the horizon down, the region, its rim, the borders, the shade at the horizon, the ground of the texts
DARK = (("#0B2E74", "#1C4BA6", "#3D6FD0", "#A9C2F2"), ("#1C4FA8", "#0A2A68"), ("#2A62D6", "#5B92F5", "#A6C5FF", "#EAF1FF"), "#E3ECFF", "#6F98EA", "#3A66C4", ("#000000", .42), "#031A3E")
CLEAR = (("#A9BFEC", "#DCE7FC", "#FFFFFF", "#FFFFFF"), ("#B4C9F4", "#C6D7F7"), ("#4470D2", "#7FA5F2", "#CFDFFF", "#FFFFFF"), "#FFFFFF", "#FFFFFF", "#4F7ADB", ("#5B86E0", .5), "#F4F8FF")


def turned(lon, lat):
    """the unit vectors to the east, to the north and upwards at a place"""
    a, b = radians(lon), radians(lat)
    return np.float64([[-sin(a), cos(a), 0], [-sin(b)*cos(a), -sin(b)*sin(a), cos(b)], [cos(b)*cos(a), cos(b)*sin(a), sin(b)]])


def ball(ring):
    """[lon, lat, lon, lat, ...] -> points on the unit sphere"""
    p = np.radians(np.float64(ring).reshape(-1, 2))
    return np.stack([np.cos(p[:, 1])*np.cos(p[:, 0]), np.cos(p[:, 1])*np.sin(p[:, 0]), np.sin(p[:, 1])], 1)


def earth(n, R, cx, cy, px, py, look=DARK):
    """The part of the card below the horizon, as pixels: a globe of the radius R round cx, cy, turned so that the place of the news appears at px, py.
    -> BGR, and the height at which it begins"""
    around, seas, main_, rim_, border, inner, (tint, much), _ = look
    dusk = (1-bgr(tint))*much
    S = n.pic.scale
    data = atlas(True)
    m = Map(n.region, 0, 0, 100, 100, n.at, 0, n.land, large=True)
    rings = m.rings
    if n.at:
        lon, lat = n.at
    elif n.region == "world":
        lon, lat = 52, 30
    else:                                                   # without a place: the middle of the region
        p = np.concatenate([ball(r) for r in rings]).mean(0)
        lon, lat = np.degrees(atan2(p[1], p[0])), np.degrees(atan2(p[2], hypot(p[0], p[1])))
    a, b = (px-cx)/R, (cy-py)/R
    z, f = sqrt(1-a*a-b*b), sin(radians(lat))
    M = hypot(b, z)
    lat0 = np.degrees(asin(max(-1, min(1, f/M)))-atan2(b, z))
    lon0 = lon-np.degrees(asin(max(-1, min(1, a/max(cos(radians(lat)), .05)))))
    frame = turned(lon0, lat0)
    y0 = cy-R
    W, H = round(1080*S), round((1080-y0)*S)
    x = ((np.arange(W, dtype=np.float32)+.5)/S-cx)/R
    y = (cy-y0-(np.arange(H, dtype=np.float32)+.5)/S)/R
    x, y = np.meshgrid(x, y)
    d = x*x+y*y
    up = np.sqrt((1-d).clip(0, 1))
    # every pixel -> its point on the sphere -> its point on the flat reliefs
    e, o, u = frame.astype(np.float32)
    P = [x*e[i]+y*o[i]+up*u[i] for i in range(3)]
    v = h = None
    for region in VIEW.get(n.region, ("world", n.region)):
        at, (slope, high) = _relief(True)[region], _slopes(region, True)
        if region == "world":
            t = np.arcsin(sqrt(3)/2*P[2].clip(-1, 1))
            fx = 2*sqrt(3)*np.arctan2(P[1], P[0])*np.cos(t)/(3*(9*.003796*t**8+7*.000893*t**6-3*.081106*t*t+1.340264))
            fy = -(.003796*t**9+.000893*t**7-.081106*t**3+1.340264*t)
        else:
            c = turned(*CENTRE[region]).astype(np.float32)
            dot = lambda q: P[0]*q[0]+P[1]*q[1]+P[2]*q[2]
            k = np.sqrt(2/np.maximum(1+dot(c[2]), 1e-3))
            fx, fy = k*dot(c[0]), -k*dot(c[1])
        fx, fy = ((fx-at["x"])/at["step"]-.5).astype(np.float32), ((fy-at["y"])/at["step"]-.5).astype(np.float32)
        a_ = cv2.remap(slope, fx, fy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        b_ = cv2.remap(high, fx, fy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if v is None:
            v, h = a_, b_
        else:                                               # the finer picture where there is one, without a visible edge
            inside = (np.minimum(np.minimum(fx, slope.shape[1]-fx), np.minimum(fy, slope.shape[0]-fy))/90).clip(0, 1)
            v, h = v*(1-inside)+a_*inside, h*(1-inside)+b_*inside
    v = (v*1.9).clip(-1, 1)

    def flat(ring):
        """a ring on the picture; what lies behind the horizon is moved onto it"""
        q = ball(ring)@frame.T
        if (q[:, 2] < 0).all():
            return None
        far = q[:, 2] < 0
        q[far, :2] /= np.maximum(np.hypot(q[far, 0], q[far, 1]), 1e-9)[:, None]
        return np.stack([(cx+q[:, 0]*R)*S, (cy-q[:, 1]*R-y0)*S], 1)

    def drawn(shapes, wide=0):
        """rings as a soft-edged mask, or as lines of that width"""
        out = np.zeros((H, W), np.uint8)
        for ring in shapes:
            q = flat(ring)
            if q is None or q[:, 0].max() < 0 or q[:, 0].min() > W or q[:, 1].min() > H or len(q) < 3:
                continue
            q = np.int32(np.round(q*16))
            cv2.polylines(out, [q], True, 255, wide, cv2.LINE_AA, 4) if wide else cv2.fillPoly(out, [q], 255, cv2.LINE_AA, 4)
        return out.astype(np.float32)/255

    def coloured(colours, snow=(3600, 5400)):
        dark, level, light, white = map(bgr, colours)
        p = np.where(v[..., None] > 0, mix(level, light, v.clip(0, 1)), mix(level, dark, (-v).clip(0, 1)))
        return mix(p, mix(white, dark, (.12-v).clip(0, .75)), ease(h, *snow)*.8)
    near = [r for c in data["countries"].values() for r in c["shape"]]
    p = mix(np.broadcast_to(bgr(seas[1]), (H, W, 3)), bgr(seas[0]), np.broadcast_to(ease(y, .3, 1.02), (H, W))*.55)
    p = mix(p, coloured(around), drawn(near))
    p = mix(p, bgr(border), drawn(near, max(1, round(1*S)))*.5)
    main = drawn(rings)
    if n.region != "world":
        rim = cv2.GaussianBlur(np.roll(main, round(5*S), 0), (0, 0), 7*S)*(1-main)
        p = p*(1-rim[..., None]*dusk)
        p = mix(p, coloured(main_), main)
        p = mix(p, bgr(inner), drawn([r for q in data["provinces"] for r in q["shape"]] if n.region == "afghanistan" else near, max(1, round(.8*S)))*main*.6)
    if m.part:
        part = drawn(m.part)
        p = mix(p, coloured(FIRE), part)
        p = mix(p, bgr(WHITE), drawn(m.part, max(2, round(1.5*S))))
    if n.region != "world":
        p = mix(p, bgr(rim_), drawn(rings, max(1, round(1.2*S))))
    far = np.sqrt(d)                                        # the ground turns away towards the horizon
    p = p*(1-(ease(far, .86, 1.0)*(1-ease(far, .97, 1.0)*.4))[..., None]*dusk)
    return p.astype(np.float32), y0


def horizon(n, look=DARK):
    """photo above, the earth below: the place of the news just under the horizon, the texts further down on the globe"""
    night, floor = look is DARK, look[-1]
    ink = WHITE if night else NAVY
    top = 1080-104-n.tall-n.low
    R, px, py = 1400, n.flip(230), top-86
    cx = 540
    y0 = min(py-182, 560)
    cy = y0+R
    Y = ceil(cy-sqrt(R*R-540*540))+6
    s = image(shade(crop(n, 1080, Y, (.5, .5))), 0, 0, 1080, Y)
    ring = lambda r, fill, extra="": f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" {extra}/>'
    s += f'<defs>{grad("g1", ORANGE, GOLD, ORANGE, box=(0, 0, 1080, 0))}{shadow("g2", -8, 18, .38)}</defs>'
    s += f'<g filter="url(#g2)">{ring(R+20, "url(#g1)")}</g>{ring(R+7, WHITE)}'
    p, y = earth(n, R, cx, cy, px, py, look)
    H, S = p.shape[0], n.pic.scale
    v = y+(np.arange(H, dtype=np.float32)+.5)/S
    p = mix(p, bgr(floor), np.broadcast_to((ease(v, top-96, top+8)*(.955 if night else .97))[:, None], p.shape[:2]))
    p = p+np.random.default_rng(5).normal(0, .004, p.shape[:2]).astype(np.float32)[..., None]
    s += f'<defs>{clip("g3", f"""<circle cx="{cx}" cy="{cy}" r="{R}"/>""")}</defs><g clip-path="url(#g3)"><image x="0" y="{y}" width="1080" height="{1080-y}" preserveAspectRatio="none" href="{uri(p, "jpg", 94)}"/></g>'
    side = 1 if n.rtl else -1
    if n.at:
        s += pin(px, py, 96, ink, NAVY if night else WHITE)
    lx = n.flip(722 if n.at else 540)
    if n.at:
        s += trail(px+side*56, lx-side*150, py, ink)
    s += badge("g4", lx, py, both(n))
    return (svg(s+logo(1024, 196, dark=.4))+column(n, 48, top, 984, source(n, 30, "#CFE0FF" if night else "#21489A"), headline(n, 262, 60, 38, color=ink, strong=AMBER if night else STRONG), gap=19)
            + foot(n, 1040, .82, "#16377C" if night else INK, ink, x=48, w=984))


LOOKS = {"horizon": horizon, "dawn": lambda n: horizon(n, CLEAR)}
