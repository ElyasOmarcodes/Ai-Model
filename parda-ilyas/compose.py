"""Compose the graduation curtain: background + gold calligraphy/text layers.
Usage: python3 compose.py <background.png> <out.png> [dpi]
All coordinates are designed on a 3600x2160 canvas and scaled to the background size.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/home/user/Ai-Model"
F = {
    "quds": f"{ROOT}/fonts/quds_extrabold.ttf",
    "quds_black": f"{ROOT}/fonts/quds_black.ttf",
    "ruqaa": f"{ROOT}/fonts/google/ArefRuqaa-Bold.ttf",
    "quran": f"{ROOT}/fonts/google/ScheherazadeNew-Bold.ttf",
    }

bg = Image.open(sys.argv[1]).convert("RGBA")
W, H = bg.size
S = W / 3600.0
canvas = bg.copy()


def gold_fill(size, light=(255, 238, 175), mid=(222, 168, 62), dark=(255, 214, 120)):
    w, h = size
    t = np.linspace(0, 1, h)[:, None]
    a, b, c = (np.array(x, float) for x in (light, mid, dark))
    col = np.where(t[..., None] < 0.55, a + (b - a) * (t[..., None] / 0.55),
                   b + (c - b) * ((t[..., None] - 0.55) / 0.45))
    col = np.broadcast_to(col, (h, w, 3)).astype("uint8")
    return Image.fromarray(col, "RGB")


def place_layer(layer, cx, cy):
    """Paste RGBA layer centred at (cx, cy) in design coords, with shadow."""
    x = int(cx * S - layer.width / 2)
    y = int(cy * S - layer.height / 2)
    a = layer.split()[3]
    shadow = Image.new("RGBA", layer.size, (25, 0, 5, 0))
    shadow.putalpha(a.point(lambda v: int(v * 0.85)))
    pad = int(30 * S)
    sh = Image.new("RGBA", (layer.width + 2 * pad, layer.height + 2 * pad), (0, 0, 0, 0))
    sh.paste(shadow, (pad, pad))
    sh = sh.filter(ImageFilter.GaussianBlur(6 * S))
    off = int(5 * S)
    canvas.alpha_composite(sh, (x - pad + off, y - pad + off))
    canvas.alpha_composite(layer, (x, y))


def text_layer(text, font, size, max_w=None, stroke=0.06, lang="ps"):
    size = int(size * S)
    while True:
        f = ImageFont.truetype(F[font], size, layout_engine=ImageFont.Layout.RAQM)
        box = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox(
            (0, 0), text, font=f, direction="rtl", language=lang)
        tw = box[2] - box[0]
        if max_w is None or tw <= max_w * S or size < 10:
            break
        size = int(size * 0.95)
    sw = max(1, int(size * stroke))
    pad = sw * 2 + int(size * 0.3)
    w, h = box[2] - box[0] + 2 * pad, box[3] - box[1] + 2 * pad
    org = (pad - box[0], pad - box[1])
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text(org, text, font=f, fill=255, direction="rtl", language=lang)
    outline = Image.new("L", (w, h), 0)
    ImageDraw.Draw(outline).text(org, text, font=f, fill=255, direction="rtl", language=lang,
                                 stroke_width=sw, stroke_fill=255)
    layer = Image.new("RGBA", (w, h), (60, 20, 0, 0))
    layer.putalpha(outline)  # dark-brown outline
    g = gold_fill((w, h)).convert("RGBA")
    g.putalpha(mask)
    layer.alpha_composite(g)
    return layer.crop(layer.getbbox())


def image_layer(path, width):
    im = Image.open(path).convert("RGBA")
    w = int(width * S)
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


# --- Top center plaque: madrasa name
place_layer(text_layer("جامعه منبع العلوم کابل", "ruqaa", 120, max_w=1000), 1800, 140)

# --- Poem: right plaque = first bayt, left plaque = second bayt (read right to left)
poem = [
    ("اغزنې لارې وې خو زه تر خپل مقصده راغلم", "د مور او پلار په دعاګانو تر دې حده راغلم", 3130),
    ("له استاذانو مې نړۍ نړۍ مننه کوم", "په نا بلدو لارو سم لکه بلده راغلم", 470),
]
for l1, l2, cx in poem:
    place_layer(text_layer(l1, "quds", 50, max_w=560), cx, 165)
    place_layer(text_layer(l2, "quds", 50, max_w=560), cx, 240)

# --- Central cartouche
place_layer(text_layer("يَرْفَعِ اللَّهُ الَّذِينَ آمَنُوا مِنكُمْ وَالَّذِينَ أُوتُوا الْعِلْمَ دَرَجَاتٍ",
                       "quran", 60, max_w=720, stroke=0.04, lang="ar"), 1800, 1050)
place_layer(image_layer(f"{ROOT}/parda-ilyas/assets/name-gold.png", 960), 1800, 1205)
place_layer(text_layer("بن مولوي حبیب الله سلیمان", "quds", 58, max_w=700), 1800, 1360)
place_layer(text_layer("ته د دستار فضیلت مبارکي وایو", "quds_black", 68, max_w=760), 1800, 1438)

# --- Bottom banner
place_layer(text_layer("له طرفه: م الیاس عمر، قاري صاحب محمد امین برهان او قاري صاحب حفیظ الله",
                       "quds", 66, max_w=2450), 1800, 2020)

out = canvas.convert("RGB")
dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 100
out.save(sys.argv[2], dpi=(dpi, dpi), quality=95)
print("saved", sys.argv[2], out.size)
