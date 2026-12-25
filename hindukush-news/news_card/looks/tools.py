"""What the new designs share: windows of any shape for the photo, light grounds, the logo on light, maps with their names."""
from math import acos, hypot, tan

import cv2
import numpy as np

from ..draw import (_U, _WIDE, AMBER, CLEAR, FIRE, FLAP, FOG, GLOBE, GOLD, LOGO, MIST, NAVY, ORANGE, ROYAL, SOCIAL, WHITE, clip, grad, line, mask, path, pin, rect, shadow,
                    terrain, txt)
from ..maps import Map
from ..photo import bgr, ease, mix, uri

INK, STRONG, BLUE, DEEP = "#0B2A5C", "#E56F00", "#2450B4", "#14307A"
SEA = "#B9CDF4"                                             # the sea on a light map


# ------------------------------------------------------------------------------------------------ shapes
def rounded(points, r):
    """a closed path through the points with soft corners, also where a corner points inwards; r: one radius for all, or one for every point"""
    n = len(points)
    r, out = list(r) if isinstance(r, (list, tuple)) else [r]*n, []
    for i, (x, y) in enumerate(points):
        (ax, ay), (bx, by) = points[i-1], points[(i+1) % n]
        a, b = hypot(ax-x, ay-y), hypot(bx-x, by-y)
        if not r[i] or not a or not b:
            out.append(f"{x:.2f} {y:.2f}")
            continue
        half = acos(max(-1, min(1, ((ax-x)*(bx-x)+(ay-y)*(by-y))/(a*b))))/2
        t = min(r[i]/tan(half), a/2.02, b/2.02)
        p, q = (x+(ax-x)*t/a, y+(ay-y)*t/a), (x+(bx-x)*t/b, y+(by-y)*t/b)
        c = .56 if half > .7 else .42
        out.append(f"{p[0]:.2f} {p[1]:.2f}C{p[0]+(x-p[0])*c:.2f} {p[1]+(y-p[1])*c:.2f} {q[0]+(x-q[0])*c:.2f} {q[1]+(y-q[1])*c:.2f} {q[0]:.2f} {q[1]:.2f}")
    return "M"+"L".join(out)+"Z"


def box(x, y, w, h, r):
    """a rectangle with soft corners; r: one radius, or (upper left, upper right, lower right, lower left)"""
    return rounded([(x, y), (x+w, y), (x+w, y+h), (x, y+h)], r)


def sail(x, y, w, h, r=40, s=.6, tip=0):
    """the banner of the logo: upright sides h high, both ends rising to the right; y = its highest point"""
    return rounded([(x, y+s*w), (x+w, y), (x+w, y+h), (x, y+h+s*w)], (r, tip, r, tip))


# ------------------------------------------------------------------------------------------------ the photo
def grade(a, much=1.):
    """all photos of a day get a little closer to each other: calmer colours, clear blacks with a breath of the blue of the brand"""
    grey = a.mean(2, keepdims=True)
    b = mix(grey, a, 1-.08*much)
    b = b+(.5-np.abs(b-.5))*(b-.5)*.22*much                  # a little more contrast in the middle
    return mix(b, b*np.float32([1.05, 1.0, .965]), much*.6).clip(0, 1)


def crop(n, w, h, mid=(.5, .5), zoom=1.):
    """the photo covering a box w x h and no more, what matters at `mid` of the box: pixels, 0..1"""
    p = n.pic
    k = max(w/p.w, h/p.h)*zoom
    a, b, c, d = p.box
    x, y = w*mid[0]-k*(a+c)/2, h*mid[1]-k*(b+d)/2
    if p.faces and k*(d-b) > h:
        y = .06*h-k*b
    x, y = min(0, max(x, w-k*p.w)), min(0, max(y, h-k*p.h))
    x0, y0, x1, y1 = -x/k, -y/k, (w-x)/k, (h-y)/k
    size, q = (round(w*p.scale), round(h*p.scale)), k*p.scale
    v = p.a[int(y0):max(int(y0)+2, min(p.h, round(y1))), int(x0):max(int(x0)+2, min(p.w, round(x1)))]
    v = cv2.resize(v, size, interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_LANCZOS4)
    if q > 1.15:
        v = v+.45*(v-cv2.GaussianBlur(v, (0, 0), 1.1*q))
    return grade(v.clip(0, 1))


