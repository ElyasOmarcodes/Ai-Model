"""BunyanCode social & web kit: profile pictures, covers (Facebook, X, LinkedIn, YouTube), website hero / OG,
Instagram posts, service carousel, story, email banner.
Every SVG is self-contained: text is converted to outlines (HarfBuzz + fontTools), logos and the 3D blocks are
inlined, so the files render the same everywhere without fonts.
Writes social/svg/*.svg; work/social_png.js renders social/png/*.png at the exact platform size."""
import base64, functools, io, json, pathlib, re, sys
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from textpath import text
from theme import B, GROUND, SLOGAN, THEME, place

R = pathlib.Path(__file__).parent.parent
OUT = R / "social" / "svg"; OUT.mkdir(parents=True, exist_ok=True)
G, N, M, T = "#009458", "#013543", "#0FE8B3", "#0A5B6B"
INK, SLATE, MIST, PAPER = "#0B1F26", "#5B6B70", "#D7E1DE", "#F4F7F6"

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
    gap = size * .62; tsize = size * .86
    tw = W_(HANDLE, "sora", 700, tsize) if label else 0
    tot = len(ORDER) * size + (len(ORDER) - 1) * gap + (size * .9 + tw if label else 0)
    x0 = x - (tot if anchor == "end" else tot / 2 if anchor == "middle" else 0); out = []
    for i, k in enumerate(ORDER):
        n = NETS[k]; k_ = size / 512; ox = x0 + i * (size + gap) + (size - n["w"] * k_) / 2
        out.append(f'<path transform="translate({ox:.1f} {y - size / 2:.1f}) scale({k_:.5f})" d="{n["d"]}" fill="{color}"/>')
    if label:
        out.append(T_(HANDLE, "sora", 700, tsize, x0 + tot - tw, y + tsize * .34, tcolor or color)[0])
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

# ---------------- grounds and blocks ----------------
@functools.lru_cache(None)
def picture(name, w):
    im = Image.open(B / "blocks" / f"{name}.webp"); w = min(w, im.width); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    f = io.BytesIO(); im.save(f, "PNG", optimize=True); return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()
def block(name, cx, bottom, w):
    """a 3D scene: its solid part is w wide, its middle at cx and its foot at `bottom`"""
    x, y, W, H = place(name, cx, bottom, w)
    return f'<image x="{x:.1f}" y="{y:.1f}" width="{W:.1f}" height="{H:.1f}" href="{picture(name, round(W * 1.7))}"/>'
def ground(W, H, th):
    """a calm ground"""
    b = f'<rect width="{W}" height="{H}" fill="{THEME[th][0]}"/>'
    return b
def slogan(x, y, size, color, lines=2, lead=1.22):
    """the Pashto slogan, right-aligned at x; y = first baseline"""
    return "".join(T_(t, "vaz", 900, size, x, y + i * size * lead, color, "end")[0] for i, t in enumerate(SLOGAN if lines == 2 else (" ".join(SLOGAN),)))

def svg(name, Wd, Hd, body, title):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}">'
         f'<title>{title.replace("&","&amp;")}</title>{body}</svg>\n')
    (OUT / f"{name}.svg").write_text(s); print(f"{name}.svg {Wd}x{Hd}")

SUB_EN = "A solid foundation, effortless management."

def profiles():
    S = 1080
    for n, g, m in (("navy", N, "ondark"), ("light", "#fff", "color"), ("green", G, "white")):
        svg(f"profile-{n}", S, S, f'<rect width="{S}" height="{S}" fill="{g}"/>' + mark(m, S / 2, S / 2, 570), f"BunyanCode profile, {n}")

def facebook():
    W, H = 1640, 624
    # phones crop the sides (keep 160..1480); the profile picture covers about (0..400, 430..624)
    b = ground(W, H, "green") + block("launch", 660, 604, 560)
    b += logo("horizontal-nodesc-white", 168, 56, h=70)[0]
    b += slogan(1480, 226, 96, "#fff")
    b += T_(SUB_EN, "sora", 600, 24, 1480, 408, "#DDF7EC", "end")[0]
    b += T_(SITE, "sora", 700, 27, 1480, 478, "#fff", "end")[0] + nets(1480, 536, 26, "#fff", "end")[0]
    svg("facebook-cover", W, H, b, "BunyanCode, Facebook cover 1640x624")

def xheader():
    W, H = 1500, 500                                          # the profile picture covers about (0..400, 330..500)
    b = ground(W, H, "paper") + block("city", 1120, 480, 700)
    b += logo("horizontal-nodesc-color", 84, 58, h=62)[0]
    b += T_(" ".join(SLOGAN), "vaz", 900, 62, 90, 226, N)[0]
    b += T_(SUB_EN, "sora", 600, 25, 90, 280, SLATE)[0]
    b += nets(420, 440, 23, G, tcolor=N)[0]
    svg("x-header", W, H, b, "BunyanCode, X header 1500x500")

