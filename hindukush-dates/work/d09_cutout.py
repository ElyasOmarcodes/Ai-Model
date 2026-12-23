"""9  The day of the lunar month cut out of white paper; under it, in stepped coloured sheets, the real relief of the high Hindu Kush."""
import peaks
import texture as tx
from kit import *

SHEETS = ["#051C4A", "#0F2F7C", "#1C4DB4", "#3B78E6", "#FF8606", "#FFB62A"]        # from the valleys up to the summits


def relief():
    """elevation around Noshaq and Tirich Mir, softened until its contours are smooth enough to be cut with a knife"""
    f = CACHE/"relief.npy"
    if not f.exists():
        h = peaks.elevations()[1000:3180, 330:3130]
        h = h-.8*cv2.GaussianBlur(h, (0, 0), 330)           # without the general slope, so that every digit gets valleys and summits
        np.save(f, cv2.resize(cv2.GaussianBlur(h, (0, 0), 15), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    return np.load(f)


def sheet(img, mask, colour, depth, light=(-.55, -.83), dark=.62):
    """lay one sheet of paper with the shape mask (0..1) on the picture"""
    mask = mask.astype(np.float32)
    sh = np.zeros(mask.shape, np.float32)
    for k, a in ((.35, .5), (1., .5)):                      # contact shadow and soft shadow
        m = np.float32([[1, 0, -light[0]*depth*k], [0, 1, -light[1]*depth*k]])
        sh += a*cv2.GaussianBlur(cv2.warpAffine(mask, m, mask.shape[::-1]), (0, 0), depth*(.18+.5*k))
    img = img*(1-(dark*sh)[..., None]*np.array([1., .92, .74], np.float32))
    gx, gy = cv2.Sobel(cv2.GaussianBlur(mask, (0, 0), 1.3), cv2.CV_32F, 1, 0, ksize=3)/4, cv2.Sobel(cv2.GaussianBlur(mask, (0, 0), 1.3), cv2.CV_32F, 0, 1, ksize=3)/4
    rim = (gx*light[0]+gy*light[1])*-1.                     # the cut edge: bright towards the light, dark on the far side
    c = colour if isinstance(colour, np.ndarray) else tx.rgb(colour)[None, None]
    c = c+(255-c)*(np.clip(rim, 0, 1)*.55)[..., None]
    c = c*(1-.35*np.clip(-rim, 0, 1))[..., None]
    return img*(1-mask[..., None])+c*mask[..., None]


def make(lang):
    t = T[lang]
    rtl = t["dir"] == "rtl"
    L, So, Gr = (info(lang, k) for k in ("lunar", "solar", "greg"))
    px = 826 if rtl else 790
    num = f'<div class="a c" style="left:0;width:1080px;top:130px;height:620px;font:900 {px}px/620px Modam;direction:ltr;color:#000">{fit(1000, ink(L["day"]))}</div>'

    def date(i):
        o = f"font:900 {76 if rtl else 70}px/1 Modam;color:{NAVY};direction:ltr"
        return f"""<div style="display:flex;align-items:center;gap:18px"><div style="{o}">{i["day"]}</div>
<div style="text-align:start"><div style="display:flex;align-items:center;gap:8px;font:700 {23 if rtl else 19}px/1.2 Modam;color:#F47A00;white-space:nowrap">{icon(ICONS[i["kind"]], 24, "#F47A00")}{i["label"]}</div>
<div style="font:900 {34 if rtl else 29}px/1.3 Modam;color:{NAVY}">{fit(230, i["month"] + " " + i["year"])}</div></div></div>"""
    text = f"""<div class="a" style="inset-inline-start:58px;top:36px">{logo(270, NAVY)}</div>
<div class="a" style="inset-inline-end:60px;top:68px;font:400 {28 if rtl else 21}px/1.3 Modam;color:#33507F;white-space:nowrap">{t["org"]}</div>
<div class="a" style="left:60px;right:60px;top:768px;display:flex;align-items:baseline;justify-content:space-between"><div style="font:900 {92 if rtl else 74}px/1 Modam;color:{NAVY}">{t["week"][TODAY["week"]]}</div>
<div style="position:relative;font:900 {54 if rtl else 46}px/1 Modam;color:#1B4CB0">{fit(520, L["month"] + " " + L["year"])}<div class="a" style="inset-inline-start:0;bottom:{62 if rtl else 56}px;display:flex;align-items:center;gap:8px;font:700 {23 if rtl else 19}px/1.2 Modam;color:#F47A00;white-space:nowrap">{icon("lunar", 26, "#F47A00")}{L["label"]}</div></div></div>
<div class="a" style="left:60px;right:60px;top:884px;height:2px;background:#021E4526"></div>
<div class="a" style="left:60px;right:60px;top:903px;display:flex;justify-content:space-between">{date(So)}{date(Gr)}</div>
<div class="a" style="left:0;right:0;bottom:34px;display:flex;justify-content:center">{contacts(lang, "#17386F", 25, 20, "#021E4533")}</div>"""
    wrap = lambda x: html(lang, "", x, "html,body{background:transparent}")
    m, front = shots([wrap(num), wrap(text)])
    m = m[..., 3]/255
    n = m.shape[0]
    ys, xs = np.where(m > .5)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    h = relief()
    k = max((x1-x0)/h.shape[1], (y1-y0)/h.shape[0])*1.02
    z = np.zeros((n, n), np.float32)
    big = cv2.resize(h, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    oy, ox = y0-(big.shape[0]-(y1-y0))//2, x0-(big.shape[1]-(x1-x0))//2
    ya, xa, yb, xb = max(oy, 0), max(ox, 0), min(oy+big.shape[0], n), min(ox+big.shape[1], n)
    z[ya:yb, xa:xb] = big[ya-oy:yb-oy, xa-ox:xb-ox]
    z = cv2.GaussianBlur(z, (0, 0), 5)
    cuts = np.quantile(z[m > .5], [.16, .34, .54, .74, .90])
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3)/8, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3)/8
    slope = np.maximum(np.hypot(gx, gy), 1e-3)
    fibre = 1+.030*(tx.fbm(n, n, 420, 3, 4)-.5)+.012*(tx.fbm(n, n, 60, 3, 7, aspect=.4)-.5)
    img = np.zeros((n, n, 3), np.float32)+tx.rgb(SHEETS[0])
    for c, q in zip(SHEETS[1:], cuts):
        s = np.clip((z-q)/slope+.5, 0, 1)
        img = sheet(img, s, tx.rgb(c)[None, None]*fibre[..., None], 15)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)/n
    page = tx.ramp(np.clip(.62*yy+.38*xx, 0, 1), [(0, "#FFFFFF"), (.5, "#F8FAFE"), (1, "#E6ECF8")])*fibre[..., None]
    img = sheet(img, 1-m, page, 34, dark=.78)
    img = img[..., ::-1]
    img = over(img, front)
    return img
