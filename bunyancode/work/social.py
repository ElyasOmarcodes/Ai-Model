"""BunyanCode social & web kit: profile pictures, covers (Facebook, X, LinkedIn, YouTube), website hero / OG,
Instagram posts, service carousel, story, email banner.
Every SVG is self-contained: text is converted to outlines (HarfBuzz + fontTools), logos and the Bunyan-wall
pattern are inlined, so the files render the same everywhere without fonts.
Writes social/svg/*.svg; work/social_png.js renders social/png/*.png at the exact platform size."""
import json, pathlib, random, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from textpath import text

R = pathlib.Path(__file__).parent.parent
OUT = R / "social" / "svg"; OUT.mkdir(parents=True, exist_ok=True)
G, N, M, T = "#009458", "#013543", "#0FE8B3", "#0A5B6B"
INK, SLATE, MIST, PAPER, NAVY2 = "#0B1F26", "#5B6B70", "#D7E1DE", "#F4F7F6", "#012C38"

SERVICES = [  # (key, English, Pashto)
    ("software", "Software Development", "سافټویر جوړونه"),
    ("web", "Web Development", "وېب‌سایټ جوړونه"),
    ("mobile", "Mobile App Development", "موبایل اپلېکېشن جوړونه"),
    ("network", "Network Solutions", "د شبکو حللارې"),
    ("security", "Cybersecurity", "سایبري امنیت"),
    ("ai", "Artificial Intelligence", "مصنوعي ځیرکتیا"),
    ("cloud", "Cloud & Infrastructure", "کلاوډ او تخنیکي زیربنا"),
    ("support", "IT Support", "تخنیکي ملاتړ"),
]
TAG_EN = "Engineering solid software."
TAG_PS = "محکم بنیاد، هوسا سبا"          # a strong foundation now, no hardship later
SITE = "bunyan.codes"
MAIL = "BunyanCodes@gmail.com"
HANDLE = "@BunyanCodes"                   # the same name on every network
NETS = json.loads((pathlib.Path(__file__).parent / "networks.json").read_text())   # Font Awesome Free brand icons, CC BY 4.0
ORDER = ("facebook", "instagram", "x", "linkedin", "youtube", "tiktok")

# ---------------- text ----------------
FONTS = {"sora": "Sora[wght].ttf", "man": "Manrope[wght].ttf", "mono": "JetBrainsMono[wght].ttf", "vaz": "Vazirmatn[wght].ttf"}
def T_(s, f, w, size, x, y, fill, anchor="start", tracking=0, opacity=1):
    d, wd, _ = text(s, FONTS[f], w, size, x, y, tracking=tracking, anchor=anchor)
    op = f' opacity="{opacity}"' if opacity != 1 else ""
    return f'<path d="{d}" fill="{fill}"{op}/>', wd
def W_(s, f, w, size, tracking=0):
    return text(s, FONTS[f], w, size, 0, 0, tracking=tracking)[1]
def runs(parts, f, w, size, x, y, anchor="start", tracking=0):
    """several coloured runs on one LTR line: parts=[(text, fill)]"""
    ws = [W_(t, f, w, size, tracking) for t, _ in parts]; tot = sum(ws)
    x0 = x - (tot if anchor == "end" else tot / 2 if anchor == "middle" else 0); out = []
    for (t, c), wd in zip(parts, ws):
        out.append(T_(t, f, w, size, x0, y, c, tracking=tracking)[0]); x0 += wd
    return "".join(out), tot

def nets(x, y, size, color, anchor="start", label=True, tcolor=None):
    """the network icons in a row, then the one handle; y = middle of the row. returns (svg, width)"""
    gap = size * .62; tsize = size * .74
    tw = W_(HANDLE, "mono", 600, tsize, tracking=tsize * .04) if label else 0
    tot = len(ORDER) * size + (len(ORDER) - 1) * gap + (size * .9 + tw if label else 0)
    x0 = x - (tot if anchor == "end" else tot / 2 if anchor == "middle" else 0); out = []
    for i, k in enumerate(ORDER):
        n = NETS[k]; k_ = size / 512; ox = x0 + i * (size + gap) + (size - n["w"] * k_) / 2
        out.append(f'<path transform="translate({ox:.1f} {y - size / 2:.1f}) scale({k_:.5f})" d="{n["d"]}" fill="{color}"/>')
    if label:
        out.append(T_(HANDLE, "mono", 600, tsize, x0 + tot - tw, y + tsize * .36, tcolor or color, tracking=tsize * .04)[0])
    return "".join(out), tot

