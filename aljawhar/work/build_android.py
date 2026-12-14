"""Generate Android VectorDrawables that reproduce the Aljawhar post template exactly
(same 1024x1280 design coordinates as template/aljawhar-post-template.svg)."""
import json, re, os
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

ROOT = "/home/user/Ai-Model/aljawhar"
SI = "/tmp/claude-0/s/768336387775/scratchpad/si/package/icons"
OUT = f"{ROOT}/android/aljawhar-template/src/main/res/drawable"
os.makedirs(OUT, exist_ok=True)

BLUE, NAVY, ORANGE, FRAME = "#FF0453B0", "#FF0A3F86", "#FFFB9E07", "#FF1359B0"
WHITE = "#FFFFFFFF"

# ---------- source geometry ----------
raw = open(f"{ROOT}/work/arabic.svg").read()
ARABIC_D = " ".join(re.findall(r'<path d="([^"]+)"', raw)).replace("\n", " ")
ns = {}
os.chdir(ROOT)
exec(open(f"{ROOT}/work/build_logo.py").read().split("latin=text_path")[0], ns)
LATIN_LOCKUP = ns["text_path"]("ALJAWHAR", 296, 548, 738.5, 23.5, weight=700)   # post lockup (white on pill)
LATIN_LOGO = ns["text_path"]("ALJAWHAR", 308, 539.5, 734.5, 18.8)                # stand-alone logo
DOTS = json.load(open(f"{ROOT}/work/dots.json"))["dots"]
TAB = "M37,348 L37,306 Q37,272 71,272 L236,272 L219,289 L82,289 Q70,290 65,300 L40,348 Z"

def icon(name):
    return re.search(r' d="([^"]+)"', open(f"{SI}/{name}.svg").read()).group(1)

def text_outline(txt, font, wght, x, base, size, target_w):
    f = instantiateVariableFont(TTFont(font), {"wght": wght})
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    upm = f["head"].unitsPerEm
    sc = size / upm
    adv = sum(hmtx[cmap[ord(c)]][0] for c in txt) * sc
    sx = target_w / adv if target_w else 1.0
    d, cx = "", x
    for c in txt:
        g = cmap[ord(c)]
        pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (sc * sx, 0, 0, -sc, cx, base)))
        d += pen.getCommands()
        cx += hmtx[g][0] * sc * sx
    return d

def circles(pts, r):
    return "".join(f"M{x-r:.2f},{y:.2f}a{r},{r} 0 1,0 {2*r},0a{r},{r} 0 1,0 {-2*r},0" for x, y in pts)

# ---------- XML helpers ----------
def path(d, fill=None, stroke=None, sw=None, even=False, extra=""):
    assert len(d) < 30000, f"pathData too long for aapt2 ({len(d)} chars)"
    a = [f'android:pathData="{d}"']
    if fill: a.append(f'android:fillColor="{fill}"')
    if stroke: a.append(f'android:strokeColor="{stroke}" android:strokeWidth="{sw}" android:strokeLineJoin="round"')
    if even: a.append('android:fillType="evenOdd"')
    return f"<path {' '.join(a)}{extra}/>"

def grad_path(d, grad):
    return (f'<path android:pathData="{d}"><aapt:attr name="android:fillColor">{grad}</aapt:attr></path>')

def linear(x1, y1, x2, y2, stops):
    items = "".join(f'<item android:offset="{o}" android:color="{c}"/>' for o, c in stops)
    return (f'<gradient android:type="linear" android:startX="{x1}" android:startY="{y1}" '
            f'android:endX="{x2}" android:endY="{y2}">{items}</gradient>')

def radial(cx, cy, r, stops):
    items = "".join(f'<item android:offset="{o}" android:color="{c}"/>' for o, c in stops)
    return (f'<gradient android:type="radial" android:centerX="{cx}" android:centerY="{cy}" '
            f'android:gradientRadius="{r}">{items}</gradient>')

def group(content, name=None, tx=0, ty=0, sx=1, sy=1, px=0, py=0):
    a = []
    if name: a.append(f'android:name="{name}"')
    if tx: a.append(f'android:translateX="{tx}"')
    if ty: a.append(f'android:translateY="{ty}"')
    if sx != 1: a.append(f'android:scaleX="{sx}"')
    if sy != 1: a.append(f'android:scaleY="{sy}"')
    if px: a.append(f'android:pivotX="{px}"')
    if py: a.append(f'android:pivotY="{py}"')
    return f"<group {' '.join(a)}>{content}</group>"

def vector(body, w=1024, h=1280, vw=None, vh=None, dp_w=None, dp_h=None):
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<!-- Generated from the Aljawhar post template (design grid 1024x1280). -->\n'
            '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    xmlns:aapt="http://schemas.android.com/aapt"\n'
            f'    android:width="{dp_w or w/4}dp" android:height="{dp_h or h/4}dp"\n'
            f'    android:viewportWidth="{vw or w}" android:viewportHeight="{vh or h}">\n'
            f'{body}\n</vector>\n')

