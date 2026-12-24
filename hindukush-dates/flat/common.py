"""Tools for the flat date cards. Every text stands on an exact baseline; the only ornaments are pieces of the logo:
its slanted banner, its round dots, its letters as a quiet drawing on the ground, and the drawn-out stroke of the weekday."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"work"))
import kit  # noqa: E402
from kit import T, contacts, html, info, logo  # noqa: E402,F401

NAVY, QUIET, ROYAL, AMBER, WHITE, LILAC = "#021E45", "#052451", "#14307A", "#FFB200", "#FFFFFF", "#A9B4D0"
ORDER = ("solar", "lunar", "greg")
EM = dict(zip("۰۱۲۳۴۵۶۷۸۹0123456789", (.442, .295, .592, .749, .671, .687, .626, .655, .655, .557, .628, .543, .556, .582, .6, .557, .55, .502, .56, .55)))   # widths of the digits, em

# Everything is placed by what is really drawn, not by the type box: the shape is drawn once on a canvas and measured.
kit.INK = """() => {
  const c = document.createElement('canvas'), g = c.getContext('2d', {willReadFrequently: true}), K = 2, P = 60;
  const bearings = (e, text) => {                           // empty space left and right of the drawn shape
    const s = getComputedStyle(e), size = parseFloat(s.fontSize)*K, f = `${s.fontWeight} ${size}px Modam`;
    g.font = f; g.direction = s.direction; const w = g.measureText(text).width;
    c.width = Math.ceil(w)+2*P; c.height = Math.ceil(size*1.7); g.font = f; g.direction = s.direction; g.textAlign = 'left';
    g.fillText(text, P, size*1.15);
    const d = g.getImageData(0, 0, c.width, c.height).data, n = c.width; let a = n, b = 0;
    for (let i = 3, x = 0; i < d.length; i += 4, x = x+1 == n ? 0 : x+1) if (d[i] > 127) { if (x < a) a = x; if (x >= b) b = x+1; }
    return [(a-P)/K, (w-(b-P))/K]; };
  document.querySelectorAll('[data-ink]').forEach(e => {
    const [l, r] = bearings(e, e.textContent);
    e.style.transform = `translateX(${ {l: -l, r: r, m: (r-l)/2}[e.dataset.ink] }px)`; });
  document.querySelectorAll('[data-word]').forEach(e => {   // a weekday fills its measure from edge to edge
    const p = e.querySelectorAll('span'), rtl = getComputedStyle(e).direction == 'rtl', right = e.dataset.word.includes('r'), left = e.dataset.word.includes('l');
    const l = left ? bearings(p[rtl ? p.length-1 : 0], p[rtl ? p.length-1 : 0].textContent)[0] : 0, r = right ? bearings(p[0], p[0].textContent)[1] : 0;
    e.style.left = parseFloat(e.style.left)-l+'px'; e.style.width = parseFloat(e.style.width)+l+r+'px'; }); }"""


def rtl(lang):
    return T[lang]["dir"] == "rtl"


def cols(lang, xs):
    """column positions in reading order"""
    return xs[::-1] if rtl(lang) else xs


def svg(inner):
    return f'<svg class="a" width="1080" height="1080" viewBox="0 0 1080 1080" style="left:0;top:0">{inner}</svg>'


def rect(x, y, w, h, fill, r=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'


def path(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def grad(i, a="#FF8A00", b="#FFB71A", x1=0, y1=0, x2=0, y2=1):
    """the two oranges of the logo, in the direction of its banner"""
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'


def txt(x, y, s, size, color=WHITE, weight=900, at="m", fit=None):
    """text on the baseline y; at = l, m or r: its left edge, its middle or its right edge stands exactly at x; fit = greatest width"""
    d = "rtl" if any("\u0620" <= c <= "\u06d3" and not c.isdigit() for c in s) else "ltr"
    a = {"m": "middle", "l": "end" if d == "rtl" else "start", "r": "start" if d == "rtl" else "end"}[at]
    more = f' data-fit="{fit}"' if fit else ""
    return (f'<text x="{x}" y="{y}" text-anchor="{a}" data-ink="{at}"{more} style="direction:{d};font-family:Modam;font-size:{size}px;font-weight:{weight};'
            f'fill:{color};white-space:pre">{s}</text>')


SPLIT = {"شنبه": ("ش", "نبه"), "یکشنبه": ("یکش", "نبه"), "دوشنبه": ("دوش", "نبه"), "سه‌شنبه": ("سه‌ش", "نبه"),
         "چهارشنبه": ("چهارش", "نبه"), "پنجشنبه": ("پنجش", "نبه"), "جمعه": ("جم", "عه")}
CAPS = dict(A=647, D=667, E=551, F=515, H=669, I=269, M=899, N=704, O=698, R=623, S=588, T=508, U=651, W=895, Y=613)   # widths, 1/1000 em
STROKE = .203                                               # thickness of the connecting stroke of Modam Black, in em


def today(lang):
    return T[lang]["week"][kit.TODAY["week"]]


def _line(x0, x1, base, size, color, inner, more="", edges=""):
    return (f'<div class="a" data-word="{edges}" style="left:{x0}px;width:{x1-x0}px;top:{base-.815*size:.2f}px;display:flex;align-items:baseline;'
            f'font:900 {size}px/1 Modam;color:{color};white-space:nowrap;{more}">{inner}</div>')


def _bar(size, color, margin="0 -1px"):
    return f'<i style="flex:1;display:block;height:{STROKE*size:.2f}px;background:{color};margin:{margin}"></i>'


def word(lang, x0, x1, base, size, color=WHITE, start=False):
    """the weekday from x0 to x1: its connecting stroke takes up the exact rest. Latin capitals do not join: they are only
    spaced, and never wider than still reads as one word"""
    d = today(lang)
    if d in SPLIT:
        a, b = SPLIT[d]
        return _line(x0, x1, base, size, color, f"<span>{a}&zwj;</span>{_bar(size, color)}<span>&zwj;{b}</span>", "direction:rtl;", "lr")
    em = sum(CAPS[c] for c in d)/1000
    size = min(size, (x1-x0)/(em+.03*(len(d)-1)))
    space = min((x1-x0-em*size)/(len(d)-1), .13*size)
    return _line(x0, x1, base, size, color, f'<span style="letter-spacing:{space:.2f}px;margin-right:{-space:.2f}px">{d}</span>',
                 f"direction:ltr;justify-content:{'flex-start' if start else 'center'};", "l" if start else "")


def halves(lang, x0, a, b, x1, base, size, color=WHITE):
    """the weekday in two halves whose stroke runs into whatever stands between a and b"""
    p, q = SPLIT[today(lang)]
    return (_line(b, x1, base, size, color, f"<span>{p}&zwj;</span>{_bar(size, color, '0 -1px 0 0')}", "direction:rtl;", "r")
            + _line(x0, a, base, size, color, f"{_bar(size, color, '0 0 0 -1px')}<span>&zwj;{q}</span>", "direction:rtl;", "l"))


def _flap(x, y, w, h):
    s = w/208
    e = h-226*s
    return lambda a, b, low=0: f"{x+(a-283)*s:.2f} {y+(b+6)*s+(e if low else 0):.2f}"


def banner(x, y, w, h):
    """the banner of the logo: same curves and slope, only its upright sides are longer"""
    p = _flap(x, y, w, h)
    return f"M{p(283,220,1)}L{p(283,166)}C{p(284,134)} {p(295,114)} {p(318,98)}L{p(491,-6)}L{p(491,46,1)}C{p(490,71,1)} {p(481,82,1)} {p(462,96,1)}Z"


def ribbon(x, y, w, h):
    """straight above, below cut like the banner of the logo"""
    p = _flap(x, y, w, h)
    return f"M{x} {y}H{x+w}L{p(491,46,1)}C{p(490,71,1)} {p(481,82,1)} {p(462,96,1)}L{p(283,220,1)}Z"


def slanted(x, y, w, h, fill, k=.42):
    """the slanted tab of the present weekday plate"""
    return f'<path d="M{x+h*k:.1f} {y}H{x+w+h*k:.1f}L{x+w} {y+h}H{x}Z" fill="{fill}"/>'


def letters(x, y, w, fill, opacity=1, flap=False):
    """the logo in one colour, as a drawing"""
    k, u, L = w/5110, 5110/323, kit._L
    f = f'<g transform="translate({60-318*u:.1f} {40-87*u:.1f}) scale({u:.4f})"><path d="{kit.FLAP}"/></g>' if flap else ""
    return (f'<g transform="translate({x-60*k:.1f} {y-40*k:.1f}) scale({k:.5f})" fill="{fill}" opacity="{opacity}">{f}'
            f'<g transform="{L["tr"]}"><path d="{L["letters"]}"/><path d="{L["he"]}"/></g></g>')


def ground(drawing=False):
    """flat navy; drawing = the whole logo, very large and very quiet, as on the present card"""
    return svg(rect(0, 0, 1080, 1080, NAVY)+(letters(-190, 560, 1500, QUIET, flap=True) if drawing else ""))


def brand(lang, w=236, y=-26):
    """the logo hangs by its banner from the upper edge, exactly in the middle; the name of the organisation below"""
    k = w/5110
    return (f'<div class="a" style="left:{540-2835*k:.1f}px;top:{y}px">{logo(w, WHITE, flap=True)}</div>'
            + svg(txt(540, round(y+3160*k+54), T[lang]["org"], 29 if rtl(lang) else 23, WHITE, 400)))


def foot(lang, middle=1032):
    return f'<div class="a" style="left:0;width:1080px;top:{middle-30}px;height:60px;display:flex;justify-content:center;align-items:center">{contacts(lang, WHITE, 25, 20, "#ffffff66")}</div>'


def week(lang, y, r=20, step=58):
    """the seven days as round dots, today in amber"""
    s = ""
    for j, name in enumerate(T[lang]["week_short"]):
        x, t = 540+(j-3)*(-step if rtl(lang) else step), j == kit.TODAY["week"]
        s += (f'<circle cx="{x}" cy="{y}" r="{r+3 if t else r}" fill="{AMBER if t else ROYAL}"/>'
              + txt(x, y+r*(.36 if rtl(lang) else .33), name, round(r*(1.2 if rtl(lang) else .95)), NAVY if t else LILAC, 700))
    return s
