"""Builds cover/cover.html — the full A5 book cover (front + spine + back) at exact print size.

Pashto book (right-to-left): laid flat and seen from outside, FRONT is on the LEFT, BACK on the RIGHT.
All measures in millimetres.
"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import pashto_thmanyah as P

R = pathlib.Path(__file__).parent.parent
SPEC = json.load(open(R / "work/spec.json"))
B, TW, TH, SP, SAFE, HINGE = (SPEC[k] for k in ("bleed", "trim_w", "trim_h", "spine", "safe", "hinge"))
W = B + TW + SP + TW + B          # full document width
H = B + TH + B
FX0, FX1 = B, B + TW              # front panel (trim) x-range
SX0, SX1 = FX1, FX1 + SP          # spine
BX0, BX1 = SX1, SX1 + TW          # back panel
FCX = (FX0 + FX1) / 2; BCX = (BX0 + BX1) / 2; SCX = (SX0 + SX1) / 2

F = lambda w: P.Font(str(R / f"fonts/thmanyahserifdisplay-{w}.otf"))
TITLE_FONT = F("Black")

def title_svg():
    # title on two lines feels monumental: «نړېدلي» / «څلي» — each with calligraphic kashida
    w1 = "نړېدلي"; w2 = "څلي"
    size = 27.0
    d1, a1 = P.text_path(TITLE_FONT, w1, size, kashida={2: 3}, gaps={1: 170})
    d2, a2 = P.text_path(TITLE_FONT, w2, size * 1.18, kashida={0: 3})
    # one line, centred: «نړېدلي څلي»
    d, a = P.text_path(TITLE_FONT, "نړېدلي څلي", size, FCX, 0, anchor="middle", kashida={2: 3, 7: 3}, gaps={1: 170})
    return d, a, size

def build():
    tpath, tw, tsize = title_svg()
    sd, sw = P.text_path(TITLE_FONT, "نړېدلي څلي", 8.6, 0, 8.4, kashida={2: 3, 7: 3}, gaps={1: 170})
    ty = B + 45.5                       # title baseline
    S = SPEC
    html = f"""<!DOCTYPE html><html lang="ps" dir="rtl"><head><meta charset="utf-8">