def image(a, x, y, w, h, extra="", kind="jpg"):
    noise = np.random.default_rng(7).normal(0, .004, a.shape[:2]).astype(np.float32)[..., None]
    if a.shape[2] == 4:
        noise = noise*np.float32([1, 1, 1, 0])
    return f'<image x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" preserveAspectRatio="none" href="{uri(a+noise, "webp" if a.shape[2] == 4 else kind, 95)}" {extra}/>'


def window(n, name, d, x, y, w, h, mid=(.5, .5), work=None, extra=""):
    """the photo seen through the path d, which lies in the box x, y, w, h. work: what is done to its pixels before"""
    a = crop(n, w, h, mid)
    return f'<defs>{clip(name, path(d, "#000"))}</defs><g clip-path="url(#{name})" {extra}>{image(work(a) if work else a, x, y, w, h)}</g>'


def ramp(a, axis=0):
    """0..1 along the height (0) or the width (1) of pixels, ready to be mixed"""
    v = (np.arange(a.shape[axis], dtype=np.float32)+.5)/a.shape[axis]
    return v[:, None] if axis == 0 else v[None, :]


def shade(a, light=.9):
    """a natural shade at the upper right corner, where the logo hangs; the brighter the photo there, the deeper"""
    h, w = a.shape[:2]
    y, x = ramp(a)*h/w, ramp(a, 1)
    bright = float(np.clip((np.percentile(a[:int(w*.107), int(w*.74):int(w*.955)].mean(2), 75)-.2)*1.4, .12, .8))*light
    return mix(a, a*bgr("#38538E"), ease(1-np.hypot((x-.9)/.62, (y+.01)/.33), 0, 1)*bright)


def laid(n, h, mid):
    """all pixels of the card, the photo in its upper part h high, with the shade for the logo: for designs in which it melts into something"""
    p = n.pic
    a = grade(p.lay(0, 0, 1080, h, mid))
    k = round(380*p.scale)
    a[:k] = shade(a[:k])
    return a


# ------------------------------------------------------------------------------------------------ grounds
def ground(top="#FFFFFF", low="#DFE8FB", name="gd", way=(0, 0, 420, 1080)):
    return f'<defs>{grad(name, top, low, box=way)}</defs>{rect(0, 0, 1080, 1080, f"url(#{name})")}'


def flap(x, y, w, fill, extra=""):
    """the banner of the logo itself, w wide, its upper left corner of the box at x, y"""
    k = w/208
    return f'<g transform="translate({x-283*k:.2f} {y+6*k:.2f}) scale({k:.5f})" {extra}>{path(FLAP, fill)}</g>'


def backdrop(name="bd"):
    """the ground of the rate card: pale blue, large banners of the logo in white, blue and orange"""
    d = (f'<radialGradient id="{name}0" gradientUnits="userSpaceOnUse" cx="1080" cy="0" r="760"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
         + grad(name+"1", "#EAF1FF", "#C9D9F8", box=(200, 0, 560, 1080))+grad(name+"2", WHITE, "#CFDDFA")+grad(name+"3", "#6F9BF2", "#2B53AB", "#173A8C")
         + grad(name+"4", "#FFC53D", "#FF9408", "#F27400", to=(0, 1))+shadow(name+"5", 20, 34, .16))
    s = f'<defs>{d}</defs>{rect(0, 0, 1080, 1080, f"url(#{name}1)")}{rect(0, 0, 1080, 1080, f"url(#{name}0)")}<g filter="url(#{name}5)">'
    for x, y, w, i in ((420, -330, 900, 2), (-270, 330, 820, 3), (640, 410, 520, 4), (360, 720, 620, 2), (-90, 850, 330, 4)):
        s += flap(x, y, w, f"url(#{name}{i})")
    return s+"</g>"


def big(x, y, w, fill, extra=""):
    """the letters of the logo, very large, as a quiet figure of the ground"""
    return f'<g transform="translate({x} {y}) scale({w/5170:.5f})" {extra}><g transform="{LOGO["tr"]}">{path(LOGO["letters"]+LOGO["he"], fill)}</g></g>'


def blur(name, much):
    return f'<filter id="{name}" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="{much}"/></filter>'