def linkedin():
    W, H = 1128, 191
    b = ground(W, H, "navy") + block("security", 800, 214, 176) + block("markdark", 990, 216, 196)
    b += T_(" ".join(SLOGAN), "vaz", 900, 41, 250, 92, "#fff")[0]
    b += T_(SUB_EN, "sora", 600, 17.5, 250, 132, M)[0]
    svg("linkedin-company-cover", W, H, b, "BunyanCode, LinkedIn company cover 1128x191")
    W, H = 1584, 396
    b = ground(W, H, "navy") + block("cloud", 1150, 372, 215) + block("software", 1410, 378, 280)
    b += T_(" ".join(SLOGAN), "vaz", 900, 58, 390, 152, "#fff")[0]
    b += T_(SUB_EN, "sora", 600, 24, 390, 208, M)[0]
    b += T_(SITE, "sora", 700, 22, 470, 330, "#fff")[0] + nets(644, 322, 21, "#fff")[0]
    svg("linkedin-personal-cover", W, H, b, "BunyanCode, LinkedIn cover 1584x396")

def youtube():
    W, H = 2560, 1440                                          # every device shows the middle 1546x423: 507..2053, 508..931
    b = ground(W, H, "green") + block("launch", 880, 1100, 720)
    b += slogan(2040, 628, 116, "#fff")
    b += T_(SUB_EN, "sora", 600, 32, 2040, 846, "#DDF7EC", "end")[0]
    b += nets(2040, 900, 32, "#fff", "end")[0]
    b += logo("horizontal-nodesc-white", 1700, 330, h=100)[0]
    svg("youtube-banner", W, H, b, "BunyanCode, YouTube banner 2560x1440 (safe 1546x423)")

def tile(k, en, ps, x, y, w, h, size, foot=.70, fs=24, ps_only=False):
    """a service on its own ground"""
    th = THEME[GROUND[k]]; b = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{th[0]}"/>' + block(k, x + w / 2, y + h * foot, size)
    b += T_(ps, "vaz", 800, fs * 1.12, x + w - fs, y + h - (fs * 1.1 if ps_only else fs * 2.35), th[1], "end")[0]
    if not ps_only: b += T_(en, "sora", 600, fs * .72, x + w - fs, y + h - fs * 1.05, th[2], "end")[0]
    return b

SIZE = dict(software=.7, web=.74, mobile=.6, network=.82, security=.66, ai=.82, cloud=.6, support=.78)      # width in its tile

