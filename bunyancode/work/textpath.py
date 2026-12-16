"""Shape text with HarfBuzz and return outlined SVG path data (font-independent SVG)."""
import uharfbuzz as hb, io
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
import pathlib
FD = pathlib.Path(__file__).parent.parent/"brand"/"fonts"
_cache = {}
def font(name, wght):
    k = (name, wght)
    if k not in _cache:
        tt = TTFont(FD/name); tt = instantiateVariableFont(tt, {"wght": wght})
        buf = io.BytesIO(); tt.save(buf); data = buf.getvalue()
        hf = hb.Font(hb.Face(data)); _cache[k] = (TTFont(io.BytesIO(data)), hf)
    return _cache[k]
def text(s, name, wght, size, x=0, y=0, tracking=0, anchor="start"):
    """returns (d, width, capheight_px). y = baseline."""
    tt, hf = font(name, wght); upm = tt["head"].unitsPerEm; sc = size/upm
    b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(hf, b, {"kern": True, "liga": True})
    gs = tt.getGlyphSet(); order = tt.getGlyphOrder()
    pen = SVGPathPen(gs); adv = 0; items=[]
    for i,(inf,pos) in enumerate(zip(b.glyph_infos, b.glyph_positions)):
        items.append((order[inf.codepoint], adv+pos.x_offset, pos.y_offset)); adv += pos.x_advance + (tracking*upm/size if i < len(b.glyph_infos)-1 else 0)
    w = adv*sc
    x0 = x - (w if anchor=="end" else w/2 if anchor=="middle" else 0)
    for g, gx, gy in items:
        gs[g].draw(TransformPen(pen, (sc,0,0,-sc,x0+gx*sc,y-gy*sc)))
    cap = tt["OS/2"].sCapHeight*sc
    return pen.getCommands(), w, cap
def bounds(s,name,wght,size):
    d,w,c=text(s,name,wght,size); return w,c
