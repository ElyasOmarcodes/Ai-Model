import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from textpath import text, font
R = pathlib.Path(__file__).parent.parent; L = R/"logo"
g = json.load(open(R/"work/geom.json")); P = g["P"]
G, N, M = "#009458", "#013543", "#0FE8B3"
WIN = [(417,364),(820,364),(820,913),(417,913)]
def pts(p): return " ".join(f"{x:g},{y:g}" for x,y in p)
def mark(c, dx=0, dy=0, s=1.0):
    """c: dict with top,left,bottom,code1,code2,win (None to skip)."""
    out=[f'<g transform="translate({dx:g} {dy:g}) scale({s:g}) translate(-260 -145)">']
    if c.get("win"): out.append(f'<polygon fill="{c["win"]}" points="{pts(WIN)}"/>')
    m={"face-top":"top","face-left":"left","face-bottom":"bottom","code-lt":"code1","code-slash":"code2","code-gt":"code2"}
    for k,p in P.items(): out.append(f'<polygon fill="{c[m[k]]}" points="{pts(p)}"/>')
    return "".join(out)+"</g>"
MW, MH = 735, 964           # mark size in its own units (x 260-995, y 145-1109)
SCHEMES = {
 "color":   dict(mark=dict(top=G,left=N,bottom=M,code1=N,code2=G,win="#FFFFFF"), w1=N, w2=G, d=N),
 "ondark":  dict(mark=dict(top=G,left="#0A5B6B",bottom=M,code1=N,code2=G,win="#FFFFFF"), w1="#FFFFFF", w2=M, d=M),
 "navy":    dict(mark=dict(top=N,left=N,bottom=N,code1=N,code2=N,win=None), w1=N, w2=N, d=N),
 "white":   dict(mark=dict(top="#fff",left="#fff",bottom="#fff",code1="#fff",code2="#fff",win=None), w1="#fff", w2="#fff", d="#fff"),
 "black":   dict(mark=dict(top="#000",left="#000",bottom="#000",code1="#000",code2="#000",win=None), w1="#000", w2="#000", d="#000"),
}
SORA, MONO = "Sora[wght].ttf", "JetBrainsMono[wght].ttf"
def wordmark(x, base, size, sch, anchor="start"):
    # measure whole word so kerning between halves is natural
    _, wB, cap = text("Bunyan", SORA, 700, size, tracking=-0.03*size)
    _, wAll, _ = text("BunyanCode", SORA, 700, size, tracking=-0.03*size)
    x0 = x - (wAll if anchor=="end" else wAll/2 if anchor=="middle" else 0)
    d1,_,_ = text("Bunyan", SORA, 700, size, x0, base, tracking=-0.03*size)
    _, wBC, _ = text("BunyanC", SORA, 700, size, tracking=-0.03*size)
    _, wC, _ = text("C", SORA, 700, size)
    d2,_,_ = text("Code", SORA, 700, size, x0 + wBC - wC, base, tracking=-0.03*size)
    return f'<path fill="{sch["w1"]}" d="{d1}"/><path fill="{sch["w2"]}" d="{d2}"/>', wAll, cap
def descriptor(x, base, size, width, sch, anchor="start", s="TECHNOLOGIES"):
    """letter-spaced mono descriptor + hairline rule(s) filling the wordmark width."""
    tr = 0.42*size
    _, w, cap = text(s, MONO, 600, size, tracking=tr)
    th = max(2, size*0.075); gap = size*0.9; ry = base - cap/2 - th/2
    if anchor == "start":
        d,_,_ = text(s, MONO, 600, size, x, base, tracking=tr)
        rule = f'<rect fill="{sch["w2"]}" x="{x+w+gap:.1f}" y="{ry:.1f}" width="{max(0,width-w-gap):.1f}" height="{th:.1f}"/>'
    else:   # centred between rules, x = left edge of block
        cx = x + width/2; d,_,_ = text(s, MONO, 600, size, cx, base, tracking=tr, anchor="middle")
        L = (width - w)/2 - gap
        rule = (f'<rect fill="{sch["w2"]}" x="{x:.1f}" y="{ry:.1f}" width="{L:.1f}" height="{th:.1f}"/>'
                f'<rect fill="{sch["w2"]}" x="{cx+w/2+gap:.1f}" y="{ry:.1f}" width="{L:.1f}" height="{th:.1f}"/>')
    return f'<path fill="{sch["d"]}" d="{d}"/>' + rule, cap
def svg(body, w, h, bg=None):
    r = f'<rect width="{w:g}" height="{h:g}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}" height="{h:g}">{r}{body}</svg>\n'
PAD = 157   # clear space x = width of the navy face
def horizontal(sch, desc=True):
    size = 520                           # cap ≈ 0.38*MH
    gap = 0.30*MW
    x = PAD + MW + gap
    wm, wW, cap = wordmark(0,0,size,sch)
    if desc:
        dsz = size*0.20; _, dcap = descriptor(0,0,dsz,wW,sch)
        block = cap + 0.66*cap + dcap; top = PAD + (MH-block)/2
        base = top + cap; dbase = base + 0.66*cap + dcap
        wm,_,_ = wordmark(x, base, size, sch); dd,_ = descriptor(x, dbase, dsz, wW, sch)
        body = mark(sch["mark"], PAD, PAD) + wm + dd
    else:
        base = PAD + MH/2 + cap/2; wm,_,_ = wordmark(x, base, size, sch); body = mark(sch["mark"], PAD, PAD) + wm
    return body, x + wW + PAD, MH + 2*PAD
def stacked(sch):
    size = 400; wm, wW, cap = wordmark(0,0,size,sch)
    W = max(wW, MW) + 2*PAD; cx = W/2
    mtop = PAD; base = mtop + MH + 0.42*MH*0.5 + cap
    dsz = size*0.20; _, dcap = descriptor(0,0,dsz,wW,sch)
    dbase = base + 0.66*cap + dcap
    wm,_,_ = wordmark(cx, base, size, sch, "middle"); dd,_ = descriptor(cx - wW/2, dbase, dsz, wW, sch, "middle")
    return mark(sch["mark"], cx - MW/2, mtop) + wm + dd, W, dbase + PAD
def markonly(sch):
    return mark(sch["mark"], PAD, PAD), MW+2*PAD, MH+2*PAD
out = {}
for n, sch in SCHEMES.items():
    for kind, fn in [("horizontal", lambda s: horizontal(s, True)), ("horizontal-nodesc", lambda s: horizontal(s, False)), ("stacked", stacked), ("mark", markonly)]:
        body, w, h = fn(sch); out[f"bunyancode-{kind}-{n}.svg"] = svg(body, w, h)
# app icon: mark on rounded navy/white squares
S=1024
def icon(bg, sch, r=224):
    s = 0.62*S/MH
    return svg(f'<rect width="{S}" height="{S}" rx="{r}" fill="{bg}"/>' + mark(sch, (S-MW*s)/2, (S-MH*s)/2, s), S, S)
out["bunyancode-appicon-light.svg"] = icon("#FFFFFF", SCHEMES["color"]["mark"])
out["bunyancode-appicon-dark.svg"]  = icon(N, SCHEMES["ondark"]["mark"])
out["bunyancode-appicon-green.svg"] = icon(G, dict(top="#fff",left="#fff",bottom="#fff",code1="#fff",code2="#fff",win=None))
for k, v in out.items(): (L/k).write_text(v)
print(len(out), "files")