# ------------------------------------------------------------------------------------------------ logo and addresses
def logo(right, w, letters=WHITE, flap="url(#lg)", sign="url(#lg)", dark=0):
    """the logo hangs by its banner from the upper edge; right = its right edge. dark: strength of the soft shadow behind it on photos"""
    k = w/(_WIDE[1]-_WIDE[0])
    y = -4+(93*_U-40)*k
    out = f'<defs>{grad("lg", ORANGE, GOLD)}'
    back = ""
    if dark:
        shape = path(LOGO["letters"]+LOGO["he"], "#00102E", f'stroke="#00102E" stroke-width="{30/k:.0f}" transform="{LOGO["tr"]}"')
        out += "".join(f'<filter id="{i}" x="-30%" y="-90%" width="160%" height="280%"><feGaussianBlur stdDeviation="{b/k:.1f}"/></filter>' for i, b in (("ls", 16), ("lt", 4)))
        back = f'<g filter="url(#ls)" opacity="{dark}">{shape}</g><g filter="url(#lt)" opacity="{dark*.55:.2f}">{shape}</g>'
    return (out+f'</defs><g transform="translate({right-_WIDE[1]*k:.2f} {y:.2f}) scale({k:.5f})">{back}'
            f'<g transform="translate({60-318*_U:.1f} {40-87*_U:.1f}) scale({_U:.4f})">{path(FLAP, flap)}</g>'
            f'<g transform="{LOGO["tr"]}">{path(LOGO["letters"], letters)}{path(LOGO["he"], sign)}</g></g>')


def icons(k, tile, ink, gap=8, r=11):
    """the four networks; tile: colour of the little squares behind them, or None"""
    one = lambda d: (f'<span style="width:{38*k:.1f}px;height:{38*k:.1f}px;border-radius:{r*k:.1f}px;{f"background:{tile};" if tile else ""}display:grid;place-items:center">'
                     f'<svg width="{(20 if tile else 25)*k:.1f}" height="{(20 if tile else 25)*k:.1f}" viewBox="0 0 24 24">{path(d, ink)}</svg></span>')
    return f'<span style="display:flex;gap:{gap*k:.1f}px">{"".join(map(one, SOCIAL.values()))}</span>'


def globe(k, ink):
    return f'<svg width="{25*k:.1f}" height="{25*k:.1f}" viewBox="0 0 24 24" style="flex:none">{GLOBE.replace(WHITE, ink)}</svg>'


def pill(n, y, k=1., ground_="#FFFFFF", ink=NAVY, x=540, look="box-shadow:0 8px 24px rgba(16,42,100,.16)", rule="#C6D3EE"):
    """site, handle and networks in one long rounded label in the middle, as on the rate card"""
    bar = f'<span style="width:1.5px;height:{30*k:.0f}px;background:{rule}"></span>'
    return (f'<div class="a" style="left:{x}px;top:{y}px;transform:translate(-50%,-50%);display:flex;align-items:center;gap:{18*k:.0f}px;direction:ltr;height:{62*k:.0f}px;padding:0 {28*k:.0f}px;'
            f'border-radius:{31*k:.0f}px;background:{ground_};color:{ink};white-space:nowrap;{look}"><span style="display:flex;align-items:center;gap:{10*k:.0f}px;font:700 {25*k:.1f}px/1 Modam">{globe(k, ink)}{n.t["site"]}</span>'
            f'{bar}<span style="font:400 {23*k:.1f}px/1 Modam">{n.t["handle"]}</span>{icons(k*.86, None, ink, 2)}</div>')


def badge(name, x, y, text, dark=.34):
    """the place of the news on a long white label, its middle at x, y"""
    return (f'<defs><filter id="{name}" filterUnits="userSpaceOnUse" x="0" y="{y-90:.0f}" width="1080" height="220" color-interpolation-filters="sRGB">'
            f'<feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#000A20" flood-opacity="{dark}"/></filter></defs>'
            f'<g filter="url(#{name})">{rect(x-150, y-29, 300, 58, WHITE, 29)}</g>'+txt(x, y+10, text, 27, NAVY, 700, fit=262))


def trail(x0, x1, y, ink):
    """a dotted line from the pin to what belongs to it"""
    return line(f"M{x0} {y}H{x1}", ink, 5.5, 'stroke-linecap="round" stroke-dasharray=".1 13"')


def haze(name, colour):
    """a breath of the ground behind the logo, where a map fills the card"""
    return (f'<defs><radialGradient id="{name}" gradientUnits="userSpaceOnUse" cx="940" cy="40" r="330" gradientTransform="translate(940 40) scale(1 .56) translate(-940 -40)">'
            f'<stop offset=".25" stop-color="{colour}" stop-opacity=".94"/><stop offset="1" stop-color="{colour}" stop-opacity="0"/></radialGradient></defs>{rect(500, 0, 580, 300, f"url(#{name})")}')