def arabic_group(fill):
    # potrace: translate(110,430) scale(1/6) translate(0,2220) scale(0.1,-0.1)
    inner = group(path(ARABIC_D, fill), tx=0, ty=2220, sx=0.1, sy=-0.1)
    return group(inner, tx=110, ty=430, sx=1/6, sy=1/6)

# ---------- base (everything under the photo) ----------
glow_k = 75 / 563.0
def ty(y): return 1314 + (y - 1314) / glow_k  # undo the group's vertical squash
bar = "M0,1280 V1206 Q0,1144 62,1144 H1024 V1280 Z"
bar_glow = f"M0,{ty(1280):.1f} V{ty(1206):.1f} Q0,{ty(1144):.1f} 62,{ty(1144):.1f} H1024 V{ty(1280):.1f} Z"

socials = [("telegram", "Telegram: ALJAWHAR", 45, 158), ("facebook", "Facebook: ALJAWHAR", 284, 155),
           ("instagram", "Instagram: ALJAWHAR", 520, 161), ("youtube", "YouTube: ALJAWHAR", 763, 159)]
RC = "/home/user/Ai-Model/fonts/google/RobotoCondensed[wght].ttf"
soc = ""
for name, label, x, tl in socials:
    d = icon(name)
    if name in ("telegram", "facebook"):
        soc += group(path(d, WHITE, even=True), tx=x, ty=1190, sx=1.30, sy=1.30)
    elif name == "instagram":
        soc += group(path(d, WHITE), tx=x + 2, ty=1192, sx=1.13, sy=1.13)
    else:
        soc += group(path(d, WHITE), tx=x, ty=1189, sx=1.45, sy=1.45)
    soc += path(text_outline(label, RC, 700, x + 43, 1210.5, 18.5, tl), WHITE)
seps = "".join(f"M{x},1186.5 a1.5,1.5 0 0,1 3,0 V1222.5 a1.5,1.5 0 0,1 -3,0 Z" for x in (263, 500, 742))

lockup = (arabic_group(BLUE)
          + path("M286,701 H566 L548,752 H268 Z", BLUE)
          + path(LATIN_LOCKUP, WHITE)
          + path(circles([(812, 749.3)], 32.4), ORANGE))

base = "\n".join([
    group(grad_path("M0,0 H1024 V1280 H0 Z",
                    linear(0, 0, 1024, 1280, [(0, "#FFF7F9FE"), (0.6, "#FFFCFDFF"), (1, "#FFEEF4FE")]))
          + path("M1024,990 L1024,1135 L968,1135 Z", "#FFE4EEFD"), "background"),
    group(path("M0,0 H182 L0,413 Z", "#FF3AABFB") + path("M0,0 H152 L0,330 Z", "#FF0791F7")
          + grad_path("M0,0 H134 L0,282 Z", linear(0, 0, 134, 0, [(0, "#FF0277DA"), (1, "#FF0164C6")])),
          "corner_bands"),
    group("".join(path(circles(DOTS[i:i+300], 1.8), "#FFA6C2E2") for i in range(0, len(DOTS), 300)), "world_map"),
    group(group(group(lockup, tx=-129, ty=-449), tx=674, ty=70, sx=0.3064, sy=0.3064), "logo"),
    group(path("M39.5,285.5 H980 V814 H39.5 Z", WHITE, FRAME, 3.2), "photo_frame"),
    group(path("M41,879 a7,7 0 0,1 14,0 V1050 a7,7 0 0,1 -14,0 Z", ORANGE), "title_bar"),
    group(grad_path(bar, linear(0, 1144, 1024, 1144, [(0, "#FF0A8BEA"), (0.45, "#FF0467C6"), (1, "#FF0457B3")]))
          + group(grad_path(bar_glow, radial(123, 1314, 563, [(0, "#8C29A3FF"), (1, "#0029A3FF")])),
                  sy=glow_k, py=1314)
          + path("M893,1177 C915,1150 935,1129 972,1126 L1024,1121 V1177 Z", ORANGE)
          + path("M1024,1221 C985,1233 925,1252 862,1280 H1024 Z", ORANGE), "footer_bar"),
    group(soc + path(seps, ORANGE), "social_links"),
])
open(f"{OUT}/aljawhar_post_base.xml", "w").write(vector(base))

# ---------- overlay (drawn above the photo) ----------
tabs = (path(TAB, None, WHITE, 5) + path(TAB, ORANGE))
overlay = group(tabs, "tab_top_left") + group(group(tabs, tx=1021, ty=1099, sx=-1, sy=-1), "tab_bottom_right")
open(f"{OUT}/aljawhar_post_overlay.xml", "w").write(vector(overlay))

# ---------- stand-alone logos ----------
for name, col in (("aljawhar_logo_blue", BLUE), ("aljawhar_logo_white", WHITE)):
    body = group(arabic_group(col) + path(LATIN_LOGO, col) + path(circles([(812, 749.3)], 32.4), ORANGE),
                 tx=-110, ty=-430)
    open(f"{OUT}/{name}.xml", "w").write(vector(body, vw=1030, vh=370, dp_w=206, dp_h=74))

for f in sorted(os.listdir(OUT)):
    print(f, os.path.getsize(f"{OUT}/{f}"))
