"""v2 — light, minimal style (like the client's reference #4): ivory paper with a faint girih pattern,
a vertical crimson band carrying a cut-out hero image, a large two-colour Thmanyah title with kashida,
crimson spine and a crimson info box on the back.

Writes cover/cover-v2.html (same layer ids as v1, so work/render_cover.js renders it with COVER=cover-v2.html).
Pashto book: FRONT on the LEFT, BACK on the RIGHT. Units: mm.
"""
import json, math, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import pashto_thmanyah as P

R = pathlib.Path(__file__).parent.parent
S = json.load(open(R / "work/spec.json"))
B, TW, TH, SP, SAFE, HINGE = (S[k] for k in ("bleed", "trim_w", "trim_h", "spine", "safe", "hinge"))
W = B + TW + SP + TW + B; H = B + TH + B
FX0, FX1 = B, B + TW; SX0, SX1 = FX1, FX1 + SP; BX0, BX1 = SX1, SX1 + TW
FCX, BCX, SCX = (FX0 + FX1) / 2, (BX0 + BX1) / 2, (SX0 + SX1) / 2

C = S.get("palette") or {"main": "#9B1B20", "main2": "#C2272D", "deep": "#5E0D11", "ink": "#2E2623", "paper": "#F7F2EA", "line": "#CBB89B"}
TF = P.Font(str(R / "fonts/thmanyahserifdisplay-Black.otf"))

def girih(cell=16.0):
    """8-point star (khatam) tile outline, one cell, stroke only."""
    c = cell / 2; r1 = cell * 0.48; r2 = cell * 0.22
    pts = []
    for i in range(16):
        a = math.pi / 8 * i; r = r1 if i % 2 == 0 else r2 * 1.55
        pts.append(f"{c + r*math.cos(a):.2f},{c + r*math.sin(a):.2f}")
    sq = lambda rot: f'<rect x="{c-r2:.2f}" y="{c-r2:.2f}" width="{2*r2:.2f}" height="{2*r2:.2f}" transform="rotate({rot} {c} {c})"/>'
    return (f'<pattern id="gz" width="{cell}" height="{cell}" patternUnits="userSpaceOnUse">'
            f'<g fill="none" stroke="{C["line"]}" stroke-width=".22"><polygon points="{" ".join(pts)}"/>{sq(0)}{sq(45)}'
            f'<circle cx="{c}" cy="{c}" r="{r2*0.55:.2f}"/></g></pattern>')

