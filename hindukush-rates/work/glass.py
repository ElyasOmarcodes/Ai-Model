"""Liquid-glass compositor. Shapes come from the page layout; every pixel of the glass is computed:
rounded-box distance fields, smooth union (drops that flow together), edge refraction with dispersion, frosting, rim light, shadow."""
import numpy as np, cv2, json
S = 2
def sdf(x, y, s):
    r = s["r"]*S; hw, hh = s["w"]*S/2, s["h"]*S/2; qx = abs(x-(s["x"]*S+hw))-hw+r; qy = abs(y-(s["y"]*S+hh))-hh+r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+np.minimum(np.maximum(qx, qy), 0)-r
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
def pane(img, shapes, blur=9, bezel=17, bend=34, tint=(255, 255, 255), a=.10, sat=1.35, shadow=.34, rim=1.0, k=0, drop=16, disp=.05, sheen=.10, shc=(0, 0, 0), edge=0, body=0, shade=(.40, .56, .92)):
    """edge: how much clearer the lens border is than the frosted centre. No contour is ever drawn: volume comes from
    refraction, a soft inner glow, and one hairline of light that peaks at two opposite corners and dies away between them."""
    H, W = img.shape[:2]; m = int(drop*S*3.2)+8; x0 = max(0, int(min(s["x"] for s in shapes)*S)-m); y0 = max(0, int(min(s["y"] for s in shapes)*S)-m)
    x1 = min(W, int(max(s["x"]+s["w"] for s in shapes)*S)+m); y1 = min(H, int(max(s["y"]+s["h"] for s in shapes)*S)+m)
    y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32); x += .5; y += .5; d = sdf(x, y, shapes[0])
    for s in shapes[1:]: d = smin(d, sdf(x, y, s), k*S)
    cov = np.clip(.5-d, 0, 1); q = int(blur*S*3)+4; X0, Y0, X1, Y1 = max(0, x0-q), max(0, y0-q), min(W, x1+q), min(H, y1+q); part = img[Y0:Y1, X0:X1]
    src = cv2.GaussianBlur(part, (0, 0), max(.6, blur*S)); soft = cv2.GaussianBlur(part, (0, 0), max(.8, blur*S*.45)); roi = img[y0:y1, x0:x1].copy()
    # one wide ambient shadow, pulled in from the sides so it reads as height, not as an outline
    core = np.clip(.5-(d+drop*S*.30), 0, 1); sh = cv2.GaussianBlur(np.roll(core, int(drop*S*.72), 0), (0, 0), drop*S*.80)*shadow*(1+.35*body); roi *= 1-(sh*(1-cov))[..., None]*(1-np.array(shc, np.float32))
    ds = cv2.GaussianBlur(d, (0, 0), 1.6); gx, gy = cv2.Sobel(ds, cv2.CV_32F, 1, 0, ksize=3)/8, cv2.Sobel(ds, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.hypot(gx, gy)+1e-4; gx /= n; gy /= n
    u = 1-np.clip(-d/(bezel*S), 0, 1); u = u*u*(3-2*u); slope = u*u/np.sqrt(1.12-u*u)/2.89             # lens thickness falls smoothly to the border
    out = np.empty_like(roi); w = u*.85
    for c, f in enumerate((1-disp, 1, 1+disp)):          # dispersion: each channel bends a little differently
        qx, qy = x-.5-X0-gx*slope*bend*S*f, y-.5-Y0-gy*slope*bend*S*f; A = cv2.remap(src[..., c], qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); B = cv2.remap(soft[..., c], qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); out[..., c] = A*(1-w)+B*w
    l = out @ np.array([.299, .587, .114], np.float32); out = l[..., None]+(out-l[..., None])*sat; aa = (a*(1-edge*u))[..., None]; out = out*(1-aa)+np.array(tint, np.float32)*aa
    ax = gx*.66+gy*.75
    if body:                                             # thickness: one wide shade that deepens steadily towards the far edge (never a line of its own)
        wd = min(15.0, min(min(s["w"], s["h"]) for s in shapes)*.20)*S; f = np.exp(-np.clip(-d, 0, None)/(wd*.55)); out *= 1-(body*f*(.13+.40*np.clip(ax*.8+.2, 0, 1)))[..., None]*(1-np.array(shade, np.float32))
    spec = .10+.62*np.clip(-ax, 0, 1)**2.6+.40*np.clip(ax, 0, 1)**3.4                 # facing the light / bounce on the far corner
    spec = spec+body*(.24+.22*np.clip(-ax, 0, 1)); hair = np.clip(1.25-abs(-d-1.0-.35*body)/(1.35+.75*body), 0, 1); hair = hair*hair*(3-2*np.minimum(hair, 1)); glow = u**3*((.16+.20*body)*np.clip(-ax, 0, 1)+.07*(1-body))
    hgt = max(s["y"]+s["h"] for s in shapes)*S-min(s["y"] for s in shapes)*S; ty = (y-min(s["y"] for s in shapes)*S)/hgt; L = rim*(hair*spec+glow)+sheen*np.clip(1-ty*1.6, 0, 1)**2
    out = out+(255-out)*np.clip(L, 0, 1)[..., None]; img[y0:y1, x0:x1] = roi*(1-cov[..., None])+np.clip(out, 0, 255)*cov[..., None]
def calm(img, v, white=(249, 251, 255)):
    """lift the backdrop towards white; dark and saturated areas are lifted the most, so it never competes with the figures"""
    top = img.max(2, keepdims=True); img = img*(1+.85*(np.maximum(top, 246)/np.maximum(top, 1)-1))      # darks become clean pastels, not grey
    l = img @ np.array([.299, .587, .114], np.float32)/255; ch = (img.max(2)-img.min(2))/255; k = np.clip(v+(1-v)*(.42*(1-l)+.30*ch), 0, .94)[..., None]; return img*(1-k)+np.array(white, np.float32)*k
def compose(prefix, out, styles):
    img = cv2.imread(prefix+"-bg.png")[:, :, ::-1].astype(np.float32); img = calm(img, styles["calm"]) if "calm" in styles else img; rng = np.random.default_rng(1); img += rng.normal(0, 1.3, img.shape[:2])[..., None]   # dither: no banding
    groups = {}
    for i, s in enumerate(json.load(open(prefix+".json"))): groups.setdefault(s.get("g", f"_{i}"), []).append(s)
    for g in groups.values(): pane(img, g, **{"body": styles.get("body", 0), **styles[g[0].get("s", "row")]})
    f = cv2.imread(prefix+"-fg.png", cv2.IMREAD_UNCHANGED).astype(np.float32); a = f[..., 3:]/255; img = img*(1-a)+f[..., 2::-1]*a
    cv2.imwrite(out, np.clip(img, 0, 255).astype(np.uint8)[:, :, ::-1])