# ---------------- logos ----------------
def logo(name, x, y, h=None, w=None):
    s = (R / "logo" / f"bunyancode-{name}.svg").read_text()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
    inner = s[s.index(">") + 1:s.rindex("</svg>")]
    if name.endswith("white"):  # close hairline seams between adjacent white polygons
        inner = inner.replace('fill="#fff"', 'fill="#fff" stroke="#fff" stroke-width="2" stroke-linejoin="round"')
    if h is None: h = w * vb[3] / vb[2]
    if w is None: w = h * vb[2] / vb[3]
    return f'<svg x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" viewBox="{" ".join(map(str, vb))}">{inner}</svg>', w, h
# the mark artwork occupies (157,157)-(892,1121) of its 1049x1278 box
def mark(name, cx, cy, h):
    k = h / 964; W, H = 1049 * k, 1278 * k
    return logo(f"mark-{name}", cx - W / 2, cy - H / 2, h=H)[0]

# ---------------- Bunyan wall ----------------
WALL = {
    "navy": (NAVY2, ["#013543", "#013543", "#02394A", "#033F4E"], ["#045046", "#077A5A"]),
    "green": ("#008A52", ["#009458", "#009458", "#00995B", "#008F55"], ["#00A865", "#00A865"]),
    "light": ("#EAF0EE", ["#E6EEEB", "#EEF3F1", "#F4F7F6", "#E9F0ED"], ["#BDEBD9", "#9FE3C9"]),
}
def wall(Wd, Hd, theme="navy", seed=1, accent=0.05, scale=1.0, fade=None):
    """brick pattern (120x48 chamfered bricks, 128x56 pitch, half-offset rows). fade=(x0,x1) horizontal fade-in."""
    bg, bricks, acc = WALL[theme]; rnd = random.Random(seed)
    s = scale; out = [f'<rect width="{Wd}" height="{Hd}" fill="{bg}"/>']
    out.append('<g>')
    row = 0; y = 0
    while y < Hd:
        x = -64 * s if row % 2 else 0
        while x < Wd:
            c = rnd.choice(acc) if rnd.random() < accent else rnd.choice(bricks)
            if fade:
                f0, f1 = fade; t = max(0, min(1, (x + 60 * s - f0) / (f1 - f0)))
                if t <= 0.02: x += 128 * s; continue
                op = f' opacity="{t:.2f}"'
            else: op = ""
            p = [(12, 0), (108, 0), (120, 12), (120, 36), (108, 48), (12, 48), (0, 36), (0, 12)]
            pts = " ".join(f"{x + a * s:.1f},{y + b * s:.1f}" for a, b in p)
            out.append(f'<polygon fill="{c}"{op} points="{pts}"/>')
            x += 128 * s
        y += 56 * s; row += 1
    out.append('</g>')
    return "".join(out)

