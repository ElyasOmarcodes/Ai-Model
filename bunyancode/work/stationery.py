"""Business card (85x55 mm + 3 mm bleed) and A4 letterhead -> brand/assets/assets.html; work/assets.js exports PNG and print PDF."""
from theme import B, SLOGAN, THEME, place
def block(name, cx, bottom, w):
    x, y, W, _ = place(name, cx, bottom, w)
    return f'<img src="../../blocks/{name}.webp" style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{W:.1f}px">'
S = " ".join(SLOGAN)
(B / "brand" / "assets" / "assets.html").write_text(f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
@font-face{{font-family:Sora;src:url(../fonts/Sora[wght].ttf);font-weight:100 900}}
@font-face{{font-family:Vaz;src:url(../fonts/Vazirmatn[wght].ttf);font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{background:#888}}
.a{{position:relative;overflow:hidden;margin-bottom:20px;font-family:Sora;color:#013543}}
.a>*{{position:absolute}} .ps{{font-family:Vaz;direction:rtl;font-weight:900}}
</style></head><body>
<!-- 91x61 mm at 12 px/mm; keep text 8 mm (96 px) from this edge -->
<div class="a" id="card-front" style="width:1092px;height:732px;background:#009458">
  {block("launch", 312, 690, 520)}
  <img src="../../logo/bunyancode-horizontal-nodesc-white.svg" style="right:84px;top:84px;height:96px">
  <div class="ps" style="right:100px;top:330px;font-size:76px;line-height:1.25;color:#fff">{SLOGAN[0]}<br>{SLOGAN[1]}</div>
</div>
<div class="a" id="card-back" style="width:1092px;height:732px;background:#fff">
  <img src="../../logo/bunyancode-mark-color.svg" style="right:84px;top:76px;height:190px">
  <div style="left:100px;top:104px;font-weight:700;font-size:66px;letter-spacing:-.03em">Your Name</div>
  <div style="left:102px;top:192px;font-weight:600;font-size:31px;color:#009458">Job title</div>
  <div style="left:102px;top:404px;font-weight:600;font-size:33px;line-height:1.62">bunyan.codes<br>BunyanCodes@gmail.com<br>@BunyanCodes</div>
  <div style="left:0;right:0;bottom:0;height:88px;display:flex"><i style="flex:5;background:#013543"></i><i style="flex:3;background:#009458"></i><i style="flex:1;background:#0FE8B3"></i></div>
</div>
<!-- A4, 210x297 mm -->
<div class="a" id="letterhead" style="width:794px;height:1123px;background:#fff">
  <img src="../../logo/bunyancode-horizontal-nodesc-color.svg" style="left:58px;top:48px;height:58px">
  <div class="ps" style="right:64px;top:60px;font-size:21px">{S}</div>
  <div style="left:64px;right:64px;bottom:44px;display:flex;justify-content:space-between;font-weight:600;font-size:13px"><span>bunyan.codes</span><span>BunyanCodes@gmail.com</span><span>@BunyanCodes</span></div>
  <div style="left:0;right:0;bottom:0;height:16px;display:flex"><i style="flex:5;background:#013543"></i><i style="flex:3;background:#009458"></i><i style="flex:1;background:#0FE8B3"></i></div>
</div>
</body></html>
""", encoding="utf-8")
