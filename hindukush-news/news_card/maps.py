"""Maps of the regions, the Afghan provinces and the countries (Natural Earth, public domain), drawn at any size.
The pin stands where the news happened: a place is a province, a country or a pair (longitude, latitude)."""
import json
from functools import lru_cache
from math import asin, cos, hypot, radians, sin, sqrt
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE/"assets"/"maps.json").read_text(encoding="utf-8"))
LANGS = json.loads((HERE/"languages.json").read_text(encoding="utf-8"))
CENTRE = {"afghanistan": (67.2, 33.9), "middle_east": (45, 29), "asia": (92, 34), "europe": (18, 52), "africa": (18, 3), "america": (-88, 12)}


@lru_cache(None)
def atlas(large=False):
    """the outlines of all maps; large: the finer ones for a map that fills the card"""
    return json.loads((HERE/"assets"/"large"/"maps.json").read_text(encoding="utf-8")) if large else DATA


def project(lon, lat, centre=None):
    """degrees -> x to the right, y down. Around a centre: Lambert's equal-area projection; the whole world: Equal Earth"""
    if centre is None:
        t = asin(sqrt(3)/2*sin(radians(lat)))
        a, b, c, d = 1.340264, -.081106, .000893, .003796
        return 2*sqrt(3)*radians(lon)*cos(t)/(3*(9*d*t**8+7*c*t**6+3*b*t*t+a)), -(d*t**9+c*t**7+b*t**3+a*t)
    p, p0, l = radians(lat), radians(centre[1]), radians(lon-centre[0])
    k = sqrt(2/max(1+sin(p0)*sin(p)+cos(p0)*cos(p)*cos(l), 1e-9))
    return k*cos(p)*sin(l), -k*(cos(p0)*sin(p)-sin(p0)*cos(p)*cos(l))


def _inside(x, y, rings):
    """is the point inside? (even-odd rule)"""
    odd = False
    for r in rings:
        n = len(r)
        for i in range(0, n, 2):
            x0, y0, x1, y1 = r[i], r[i+1], r[i-2], r[i-1]
            if (y0 > y) != (y1 > y) and x < (x1-x0)*(y-y0)/(y1-y0)+x0:
                odd = not odd
    return odd