# ---------------- service icons (64x64 grid, stroke) ----------------
ICON = {
    "software": '<rect x="6" y="10" width="52" height="44" rx="5"/><path d="M6 20h52"/><circle cx="12" cy="15" r="1.2"/><circle cx="17" cy="15" r="1.2"/><path d="M24 30l-7 7 7 7M40 30l7 7-7 7M35 27l-6 20"/>',
    "web": '<rect x="4" y="10" width="56" height="44" rx="5"/><path d="M4 20h56"/><circle cx="32" cy="37" r="11"/><path d="M21 37h22M32 26c-5 6-5 16 0 22M32 26c5 6 5 16 0 22"/>',
    "mobile": '<rect x="18" y="4" width="28" height="56" rx="6"/><path d="M28 9h8"/><path d="M27 54h10"/><path d="M24 22h16v10H24zM24 36h7v8h-7zM34 36h6v8h-6z"/>',
    "network": '<circle cx="32" cy="12" r="6"/><circle cx="12" cy="50" r="6"/><circle cx="52" cy="50" r="6"/><circle cx="32" cy="36" r="5"/><path d="M32 18v13M28 39l-11 7M36 39l11 7M18 50h28"/>',
    "security": '<path d="M32 4l22 8v16c0 15-9 26-22 32C19 54 10 43 10 28V12z"/><rect x="23" y="28" width="18" height="14" rx="2"/><path d="M27 28v-4a5 5 0 0110 0v4"/><path d="M32 33v4"/>',
    "ai": '<rect x="16" y="16" width="32" height="32" rx="4"/><path d="M24 4v12M32 4v12M40 4v12M24 48v12M32 48v12M40 48v12M4 24h12M4 32h12M4 40h12M48 24h12M48 32h12M48 40h12"/><path d="M24 40l5-16h2l5 16M26 34h8M41 24v16"/>',
    "cloud": '<path d="M18 34h30a10 10 0 000-20 14 14 0 00-27-3A11 11 0 0018 34z"/><rect x="14" y="40" width="36" height="8" rx="2"/><rect x="14" y="52" width="36" height="8" rx="2"/><path d="M20 44h4M20 56h4"/>',
    "support": '<path d="M12 36v-6a20 20 0 0140 0v6"/><rect x="8" y="34" width="10" height="16" rx="3"/><rect x="46" y="34" width="10" height="16" rx="3"/><path d="M51 50c0 6-6 9-14 9h-3"/><rect x="28" y="56" width="8" height="6" rx="2"/>',
}
def icon(key, x, y, size, color, sw=3.2):
    k = size / 64
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICON[key]}</g>')

def svg(name, Wd, Hd, body, title):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}">'
         f'<title>{title.replace("&","&amp;")}</title><defs>{DEFS}</defs>{body}</svg>\n')
    (OUT / f"{name}.svg").write_text(s); print(f"{name}.svg {Wd}x{Hd}")

DEFS = (f'<linearGradient id="fadeL" x1="0" x2="1"><stop offset="0" stop-color="{NAVY2}"/><stop offset=".45" stop-color="{NAVY2}" stop-opacity=".92"/><stop offset="1" stop-color="{NAVY2}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="fadeB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NAVY2}" stop-opacity="0"/><stop offset=".6" stop-color="{NAVY2}" stop-opacity=".85"/><stop offset="1" stop-color="{NAVY2}"/></linearGradient>'
        f'<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{M}" stop-opacity=".22"/><stop offset="1" stop-color="{M}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="gm" x1="0" x2="1"><stop offset="0" stop-color="{G}"/><stop offset="1" stop-color="{M}"/></linearGradient>')

def chip(key, label, x, y, h, dark=True):
    """service pill: icon + English label; returns (svg, width)"""
    fs = h * 0.36; t, tw = T_(label, "man", 700, fs, 0, 0, "#fff" if dark else N)
    pad = h * 0.34; iw = h * 0.52; wd = pad + iw + h * 0.24 + tw + pad
    bg = '#ffffff' if not dark else '#ffffff'
    s = (f'<g transform="translate({x:.1f} {y:.1f})"><rect width="{wd:.1f}" height="{h}" rx="{h/2}" fill="{bg}" fill-opacity="{0.07 if dark else 1}" '
         f'stroke="{M if dark else MIST}" stroke-opacity="{0.35 if dark else 1}" stroke-width="1.5"/>'
         f'{icon(key, pad, (h - iw) / 2, iw, M if dark else G, 3.6)}'
         f'<g transform="translate({pad + iw + h*0.24:.1f} {h/2 + fs*0.36:.1f})">{t}</g></g>')
    return s, wd

def chips_rows(items, x, y, h, maxw, gap=14, dark=True, center=False):
    rows = [[]]; cur = 0
    for k, lab in items:
        _, wd = chip(k, lab, 0, 0, h, dark)
        if rows[-1] and cur + gap + wd > maxw: rows.append([]); cur = 0
        rows[-1].append((k, lab, wd)); cur += (gap if cur else 0) + wd
    out = []
    for r, row in enumerate(rows):
        tot = sum(w for *_, w in row) + gap * (len(row) - 1)
        xx = x + (maxw - tot) / 2 if center else x
        for k, lab, wd in row:
            out.append(chip(k, lab, xx, y + r * (h + gap), h, dark)[0]); xx += wd + gap
    return "".join(out), len(rows) * (h + gap) - gap

