"""8  Alpenglow on the real Hindu Kush; the golden Moon of the lunar date rises behind Noshaq, the highest peak of Afghanistan."""
import moon
from kit import *


def column(lang, kind, x):
    i = info(lang, kind)
    rtl = lang != "en"
    sh = "text-shadow:0 3px 16px #0c2a6b66"
    return f"""<div class="a" style="left:{x-150}px;width:300px;top:206px;text-align:center;color:#fff;{sh}">
  <div style="display:inline-flex;align-items:center;gap:10px;font:700 {27 if rtl else 23}px/1 Modam;white-space:nowrap">{icon(ICONS[kind], 31, "#FFD070")}{i["label"]}</div>
  <div class="c" style="height:138px;font:900 150px/138px Modam;direction:ltr;margin-top:8px">{ink(i["day"])}</div>
  <div style="font:900 41px/1.3 Modam;margin-top:3px">{fit(280, i["month"])}</div><div style="font:700 33px/1.25 Modam;opacity:.95">{i["year"]}</div></div>"""


def page(lang):
    t, l = T[lang], info(lang, "lunar")
    rtl = t["dir"] == "rtl"
    R, CX, CY = 216, 540, 398
    # the disc always shows the bright full face (a picture, not the phase of the day), so that the words on it stay readable
    bg = f"""<div class="a" style="inset:0;background:linear-gradient(180deg,#1A49B8 0,#2F68DA 24%,#5E8FF0 40%,#A9C4F9 50%,#E9EDFA 56%,#FFE7C4 62%)"></div>
<div class="a" style="left:{CX-420}px;top:{CY-400}px;width:840px;height:800px;background:radial-gradient(closest-side,#FFF1CCee 0,#FFE9BC99 56%,#FFE9BC2e 74%,#FFE9BC00 100%)"></div>
<div class="a" style="left:{CX-R}px;top:{CY-R}px;width:{2*R}px;height:{2*R}px;border-radius:50%;background:linear-gradient(180deg,#FFC23A 0,#FF9A14 45%,#F87200 100%);box-shadow:0 0 60px #ffd07acc,inset 0 6px 14px #ffe9b0aa"></div>
<img class="a" src="{moon.picture(864, 174)}" style="left:{CX-R}px;top:{CY-R}px;width:{2*R}px;mix-blend-mode:soft-light;opacity:.62">
<img class="a" src="{uri(ROOT/'assets/data/peaks.webp')}" style="left:0;top:262px;width:1080px">
<div class="a" style="left:0;right:0;bottom:0;height:230px;background:linear-gradient(180deg,#ffffff00,#ffffffcc 60%,#fff)"></div>"""
    fg = f"""<div class="a" style="inset-inline-start:54px;top:36px">{logo(312)}</div>
<div class="a" style="inset-inline-end:56px;top:80px;font:400 {29 if rtl else 21.5}px/1.3 Modam;color:#fff;white-space:nowrap">{t["org"]}</div>
<div class="a" style="left:{CX-R}px;width:{2*R}px;top:{CY-R+26}px;text-align:center;color:#fff">
  <div style="display:inline-flex;align-items:center;gap:9px;font:700 {25 if rtl else 21}px/1 Modam;white-space:nowrap">{icon(ICONS["lunar"], 28, "#fff")}{l["label"]}</div>
  <div class="c" style="height:186px;font:900 232px/186px Modam;direction:ltr;margin-top:0;text-shadow:0 8px 22px #a84a0066">{ink(l["day"])}</div>
  <div style="font:900 37px/1.25 Modam;margin-top:2px;text-shadow:0 2px 8px #a84a0055">{fit(330, l["month"] + " " + l["year"])}</div></div>
{column(lang, "solar", 878)}{column(lang, "greg", 202)}
<div class="a" style="left:0;right:0;top:856px;text-align:center;font:900 {112 if rtl else 86}px/1.2 Modam;color:{NAVY};letter-spacing:{0 if rtl else 5}px">{t["week"][TODAY["week"]]}</div>
<div class="a" style="left:0;right:0;bottom:36px;display:flex;justify-content:center">{contacts(lang, NAVY, 27, 22, "#021E4540")}</div>"""
    return html(lang, bg, fg)
