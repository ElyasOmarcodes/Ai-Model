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
def pane(img, shapes, blur=9, bezel=17, bend=34, tint=(255, 255, 255), a=.10, sat=1.35, gain=1.0, shadow=.34, rim=1.0, k=0, drop=16, disp=.05, sheen=.10, shc=(0, 0, 0), edge=0, line=0, linec=(.35, .50, .88)):
    """edge: how clear the lens border stays (0 = evenly frosted, 1 = no tint at the rim); line: fine shaded contour inside the rim"""
    H, W = img.shape[:2]; m = 80*S//2+bezel*S; x0 = max(0, int(min(s["x"] for s in shapes)*S)-m); y0 = max(0, int(min(s["y"] for s in shapes)*S)-m)
    x1 = min(W, int(max(s["x"]+s["w"] for s in shapes)*S)+m); y1 = min(H, int(max(s["y"]+s["h"] for s in shapes)*S)+m)
    y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32); x += .5; y += .5; d = sdf(x, y, shapes[0])
    for s in shapes[1:]: d = smin(d, sdf(x, y, s), k*S)
    cov = np.clip(.5-d, 0, 1); roi = img[y0:y1, x0:x1].copy()
    # soft contact + ambient shadow, only outside the glass
    big = cv2.GaussianBlur(np.roll(cov, drop*S, 0), (0, 0), drop*S*.9); near = cv2.GaussianBlur(np.roll(cov, 2*S, 0), (0, 0), 3*S); sh = np.clip(big*shadow+near*shadow*.45, 0, 1); roi *= 1-(sh*(1-cov))[..., None]*(1-np.array(shc, np.float32))
    gx, gy = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=3)/8, cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.hypot(gx, gy)+1e-4; gx /= n; gy /= n; gx = cv2.GaussianBlur(gx, (0, 0), 1.2); gy = cv2.GaussianBlur(gy, (0, 0), 1.2)
    t = np.clip(-d/(bezel*S), 0, 1); u = 1-t; slope = u**3/np.sqrt(np.maximum(1-u**4, .05)); slope = np.minimum(slope, 2.2)/2.2   # convex squircle profile
    src = cv2.GaussianBlur(img, (0, 0), blur*S) if blur else img; soft = cv2.GaussianBlur(img, (0, 0), max(1.0, blur*S*.28))
    px, py = x-.5-gx*slope*bend*S, y-.5-gy*slope*bend*S; out = np.empty_like(roi)
    for c, f in enumerate((1-disp, 1, 1+disp)):          # dispersion: each channel bends a little differently
        qx, qy = x-.5-gx*slope*bend*S*f, y-.5-gy*slope*bend*S*f; A = cv2.remap(src[..., c], qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); B = cv2.remap(soft[..., c], qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        w = np.clip(slope*1.6, 0, 1); out[..., c] = A*(1-w)+B*w
    l = out @ np.array([.299, .587, .114], np.float32); out = (l[..., None]+(out-l[..., None])*sat)*gain
    aa = (a*(1-edge*u**1.3))[..., None]; out = out*(1-aa)+np.array(tint, np.float32)*aa
    # light: key from the top-left, bounce from the bottom-right, thin bright rim + wide soft glow
    ndl = -(gx*.55+gy*.835); key = np.clip(ndl, 0, 1)**1.5; back = np.clip(-ndl, 0, 1)**2.2
    if line: out *= 1-(line*np.exp(-((-d-6.0)/2.6)**2)*(.22+.78*np.clip(-ndl+.30, 0, 1)))[..., None]*(1-np.array(linec, np.float32))
    hl = np.exp(-((-d-1.7)/(1.35+.55*bool(line)))**2); glow = u**5*np.clip(-d*2, 0, 1)
    L = rim*(hl*(.20+.80*key+.55*back)+glow*(.30*key+.17*back)); ty = (y-shapes[0]["y"]*S)/(shapes[0]["h"]*S); L += sheen*np.clip(1-ty*1.9, 0, 1)**1.6
    out = out+(255-out)*np.clip(L, 0, 1)[..., None]; out *= (1-.10*np.exp(-((-d-4.5)/2.2)**2)*np.clip(ndl*-1+.3, 0, 1))[..., None]
    img[y0:y1, x0:x1] = roi*(1-cov[..., None])+np.clip(out, 0, 255)*cov[..., None]
def calm(img, v, white=(249, 251, 255)):
    """lift the backdrop towards white; dark and saturated areas are lifted the most, so it never competes with the figures"""
    top = img.max(2, keepdims=True); img = img*(1+.85*(np.maximum(top, 246)/np.maximum(top, 1)-1))      # darks become clean pastels, not grey
    l = img @ np.array([.299, .587, .114], np.float32)/255; ch = (img.max(2)-img.min(2))/255; k = np.clip(v+(1-v)*(.42*(1-l)+.30*ch), 0, .94)[..., None]; return img*(1-k)+np.array(white, np.float32)*k
def compose(prefix, out, styles):
    img = cv2.imread(prefix+"-bg.png")[:, :, ::-1].astype(np.float32); img = calm(img, styles["calm"]) if "calm" in styles else img; rng = np.random.default_rng(1); img += rng.normal(0, 1.3, img.shape[:2])[..., None]   # dither: no banding
    groups = {}
    for i, s in enumerate(json.load(open(prefix+".json"))): groups.setdefault(s.get("g", f"_{i}"), []).append(s)
    for g in groups.values(): pane(img, g, **styles[g[0].get("s", "row")])
    f = cv2.imread(prefix+"-fg.png", cv2.IMREAD_UNCHANGED).astype(np.float32); a = f[..., 3:]/255; img = img*(1-a)+f[..., 2::-1]*a
    cv2.imwrite(out, np.clip(img, 0, 255).astype(np.uint8)[:, :, ::-1])