# ------------------------------------------------------------------------------------------------ the map and its names
LIGHT = (FOG, CLEAR, WHITE, "#6E95E4", WHITE, .34)
DARK = (MIST, ROYAL, "#4A76D8", "#2D5CC4", "#E3ECFF", .55)
NIGHT = (("#02142F", "#08285A", "#143B7E", "#1D4C99"), ROYAL, "#1E4C9C", "#2D5CC4", "#E3ECFF", .6)              # the same on navy
CLOTH = (("#EE8F0C", "#FFA81E", "#FFC763", "#FFD890"), ("#0A2A62", "#17459C", "#4E7FE0", "#DCE8FF"), "#FFC463", "#3E6CCB", WHITE, .3)          # a blue region on orange
WARM = (("#F08A10", "#FFA526", "#FFBE57", "#FFD48A"), ("#0C2E6E", "#1A4BA8", "#5B8BE8", "#DCE8FF"), "#FFC067", "#4A78D6", WHITE, .28)           # the same, a little lighter
SEAS = (("#0A2A66", "#123C8C", "#1F54B4", "#3E6FCE"), ("#1D4DB4", "#3A70DE", "#7BA4FA", "#CFDEFF"), "#3F6FD2", "#2A5AC4", "#E3ECFF", .6)        # a map that fills a dark card


def locator(n, m, win, look, r=0, veil="", near=True, name="g"):
    """The region among its neighbours, raised like a model, the place of the news in amber. win: the window it fills, r: its round corners;
    look: colours of the neighbours, the region, the borders, the provinces, the rim, and its shadow; veil: a mask for the neighbours alone"""
    around, main, border, inner, rim, lift = look
    i = lambda s: name+s
    s = f'<defs>{clip(i("w"), rect(*win, "#000", r))}{shadow(i("s"), 3, 5, lift)}{clip(i("r"), path(m.path(), "#000"))}</defs><g clip-path="url(#{i("w")})">'
    borders = m.borders(*win)
    if near and n.region in m.data["around"]:
        land = terrain(m, around, i("a"), win, m.data["around"][n.region]["shape"], n.pic.scale, 1.1)+line(borders, border, .9, 'stroke-linejoin="round"')
        s += f'<g mask="url(#{veil})">{land}</g>' if veil else land
    s += f'<g filter="url(#{i("s")})">{path(m.path(), main[1])}</g>'+terrain(m, main, i("m"), win, scale=n.pic.scale)
    s += f'<g clip-path="url(#{i("r")})">{line(m.parts() or borders, inner, .8, """stroke-linejoin="round" """)}</g>'+line(m.path(), rim, 1.5, 'stroke-linejoin="round"')
    if m.part:
        fire = terrain(m, FIRE, i("p"), win, m.part, n.pic.scale)+line(m.path(m.part), rim, 1.3, 'stroke-linejoin="round"')
        s += f'<g clip-path="url(#{i("r")})">{fire}</g>{line(m.path(), rim, 1.5)}' if m.beyond() else fire
    return s+"</g>"


def chart(n, x, y, w, h, high):
    """the map of the news in the box x, y, w, h with a pin `high`"""
    return Map(n.region, x, y, w, h, n.at, high, n.land).nearer()


def stick(n, m, high, fill, hole):
    return pin(*m.at(*n.at), high, fill, hole) if n.at else ""


def centre_foot(n, y, k=.86, tile="#16377C", ink=WHITE, slash=AMBER, sign=WHITE):
    """site / handle and networks in the middle of the card, as on the date card"""
    chip = f'<span style="width:{38*k:.1f}px;height:{38*k:.1f}px;border-radius:{11*k:.1f}px;background:{tile};display:grid;place-items:center">{globe(k*.8, sign)}</span>'
    return (f'<div class="a" style="left:0;width:1080px;top:{y-30}px;height:60px;display:flex;justify-content:center;align-items:center;gap:{20*k:.0f}px;direction:ltr;color:{ink};white-space:nowrap">'
            f'<span style="display:flex;align-items:center;gap:{14*k:.0f}px;font:700 {26*k:.1f}px/1 Modam">{chip}{n.t["site"]}</span>'
            f'<i style="width:{3*k:.1f}px;height:{30*k:.0f}px;background:{slash};transform:skewX(-23deg)"></i>'
            f'<span style="display:flex;align-items:center;gap:{16*k:.0f}px;font:400 {24*k:.1f}px/1 Modam">{n.t["handle"]}{icons(k, tile, sign)}</span></div>')


