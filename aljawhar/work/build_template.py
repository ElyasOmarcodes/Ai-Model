"""Builds template/aljawhar-post-template.svg (1024x1280 design units, 4:5).
Each visual part is its own <g id="..."> so it can be shown/hidden and exported as a layer."""
import json, re, sys
TITLESIZE = float(sys.argv[1]) if len(sys.argv) > 1 else 70

ROOT = "/home/user/Ai-Model/aljawhar"
SI = "/tmp/claude-0/s/768336387775/scratchpad/si/package/icons"

def icon(name):
    return re.search(r' d="([^"]+)"', open(f"{SI}/{name}.svg").read()).group(1)

# ---------- logo (traced) ----------
raw = open(f"{ROOT}/work/arabic.svg").read()
g = re.search(r'<g transform="([^"]+)"[^>]*>(.*?)</g>', raw, re.S)
ARABIC = f'<g transform="translate(110,430) scale({1/6}) {g.group(1)}">{g.group(2)}</g>'
import os; os.chdir(ROOT)
src = open(f"{ROOT}/work/build_logo.py").read()
ns = {}
exec(src.split("latin=text_path")[0], ns)
LATIN = ns["text_path"]("ALJAWHAR", 296, 548, 738.5, 23.5, weight=700)

BLUE = "#0453B0"
NAVY = "#0A3F86"
ORANGE = "#FB9E07"
FRAME = "#1359B0"

dots = json.load(open(f"{ROOT}/work/dots.json"))["dots"]
dots_svg = "".join(f'<circle cx="{x}" cy="{y}" r="1.8"/>' for x, y in dots)

TITLE1 = "تصعيـــــد جديـــــد فـــــي غـــــزة"
TITLE2 = "والمفاوضات تواجه مأزقا جديداً"

socials = [("telegram", "Telegram: ALJAWHAR", 45), ("facebook", "Facebook: ALJAWHAR", 284),
           ("instagram", "Instagram: ALJAWHAR", 520), ("youtube", "YouTube: ALJAWHAR", 763)]

def social_items():
    out = []
    for (name, label, x), tl in zip(socials, (158, 155, 161, 159)):
        d = icon(name)
        if name in ("telegram", "facebook"):
            # white disc with the glyph cut out (shows bar blue through it)
            ic = f'<path fill="#FFFFFF" fill-rule="evenodd" transform="translate({x},1190) scale(1.30)" d="{d}"/>'
        elif name == "instagram":
            ic = f'<path fill="#FFFFFF" transform="translate({x+2},1192) scale(1.13)" d="{d}"/>'
        else:
            ic = f'<path fill="#FFFFFF" transform="translate({x},1189) scale(1.45)" d="{d}"/>'
        out.append(f'<g id="social-{name}">{ic}<text x="{x+43}" y="1210.5" class="soc" textLength="{tl}" lengthAdjust="spacingAndGlyphs">{label}</text></g>')
    seps = "".join(f'<rect x="{x}" y="1185" width="3" height="39" rx="1.5" fill="{ORANGE}"/>' for x in (263, 500, 742))
    return "".join(out) + f'<g id="separators">{seps}</g>'