def build():
    # ---- title: two lines, two colours, calligraphic kashida ----
    TS = 27.0
    _, w1 = P.text_path(TF, "نړېدلي", TS, kashida={2: 3}, gaps={1: 170})
    _, w2 = P.text_path(TF, "څلي", TS * 1.06, kashida={0: 3})
    gap = 7.0; tot = w1 + gap + w2
    t1, _ = P.text_path(TF, "نړېدلي", TS, FCX + tot/2, 0, anchor="end", kashida={2: 3}, gaps={1: 170})
    t2, _ = P.text_path(TF, "څلي", TS * 1.06, FCX - tot/2, 0, anchor="start", kashida={0: 3})
    y1 = y2 = B + 151.0
    sd, sw = P.text_path(TF, "نړېدلي څلي", 8.2, 0, 8.2, kashida={2: 3, 7: 3}, gaps={1: 170})
    bt, bw = P.text_path(TF, "نړېدلي څلي", 8.5, BCX, 0, anchor="middle", kashida={2: 3, 7: 3}, gaps={1: 170})
    band_x0, band_w, band_h = FCX - 25, 50, B + 121
    hero = S.get("hero", "../images/hero-cutout.png")

    html = f"""<!DOCTYPE html><html lang="ps" dir="rtl"><head><meta charset="utf-8"><title>نړېدلي څلي — cover v2</title>
<style>
@font-face{{font-family:Qomra;src:url(../fonts/itfQomraArabic-Light.ttf);font-weight:300}}
@font-face{{font-family:Qomra;src:url(../fonts/itfQomraArabic-Regular.ttf);font-weight:400}}
@font-face{{font-family:Qomra;src:url(../fonts/itfQomraArabic-Medium.ttf);font-weight:500}}
@font-face{{font-family:Qomra;src:url(../fonts/itfQomraArabic-Bold.ttf);font-weight:700}}
@font-face{{font-family:Qomra;src:url(../fonts/itfQomraArabic-Black.ttf);font-weight:900}}
@font-face{{font-family:Ayah;src:url(../fonts/ScheherazadeNew-Bold.ttf);font-weight:700}}
@page{{size:{W}mm {H}mm;margin:0}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}mm;height:{H}mm;overflow:hidden;background:transparent}}
.L{{position:absolute;left:0;top:0;width:{W}mm;height:{H}mm}} .abs{{position:absolute}}
</style></head><body>

<!-- LAYER art: paper, pattern, band, hero -->
<div class="L" id="art">
  <div class="abs" id="bg-paper" style="inset:0;background:{C['paper']}"></div>
  <svg class="abs" style="left:0;top:0;width:{W}mm;height:{H}mm" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
    <defs>{girih()}
      <radialGradient id="f1" cx="0" cy="0" r="1"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
      <mask id="m1"><rect width="{W}" height="{H}" fill="url(#f1)" transform="scale({W*0.42} {H*0.75})" /></mask>
      <radialGradient id="f2" cx="1" cy="0" r="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
      <linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C['deep']}"/><stop offset=".6" stop-color="{C['main']}"/><stop offset="1" stop-color="{C['main2']}"/></linearGradient>
    </defs>
    <!-- faint patterns: front top-left, back top-right -->
    <rect id="bg-pat-front" x="0" y="0" width="{FX1}" height="{H}" fill="url(#gz)" opacity=".55" mask="url(#mF)"/>
    <mask id="mF"><rect x="0" y="0" width="{FX1}" height="{H}" fill="url(#gF)"/></mask>
    <radialGradient id="gF" gradientUnits="userSpaceOnUse" cx="{FX0}" cy="{B}" r="120"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
    <rect id="bg-pat-back" x="{BX0}" y="0" width="{BX1 + B - BX0}" height="{H}" fill="url(#gz)" opacity=".5" mask="url(#mB)"/>
    <mask id="mB"><rect x="{BX0}" y="0" width="{BX1 + B - BX0}" height="{H}" fill="url(#gB)"/></mask>
    <radialGradient id="gB" gradientUnits="userSpaceOnUse" cx="{BX1 + B}" cy="{B}" r="95"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
    <!-- vertical band (front) -->
    <rect id="f-band" x="{band_x0}" y="0" width="{band_w}" height="{band_h}" fill="url(#band)"/>
    <rect id="f-band-pat" x="{band_x0}" y="0" width="{band_w}" height="{band_h}" fill="url(#gz)" opacity=".35" style="mix-blend-mode:screen"/>
    <!-- thin gold rule under band -->
    <rect id="f-rule" x="{band_x0}" y="{band_h}" width="{band_w}" height=".8" fill="#D9B46A"/>
    <!-- spine -->
    <rect id="s-bg" x="{SX0}" y="0" width="{SP}" height="{H}" fill="url(#band)"/>
  </svg>
  <!-- hero cut-out, sitting on the band's lower edge and spilling onto the paper -->
  <div class="abs" id="f-hero" style="left:{band_x0 + band_w/2 - 52}mm;top:{band_h - 112}mm;width:104mm;height:118mm;
       background:url({hero}) center bottom/contain no-repeat;filter:drop-shadow(0 1.2mm 1.6mm rgba(60,10,10,.35))"></div>
</div>

<!-- LAYER shade: (kept for structure; subtle paper vignette) -->
<div class="L" id="shade"><div class="abs" id="bg-shade" style="inset:0;background:radial-gradient(ellipse at 50% 55%,transparent 60%,rgba(120,90,60,.10))"></div></div>

<!-- LAYER title -->
<svg class="L" id="title" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
  <path id="f-title-1" transform="translate(0 {y1})" d="{t1}" fill="{C['ink']}"/>
  <path id="f-title-2" transform="translate(0 {y2})" d="{t2}" fill="{C['main']}"/>
</svg>

<!-- LAYER front texts -->
<div class="L" id="front">
  <div class="abs" id="f-sub" style="left:{FX0}mm;width:{TW}mm;top:{y2 + 15}mm;text-align:center;font:500 4.6mm/1.5 Qomra;color:{C['ink']}">
    د لوګر ولایت د <b style="color:{C['main']};font-weight:900">سلو</b> شهیدو اتلانو ژوندلیکونه
  </div>
  <div class="abs" id="f-author" style="left:{FX0}mm;width:{TW}mm;top:{y2 + 25.5}mm;text-align:center;font:500 3.7mm Qomra;color:{C['ink']}">
    <span style="color:{C['main']}">ټولوونکی:</span> <b style="font-weight:700">{S['author']}</b>
  </div>
  <!-- small corner tag -->
  <div class="abs" style="left:{FX0 + SAFE + 3}mm;top:{B + SAFE + 4}mm;width:0;height:0">
    <div id="f-tag" style="position:absolute;left:0;top:0;transform-origin:0 0;transform:rotate(90deg) translate(0,-100%);white-space:nowrap;font:500 2.9mm Qomra;color:{C['main']};letter-spacing:.3mm;opacity:.85">د ایمان، قربانۍ او وفا کیسې</div></div>
</div>

<!-- LAYER spine -->
<div class="L" id="spine">
  <div class="abs" style="left:{SCX}mm;top:{H/2}mm;width:{TH - 2*SAFE - 6}mm;height:{SP}mm;transform:translate(-50%,-50%) rotate(90deg);
      display:flex;align-items:center;justify-content:space-between;direction:ltr;color:#fff">
    <svg viewBox="0 0 {sw:.2f} 11" style="height:{SP*0.64}mm;flex:none" xmlns="http://www.w3.org/2000/svg"><path id="s-title" d="{sd}" fill="#fff"/></svg>
    <div id="s-sub" style="font:500 3.1mm Qomra;white-space:nowrap;color:#F3DCC0">د لوګر ولایت د سلو شهیدو اتلانو ژوندلیکونه</div>
    <div id="s-author" style="font:500 2.9mm Qomra;white-space:nowrap">{S['author']}</div>
    <div id="s-logo" style="width:{SP*0.62}mm;height:{SP*0.62}mm;border-radius:50%;background:#fff;color:{C['main']};font:700 1.9mm Qomra;display:flex;align-items:center;justify-content:center;transform:rotate(-90deg)"><span id="s-logo-t">لوګو</span></div>
  </div>
</div>

<!-- LAYER back -->
<div class="L" id="back">
  <div class="abs" id="b-wm" style="left:{BCX - 32}mm;top:{B + 118}mm;width:64mm;height:62mm;background:url({hero}) center bottom/contain no-repeat;opacity:.13;filter:grayscale(1) sepia(.6)"></div>
  <svg class="abs" style="left:{BCX - 6}mm;top:{B + 16}mm;width:12mm" viewBox="0 0 40 24" xmlns="http://www.w3.org/2000/svg"><path id="b-quote" fill="{C['main']}" d="M0 24V13C0 5 5 1 12 0l1.5 3C9 4.5 7 7.5 7 11h6v13zM22 24V13c0-8 5-12 12-13l1.5 3C31 4.5 29 7.5 29 11h6v13z"/></svg>
  <svg class="abs" style="left:0;top:0;width:{W}mm;height:{H}mm" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg"><path id="b-title" transform="translate(0 {B + 38})" d="{bt}" fill="{C['ink']}"/></svg>
  <div class="abs" style="left:{BX0 + SAFE + 9}mm;width:{TW - 2*SAFE - 18}mm;top:{B + 45}mm;text-align:center">
    <div id="b-ayah" style="font:700 5.0mm/1.8 Ayah;color:{C['main']};direction:rtl">وَلَا تَحْسَبَنَّ الَّذِينَ قُتِلُوا فِي سَبِيلِ اللَّهِ أَمْوَاتًا ۚ<br>بَلْ أَحْيَاءٌ عِندَ رَبِّهِمْ يُرْزَقُونَ</div>
    <div id="b-ref" style="font:400 2.7mm Qomra;color:#8a7360;margin-top:.6mm">[آل عمران: ۱۶۹]</div>
    <div id="b-div" style="height:.3mm;width:26mm;margin:5mm auto;background:linear-gradient(90deg,transparent,{C['line']},transparent)"></div>
    <div id="b-blurb" style="font:400 3.65mm/1.95 Qomra;color:{C['ink']};text-align:justify;text-align-last:center;direction:rtl">{S['blurb']}</div>
  </div>
  <div class="abs" id="b-box" style="left:{BX0 + SAFE + 9}mm;top:{B + TH - SAFE - 30}mm;width:{TW - 2*SAFE - 18}mm;height:21mm;border-radius:3.2mm;
      background:linear-gradient(90deg,{C['main2']},{C['main']});display:flex;align-items:center;justify-content:space-between;padding:0 4mm;direction:rtl;color:#fff">
    <div style="display:flex;align-items:center;gap:3mm">
      <div id="b-logo" style="width:13mm;height:13mm;border-radius:50%;background:#fff;color:{C['main']};font:700 2.2mm Qomra;display:flex;align-items:center;justify-content:center"><span id="b-logo-t">لوګو</span></div>
      <div><div id="b-pub" style="font:700 3.9mm Qomra">{S['publisher']}</div><div id="b-publine" style="font:400 2.4mm/1.6 Qomra;opacity:.9">{S['publisher_line']}</div></div>
    </div>
    <div style="display:flex;gap:2mm">
      <div id="b-qr1" style="width:14mm;height:14mm;background:#fff;border-radius:1mm;display:flex;align-items:center;justify-content:center;font:700 2.6mm Qomra;color:{C['main']}"><span id="b-qr1-t">QR</span></div>
      <div id="b-qr2" style="width:14mm;height:14mm;background:#fff;border-radius:1mm;display:flex;align-items:center;justify-content:center;font:700 2.6mm Qomra;color:{C['main']}"><span id="b-qr2-t">QR</span></div>
    </div>
  </div>
</div>

<!-- LAYER guides -->
<svg class="L" id="guides" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" style="display:none">
  <g fill="none" stroke-width=".25">
    <rect x="{B}" y="{B}" width="{W - 2*B}" height="{TH}" stroke="#00C2FF"/>
    <rect x="{FX0 + SAFE}" y="{B + SAFE}" width="{TW - 2*SAFE}" height="{TH - 2*SAFE}" stroke="#FF00D4" stroke-dasharray="1.2 .8"/>
    <rect x="{BX0 + SAFE}" y="{B + SAFE}" width="{TW - 2*SAFE}" height="{TH - 2*SAFE}" stroke="#FF00D4" stroke-dasharray="1.2 .8"/>
    <line x1="{SX0}" y1="0" x2="{SX0}" y2="{H}" stroke="#00FF66"/><line x1="{SX1}" y1="0" x2="{SX1}" y2="{H}" stroke="#00FF66"/>
    <line x1="{SX0 - HINGE}" y1="0" x2="{SX0 - HINGE}" y2="{H}" stroke="#FFC400" stroke-dasharray=".6 .6"/>
    <line x1="{SX1 + HINGE}" y1="0" x2="{SX1 + HINGE}" y2="{H}" stroke="#FFC400" stroke-dasharray=".6 .6"/>
  </g>
  <g font-family="monospace" font-size="2.4" fill="#00A0D0">
    <text x="{FCX}" y="{B + 2.6}" text-anchor="middle">FRONT 148 x 210 mm</text>
    <text x="{BCX}" y="{B + 2.6}" text-anchor="middle">BACK 148 x 210 mm</text>
    <text x="{SCX}" y="{H - 1}" text-anchor="middle" fill="#00C060">SPINE {SP} mm</text>
  </g>
</svg>
</body></html>"""
    out = S.get("out_html", "cover-v2.html")
    (R / "cover" / out).write_text(html)
    print("title widths", round(w1, 1), round(w2, 1), "->", out)

if __name__ == "__main__":
    build()
