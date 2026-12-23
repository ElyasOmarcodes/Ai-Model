"""Light backgrounds, all computed: python3 backgrounds.py peaks|silk|orbs|reeded  -> html/bg-<name>.png"""
import numpy as np, cv2, sys, pathlib
O = pathlib.Path(__file__).resolve().parent/"html"; O.mkdir(exist_ok=True); W, H = 2160, 2700
c = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)/255
NAVY, ROYAL, BLUE, SKY, ICE, OR1, OR2 = map(c, ("#021E45", "#1C3F96", "#2B53AB", "#A9C2F2", "#EEF4FF", "#FF8A00", "#FFB71A"))
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def save(n, im): cv2.imwrite(str(O/f"bg-{n}.png"), (np.clip(im, 0, 1)*255+np.random.default_rng(0).random(im.shape[:2])[..., None]).clip(0, 255).astype(np.uint8)[..., ::-1])
mix = lambda a, b, t: a*(1-t[..., None])+b*t[..., None]
def peaks():
    """stacked snow ridges: every summit gets a sunlit and a shaded face, fading into haze at its foot"""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); v = y/H; im = mix(np.broadcast_to(c("#CFE0FF"), (H, W, 3)), c("#FFF1DC"), ss(0, .50, v)); d = np.hypot(x-980, y-520)
    im = mix(im, c("#FFD58A"), .60*np.exp(-(d/520)**2)); sun = np.clip((212-d)+.5, 0, 1); im = mix(im, c("#FF8A00")*(1-v[..., None]*0)+(OR2-c("#FF8A00"))*np.clip((y-300)/440, 0, 1)[..., None], sun)
    rng = np.random.default_rng(12)
    L = [(800, 270, 520, "#FFFFFF", "#A9C3F6", "#DDE8FF"), (1180, 300, 430, "#F4F8FF", "#86A8EC", "#CFDFFF"), (1560, 270, 390, "#E3ECFF", "#5F88DE", "#B9CFFA"), (1960, 250, 350, "#C9DAFF", "#3D69C6", "#94B3F1"), (2290, 230, 330, "#8FB0F2", "#234C9F", "#5F88DE")]
    for i, (base, amp, step, lit, dark, haze) in enumerate(L):
        n = W//step*2+8; px = (np.arange(n)-2)*step/2+rng.uniform(-.17, .17, n)*step; up = np.arange(n) % 2; py = base-np.where(up, rng.uniform(.45, 1.0, n), rng.uniform(-.15, .22, n))*amp
        if i == 0: j = np.argmin(abs(px-560)+1e6*(1-up)); py[j] = base-amp*1.55
        xs = np.arange(W); h = np.interp(xs, px, py); jag = sum(np.interp(xs, np.arange(W//st+2)*st, rng.uniform(-1, 1, W//st+2))*a for st, a in ((90, 20), (38, 9), (16, 4))); h = h+jag
        dy = y-h[None, :]; m = np.clip(dy+.5, 0, 1); q = np.linspace(0, 1500, 1501); z = sum(np.interp(q, np.arange(1500//st+2)*st, rng.uniform(-1, 1, 1500//st+2))*a for st, a in ((120, 46), (45, 18), (18, 6)))
        off = z[np.clip(dy, 0, 1500).astype(int)]*np.clip(dy/60, 0, 1); hx = np.interp(xs, px, py); sl = np.gradient(cv2.GaussianBlur(hx[None].astype(np.float32), (0, 0), 2)[0])*1.0
        xi = np.clip(x+off+.10*np.maximum(dy, 0), 0, W-1).astype(int); face = ss(-.10, .10, sl[xi]); fold = (np.sin((x+off*1.4+dy*.35)/47+i)*.5+.5)*.16
        C = mix(np.broadcast_to(c(dark), (H, W, 3)), c(lit), np.clip(face*.92+fold*(1-face), 0, 1)); hz = ss(0, amp*1.35, dy)*.94; C = mix(C, c(haze), hz); im = mix(im, C, m)
    im = mix(im, c("#DCE8FF"), .30*ss(.9, 1, v)); save("peaks", cv2.GaussianBlur(im.astype(np.float32), (0, 0), .9))
def silk():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)/W; t = x*.55+y*.83; s = x*.83-y*.55
    w = .10*np.sin(3.1*s+1.1)+.055*np.sin(6.3*s+2.0*t+.4)+.05*np.sin(4.0*t+1.7); p = (t+w)*2*np.pi*3.1
    def fold(p): u = (p/(2*np.pi)) % 1; return u, np.floor(p/(2*np.pi)).astype(int)
    u, k = fold(p); hgt = np.sin(np.pi*np.clip(u, 0, 1)**.62); lit = np.clip(.60+.46*np.cos(np.pi*(u-.18)*1.25), 0, 1.1); edge = np.exp(-u*30); occ = np.exp(-(1-u)*5.5)
    pal = [("#FFFFFF", "#C2D4F8"), ("#FFFFFF", "#B4CAF6"), ("#6C95EA", "#1C4090"), ("#FFFFFF", "#C6D7FA"), ("#FFC64A", "#F07A00"), ("#FFFFFF", "#BDD0F7"), ("#FFFFFF", "#CBDAFA"), ("#FFFFFF", "#BACEF6")]
    k = (k-k.min()) % len(pal); A = np.array([c(a) for a, _ in pal])[k]; B = np.array([c(b) for _, b in pal])[k]; im = B+(A-B)*np.clip(lit*(1-.62*occ), 0, 1)[..., None]
    fine = .5+.5*np.sin(p*9+6*s); im *= (1-.022*fine*(1-u))[..., None]; im += edge[..., None]*.16; save("silk", cv2.GaussianBlur(im, (0, 0), 1.0))
def orbs():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); im = mix(np.broadcast_to(c("#F7FAFF"), (H, W, 3)), c("#BFD2F7"), np.clip((x/W*.35+y/H*.75), 0, 1)); im = im.astype(np.float32)
    L = np.array([-.52, -.66, .55]); L /= np.linalg.norm(L); V = np.array([0, 0, 1.]); Hh = (L+V)/np.linalg.norm(L+V)
    O_ = [(1890, 250, 420, "#FFFFFF", "#A9C1F3"), (250, 760, 330, "#4C7BE0", "#112C70"), (1720, 1180, 380, "#FFB52B", "#E96A00"), (150, 1560, 210, "#FFFFFF", "#A9C1F3"), (760, 1720, 300, "#FFFFFF", "#A5BEF2"), (2060, 1960, 270, "#FFB52B", "#EC7000"), (330, 2330, 370, "#FFFFFF", "#A9C1F3"), (1560, 2560, 330, "#4C7BE0", "#112C70"), (1010, 420, 90, "#FFB52B", "#E96A00"), (1250, 2090, 95, "#FFB52B", "#EC7000"), (690, 1130, 80, "#FFFFFF", "#A9C1F3")]
    for cx, cy, r, a, b in O_:
        d2 = np.hypot((x-cx-r*.42), (y-cy-r*.62)); im = mix(im, im*c("#7C9BE0"), .55*np.exp(-(d2/(r*1.02))**2.6))
        X, Y = (x-cx)/r, (y-cy)/r; q = X*X+Y*Y; m = np.clip((1-np.sqrt(q))*r+.5, 0, 1); Z = np.sqrt(np.clip(1-q, 0, 1)); dl = X*L[0]+Y*L[1]+Z*L[2]; sp = np.clip(X*Hh[0]+Y*Hh[1]+Z*Hh[2], 0, 1); fr = (1-Z)**3
        diff = np.clip(dl*.62+.42, 0, 1); C = c(b)+(c(a)-c(b))*diff[..., None]; C += (fr*.42*np.clip(.55+Y*.6, 0, 1))[..., None]*c("#BCD0FF"); C += (sp**90*.75+sp**14*.17)[..., None]; im = mix(im, C, m)
    save("orbs", im)
def reeded():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); base = np.empty((H//4, W//4, 3), np.float32); by, bx = np.mgrid[0:H//4, 0:W//4].astype(np.float32)/(W//4); base[:] = c("#F3F7FF")
    for cx, cy, r, col, a in [(.10, .10, .42, "#7FA4F0", .85), (.92, .30, .36, "#FF9B12", 1), (.80, .52, .30, "#FFC650", .9), (.12, .62, .36, "#2B53AB", .95), (.30, .84, .26, "#8FB0F4", .9), (.95, .96, .34, "#2B53AB", .9), (.42, 1.20, .34, "#FF9408", 1), (.55, .46, .25, "#FFFFFF", .9), (.60, .02, .28, "#FFFFFF", .9)]:
        d = np.hypot(bx-cx, (by-cy)*1.05+.28*(bx-cx)); base = mix(base, c(col), a*np.exp(-(d/r)**2.6))
    p = 72; u = ((x % p)/p-.5)*2; bend = np.sign(u)*(1-np.sqrt(np.clip(1-u*u*.98, 0, 1))); sx = (x-u*p/2)+bend*p*3.4
    im = cv2.remap(base, np.clip(sx/4, 0, W//4-1).astype(np.float32), (y/4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    im *= (1-.13*np.clip(u, 0, 1)**3)[..., None]; im += ((1-im)*(np.exp(-((u+.72)/.13)**2)*.62)[..., None]); im *= (1-.16*np.exp(-((abs(u)-1)/.035)**2))[..., None]; save("reeded", im)
if __name__ == "__main__": [globals()[n]() for n in sys.argv[1:]]
