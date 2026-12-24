"""Maps of the regions, the Afghan provinces and the countries (Natural Earth, public domain), drawn at any size.
The pin stands where the news happened: a place is a province, a country or a pair (longitude, latitude)."""
import json
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parent/"assets"/"maps.json").read_text(encoding="utf-8"))
CENTRE = {"afghanistan": (67.2, 33.9), "middle_east": (45, 29), "asia": (92, 34), "europe": (18, 52), "africa": (18, 3), "america": (-88, 12)}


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


def same(s):
    """names are compared without regard to the ways of writing ک گ ی"""
    return "".join({"ك": "ک", "ګ": "گ", "ي": "ی", "ې": "ی", "ى": "ی", "ڼ": "ن", "ړ": "ر", "\u200c": ""}.get(c, c) for c in s).casefold().strip()


PROVINCES = {same(p[k]): p for p in DATA["provinces"] for k in ("ps", "fa", "en")}
COUNTRIES = {same(n): code for code, c in DATA["countries"].items() for n in (code, *c["name"]) if n}


def find(place, t, lang):
    """"هرات", "Herat", "SYR", "Syria", "سوریه", (lon, lat), (name, lon, lat) or {"ps": name, "fa": name, "en": name, "at": (lon, lat)}
    -> (lon, lat), its name in the language of the card or "" """
    if place is None or place == "":
        return None, ""
    if isinstance(place, dict):
        return tuple(place["at"]), place.get(lang, "")
    if not isinstance(place, str):
        *name, lon, lat = place
        return (lon, lat), name[0] if name else ""
    if p := PROVINCES.get(same(place)):
        return tuple(p["at"]), p[lang]
    if code := COUNTRIES.get(same(place)):
        c = DATA["countries"][code]
        return tuple(c["at"]), t.get("countries", {}).get(code) or {"fa": c["name"][1], "en": c["name"][0]}.get(lang) or ""
    raise ValueError(f"Unknown place {place!r}: use a province of Afghanistan, a country, its three letters (SYR), (lon, lat) or (name, lon, lat)")


class Map:
    """a region drawn as large as fits into the box x, y, w, h"""

    def __init__(self, region, x, y, w, h, pin=None, high=0):
        """pin, high: the place of a pin and its height; map and pin together then stand in the middle of the box"""
        self.region, self.rings, self.centre = region, DATA["regions"][region], CENTRE.get(region)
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
                self.__init__(region, x+w*(1-k)/2, y+h*(1-k)/2, w*k, h*k)
                px, py = self.at(*pin)
                a, b = min(self.box[0], px-.35*high), max(self.box[0]+self.box[2], px+.35*high)
                c, d = min(self.box[1], py-high), max(self.box[1]+self.box[3], py)
            mx, my = x+w/2-(a+b)/2, y+h/2-(c+d)/2
            self.dx, self.dy = self.dx+mx, self.dy+my
            self.box = self.box[0]+mx, self.box[1]+my, *self.box[2:]

    def at(self, lon, lat):
        """a place -> its point on the card"""
        x, y = project(lon, lat, self.centre)
        return x*self.k+self.dx, y*self.k+self.dy

    def path(self, rings=None):
        """the outline of the region or of other rings (a province, a country) as an SVG path"""
        out = []
        for r in rings or self.rings:
            out.append("M"+"L".join("{:.1f} {:.1f}".format(*self.at(r[i], r[i+1])) for i in range(0, len(r), 2))+"Z")
        return "".join(out)

    def part(self, place):
        """the province, or on the maps of larger regions the country, in which a place lies: its rings, or None"""
        if self.region == "afghanistan":
            return next((p["shape"] for p in DATA["provinces"] if _inside(*place, p["shape"])), None)
        return next((c["shape"] for c in DATA["countries"].values() if _inside(*place, c["shape"])), None)

    def parts(self):
        """the outlines of all provinces (only Afghanistan has them)"""
        return "".join(self.path(p["shape"]) for p in DATA["provinces"]) if self.region == "afghanistan" else ""
