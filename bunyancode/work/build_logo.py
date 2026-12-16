"""Clean vector rebuild of the BunyanCode 'B' mark (traced from the supplied JPG, snapped to straight edges)."""
import json, pathlib
G, N, M = "#009458", "#013543", "#0FE8B3"
P = {
 "face-top":  [(260,296),(408,145),(844,145),(995,296),(995,484),(844,640),(995,786),(995,938),(820,812),(545,812),(780,642),(545,467),(820,467),(820,364),(417,364)],
 "face-left": [(260,296),(417,364),(417,913),(260,1026)],
 "face-bottom":[(260,1026),(417,913),(820,913),(820,812),(995,938),(832,1109),(346,1109)],
 "code-lt":   [(527,576),(443,632),(443,653),(527,708),(527,678),(477,642.5),(527,607)],
 "code-slash":[(594,562),(617,562),(558,722),(535,722)],
 "code-gt":   [(626,576),(710,632),(710,653),(626,708),(626,678),(676,642.5),(626,607)],
}
def pts(p): return " ".join(f"{x:g},{y:g}" for x,y in p)
def mark(colors, inner=None):
    """colors: dict face->fill. inner: fill of the 'E' window (None = transparent)."""
    s=[]
    if inner: s.append(f'<polygon fill="{inner}" points="{pts([(417,364),(820,364),(820,913),(417,913)])}"/>')
    for k,p in P.items(): s.append(f'<polygon id="{k}" fill="{colors[k]}" points="{pts(p)}"/>')
    return "\n  ".join(s)
FULL={"face-top":G,"face-left":N,"face-bottom":M,"code-lt":N,"code-slash":G,"code-gt":G}
ONDARK={"face-top":G,"face-left":"#0A5B6B","face-bottom":M,"code-lt":N,"code-slash":G,"code-gt":G}
def mono(c): return {k:c for k in P}
VB="230 115 795 1024"   # 30px margin around the mark
def svg(body,vb=VB,bg=None):
    x,y,w,h=map(float,vb.split())
    r=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w:g}" height="{h:g}">\n  {r}{body}\n</svg>\n'
out=pathlib.Path(__file__).parent.parent/"logo"
files={
 "bunyancode-mark.svg": svg(mark(FULL,"#FFFFFF")),
 "bunyancode-mark-transparent.svg": svg(mark(FULL)),
 "bunyancode-mark-ondark.svg": svg(mark(ONDARK,"#FFFFFF")),
}
# mono marks: one colour, the E-window stays transparent
def knock(c):
    return f'<g fill="{c}">' + "".join(f'<polygon points="{pts(p)}"/>' for p in P.values()) + '</g>'
files["bunyancode-mark-navy.svg"]=svg(knock(N))
files["bunyancode-mark-white.svg"]=svg(knock("#FFFFFF"))
files["bunyancode-mark-black.svg"]=svg(knock("#000000"))
for n,s in files.items(): (out/n).write_text(s)
json.dump({"G":G,"N":N,"M":M,"P":P},open(pathlib.Path(__file__).parent/"geom.json","w"))
print(list(files))
