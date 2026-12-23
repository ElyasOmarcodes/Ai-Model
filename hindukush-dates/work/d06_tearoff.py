"""6  The tear-off wall calendar: paper, morning light from a window, and a corner that already lifts."""
import moon
import texture as tx
from kit import *

PX, PY, PW, PH = 170, 250, 740, 700                               # the sheet
BX, BY, BW, BH = 146, 92, 788, 176                                # the head board
N = W*S
SUN = np.array([.962, 1.004, 1.03], np.float32)                     # BGR, warm
SHADE = np.array([.962, .898, .858], np.float32)                   # BGR, cool


def grid():
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)/S
    return x, y


def window_light(x, y):
    """light of a window falling at an angle, 0 .. 1; its middle pane lies on the big number"""
    u, v = (x-540)*.955+(y-590)*.30, (y-590)*.965-(x-540)*.262
    k = np.zeros_like(x)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            k = np.maximum(k, ((abs(u-i*508) < 238) & (abs(v-j*470) < 219)).astype(np.float32))
    return cv2.GaussianBlur(k, (0, 0), 16)*.88+.12*cv2.GaussianBlur(k, (0, 0), 90)


def sheet(lang):
    """the printed page, flat"""
    t = T[lang]
    rtl = t["dir"] == "rtl"
    Lu, So, Gr = (info(lang, k) for k in ("lunar", "solar", "greg"))
    holes = "".join(f'<i style="width:9px;height:9px;border-radius:50%;background:#0b1c44;box-shadow:inset 0 2px 2px #000,0 1px 0 #fff"></i>' for _ in range(31))

    def cell(i, color, side):
        return f"""<div class="a" style="{side};width:270px;top:474px;text-align:center">
  <div style="display:inline-flex;align-items:center;gap:9px;font:700 {25 if rtl else 22}px/1 Modam;color:#5870A2;white-space:nowrap">{icon(ICONS[i["kind"]], 27, color)}{i["label"]}</div>
  <div style="display:flex;align-items:center;justify-content:center;gap:16px;margin-top:2px"><span style="font:900 104px/1.12 Modam;color:{color};direction:ltr">{i["day"]}</span>
  <span style="text-align:start"><span style="display:block;font:900 33px/1.3 Modam;color:{NAVY}">{fit(140, i["month"])}</span><span style="display:block;font:700 29px/1.25 Modam;color:#4A6296;direction:ltr;text-align:{'right' if rtl else 'left'}">{i["year"]}</span></span></div></div>"""

    art = f"""<div class="a" style="left:{PX}px;top:{PY}px;width:{PW}px;height:{PH}px;background:#FCFCFA;border-radius:3px;overflow:hidden">
  <div class="a" style="left:22px;right:22px;top:26px;display:flex;justify-content:space-between">{holes}</div>
  <div class="a" style="left:0;right:0;top:50px;text-align:center;font:900 {82 if rtl else 66}px/1.22 Modam;color:{NAVY};letter-spacing:{0 if rtl else 3}px">{t["week"][TODAY["week"]]}</div>
  <div class="a c" style="left:0;right:0;top:161px;height:216px;font:900 286px/216px Modam;color:#F47A00;direction:ltr">{ink(Lu["day"])}</div>
  <div class="a" style="left:0;right:0;top:374px;text-align:center;font:900 {47 if rtl else 50}px/1.3 Modam;color:{NAVY};white-space:nowrap">{Lu["month"]} <span style="font-weight:700;color:#4A6296;direction:ltr;unicode-bidi:isolate">{Lu["year"]}</span></div>
  <div class="a" style="inset-inline-start:34px;top:196px;display:grid;justify-items:center;gap:9px;font:700 {25 if rtl else 21}px/1 Modam;color:#5870A2">{icon(ICONS["lunar"], 46, "#F47A00")}{Lu["label"]}</div>
  <div class="a" style="inset-inline-end:52px;top:192px;width:100px;height:100px;border-radius:50%;box-shadow:0 0 0 5px #FCFCFA,0 0 0 7px {NAVY}"><img src="{moon.picture(400, moon.elongation(moon.evening(TODAY["greg"][::-1])))}" style="width:100px;display:block"></div>
  <div class="a" style="left:44px;right:44px;top:452px;height:3px;background:{NAVY}"></div>
  <div class="a" style="left:50%;top:478px;height:138px;width:2px;margin-left:-1px;background:#021E4533"></div>
  {cell(So, BLUE, "right:62px" if rtl else "right:82px")}{cell(Gr, BLUE, "left:82px" if rtl else "left:62px")}
  <div class="a" style="left:0;right:0;bottom:26px;display:flex;justify-content:center"><div style="display:flex;gap:9px;direction:{t["dir"]}">{"".join(f'<i style="width:{38 if k == TODAY["week"] else 11}px;height:11px;border-radius:6px;background:{"#F47A00" if k == TODAY["week"] else "#C9D4EA"}"></i>' for k in range(7))}</div></div></div>"""
    return html(lang, "", art)