def website():
    W, H = 1920, 1080
    b = ground(W, H, "paper") + block("city", 1330, 960, 1100)
    b += logo("horizontal-nodesc-color", 116, 76, h=84)[0]
    b += T_("Software", "sora", 700, 116, 116, 360, N, tracking=-4)[0]
    b += T_("that stands.", "sora", 700, 116, 116, 490, G, tracking=-4)[0]
    b += T_(" ".join(SLOGAN), "vaz", 900, 58, 122, 610, N)[0]
    b += T_(SITE, "sora", 700, 30, 122, 850, N)[0] + T_(MAIL, "sora", 600, 26, 122, 896, SLATE)[0] + nets(122, 944, 26, G, tcolor=N)[0]
    svg("website-hero", W, H, b, "BunyanCode, website hero 1920x1080")
    W, H = 1200, 630                                          # link preview
    b = ground(W, H, "green") + block("launch", 306, 590, 530) + logo("horizontal-nodesc-white", 845, 62, h=72)[0]
    b += slogan(1128, 276, 104, "#fff") + T_(SUB_EN, "sora", 600, 23, 1128, 466, "#DDF7EC", "end")[0]
    b += T_(SITE, "sora", 700, 32, 1128, 556, "#fff", "end")[0]
    svg("website-og-image", W, H, b, "BunyanCode, link preview 1200x630")
    W, H = 1920, 1200                                         # services section
    b = ground(W, H, "paper")
    b += T_("زموږ خدمتونه", "vaz", 900, 84, W - 100, 160, N, "end")[0] + T_("Our services", "sora", 700, 60, 100, 152, G, tracking=-2)[0]
    w, h, g = 414, 440, 21.3
    for i, (k, en, ps) in enumerate(SERVICES):
        x = 100 + (3 - i % 4) * (w + g)
        b += tile(k, en, ps, x, 236 + (i // 4) * (h + g), w, h, w * SIZE[k], .72, 26)
        if GROUND[k] == "paper": b += f'<rect x="{x + 1}" y="{237 + (i // 4) * (h + g)}" width="{w - 2}" height="{h - 2}" fill="none" stroke="{MIST}" stroke-width="2"/>'
    svg("website-services", W, H, b, "BunyanCode, services section 1920x1200")

def instagram():
    S = 1080
    b = ground(S, S, "paper") + block("launchcolor", 540, 1026, 640) + logo("horizontal-nodesc-color", 76, 66, h=66)[0]
    b += slogan(S - 76, 252, 108, N, lead=1.16) + T_(SITE, "sora", 700, 28, S - 76, 108, G, "end")[0]
    svg("instagram-post-intro", S, S, b, "BunyanCode, post 1080x1080")
    # eight services around the logo
    c = S / 3; b = ""; spots = [(2, 0), (1, 0), (0, 0), (2, 1), (0, 1), (2, 2), (1, 2), (0, 2)]
    for (k, en, ps), (i, j) in zip(SERVICES, spots): b += tile(k, en, ps, i * c, j * c, c, c, c * SIZE[k] * .9, .76, 21, True)
    b += f'<rect x="{c}" y="{c}" width="{c}" height="{c}" fill="#fff"/>' + mark("color", S / 2, S / 2 - 26, 200) + T_(SITE, "sora", 700, 25, S / 2, S / 2 + 138, N, "middle")[0]
    svg("instagram-post-services", S, S, b, "BunyanCode, services post 1080x1080")
    # carousel in English and Pashto: cover + 8 services
    W, H = 1080, 1350
    def foot(th): return T_(SITE, "sora", 700, 26, 76, H - 84, THEME[th][1])[0] + nets(W - 76, H - 93, 25, THEME[th][1], "end")[0]
    b = ground(W, H, "green") + logo("horizontal-nodesc-white", 76, 66, h=70)[0]
    b += T_("Our", "sora", 700, 138, 72, 318, "#fff", tracking=-6)[0] + T_("services", "sora", 700, 138, 72, 454, "#fff", tracking=-6)[0]
    b += T_("زموږ خدمتونه", "vaz", 900, 72, W - 76, 580, THEME["green"][3], "end")[0] + block("city", W / 2, 1200, 960) + foot("green")
    svg("carousel-00-cover", W, H, b, "BunyanCode, services carousel cover 1080x1350")
    for i, (k, en, ps) in enumerate(SERVICES):
        th = GROUND[k]; t = THEME[th]; b = ground(W, H, th) + logo(t[4], 76, 66, h=64)[0]
        b += T_(f"{i + 1}/8", "sora", 700, 30, W - 76, 110, t[1], "end")[0]
        words = en.split(" "); lines = [" ".join(words[:-1]), words[-1]] if len(words) > 1 else [en]
        if len(words) > 2 and words[1] == "&": lines = ["Cloud &", "Infrastructure"]
        for j, l in enumerate(lines): b += T_(l, "sora", 700, 104, 72, 290 + j * 112, t[1], tracking=-4)[0]
        b += T_(ps, "vaz", 900, 62, W - 76, 290 + len(lines) * 112 - 4, t[3], "end")[0]
        b += block(k, W / 2, 1186, W * SIZE[k] * .9) + foot(th)
        svg(f"carousel-{i+1:02d}-{k}", W, H, b, f"BunyanCode, {en} 1080x1350")
    W, H = 1080, 1920                                         # story; phones cover the upper and lower 250
    b = ground(W, H, "paper") + logo("horizontal-nodesc-color", 76, 250, h=74)[0] + block("city", W / 2, 1010, 960)
    b += T_("زموږ خدمتونه", "vaz", 900, 84, W - 76, 1110, N, "end")[0]
    for i, (k, en, ps) in enumerate(SERVICES):
        x = 76 + (1 - i % 2) * 476; y = 1160 + (i // 2) * 104
        b += f'<rect x="{x}" y="{y}" width="452" height="3" fill="{N}"/>'
        b += T_(ps, "vaz", 800, 33, x + 452, y + 48, N, "end")[0] + T_(en, "sora", 600, 21, x + 452, y + 82, SLATE, "end")[0]
    b += T_(SITE, "sora", 700, 30, 76, 1640, G)[0] + nets(W - 76, 1630, 29, G, "end")[0]
    svg("instagram-story-services", W, H, b, "BunyanCode, story 1080x1920")

def email():
    W, H = 600, 200
    b = ground(W, H, "green") + block("launch", 478, 190, 200) + logo("horizontal-nodesc-white", 28, 24, h=40)[0]
    b += T_(" ".join(SLOGAN), "vaz", 900, 29, 32, 112, "#fff")[0]
    b += T_(MAIL, "sora", 600, 14, 32, 146, "#fff")[0] + T_(SITE, "sora", 600, 14, 32, 169, "#fff")[0]
    svg("email-signature-banner", W, H, b, "BunyanCode, email banner 600x200")

if __name__ == "__main__":
    profiles(); facebook(); xheader(); linkedin(); youtube(); website(); instagram(); email()