TAB = "M37,348 L37,306 Q37,272 71,272 L236,272 L219,289 L82,289 Q70,290 65,300 L40,348 Z"

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 1024 1280" width="1024" height="1280">
<defs>
  <style>
    @font-face {{ font-family: "Cairo"; src: url("fonts/Cairo[slnt,wght].ttf"); font-weight: 200 1000; }}
    @font-face {{ font-family: "Roboto Condensed"; src: url("fonts/RobotoCondensed[wght].ttf"); font-weight: 100 900; }}
    @font-face {{ font-family: "Almarai"; src: url("fonts/Almarai-ExtraBold.ttf"); font-weight: 800; }}
    .title {{ font-family: "Almarai", sans-serif; font-weight: 800; font-size: TITLESIZEpx; word-spacing: -6px; fill: {NAVY}; stroke: {NAVY}; stroke-width: 1.3px; stroke-linejoin: round; paint-order: stroke; }}
    .soc   {{ font-family: "Roboto Condensed", sans-serif; font-weight: 700; font-size: 18.5px; fill: #FFFFFF; }}
  </style>
  <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#F7F9FE"/><stop offset="0.6" stop-color="#FCFDFF"/><stop offset="1" stop-color="#EEF4FE"/>
  </linearGradient>
  <linearGradient id="bandA" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#0277DA"/><stop offset="1" stop-color="#0164C6"/>
  </linearGradient>
  <linearGradient id="barGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#0A8BEA"/><stop offset="0.45" stop-color="#0467C6"/><stop offset="1" stop-color="#0457B3"/>
  </linearGradient>
  <radialGradient id="barGlow" cx="0.12" cy="1.25" r="0.55">
    <stop offset="0" stop-color="#29A3FF" stop-opacity="0.55"/><stop offset="1" stop-color="#29A3FF" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="photoClip"><rect x="47" y="294" width="924" height="512" rx="2"/></clipPath>
</defs>

<g id="background">
  <rect width="1024" height="1280" fill="url(#bgGrad)"/>
  <path d="M1024,990 L1024,1135 L968,1135 Z" fill="#E4EEFD"/>
</g>

<g id="corner-bands">
  <path d="M0,0 H182 L0,413 Z" fill="#3AABFB"/>
  <path d="M0,0 H152 L0,330 Z" fill="#0791F7"/>
  <path d="M0,0 H134 L0,282 Z" fill="url(#bandA)"/>
</g>

<g id="world-map" fill="#A6C2E2">{dots_svg}</g>

<g id="logo">
  <g transform="translate(674,70) scale(0.3064) translate(-129,-449)">
    <g fill="{BLUE}">{ARABIC}</g>
    <path fill="{BLUE}" d="M286,701 H566 L548,752 H268 Z"/>
    <path fill="#FFFFFF" d="{LATIN}"/>
    <circle cx="812" cy="749.3" r="32.4" fill="{ORANGE}"/>
  </g>
</g>

<g id="photo-frame">
  <rect x="39.5" y="285.5" width="940.5" height="528.5" fill="#FFFFFF" stroke="{FRAME}" stroke-width="3.2"/>
</g>

<g id="photo">
  <image clip-path="url(#photoClip)" x="47" y="294" width="924" height="512" preserveAspectRatio="xMidYMid slice"
         xlink:href="images/photo.jpg" href="images/photo.jpg"/>
</g>

<g id="frame-tabs" fill="{ORANGE}" stroke="#FFFFFF" stroke-width="5" paint-order="stroke" stroke-linejoin="round">
  <path d="{TAB}"/>
  <path transform="translate(1021,1099) scale(-1,-1)" d="{TAB}"/>
</g>

<g id="title-bar"><rect x="41" y="872" width="14" height="185" rx="7" fill="{ORANGE}"/></g>

<g id="title" direction="rtl">
  <text class="title" x="536" y="932" text-anchor="middle">{TITLE1}</text>
  <text class="title" x="536" y="1024" text-anchor="middle">{TITLE2}</text>
</g>

<g id="footer-bar">
  <path d="M0,1280 V1206 Q0,1144 62,1144 H1024 V1280 Z" fill="url(#barGrad)"/>
  <path d="M0,1280 V1206 Q0,1144 62,1144 H1024 V1280 Z" fill="url(#barGlow)"/>
  <path d="M893,1177 C915,1150 935,1129 972,1126 L1024,1121 V1177 Z" fill="{ORANGE}"/>
  <path d="M1024,1221 C985,1233 925,1252 862,1280 H1024 Z" fill="{ORANGE}"/>
</g>

<g id="social-links">{social_items()}</g>
</svg>'''

svg = svg.replace("TITLESIZE", f"{TITLESIZE:g}")
open(f"{ROOT}/template/aljawhar-post-template.svg", "w").write(svg)
print("ok", len(svg))