def furniture(lang):
    """head board with the logo, nail, and the address on the wall"""
    t = T[lang]
    rtl = t["dir"] == "rtl"
    board = f"""<div class="a" style="left:{BX}px;top:{BY}px;width:{BW}px;height:{BH}px;border-radius:26px;background:linear-gradient(180deg,#143379 0,#0B2560 45%,#071A47 100%);box-shadow:inset 0 2px 1px #7FA2F0aa,inset 0 -4px 5px #020b24">
  <div class="a" style="inset-inline-start:40px;top:32px">{logo(312 if rtl else 300)}</div><div class="a" style="inset-inline-end:38px;top:77px;font:400 {28 if rtl else 19}px/1.3 Modam;color:#DCE7FF;white-space:nowrap">{t["org"]}</div></div>
<div class="a" style="left:{BX}px;top:{BY+BH-20}px;width:{BW}px;height:20px;border-radius:0 0 26px 26px;background:linear-gradient(180deg,#FFA51E,#F07A00);box-shadow:inset 0 1px 0 #ffe0a0"></div>
<div class="a" style="left:522px;top:{BY+13}px;width:36px;height:36px;border-radius:50%;background:radial-gradient(circle at 34% 28%,#fff 0,#DCE3F0 22%,#8E9BB8 62%,#4A5675 100%);box-shadow:0 5px 7px #0008"></div>"""
    addr = f'<div class="a" style="left:0;right:0;bottom:36px;display:flex;justify-content:center">{contacts(lang, NAVY, 27, 22, "#021E4540")}</div>'
    return html(lang, "", board), html(lang, "", addr)


