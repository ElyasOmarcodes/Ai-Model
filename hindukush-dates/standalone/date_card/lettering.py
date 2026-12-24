"""The English weekdays as drawn lettering. All seven end in Y, and the line that carries the banner is the tail of that Y.

Letters of the same weight, whose width gives way like the drawn-out stroke in Pashto: FRIDAY and WEDNESDAY fill the same measure.
Shapes are written as corners, y downwards from the top of the letter. p = the pen: p.h height, p.v upright, p.b level strokes."""
from collections import namedtuple
from math import hypot

from .draw import SLOPE

Pen = namedtuple("Pen", "h v b")
ROUND = .64                                                 # fullness of the curves: .55 is a circle, 1 a corner
LEAN = .58                                                  # run per rise of the long arm of the Y
REST = 20                                                   # space between the letters and the line


def outline(corners):
    """corners (x, y) or, rounded, (x, y, length before, length after) -> path and polygon"""
    d, polygon = [], []
    for i, (x, y, *cut) in enumerate(corners):
        step = "L" if d else "M"
        if not cut:
            d.append(f"{step}{x:.2f} {y:.2f}")
            polygon.append((x, y))
            continue
        curve = []
        for (px, py, *_), length in zip((corners[i-1], corners[(i+1) % len(corners)]), cut):
            s = length/hypot(px-x, py-y)
            curve.append((x+(px-x)*s, y+(py-y)*s))
        (ax, ay), (bx, by) = curve
        curve = [(ax, ay), (ax+(x-ax)*ROUND, ay+(y-ay)*ROUND), (bx+(x-bx)*ROUND, by+(y-by)*ROUND), (bx, by)]
        d.append(step+"C".join(" ".join(f"{u:.2f} {v:.2f}" for u, v in part) for part in (curve[:1], curve[1:])))
        for t in (n/8 for n in range(9)):
            weights = (1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3
            polygon.append(tuple(sum(w*q[axis] for w, q in zip(weights, curve)) for axis in (0, 1)))
    return "".join(d)+"Z", polygon


def box(x0, x1, h):
    return [[(x0, 0), (x1, 0), (x1, h), (x0, h)]]


def slanted(thick, run, rise):
    """level width of a slanted stroke of this thickness"""
    return thick*hypot(run, rise)/rise


def bend(p, w, share=.49):
    """rounding of the great curves: outside along the level and the upright stroke, the same inside"""
    y = p.h*share
    x = min(w*.48, y*1.06)
    return x, y, max(x-p.v, 8), max(y-p.b, 8)


# ------------------------------------------------------------------------------------------------ the letters
# each returns its shapes; a shape is an outline and perhaps a hole
def _a(p, w):
    h, b = p.h, p.b
    top = .4*h+.4*max(w-1.02*h, 0)                          # the flat top grows with the width
    x = (w-top)/2
    f = slanted(p.v*.95, x, h)
    leg = lambda y: f+(1-y/h)*x                             # inner edge of the left leg at the height y
    peak, bar, foot = h*(1-(w/2-f)/x), .585*h, .8*h
    roof = [(w/2, peak)] if peak >= b else [(leg(b), b), (w-leg(b), b)]
    return [[[(0, h), (x, 0), (w-x, 0), (w, h), (w-f, h), (w-leg(foot), foot), (leg(foot), foot), (f, h)],
             roof+[(w-leg(bar), bar), (leg(bar), bar)]]]


def _d(p, w):
    x, y, i, j = bend(p, w)
    return [[[(0, 0), (w, 0, x, y), (w, p.h, y, x), (0, p.h)],
             [(p.v, p.b), (w-p.v, p.b, i, j), (w-p.v, p.h-p.b, j, i), (p.v, p.h-p.b)]]]


def _e(p, w):
    h, v, b = p
    m = .49*h-b/2
    return [[[(0, 0), (w*.985, 0), (w*.985, b), (v, b), (v, m), (w*.9, m), (w*.9, m+b), (v, m+b), (v, h-b), (w, h-b), (w, h), (0, h)]]]


def _f(p, w):
    h, v, b = p
    m = .53*h-b/2
    return [[[(0, 0), (w, 0), (w, b), (v, b), (v, m), (w*.92, m), (w*.92, m+b), (v, m+b), (v, h), (0, h)]]]


def _h(p, w):
    h, v, b = p
    m = .49*h-b/2
    return [[[(0, 0), (v, 0), (v, m), (w-v, m), (w-v, 0), (w, 0), (w, h), (w-v, h), (w-v, m+b), (v, m+b), (v, h), (0, h)]]]


def _i(p, w):
    return [box(0, w, p.h)]


def _m(p, w):
    h, v = p.h, p.v*.95
    low, foot = .9*h, .16*h                                 # lower edge of the middle and half its width
    f = slanted(p.v*.95, w/2-foot, low)
    notch = min(low*(w/2-f)/(w/2-foot), .64*h)
    return [box(0, v, h), box(w-v, w, h), [[(0, 0), (f, 0), (w/2, notch), (w-f, 0), (w, 0), (w/2+foot, low), (w/2-foot, low)]]]


def _n(p, w):
    h, v = p.h, p.v*.95
    f = min(slanted(p.v*.98, w-2*v, h), v*1.75)
    return [box(0, v, h), box(w-v, w, h), [[(0, 0), (f, 0), (w, h), (w-f, h)]]]


def _o(p, w):
    h, v, b = p
    x, y, i, j = bend(p, w)
    return [[[(0, 0, y, x), (w, 0, x, y), (w, h, y, x), (0, h, x, y)],
             [(v, b, j, i), (w-v, b, i, j), (w-v, h-b, j, i), (v, h-b, i, j)]]]


def _r(p, w):
    h, v, b = p
    low, side = .655*h, w*.97                               # lower and right edge of the bowl
    y = low*.49
    x = min(w*.42, y*1.15)
    i, j, run = max(x-v, 9), y-b, min(.36*w, .55*h)
    f = min(slanted(v*.9, run, h-low), v*1.35)
    return [[[(0, 0), (side, 0, x, y), (side, low, y, x), (v, low), (v, h), (0, h)],
             [(v, b), (side-v, b, i, j), (side-v, low-b, j, i), (v, low-b)]],
            [[(w-f-run, low-b*.6), (w-run, low-b*.6), (w, h), (w-f, h)]]]


def _s(p, w):
    h, v, b = p
    m, fall, end, cut = .488*h-b/2, .035*h, .03*w, .05*h    # the middle stroke falls from left to right
    up, low = (m+b-fall)/2, (h-m-fall)/2                    # half the height of the two bowls
    i, j, x = (m-fall-b)/2, (h-m-2*b-fall)/2, min(w*.42, .44*h)
    return [[[(w-end, 0), (w-end-cut, b), (v, b, 13, i), (v, m-fall, i, 13), (w, m+fall, x, low), (w, h, low, x), (end*.6, h), (end*.6+cut, h-b),
              (w-v, h-b, 13, j), (w-v, m+b+fall, j, 13), (0, m+b-fall, x, up), (0, 0, up, x)]]]


def _t(p, w):
    l, r = (w-p.v)/2, (w+p.v)/2
    return [[[(0, 0), (w, 0), (w, p.b), (r, p.b), (r, p.h), (l, p.h), (l, p.b), (0, p.b)]]]


def _u(p, w):
    h, v, b = p
    x, y, i, j = bend(p, w, .46)
    return [[[(0, 0), (v, 0), (v, h-b, j, i), (w-v, h-b, i, j), (w-v, 0), (w, 0), (w, h, y, x), (0, h, x, y)]]]


def _w(p, w):
    h, a = p.h, p.v*1.04
    l, r, m = .085*w, .425*w, .125*h                        # a foot from l to r, half the flat top of the middle
    return [[[(0, 0), (a, 0), (.275*w, .7*h), (w/2-m, .07*h), (w/2+m, .07*h), (.725*w, .7*h), (w-a, 0), (w, 0),
              (w-l, h), (w-r, h), (w/2, .36*h), (r, h), (l, h)]]]


def _y(p, w, tail=None):
    """The long arm runs through as in a small y. tail = (upper edge of the line, its thickness, x of its tip): the arm runs on
    below the letters, turns and becomes the line, cut at its end like the banner of the logo"""
    f, low = slanted(p.v*.97, LEAN, 1), .8*p.h              # level width of the long arm; there the short one meets it
    edge = lambda y: w-f-LEAN*y                             # left edge of the long arm at the height y
    a = slanted(p.v*.93, edge(low), low)
    t = (w-f-a)/(edge(low)+LEAN*low)
    arms = [(0, 0), (a, 0), (a+t*edge(low), t*low), (w-f, 0), (w, 0)]
    if tail:
        y, thick, tip = tail
        foot = [(w-LEAN*(y+thick), y+thick, 40, 46), (tip, y+thick), (tip+thick/SLOPE, y), (edge(y), y, 9, 9)]
    else:
        foot = [(w-LEAN*p.h, p.h), (edge(p.h), p.h)]
    return [[arms+foot+[(edge(low), low)]]]


# letter: how it is drawn, its width at rest in heights of the letter, how readily the width gives way
LETTERS = dict(A=(_a, 1.02, .95), D=(_d, .88, 1), E=(_e, .70, .9), F=(_f, .68, .9), H=(_h, .92, 1), I=(_i, .27, 0), M=(_m, 1.22, .8),
               N=(_n, .94, 1), O=(_o, .94, 1), R=(_r, .88, 1), S=(_s, .82, .95), T=(_t, .78, .95), U=(_u, .90, 1), W=(_w, 1.52, .6), Y=(_y, 1.06, .22))


# ------------------------------------------------------------------------------------------------ the word
def sides(shapes, h, n=22):
    """left and right end of the drawn letter at n heights"""
    edges = [(a, b) for shape in shapes for polygon in [outline(shape[0])[1]] for a, b in zip(polygon, polygon[1:]+polygon[:1])]
    out = []
    for y in (h*(i+.5)/n for i in range(n)):
        xs = [a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a, b in edges if (a[1] <= y) != (b[1] <= y)]
        out.append((min(xs), max(xs)))
    return out


def setting(name, wide):
    """pen, [(letter, x, width)] and length of the word; wide = 0 letters at rest, 1 about twice as wide. Neighbours are spaced
    by the area between them, so A and Y move together while E and D keep apart"""
    more = max(min(wide, 1), 0)                             # wide letters also want a little height, weight and air
    pen = Pen(101+15*more, 27+2*more, 22.5+1.5*more)
    gap, least = 17+8*more, 13+7*more
    x, w0, before, out = 0, 0, None, []
    for c in name:
        draw, width, gives = LETTERS[c]
        w = width*pen.h*(1+wide*gives) if gives else pen.v
        now = sides(draw(pen, w), pen.h)
        if before:
            free = [l-r for (_, r), (l, _) in zip(before, now)]
            area = sum(min(f+w0, .34*pen.h) for f in free)/len(free)
            near = least+4*(c == "Y")                       # the arm of the Y runs on towards its neighbour below the letters
            x += w0+max(gap-.8*area, near-w0-min(free))
        out.append((c, x, w))
        before, w0 = now, w
    return pen, out, x+w


def weekday(name, x0, x1, top, thick):
    """[(x, y, path)]: the line lies from x0 to x1 with its upper edge at top; the letters begin where this edge begins"""
    left = x0+thick/SLOPE
    low, high = -.4, 3
    for _ in range(40):                                     # the width that fills the measure
        wide = (low+high)/2
        low, high = (low, wide) if setting(name, wide)[2] > x1-left else (wide, high)
    pen, letters, _ = setting(name, wide)
    y, out = top-REST-pen.h, []
    for c, x, w in letters:
        shapes = _y(pen, w, (REST+pen.h, thick, x0-left-x)) if c == "Y" else LETTERS[c][0](pen, w)
        out += [(left+x, y, "".join(outline(contour)[0] for contour in shape)) for shape in shapes]
    return out