def both(n):
    """place and region in one line"""
    return f'{n.spot}{"،" if n.rtl else ","} {n.area}' if n.spot else n.area


def names(n, x, y, w, first, second, k=1.):
    """the place of the news and below it the region; without a place the region alone. y: the baseline of the last line"""
    if not n.spot:
        return txt(x, y-6*k, n.area, 27*k, first, 700, fit=w)
    return txt(x, y-31*k, n.spot, 27*k, first, 700, fit=w)+txt(x, y, n.area, 20*k, second, 400, fit=w)


def fade(name, x, y, r, inner, k=1.):
    """a round mask, full up to `inner` of the radius, empty at the radius; k: its height in widths"""
    return (f'<defs><radialGradient id="{name}g" gradientUnits="userSpaceOnUse" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" gradientTransform="translate({x:.1f} {y:.1f}) scale(1 {k:.3f}) translate({-x:.1f} {-y:.1f})">'
            f'<stop offset="{inner}" stop-color="#fff"/><stop offset="{(1+inner)/2:.3f}" stop-color="#777"/><stop offset="1" stop-color="#000"/></radialGradient>{mask(name, rect(0, 0, 1080, 1080, f"url(#{name}g)"))}</defs>')


def start(n, foot, least=205):
    """Where the lower part of a card begins and where its texts begin, if they end `foot` above the lower edge. A short headline still leaves
    `least` for the map beside it, and stands in the middle of that room"""
    top = 1080-foot-n.tall-n.low
    y = min(top, 1080-foot-least)
    return y, y+(top-y)/2


def over(m, w, h):
    """has the map come nearer, so that the region is larger than its place?"""
    return m.box[2] > w*1.04 or m.box[3] > h*1.04


def open_map(n, x, y, w, h, high=52, look=LIGHT, first=NAVY, second="#48639B", fill=NAVY, hole=WHITE, k=1.08, wide=1.3, up=0, title=True):
    """the map lies openly on the ground, without a frame: the neighbours fade away, the names stand right below the region.
    title: False leaves the names out"""
    low = (78 if n.spot else 44)*k if title else 0
    m = chart(n, x, y, w, h-low, high)
    if over(m, w, h-low):                                   # only a piece of the region is seen: it fades away inside its box, so that it never touches photo or texts
        if (cut := h-low-1.12*w) > 0:                       # a round piece, not an egg
            y, h = y+cut*(1-up)/2, h-cut
            m = chart(n, x, y, w, h-low, high)
        u, v, r, e = x+w/2, y+(h-low)/2, w/2+4, (h-low)/w
        s = fade("soft", u, v, r, .3, e)+fade("rim", u, v, r, .74, e)
        s += f'<g mask="url(#rim)">{locator(n, m, (x-6, y-6, w+12, h-low+12), look, 0, "soft", name="o")}</g>'+stick(n, m, high, fill, hole)
        return s+(names(n, u, y+h, w, first, second, k) if title else "")
    if up:                                                  # not in the middle of its box but nearer to the upper edge
        lift = up*max(0, min(m.box[1], m.at(*n.at)[1]-high if n.at else 1e9)-y)
        m.dy, m.box = m.dy-lift, (m.box[0], m.box[1]-lift, *m.box[2:])
    a, b, c, d = max(m.box[0], x-.12*w), min(m.box[0]+m.box[2], x+1.12*w), max(m.box[1], y-.1*h), min(m.box[1]+m.box[3], y+h-low+4)
    u, v, r = (a+b)/2, (c+d)/2, max((b-a)/2, (d-c)/2)*wide
    e = min(1.15, max(.8, (d-c)/(b-a)*1.12))
    s = fade("soft", u, v, r, .5, e)+locator(n, m, (u-r*1.05, v-r*e*1.05, 2.1*r, 2.1*r*e), look, 0, "soft", name="o")+stick(n, m, high, fill, hole)
    return s+(names(n, min(max(u, x+w*.42), x+w*.58), min(y+h, d+low), w, first, second, k) if title else "")