# =====================================================================
def profiles():
    S = 1080
    svg("profile-navy", S, S, wall(S, S, "navy", 3, 0.0) + f'<rect width="{S}" height="{S}" fill="{NAVY2}" opacity=".45"/><rect width="{S}" height="{S}" fill="url(#glow)"/>' + mark("ondark", S/2, S/2, 560), "BunyanCode profile — navy")
    svg("profile-light", S, S, f'<rect width="{S}" height="{S}" fill="#fff"/>' + mark("color", S/2, S/2, 580), "BunyanCode profile — light")
    svg("profile-green", S, S, f'<rect width="{S}" height="{S}" fill="{G}"/>' + mark("white", S/2, S/2, 560), "BunyanCode profile — green")

def hero_text(x, y, size, anchor="start", ps=True, label=True):
    """label, headline 'Engineering solid software.' and Pashto tagline. y = headline baseline"""
    out = []
    if label: out.append(T_("</> BUNYANCODE TECHNOLOGIES", "mono", 700, size * 0.26, x, y - size * 1.05, M, anchor, tracking=size * 0.045)[0])
    out.append(runs([("Engineering ", "#fff"), ("solid", M), (" software.", "#fff")], "sora", 700, size, x, y, anchor, tracking=-size * 0.035)[0])
    if ps: out.append(T_(TAG_PS, "vaz", 600, size * 0.46, x if anchor != "start" else x, y + size * 0.85, "#A9C7CA", anchor if anchor != "start" else "start")[0])
    return "".join(out)

def facebook():
    W, H = 1640, 624
    # safe: mobile crops sides (keep 160..1480); desktop profile photo covers bottom-left ~ (0..400, 430..624)
    b = wall(W, H, "navy", 11, 0.05) + f'<rect width="{W}" height="{H}" fill="url(#fadeL)"/>'
    b += f'<circle cx="1380" cy="140" r="420" fill="url(#glow)"/>'
    b += hero_text(420, 262, 70)
    items = [(k, e) for k, e, _ in SERVICES]
    c, _ = chips_rows(items, 420, 370, 50, 1060, 12)
    b += c
    b += logo("horizontal-nodesc-ondark", 1180, 60, h=74)[0]
    b += nets(422, 540, 26, M, tcolor="#CFE6E6")[0]
    b += T_(MAIL, "mono", 500, 19, 1480, 549, "#8FB3B8", "end", 1.2)[0]
    svg("facebook-cover", W, H, b, "BunyanCode — Facebook cover 1640x624")

def xheader():
    W, H = 1500, 500
    b = wall(W, H, "navy", 21, 0.05) + f'<rect width="{W}" height="{H}" fill="url(#fadeL)"/>'
    b += f'<circle cx="1260" cy="120" r="380" fill="url(#glow)"/>'
    b += hero_text(420, 214, 64)
    items = [(k, e) for k, e, _ in SERVICES]
    c, _ = chips_rows(items, 420, 310, 44, 1020, 10); b += c
    b += nets(422, 440, 22, M, tcolor="#CFE6E6")[0]
    b += logo("horizontal-nodesc-ondark", 1150, 44, h=64)[0]
    svg("x-header", W, H, b, "BunyanCode — X header 1500x500")

def linkedin():
    W, H = 1128, 191
    b = wall(W, H, "navy", 31, 0.05, 0.7) + f'<rect width="{W}" height="{H}" fill="url(#fadeL)"/>'
    b += runs([("Engineering ", "#fff"), ("solid", M), (" software.", "#fff")], "sora", 700, 40, 300, 92, tracking=-1.4)[0]
    b += T_("SOFTWARE · WEB · MOBILE · NETWORK · SECURITY · AI · CLOUD · IT SUPPORT", "mono", 600, 12.5, 302, 130, "#8FB3B8", tracking=1.6)[0]
    svg("linkedin-company-cover", W, H, b, "BunyanCode — LinkedIn company cover 1128x191")
    W, H = 1584, 396
    b = wall(W, H, "navy", 32, 0.05) + f'<rect width="{W}" height="{H}" fill="url(#fadeL)"/>'
    b += hero_text(470, 175, 66)
    c, _ = chips_rows([(k, e) for k, e, _ in SERVICES], 470, 262, 42, 1060, 10); b += c
    svg("linkedin-personal-cover", W, H, b, "BunyanCode — LinkedIn cover 1584x396")