def _far(x, y, rings):
    """how far a point is from the nearest edge, in degrees"""
    best = 1e9
    for r in rings:
        for i in range(0, len(r), 2):
            (x0, y0), (dx, dy) = r[i-2:i] or r[-2:], (r[i]-r[i-2], r[i+1]-r[i-1])
            t = min(1, max(0, ((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy or 1)))
            best = min(best, hypot(x0+t*dx-x, y0+t*dy-y))
    return best


def _home(place, shapes, near):
    """the shape in which a place lies; for a place on the coast or on a border the nearest one, if it is not farther than `near` degrees"""
    if hit := next((s for s in shapes if _inside(*place, s)), None):
        return hit
    far, i = min((_far(*place, s), i) for i, s in enumerate(shapes))
    return shapes[i] if far < near else None


def same(s):
    """names are compared without regard to spaces, hyphens and the ways of writing ا ک گ ی"""
    return "".join({"آ": "ا", "ك": "ک", "ګ": "گ", "ي": "ی", "ې": "ی", "ۍ": "ی", "ى": "ی", "ڼ": "ن", "ړ": "ر", "\u200c": "", " ": "", "-": ""}.get(c, c) for c in s).casefold()


PLACES = {same(p[k]): p for p in (*json.loads((HERE/"places.json").read_text(encoding="utf-8")), *DATA["provinces"]) for k in LANGS}
COUNTRIES = {same(n): code for code, c in DATA["countries"].items() for n in (code, *c["name"], *(t["countries"].get(code) for t in LANGS.values())) if n}
COUNTRIES.update({"pse": "PSX", "ssd": "SDS", "esh": "SAH", "xkx": "KOS"})              # the usual letters where Natural Earth has its own


def find(place, lang):
    """"هرات", "Herat", "تورخم" (places.json), "SYR", "Syria", "سوریه", (lon, lat), (name, lon, lat) or {"ps": name, "fa": name, "en": name, "at": (lon, lat)}
    -> (lon, lat); its name in the language of the card, or ""; the letters of the country, if a country was asked for"""
    if place is None or place == "":
        return None, "", None
    if isinstance(place, dict):
        return tuple(place["at"]), place.get(lang, ""), None
    if not isinstance(place, str):
        *name, lon, lat = place
        return (lon, lat), name[0] if name else "", None
    if p := PLACES.get(same(place)):
        return tuple(p["at"]), p[lang], None
    if code := COUNTRIES.get(same(place)):
        c = DATA["countries"][code]
        return tuple(c["at"]), LANGS[lang]["countries"].get(code) or {"fa": c["name"][1], "en": c["name"][0]}.get(lang) or "", code
    raise ValueError(f"Unknown place {place!r}: use a province of Afghanistan, a country, its three letters (SYR), a name in places.json, (lon, lat) or (name, lon, lat)")


@lru_cache(None)
def _countries(region, large=False):
    """the outlines of the countries on the map of a region, each with the box around it, not yet enlarged"""
    out, data = [], atlas(large)
    for c in data["around"].get(region, data)["countries"]:
        for r in data["countries"][c]["shape"]:
            p = [project(r[i], r[i+1], CENTRE.get(region)) for i in range(0, len(r), 2)]
            x, y = zip(*p)
            out.append((min(x), min(y), max(x), max(y), p))
    return out


class Map:
    """a region drawn as large as fits into the box x, y, w, h. part: the province in which the pin stands, or on the maps of larger regions the country"""

    def __init__(self, region, x, y, w, h, pin=None, high=0, land=None, large=False):
        """pin, high: the place of a pin and its height; map and pin together then stand in the middle of the box. land: the letters of its country.
        large: with the finer outlines and mountains, for a map as large as the card"""
        self.data, self.large = atlas(large), large
        self.region, self.rings, self.centre, self.window = region, self.data["regions"][region], CENTRE.get(region), (x, y, w, h)
        flat = [project(r[i], r[i+1], self.centre) for r in self.rings for i in range(0, len(r), 2)]
        (x0, x1), (y0, y1) = [(min(v), max(v)) for v in zip(*flat)]
        self.k = min(w/(x1-x0), h/(y1-y0))
        self.dx, self.dy = x+(w-(x1-x0)*self.k)/2-x0*self.k, y+(h-(y1-y0)*self.k)/2-y0*self.k
        self.box = x0*self.k+self.dx, y0*self.k+self.dy, (x1-x0)*self.k, (y1-y0)*self.k
        if pin and high:                                    # the head of the pin is 0.7 of its height wide
            px, py = self.at(*pin)
            a, b = min(self.box[0], px-.35*high), max(self.box[0]+self.box[2], px+.35*high)
            c, d = min(self.box[1], py-high), max(self.box[1]+self.box[3], py)
            k = min(1, w/(b-a), h/(d-c)) if b-a > w or d-c > h else 1
            if k < .999:
                self.__init__(region, x+w*(1-k)/2, y+h*(1-k)/2, w*k, h*k, large=large)
                self.window = x, y, w, h
                px, py = self.at(*pin)
                a, b = min(self.box[0], px-.35*high), max(self.box[0]+self.box[2], px+.35*high)
                c, d = min(self.box[1], py-high), max(self.box[1]+self.box[3], py)
            mx, my = x+w/2-(a+b)/2, y+h/2-(c+d)/2
            self.dx, self.dy = self.dx+mx, self.dy+my
            self.box = self.box[0]+mx, self.box[1]+my, *self.box[2:]
        self.pin, self.high, self.part = pin, high, None
        if pin and region == "afghanistan":
            self.part = _home(pin, [p["shape"] for p in self.data["provinces"]], .2)
        elif pin:
            self.part = self.data["countries"][land]["shape"] if land else _home(pin, [c["shape"] for c in self.data["countries"].values()], 1)

    def nearer(self, want=42, free=460, most=2.2):
        """On the maps of large regions a country can be very small, or hidden behind the pin. The map comes nearer until the country is `want` wide and
        `free` square units of it are seen beside the pin. It also moves, so that the pin stands further to the middle; the window cuts off the rest"""
        if not self.part or self.region == "afghanistan":
            return self
        px, py = self.at(*self.pin)
        x, y, w, h = self.window
        land = [np.array(r)-(px, py) for r in self.points(self.part)]
        size = np.ptp(max(land, key=len), axis=0).max()
        for z in np.arange(1, most+.01, .1):
            m = np.zeros((int(h), int(w)), np.uint8)
            cv2.fillPoly(m, [np.int32(p*z+(w/2, h*.6)) for p in land], 1)
            tip, head = (int(w/2), int(h*.6)), self.high*.35
            cv2.circle(m, (tip[0], int(tip[1]-self.high*.65)), int(head), 0, -1)
            cv2.fillPoly(m, [np.int32([tip, (tip[0]-head*.9, tip[1]-self.high*.5), (tip[0]+head*.9, tip[1]-self.high*.5)])], 0)
            if size*z >= want and m.sum() >= free:
                break
        if z > 1:
            t = min(1, (z-1)*1.3)*.75
            qx, qy = px+(x+w/2-px)*t, py+(y+(h+self.high*.6)/2-py)*t
            qy = min(max(qy, y+self.high), y+h)
            self.dx, self.dy, self.k = qx-(px-self.dx)*z, qy-(py-self.dy)*z, self.k*z
            self.box = (self.box[0]-px)*z+qx, (self.box[1]-py)*z+qy, self.box[2]*z, self.box[3]*z
        return self

    def at(self, lon, lat):
        """a place -> its point on the card"""
        x, y = project(lon, lat, self.centre)
        return x*self.k+self.dx, y*self.k+self.dy

    def points(self, rings):
        """rings of degrees -> rings of points on the card"""
        return [[self.at(r[i], r[i+1]) for i in range(0, len(r), 2)] for r in rings]

    def path(self, rings=None):
        """the outline of the region or of other rings (a province, a country) as an SVG path"""
        return "".join("M"+"L".join(f"{x:.1f} {y:.1f}" for x, y in r)+"Z" for r in self.points(rings or self.rings))

    def borders(self, x, y, w, h):
        """the borders of the countries that touch the window x, y, w, h"""
        a, b, c, d = (x-self.dx)/self.k, (y-self.dy)/self.k, (x+w-self.dx)/self.k, (y+h-self.dy)/self.k
        return "".join("M"+"L".join(f"{u*self.k+self.dx:.1f} {v*self.k+self.dy:.1f}" for u, v in p)+"Z"
                       for x0, y0, x1, y1, p in _countries(self.region, self.large) if x0 < c and x1 > a and y0 < d and y1 > b)

    def beyond(self):
        """does the country of the pin reach far out of the region, like Russia out of Europe?"""
        x, _, w, _ = self.box
        xs = [p[0] for r in self.points(self.part) for p in r]
        return (min(xs) < x-.1*w or max(xs) > x+1.1*w) and _inside(*self.pin, self.rings)

    def parts(self):
        """the outlines of all provinces (only Afghanistan has them)"""
        return "".join(self.path(p["shape"]) for p in self.data["provinces"]) if self.region == "afghanistan" else ""
