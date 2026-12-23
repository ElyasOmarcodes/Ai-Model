"""Shared data, brand assets and helpers. Daily numbers live in ../data.json"""
import json, pathlib, subprocess, os
R = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((R/"data.json").read_text()); RATES = D["rates"]; DAY = D["day"]; DATE = D.get("date", "")
TITLE = "د افغانیو پر وړاندې د نن ورځې بهرنیو اسعارو پېر او پلور"
ORG = "د هندوکش غږ نشراتي اداره"; SITE, HANDLE = "hindukushpa.com", "@hindukush_o"
NAVY, DEEP, BLUE, ROYAL, OR1, OR2 = "#021E45", "#011430", "#2B53AB", "#122368", "#FF8A00", "#FFB71A"
HTML = R/"work"/"html"; HTML.mkdir(exist_ok=True); (R/"output").mkdir(exist_ok=True); A = lambda p: (R/"assets"/p).as_uri()
FONTS = "".join(f"@font-face{{font-family:Modam;src:url('{(R/'fonts'/f'Modam-{n}.ttf').as_uri()}');font-weight:{w}}}" for n, w in (("Regular", 400), ("Bold", 700), ("Black", 900)))
_L = json.loads((R/"assets"/"logo.json").read_text()); _n = 0
FLAP = "M283 220V166C284 134 295 114 318 98L491-6V46C490 71 481 82 462 96Z"        # the orange banner behind the wordmark
def grad(stops, x1=0, y1=0, x2=0, y2=1):
    global _n; _n += 1; i = f"g{_n}"
    return i, f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+"".join(f'<stop offset="{o}" stop-color="{c}"'+(f' stop-opacity="{a[0]}"' if a else "")+'/>' for o, c, *a in stops)+'</linearGradient>'
def logo(w, ink="#fff", he=None, flap=True, style=""):
    """official wordmark, optionally with its orange banner; w = width of the wordmark"""
    i, g = grad([(0, OR1), (1, OR2)]); j, h = grad([(0, OR1), (1, OR2)]); k = w/5110; u = 5110/323
    f = f'<g transform="translate({60-318*u:.1f} {40-87*u:.1f}) scale({u:.4f})"><path d="{FLAP}" fill="url(#{j})"/></g>' if flap else ""
    x, y, W, H = (-500, -1440, 5670, 3580) if flap else (60, 40, 5110, 1680)
    return (f'<svg width="{W*k:.1f}" height="{H*k:.1f}" viewBox="{x} {y} {W} {H}" style="display:block;{style}"><defs>{g}{h}</defs>{f}<g transform="{_L["tr"]}">'
            f'<path fill="{ink}" d="{_L["letters"]}"/><path fill="{he or f"url(#{i})"}" d="{_L["he"]}"/></g></svg>')
def flap(w, fill, style="", extra=""):
    """the banner shape alone, used as the brand's graphic device"""
    return f'<svg class="a" width="{w}" height="{w*226/208:.1f}" viewBox="283 -6 208 226" style="{style}"><defs>{extra}</defs><path d="{FLAP}" fill="{fill}"/></svg>'
def qr(size, ink="#000", style="", compact=False):
    """compact: upper-case address fits the 21-module size, so modules are larger and scan at small sizes"""
    import segno
    m = [list(r) for r in (segno.make(("https://"+SITE).upper(), version=1, error="l") if compact else segno.make("https://"+SITE, error="m", micro=False)).matrix]; n = len(m)
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 {n} {n}" shape-rendering="crispEdges" style="display:block;{style}"><path fill="{ink}" d="'
            + "".join(f"M{x} {y}h1v1h-1z" for y, r in enumerate(m) for x, v in enumerate(r) if v) + '"/></svg>')
def flag(code, size, style=""): return f'<img src="{A(f"flags/{code}.svg")}" style="display:block;width:{size}px;height:{size}px;border-radius:50%;{style}">'
SOC = ('<path d="M14 8h3V4h-3c-3 0-5 2-5 5v2H6v4h3v7h4v-7h3l1-4h-4V9c0-.6.4-1 1-1z"/>', '<path d="M17.500 3h3.300l-7.200 8.200L22 21h-6.600l-5.200-6.400L4.300 21H1l7.700-8.800L.8 3h6.800l4.700 5.900zm-1.200 16h1.800L6.900 4.900H5z"/>',
       '<path d="M22.500 7.200a2.800 2.800 0 0 0-2-2C18.800 4.700 12 4.700 12 4.700s-6.800 0-8.500.5a2.800 2.800 0 0 0-2 2A29 29 0 0 0 1 12c0 1.600.2 3.200.5 4.800a2.800 2.800 0 0 0 2 2c1.700.5 8.500.5 8.500.5s6.800 0 8.500-.5a2.800 2.800 0 0 0 2-2c.3-1.600.5-3.200.5-4.800s-.2-3.200-.5-4.800zM9.800 15.200V8.800l5.700 3.200z"/>',
       '<path d="M21.900 3.300 1.700 11.100c-1 .4-1 1 0 1.300l5 1.600 1.900 6c.2.700.4.900.9.900s.7-.2 1-.5l2.500-2.400 5.100 3.800c.9.500 1.600.2 1.800-.9l3.300-15.900c.3-1.300-.5-1.900-1.300-1.700zM8 13.700 18.600 7c.5-.3.9-.1.5.2l-8.600 7.800-.3 3.500z"/>')
def social(size, color, gap=10): return f'<div style="display:flex;gap:{gap}px">'+"".join(f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="{color}">{p}</svg>' for p in SOC)+'</div>'
def gl(s="row", g=None): return "data-glass='"+json.dumps({"s": s, **({"g": g} if g else {})})+"'"
def render(name, css, bg, fg, styles=None):
    from glass import compose
    p = HTML/f"{name}.html"; p.write_text(f"""<!doctype html><meta charset="utf-8"><style>{FONTS}*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{font-family:Modam;direction:rtl;-webkit-font-smoothing:antialiased}}#bg,#fg{{position:absolute;inset:0;overflow:hidden}}.a{{position:absolute}}.n{{font-feature-settings:'tnum';direction:ltr;unicode-bidi:isolate}}{css}</style><div id="bg">{bg}</div><div id="fg">{fg}</div>""")
    env = dict(os.environ); env.setdefault("NODE_PATH", subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
    subprocess.run(["node", str(R/"work/shot.js"), str(p), str(HTML/name)], check=True, env=env); compose(str(HTML/name), str(R/"output"/f"{name}.png"), styles or {})