def youtube():
    W, H = 2560, 1440   # safe area for all devices: centered 1546x423
    b = wall(W, H, "navy", 41, 0.05, 1.3)
    b += f'<rect width="{W}" height="{H}" fill="{NAVY2}" opacity=".35"/><ellipse cx="1280" cy="720" rx="1100" ry="420" fill="url(#glow)"/>'
    sx, sy = (W - 1546) / 2, (H - 423) / 2
    b += logo("horizontal-nodesc-ondark", sx + 10, sy + 30, h=150)[0]
    b += runs([("Engineering ", "#fff"), ("solid", M), (" software.", "#fff")], "sora", 700, 78, sx + 10, sy + 290, tracking=-2.6)[0]
    b += T_(TAG_PS, "vaz", 600, 44, sx + 1536, sy + 290, "#A9C7CA", "end")[0]
    b += T_("SOFTWARE · WEB · MOBILE · NETWORK · SECURITY · AI · CLOUD · IT SUPPORT", "mono", 600, 24, sx + 12, sy + 372, "#8FB3B8", tracking=3.4)[0]
    b += nets(sx + 1536, sy + 105, 34, M, "end", tcolor="#CFE6E6")[0]
    svg("youtube-banner", W, H, b, "BunyanCode — YouTube banner 2560x1440 (safe 1546x423)")

