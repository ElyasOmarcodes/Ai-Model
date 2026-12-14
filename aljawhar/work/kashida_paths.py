"""Justify Arabic lines with real (stretched) kashida, as in calligraphy.
Shapes text with HarfBuzz using Readex Pro, inserts one tatweel at chosen joins, then stretches
those tatweel glyphs so every line reaches exactly the target width. Output: SVG path data."""
import sys, json, re
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import io

FONT = "/home/user/Ai-Model/aljawhar/template/fonts/ReadexPro[HEXP,wght].ttf"
WGHT = 700
NONJOIN = set("اأإآدذرزوؤةىء")
isar = lambda c: "ؠ" <= c <= "ي"

tt = instantiateVariableFont(TTFont(FONT), {"wght": WGHT, "HEXP": 0})
buf = io.BytesIO(); tt.save(buf); data = buf.getvalue()
tt = TTFont(io.BytesIO(data)); gs = tt.getGlyphSet(); order = tt.getGlyphOrder()
UPM = tt["head"].unitsPerEm
hbfont = hb.Font(hb.Face(data))

def kashida_points(line):
    """last joining position of each word (classical placement)"""
    pts, words, cur = [], [], []
    for i, c in enumerate(line):
        if c == " ":
            if cur: words.append(cur); cur = []
        else: cur.append(i)
    if cur: words.append(cur)
    for w in words:
        cands = [w[k] for k in range(len(w) - 1) if isar(line[w[k]]) and line[w[k]] not in NONJOIN and isar(line[w[k + 1]])]
        if cands: pts.append(cands[-1])
    return pts

def shape(text):
    # whole line is shaped RTL, so pre-reverse digit runs to keep numbers reading left-to-right
    text = re.sub(r'[0-9\u0660-\u0669]+', lambda m: m.group(0)[::-1], text)
    b = hb.Buffer(); b.add_str(text); b.guess_segment_properties()
    hb.shape(hbfont, b, {})
    return b.glyph_infos, b.glyph_positions

def line_path(line, x_right, base, size, target_w, word_space=-4):
    sc = size / UPM
    pts = kashida_points(line)
    text = "".join(c + ("ـ" if i in pts else "") for i, c in enumerate(line))
    infos, poss = shape(text)
    tat = hbfont.get_nominal_glyph(0x0640)
    nat = sum(p.x_advance for p in poss) * sc
    nspace = text.count(" ")
    nat += nspace * word_space
    n_tat = sum(1 for i in infos if i.codepoint == tat)
    extra = max(0.0, target_w - nat)
    stretch = extra / n_tat if n_tat else 0.0
    # glyphs come in visual (left-to-right) order for RTL runs
    total = nat + stretch * n_tat
    x = x_right - total
    d = ""
    for info, pos in zip(infos, poss):
        name = order[info.codepoint]
        adv = pos.x_advance * sc
        sx = 1.0
        if info.codepoint == tat:
            sx = (adv + stretch) / adv
            adv += stretch
        if name in ("space", "uni0020"):
            adv += word_space
        pen = SVGPathPen(gs)
        gs[name].draw(TransformPen(pen, (sc * sx, 0, 0, -sc, x + pos.x_offset * sc, base - pos.y_offset * sc)))
        d += pen.getCommands()
        x += adv
    return d, nat, total

if __name__ == "__main__":
    lines = json.loads(sys.argv[1]); x_right, w, size = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
    bases = json.loads(sys.argv[5])
    out = []
    for ln, b in zip(lines, bases):
        d, nat, tot = line_path(ln, x_right, b, size, w)
        print(f"natural {nat:.1f} -> {tot:.1f}", file=sys.stderr)
        out.append(d)
    print(json.dumps(out))