<title>نړېدلي څلي — cover</title>
<style>
@font-face{{font-family:Qomra;src:url(../fonts/itfQomraArabic-Regular.ttf);font-weight:400}}
@font-face{{font-family:Qomra;src:url(../fonts/itfQomraArabic-Light.ttf);font-weight:300}}
@font-face{{font-family:Qomra;src:url(../fonts/itfQomraArabic-Medium.ttf);font-weight:500}}
@font-face{{font-family:Qomra;src:url(../fonts/itfQomraArabic-Bold.ttf);font-weight:700}}
@font-face{{font-family:Qomra;src:url(../fonts/itfQomraArabic-Black.ttf);font-weight:900}}
@font-face{{font-family:Quds;src:url(../fonts/quds_bold.ttf);font-weight:700}}
@font-face{{font-family:Quds;src:url(../fonts/quds_black.ttf);font-weight:900}}
@font-face{{font-family:Ayah;src:url(../fonts/ScheherazadeNew-Bold.ttf);font-weight:700}}
@page{{size:{W}mm {H}mm;margin:0}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}mm;height:{H}mm;overflow:hidden;background:transparent}}
.L{{position:absolute;left:0;top:0;width:{W}mm;height:{H}mm}}
.abs{{position:absolute}}
.gold{{color:#E9C77B}}
</style></head><body>

<!-- LAYER: background artwork -->
<div class="L" id="art">
  <div class="abs" style="left:0;top:0;width:{SX1 + 6}mm;height:{H}mm;background:url(../images/front.png) center 62%/cover"></div>
  <div class="abs" style="left:{SX0 - 6}mm;top:0;width:{W - SX0 + 6}mm;height:{H}mm;background:url(../images/back.png) center/cover;
       -webkit-mask:linear-gradient(90deg,transparent 0,#000 12mm)"></div>
</div>

<!-- LAYER: tone / readability shading -->
<div class="L" id="shade">
  <div class="abs" style="left:0;top:0;width:{SX1}mm;height:{H}mm;background:linear-gradient(180deg,rgba(28,4,6,.82) 0%,rgba(40,6,8,.55) 22%,rgba(40,6,8,0) 42%,rgba(0,0,0,0) 72%,rgba(18,4,4,.65) 100%)"></div>
  <div class="abs" style="left:{SX0}mm;top:0;width:{W - SX0}mm;height:{H}mm;background:linear-gradient(180deg,rgba(30,4,6,.80),rgba(45,7,9,.72) 50%,rgba(35,6,7,.45) 78%,rgba(20,3,4,.70))"></div>
  <div class="abs" style="left:{SX0}mm;top:0;width:{SP}mm;height:{H}mm;background:linear-gradient(90deg,#3d0709,#5a0c10 50%,#3d0709)"></div>
</div>

<!-- LAYER: front title (Thmanyah Black, outlined, with kashida) -->
<svg class="L" id="title" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="tg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF6E6"/><stop offset=".55" stop-color="#F6E2B8"/><stop offset="1" stop-color="#D9A85B"/></linearGradient>
    <filter id="ts" x="-10%" y="-30%" width="120%" height="160%"><feDropShadow dx="0" dy=".5" stdDeviation=".9" flood-color="#1a0000" flood-opacity=".75"/></filter>
  </defs>
  <g transform="translate(0 {ty})" filter="url(#ts)"><path d="{tpath}" fill="url(#tg)"/></g>
</svg>

<!-- LAYER: front texts -->
<div class="L" id="front">
  <div class="abs" style="left:{FX0}mm;width:{TW}mm;top:{B + 9.5}mm;text-align:center;font:500 3.3mm Qomra;color:#F1D9A6;letter-spacing:.2mm">
    <span style="display:inline-block;border-top:.25mm solid #E9C77B88;border-bottom:.25mm solid #E9C77B88;padding:.9mm 5mm .6mm">د سلو اتلانو د ایمان، قربانۍ او وفا کیسې</span>
  </div>
  <div class="abs" style="left:{FX0}mm;width:{TW}mm;top:{ty + 14.5}mm;text-align:center;font:700 5.6mm/1.35 Qomra;color:#fff;text-shadow:0 .3mm 1mm #000a">
    د لوګر ولایت د <span style="color:#FF6A5C">سلو</span> شهیدو اتلانو ژوندلیکونه
  </div>
  <div class="abs" style="left:{FX0}mm;width:{TW}mm;top:{ty + 24}mm;text-align:center;font:500 3.6mm Qomra;color:#F6E7C8;text-shadow:0 .3mm 1mm #000">
    ټولوونکی: <b style="font-weight:700;color:#fff">{S['author']}</b>
  </div>
  <!-- seal: 100 -->
  <div class="abs" style="left:{FX0 + SAFE + 4}mm;top:{B + 112}mm;width:21mm;height:21mm;border-radius:50%;
      background:radial-gradient(circle at 35% 30%,#d3262b,#8d0d12 70%);box-shadow:0 .6mm 1.6mm #0009, inset 0 0 0 .6mm #ffffff33, inset 0 0 0 1.4mm #8d0d12, inset 0 0 0 1.7mm #F1D9A6aa;
      display:flex;flex-direction:column;align-items:center;justify-content:center;color:#FFF1D8">
    <div style="font:900 7.4mm/1 Qomra">۱۰۰</div><div style="font:500 2.5mm/1.2 Qomra">ژوندلیکونه</div>
  </div>

</div>

<!-- LAYER: spine -->
<div class="L" id="spine">
  <div class="abs" style="left:{SCX}mm;top:{H/2}mm;width:{TH - 2*SAFE - 30}mm;height:{SP}mm;transform:translate(-50%,-50%) rotate(90deg);
      display:flex;align-items:center;justify-content:space-between;direction:ltr;color:#F6E7C8">
    <svg viewBox="0 0 {sw:.2f} 11" style="height:{SP*0.66}mm;flex:none" xmlns="http://www.w3.org/2000/svg"><path d="{sd}" fill="#F6E2B8"/></svg>
    <div style="font:500 3.1mm Qomra;white-space:nowrap">د لوګر ولایت د ۱۰۰ شهیدو اتلانو ژوندلیکونه</div>
    <div style="font:400 2.8mm Qomra;white-space:nowrap;color:#E9C77B">{S['author']}</div>
  </div>
</div>

<!-- LAYER: back cover -->
<div class="L" id="back">
  <div class="abs" style="left:{BX0 + SAFE + 9}mm;width:{TW - 2*SAFE - 18}mm;top:{B + 15}mm;text-align:center">
    <svg viewBox="0 0 40 24" style="width:12mm" xmlns="http://www.w3.org/2000/svg"><path fill="#E9C77B" d="M0 24V13C0 5 5 1 12 0l1.5 3C9 4.5 7 7.5 7 11h6v13zM22 24V13c0-8 5-12 12-13l1.5 3C31 4.5 29 7.5 29 11h6v13z"/></svg>
    <div style="font:700 6.2mm/1.75 Ayah;color:#fff;margin-top:3mm;direction:rtl">وَلَا تَحْسَبَنَّ الَّذِينَ قُتِلُوا فِي سَبِيلِ اللَّهِ أَمْوَاتًا ۚ بَلْ أَحْيَاءٌ عِندَ رَبِّهِمْ يُرْزَقُونَ</div>
    <div style="font:400 2.9mm Qomra;color:#E9C77B;margin-top:1mm">[آل عمران: ۱۶۹]</div>
    <div style="height:.3mm;width:30mm;margin:6mm auto;background:linear-gradient(90deg,transparent,#E9C77B,transparent)"></div>
    <div style="font:400 3.75mm/1.95 Qomra;color:#F4E6CC;text-align:justify;text-align-last:center;direction:rtl">{S['blurb']}</div>
  </div>
  <!-- barcode / publisher box -->
  <div class="abs" style="left:{BX0 + SAFE + 9}mm;top:{B + TH - SAFE - 34}mm;width:{TW - 2*SAFE - 18}mm;height:24mm;border-radius:3mm;
      background:#F6EEDF;display:flex;align-items:center;justify-content:space-between;padding:0 5mm;direction:rtl;box-shadow:0 .6mm 2mm #0008">
    <div style="text-align:right;color:#5a0c10">
      <div style="font:700 4mm Qomra">{S['publisher']}</div>
      <div style="font:400 2.6mm/1.6 Qomra;color:#6b4a3a">{S['publisher_line']}</div>
    </div>
    <div style="width:38mm;height:17mm;background:#fff;border:.25mm dashed #b08d6a;display:flex;align-items:center;justify-content:center;font:400 2.4mm Qomra;color:#8a6b55">ISBN / بارکوډ</div>
  </div>
</div>

<!-- LAYER: print guides (hidden in final art) -->
<svg class="L" id="guides" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" style="display:none">
  <g fill="none" stroke-width=".25">
    <rect x="{B}" y="{B}" width="{W - 2*B}" height="{TH}" stroke="#00C2FF"/>
    <rect x="{FX0 + SAFE}" y="{B + SAFE}" width="{TW - 2*SAFE}" height="{TH - 2*SAFE}" stroke="#FF00D4" stroke-dasharray="1.2 .8"/>
    <rect x="{BX0 + SAFE}" y="{B + SAFE}" width="{TW - 2*SAFE}" height="{TH - 2*SAFE}" stroke="#FF00D4" stroke-dasharray="1.2 .8"/>
    <line x1="{SX0}" y1="0" x2="{SX0}" y2="{H}" stroke="#00FF66"/><line x1="{SX1}" y1="0" x2="{SX1}" y2="{H}" stroke="#00FF66"/>
    <line x1="{SX0 - HINGE}" y1="0" x2="{SX0 - HINGE}" y2="{H}" stroke="#FFC400" stroke-dasharray=".6 .6"/>
    <line x1="{SX1 + HINGE}" y1="0" x2="{SX1 + HINGE}" y2="{H}" stroke="#FFC400" stroke-dasharray=".6 .6"/>
  </g>
  <g font-family="monospace" font-size="2.4" fill="#00C2FF">
    <text x="{FCX}" y="{B + 2.6}" text-anchor="middle">FRONT 148 × 210 mm</text>
    <text x="{BCX}" y="{B + 2.6}" text-anchor="middle">BACK 148 × 210 mm</text>
    <text x="{SCX}" y="{H - 1}" text-anchor="middle" fill="#00FF66">SPINE {SP} mm</text>
  </g>
</svg>
</body></html>"""
    (R / "cover").mkdir(exist_ok=True)
    (R / "cover/cover.html").write_text(html)
    print(f"doc {W} x {H} mm; title width {tw:.1f} mm")

if __name__ == "__main__":
    build()