def website():
    W, H = 1920, 1080
    b = wall(W, H, "navy", 51, 0.05) + f'<rect width="{W}" height="{H}" fill="url(#fadeL)"/><circle cx="1500" cy="420" r="640" fill="url(#glow)"/>'
    b += logo("horizontal-nodesc-ondark", 140, 80, h=84)[0]
    b += T_("</> WE BUILD", "mono", 700, 26, 144, 380, M, tracking=4.5)[0]
    b += runs([("Software that", "#fff")], "sora", 700, 112, 140, 500, tracking=-4)[0]
    b += runs([("stands", M), (".", "#fff")], "sora", 700, 112, 140, 620, tracking=-4)[0]
    b += T_(TAG_PS, "vaz", 600, 46, 144, 700, "#A9C7CA")[0]
    c, _ = chips_rows([(k, e) for k, e, _ in SERVICES], 144, 760, 54, 1180, 14); b += c
    b += mark("ondark", 1560, 470, 560)
    b += T_(SITE, "mono", 500, 24, 144, 1010, "#8FB3B8", tracking=2.4)[0]
    b += nets(1780, 1002, 26, M, "end", tcolor="#CFE6E6")[0]
    svg("website-hero", W, H, b, "BunyanCode — website hero 1920x1080")
    # Open Graph / link preview
    W, H = 1200, 630
    b = wall(W, H, "navy", 52, 0.05, 0.9) + f'<rect width="{W}" height="{H}" fill="url(#fadeL)"/><circle cx="960" cy="300" r="420" fill="url(#glow)"/>'
    b += logo("horizontal-nodesc-ondark", 80, 70, h=72)[0]
    b += runs([("Engineering ", "#fff"), ("solid", M)], "sora", 700, 80, 82, 320, tracking=-2.8)[0]
    b += runs([("software.", "#fff")], "sora", 700, 80, 82, 410, tracking=-2.8)[0]
    b += T_(TAG_PS, "vaz", 600, 36, 84, 480, "#A9C7CA")[0]
    b += T_(f"{SITE}  ·  {HANDLE}", "mono", 600, 22, 84, 566, M, tracking=2.4)[0]
    b += mark("ondark", 990, 330, 330)
    svg("website-og-image", W, H, b, "BunyanCode — Open Graph image 1200x630")
    # services section banner (light)
    W, H = 1920, 900
    b = wall(W, H, "light", 53, 0.04)
    b += f'<rect width="{W}" height="{H}" fill="#fff" opacity=".55"/>'
    b += T_("OUR SERVICES", "mono", 700, 24, W / 2, 130, G, "middle", tracking=5)[0]
    b += T_("زموږ خدمتونه", "vaz", 800, 64, W / 2, 230, N, "middle")[0]
    cw, ch, gx, gy = 390, 270, 30, 30; x0 = (W - (4 * cw + 3 * gx)) / 2; y0 = 300
    for i, (k, en, ps) in enumerate(SERVICES):
        x = x0 + (i % 4) * (cw + gx); y = y0 + (i // 4) * (ch + gy)
        b += f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="22" fill="#fff" stroke="{MIST}" stroke-width="2"/>'
        b += f'<rect x="{x + 34}" y="{y + 34}" width="76" height="76" rx="18" fill="{N}"/>' + icon(k, x + 46, y + 46, 52, M, 3.4)
        b += T_(f"{i+1:02d}", "mono", 700, 22, x + cw - 34, y + 66, MIST, "end")[0]
        b += T_(en, "man", 800, 27, x + 34, y + 168, N)[0]
        b += T_(ps, "vaz", 600, 28, x + 34, y + 222, G)[0] if False else T_(ps, "vaz", 600, 28, x + cw - 34, y + 222, G, "end")[0]
    svg("website-services", W, H, b, "BunyanCode — services section 1920x900")

def instagram():
    S = 1080
    # brand intro post
    b = wall(S, S, "navy", 61, 0.06, 1.1) + f'<rect width="{S}" height="{S}" fill="url(#fadeB)"/>'
    b += logo("horizontal-nodesc-ondark", 80, 80, h=84)[0]
    b += T_("</> WE BUILD", "mono", 700, 26, 92, 700, M, tracking=4.5)[0]
    b += runs([("Software that", "#fff")], "sora", 700, 104, 88, 815, tracking=-4)[0]
    b += runs([("stands", M), (".", "#fff")], "sora", 700, 104, 88, 925, tracking=-4)[0]
    b += T_(TAG_PS, "vaz", 600, 40, S - 92, 925, "#A9C7CA", "end")[0]
    b += T_(SITE, "mono", 500, 22, 92, 1010, "#8FB3B8", tracking=2.2)[0]
    b += nets(S - 92, 1003, 22, M, "end", tcolor="#CFE6E6")[0]
    svg("instagram-post-intro", S, S, b, "BunyanCode — post 1080x1080")
    # services overview (square)
    b = wall(S, S, "navy", 62, 0.05) + f'<rect width="{S}" height="{S}" fill="{NAVY2}" opacity=".7"/>'
    b += T_("OUR SERVICES", "mono", 700, 24, 90, 150, M, tracking=5)[0]
    b += T_("زموږ خدمتونه", "vaz", 800, 70, S - 90, 160, "#fff", "end")[0]
    for i, (k, en, ps) in enumerate(SERVICES):
        col, rw = i % 2, i // 2; x = 90 + col * 460; y = 240 + rw * 182
        b += f'<rect x="{x}" y="{y}" width="440" height="162" rx="20" fill="#fff" fill-opacity=".06" stroke="{M}" stroke-opacity=".25" stroke-width="1.5"/>'
        b += icon(k, x + 28, y + 28, 50, M, 3.4)
        b += T_(en, "man", 800, 25, x + 28, y + 118, "#fff")[0]
        b += T_(ps, "vaz", 600, 26, x + 412, y + 64, "#A9C7CA", "end")[0]
    b += logo("horizontal-nodesc-ondark", 90, 980, h=52)[0] + T_(f"{SITE}  ·  {HANDLE}", "mono", 500, 20, S - 90, 1016, "#8FB3B8", "end", 2)[0]
    svg("instagram-post-services", S, S, b, "BunyanCode — services post 1080x1080")
    # carousel 1080x1350: cover + 8 services
    W, H = 1080, 1350
    b = wall(W, H, "green", 70, 0.05) + f'<rect width="{W}" height="{H}" fill="#006A40" opacity=".35"/>'
    b += logo("horizontal-nodesc-white", 90, 90, h=80)[0]
    b += T_("OUR SERVICES", "mono", 700, 28, 92, 640, "#C9FFEF", tracking=5)[0]
    b += T_("What we", "sora", 700, 120, 88, 790, "#fff", tracking=-4.5)[0]
    b += T_("build.", "sora", 700, 120, 88, 920, M if False else "#fff", tracking=-4.5)[0]
    b += T_("زموږ خدمتونه", "vaz", 800, 76, W - 92, 1040, "#fff", "end")[0]
    b += T_("SWIPE →", "mono", 700, 24, W - 92, 1250, "#C9FFEF", "end", 4)[0] + T_(f"{SITE}  ·  {HANDLE}", "mono", 500, 22, 92, 1250, "#C9FFEF", tracking=2)[0]
    svg("carousel-00-cover", W, H, b, "BunyanCode — services carousel cover 1080x1350")
    for i, (k, en, ps) in enumerate(SERVICES):
        b = wall(W, H, "navy", 80 + i, 0.05) + f'<rect width="{W}" height="{H}" fill="url(#fadeB)"/>'
        b += f'<circle cx="{W/2}" cy="520" r="420" fill="url(#glow)"/>'
        b += logo("horizontal-nodesc-ondark", 90, 90, h=60)[0]
        b += T_(f"{i+1:02d} / 08", "mono", 700, 26, W - 92, 136, M, "end", 3)[0]
        b += f'<rect x="{W/2-170}" y="350" width="340" height="340" rx="70" fill="{N}" stroke="{M}" stroke-opacity=".5" stroke-width="3"/>'
        b += icon(k, W/2 - 110, 410, 220, M, 3.0)
        fs = 84 if W_(en, "sora", 700, 84) < 900 else 900 / W_(en, "sora", 700, 1)
        b += T_(en, "sora", 700, fs, W / 2, 900, "#fff", "middle", tracking=-fs * 0.03)[0]
        b += T_(ps, "vaz", 700, 64, W / 2, 1010, M, "middle")[0]
        b += f'<rect x="{W/2-40}" y="1080" width="80" height="6" rx="3" fill="{G}"/>'
        b += T_(f"{SITE}  ·  {HANDLE}", "mono", 500, 22, W / 2, 1250, "#8FB3B8", "middle", 2)[0]
        svg(f"carousel-{i+1:02d}-{k}", W, H, b, f"BunyanCode — {en} 1080x1350")
    # story 1080x1920
    W, H = 1080, 1920
    b = wall(W, H, "navy", 90, 0.05) + f'<rect width="{W}" height="{H}" fill="{NAVY2}" opacity=".6"/>'
    b += f'<circle cx="{W/2}" cy="380" r="420" fill="url(#glow)"/>' + mark("ondark", W / 2, 360, 300)
    b += runs([("Engineering ", "#fff"), ("solid", M)], "sora", 700, 76, W / 2, 680, "middle", tracking=-2.6)[0]
    b += T_("software.", "sora", 700, 76, W / 2, 768, "#fff", "middle", tracking=-2.6)[0]
    b += T_(TAG_PS, "vaz", 600, 44, W / 2, 850, "#A9C7CA", "middle")[0]
    for i, (k, en, ps) in enumerate(SERVICES):
        y = 940 + i * 102
        b += f'<rect x="110" y="{y}" width="860" height="86" rx="43" fill="#fff" fill-opacity=".06" stroke="{M}" stroke-opacity=".3" stroke-width="1.5"/>'
        b += icon(k, 140, y + 19, 48, M, 3.6) + T_(en, "man", 700, 28, 212, y + 53, "#fff")[0] + T_(ps, "vaz", 600, 28, 940, y + 55, "#A9C7CA", "end")[0]
    b += T_(SITE, "mono", 600, 28, W / 2, 1790, M, "middle", 3)[0]
    b += nets(W / 2, 1850, 30, M, "middle", tcolor="#CFE6E6")[0]
    svg("instagram-story-services", W, H, b, "BunyanCode — story 1080x1920")

def email():
    W, H = 600, 200
    b = wall(W, H, "navy", 99, 0.05, 0.55) + f'<rect width="{W}" height="{H}" fill="url(#fadeL)"/>'
    b += logo("horizontal-nodesc-ondark", 32, 40, h=58)[0]
    b += runs([("Engineering ", "#fff"), ("solid", M), (" software.", "#fff")], "sora", 700, 26, 38, 140, tracking=-0.9)[0]
    b += T_(f"{MAIL}  ·  {SITE}", "mono", 500, 13, 40, 172, "#8FB3B8", tracking=1.2)[0]
    svg("email-signature-banner", W, H, b, "BunyanCode — email banner 600x200")

if __name__ == "__main__":
    profiles(); facebook(); xheader(); linkedin(); youtube(); website(); instagram(); email()
