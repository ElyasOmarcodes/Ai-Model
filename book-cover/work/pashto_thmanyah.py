"""Set Pashto text in Thmanyah Serif Display, which has no Pashto letters.

The text is shaped with HarfBuzz through a proxy string that uses letters the font has.
The missing Pashto marks are then drawn from the font's own dots, so they match the style:
  ړ -> ر + small ring below
  ې -> ى (dotless) + two vertical dots below   (initial/medial forms)
  څ -> ح + three dots above
  ټ -> ت with a small ring (not used in the title)
Kashida: N tatweels may be inserted at chosen joins.
Output: SVG path data (absolute units), its advance width and the ink box.
"""
import io, sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen, DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

YEH_X, RING_X, RING_Y = 0.7, 0.4, 0.8
PROXY = {"ړ": ("ر", "ring_below"), "ې": ("ى", "two_dots_below_v"), "څ": ("ح", "three_dots_above"),
         "ګ": ("ك", None), "ی": ("ى", None), "ک": ("ك", None)}

class Font:
    def __init__(self, path):
        self.tt = TTFont(path)
        data = open(path, "rb").read()
        self.hb = hb.Font(hb.Face(data))
        self.gs = self.tt.getGlyphSet(); self.order = self.tt.getGlyphOrder()
        self.upm = self.tt["head"].unitsPerEm
        self._dot = None

    def contours(self, gname):
        """list of (ops, bounds) per closed contour of a glyph (decomposed)."""
        rp = DecomposingRecordingPen(self.gs); self.gs[gname].draw(rp)
        out, cur = [], []
        for op, args in rp.value:
            cur.append((op, args))
            if op in ("closePath", "endPath"):
                bp = BoundsPen(self.gs); [getattr(bp, o)(*a) for o, a in cur]
                out.append((cur, bp.bounds)); cur = []
        return out

    def dot(self):
        """the font's single nuqta: smallest contour of 'ن' (centered at 0,0)."""
        if self._dot is None:
            cs = self.contours(self.tt.getBestCmap()[ord("ن")])
            ops, b = min(cs, key=lambda c: (c[1][2]-c[1][0])*(c[1][3]-c[1][1]))
            cx, cy = (b[0]+b[2])/2, (b[1]+b[3])/2
            self._dot = (ops, cx, cy, b[2]-b[0], b[3]-b[1])
        return self._dot

    def gid_bounds(self, gname):
        bp = BoundsPen(self.gs); self.gs[gname].draw(bp); return bp.bounds

def _draw_ops(pen, ops, dx, dy):
    tp = TransformPen(pen, (1, 0, 0, 1, dx, dy))
    for op, args in ops: getattr(tp, op)(*args)

def _ring(pen, cx, cy, r, w):
    """ring as two opposite-direction circles (font units)."""
    k = 0.5523
    for rad, ccw in ((r, True), (r - w, False)):
        pts = [(cx+rad, cy), (cx, cy+rad), (cx-rad, cy), (cx, cy-rad)]
        if not ccw: pts = pts[::-1]
        pen.moveTo(pts[0])
        for i in range(4):
            a, b = pts[i], pts[(i+1) % 4]
            # control points along tangents
            if ccw:
                ta = (-(a[1]-cy), a[0]-cx); tb = (-(b[1]-cy), b[0]-cx)
            else:
                ta = ((a[1]-cy), -(a[0]-cx)); tb = ((b[1]-cy), -(b[0]-cx))
            pen.curveTo((a[0]+k*ta[0], a[1]+k*ta[1]), (b[0]-k*tb[0], b[1]-k*tb[1]), b)
        pen.closePath()

def shape(font, text, kashida=None):
    """kashida: dict {index_in_text: n} inserts n tatweels AFTER that char index."""
    proxy, extras = [], []
    for i, ch in enumerate(text):
        if ch in PROXY:
            p, mark = PROXY[ch]; proxy.append(p)
            if mark: extras.append((len(proxy)-1, mark))
        else:
            proxy.append(ch)
        if kashida and i in kashida: proxy.extend(["ـ"] * kashida[i])
    s = "".join(proxy)
    b = hb.Buffer(); b.add_str(s); b.guess_segment_properties()
    hb.shape(font.hb, b, {})
    return s, b.glyph_infos, b.glyph_positions, dict(extras)

def text_path(font, text, size, x=0, y=0, anchor="start", kashida=None, tracking=0, gaps=None):
    """Returns (svg_d, width_px). (x, y) = baseline; anchor start=right edge for RTL? -> we use visual left."""
    s, infos, poss, extras = shape(font, text, kashida)
    sc = size / font.upm
    rp = RecordingPen()
    pen_x = 0
    dot_ops, dcx, dcy, dw, dh = font.dot()
    for inf, pos in zip(infos, poss):
        g = font.order[inf.codepoint]
        if gaps and inf.cluster in gaps: pen_x += gaps[inf.cluster]
        gx, gy = pen_x + pos.x_offset, pos.y_offset
        font.gs[g].draw(TransformPen(rp, (1, 0, 0, 1, gx, gy)))
        mark = extras.get(inf.cluster)
        if mark:
            bx0, by0, bx1, by1 = font.gid_bounds(g)
            gap = dh * 0.28
            if mark == "two_dots_below_v":
                # under the tooth: right part of the initial/medial yeh body
                cx = gx + bx0 + (bx1 - bx0) * YEH_X
                top = gy + min(by0, 0) - gap*1.2
                for k in range(2):
                    _draw_ops(rp, dot_ops, cx - dcx, top - dh/2 - k*(dh+gap) - dcy)
            elif mark == "three_dots_above":
                cx = gx + bx0 + (bx1 - bx0) * 0.55
                base = gy + by1 + gap*1.6
                for ddx, ddy in ((-0.58, 0), (0.58, 0), (0, 1)):
                    _draw_ops(rp, dot_ops, cx + ddx*(dw+gap*0.6) - dcx, base + dh/2 + ddy*(dh+gap*0.7) - dcy)
            elif mark == "ring_below":
                r = dw * 0.62; w = dw * 0.26
                cx = gx + bx0 + (bx1 - bx0) * RING_X
                cy = gy + by0 * RING_Y
                _ring(rp, cx, cy, r, w)
        pen_x += pos.x_advance + tracking
    width = pen_x * sc
    x0 = x - (width if anchor == "end" else width/2 if anchor == "middle" else 0)
    sp = SVGPathPen(None)
    tp = TransformPen(sp, (sc, 0, 0, -sc, x0, y))
    rp.replay(tp)
    return sp.getCommands(), width

if __name__ == "__main__":
    f = Font(sys.argv[1]); d, w = text_path(f, sys.argv[2], 200, 20, 260, kashida=None)
    print(w)