def curl(page, corner, n, L, r):
    """roll the corner of a BGRA page round a cylinder (radius r) that touches it L px before the corner; returns page, casts and masks"""
    h, w = page.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    s = (x-corner[0])*n[0]+(y-corner[1])*n[1]+L
    q = np.clip(s/r, -1, 1)
    a = np.arcsin(np.clip(q, 0, 1))

    def take(t):
        return cv2.remap(page, x+n[0]*(t-s), y+n[1]*(t-s), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    front = take(np.where(s <= 0, s, r*a))
    front[..., 3] *= s < r
    front[..., :3] *= (1-.34*np.clip(q, 0, 1)**2)[..., None]
    t2 = np.where(s > 0, r*(np.pi-a), np.pi*r-s)
    back = take(t2)
    ba = back[..., 3]*(s < r)
    phi = np.clip(t2/r, np.pi/2, np.pi)
    tone = .70+.30*np.sin((phi-np.pi/2))+.05*np.exp(-((phi-2.3)/.35)**2)
    tone -= .10*np.clip((t2/r-np.pi)/(L/r-np.pi+1e-3), 0, 1)
    paper = np.array([250, 247, 243], np.float32)*.93+back[..., :3]*.07
    return s, front, np.dstack([np.clip(paper*tone[..., None], 0, 255), ba])


def make(lang):
    x, y = grid()
    rtl = T[lang]["dir"] == "rtl"
    page, (board, addr) = sheet(lang), furniture(lang)
    page, board, addr = shots([page, board, addr])
    # wall: fine plaster
    n1, n2 = tx.fbm(N, N, 5, 5, 21), tx.fbm(N, N, 150, 3, 22)
    wall = tx.ramp(np.clip(.15+.8*y/W, 0, 1), [(0, "#FAFCFF"), (.55, "#F2F6FE"), (1, "#E6EDFB")])[..., ::-1]
    gx = cv2.Sobel(cv2.GaussianBlur(n2, (0, 0), 1.3), cv2.CV_32F, 1, 1, ksize=3)
    img = wall*(1+(n1-.5)*.035+np.clip(gx, -.2, .2)*.13)[..., None]
    lit = window_light(x, y) if rtl else window_light(W-x, y)

    def box(l, t, w, h, r=0):
        d = np.maximum(np.maximum(l-x, x-l-w), np.maximum(t-y, y-t-h))
        return np.clip(.5-d*S, 0, 1)
    side = 1 if rtl else -1                                       # the light comes from the reading side's start

    def shadow(im, m, dx, dy, blur, k, tint=(.62, .42, .32)):
        sh = cv2.GaussianBlur(np.roll(np.roll(m, int(dy*S), 0), int(dx*side*S), 1), (0, 0), blur*S)*k
        return im*(1-sh[..., None]*(1-np.array(tint, np.float32)))
    block = np.maximum(box(PX, PY, PW, PH+16), box(BX, BY, BW, BH))
    for dx, dy, bl, k in ((16, 22, 9, .55), (44, 60, 34, .62)):
        img = shadow(img, block, dx, dy, bl, k)
    # the pages still to come
    rng = np.random.default_rng(4)
    for i in range(8, 0, -1):
        o = i*2.1
        m = box(PX+rng.uniform(-.8, .8), PY+o, PW+rng.uniform(-.8, .8), PH)
        c = 236-2.2*i+rng.uniform(-4, 4)
        edge = box(PX, PY+PH+o-1.1, PW, 1.1)*.30
        img = img*(1-m[..., None])+np.array([c+6, c+2, c], np.float32)*m[..., None]
        img *= 1-(edge*m)[..., None]
    under = box(PX, PY, PW, PH)
    fibre = 1+(tx.fbm(N, N, 420, 2, 9)-.5)*.028+(tx.fbm(N, N, 7, 3, 10)-.5)*.022
    img = img*(1-under[..., None])+np.array([250, 249, 247], np.float32)*under[..., None]
    # the corner
    cx = PX*S if rtl else (PX+PW)*S
    ang = np.radians(47)
    nrm = np.array([-np.cos(ang) if rtl else np.cos(ang), np.sin(ang)], np.float32)
    L, r = 112*S, 17*S
    s, front, back = curl(page, (cx, (PY+PH)*S), nrm, L, r)
    fa, ba = front[..., 3]/255, back[..., 3]/255
    top = np.maximum(fa, ba)
    # shade under the lifted corner
    occl = np.exp(-np.clip(s, 0, None)/(1.5*r))*(s > 0)*under*.62+cv2.GaussianBlur(ba, (0, 0), 16*S)*under*.30
    img *= 1-(np.clip(occl, 0, .8)*(1-fa))[..., None]*(1-np.array([.70, .52, .44], np.float32))
    img = over(img, front)
    cast = cv2.GaussianBlur(np.roll(np.roll(ba, int(9*S), 0), int(12*side*S), 1), (0, 0), 8*S)*.50*fa*(1-ba)
    img *= 1-cast[..., None]*(1-np.array([.70, .52, .44], np.float32))
    img = over(img, back)
    img *= np.where((np.maximum(under, top) > .5)[..., None], fibre[..., None], 1)
    # light folds in the sheet, then the board's shadow on it
    img *= (1+.030*np.sin((x-PX)/PW*5.1+.6)*under*np.clip((y-PY)/PH, 0, 1))[..., None]
    img = shadow(img, box(BX, BY, BW, BH), 6, 16, 9, .72)
    img = over(img, board)
    img = over(img, addr)
    img *= (SHADE*(1-lit[..., None])+SUN*lit[..., None])
    return tx.grain(img, 1.5)
