"""Vectorize the rectangular calligraphy panel: removes the paper and the frame lines, keeps the ink (incl. the calligrapher's signature)."""
import cv2, numpy as np, subprocess, sys
src, out = sys.argv[1], sys.argv[2]
g = cv2.imread(src)[..., 2].astype(np.float32)          # red channel: yellow paper ~250, ink dark
# frame removal: long straight runs only in the border bands
d = (g < 150).astype(np.uint8)
hl = cv2.morphologyEx(d, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (50, 1)))
vl = cv2.morphologyEx(d, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, 50)))
band = np.zeros_like(d); band[:14] = 1; band[236:] = 1; band[:, :18] = 1; band[:, 724:] = 1
lines = cv2.dilate(((hl | vl) & band), np.ones((5, 5), np.uint8))
g[lines > 0] = 250
g = cv2.bilateralFilter(g, 5, 30, 3)
S = 8
u = cv2.GaussianBlur(cv2.resize(g, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC), (0, 0), S * 0.45)
b = (u < 128).astype(np.uint8)
H, W = b.shape
n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
kill = [i for i in range(1, n) if st[i, 4] < S * S * 3]   # specks
b[np.isin(lab, kill)] = 0
n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
for i in range(1, n):   # leftovers of the frame: components lying wholly in the border bands
    x, y, w, h, _a = [int(v) for v in st[i]]
    if y + h < 15 * S or y > 236 * S or x + w < 19 * S or x > 723 * S: b[lab == i] = 0
inv = 1 - b; n2, lab2, st2, _ = cv2.connectedComponentsWithStats(inv, 4)
b[np.isin(lab2, np.where(st2[:, 4] < S * S * 2)[0]) & (lab2 > 0)] = 1
ys, xs = np.where(b); P = 6 * S
b = b[max(0, ys.min() - P):ys.max() + P, max(0, xs.min() - P):xs.max() + P]
cv2.imwrite('/tmp/_bm2.pbm', ((1 - b) * 255).astype(np.uint8))
subprocess.run(['potrace', '/tmp/_bm2.pbm', '-s', '-o', '/tmp/_tr2.svg', '--turdsize', '30', '--alphamax', '1.0', '--opttolerance', '0.2', '--flat'], check=True)
s = open('/tmp/_tr2.svg').read(); h, w = b.shape
body = s[s.index('<g '):s.rindex('</svg>')]
open(out, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
    '<title>مِنَ الْمُؤْمِنِينَ رِجَالٌ صَدَقُوا مَا عَاهَدُوا اللَّهَ عَلَيْهِ — الأحزاب ۲۳</title>\n' + body + '</svg>\n')
print(w, h)
