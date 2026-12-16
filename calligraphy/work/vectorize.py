"""Vectorize the round calligraphy (Al Imran 169 + Bismillah) from a low-res JPG into a clean SVG (transparent background).
Steps: crop the roundel, edge-preserving denoise, 6x bicubic upscale, light blur, threshold, remove specks, potrace."""
import cv2, numpy as np, subprocess, sys, re
src, out = sys.argv[1], sys.argv[2]
g = cv2.imread(src, 0).astype(np.float32)
ys, xs = np.where(g < 110); m = 6
c = g[ys.min() - m:ys.max() + m + 1, xs.min() - m:xs.max() + m + 1]
c = cv2.bilateralFilter(c, 5, 30, 3)
S = 6
u = cv2.GaussianBlur(cv2.resize(c, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC), (0, 0), S * 0.45)
b = (u < 128).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
b[np.isin(lab, np.where(st[:, 4] < S * S * 3)[0]) & (lab > 0)] = 0
inv = 1 - b; n2, lab2, st2, _ = cv2.connectedComponentsWithStats(inv, 4)
b[np.isin(lab2, np.where(st2[:, 4] < S * S * 2)[0]) & (lab2 > 0)] = 1
cv2.imwrite('/tmp/_bm.pbm', ((1 - b) * 255).astype(np.uint8))
subprocess.run(['potrace', '/tmp/_bm.pbm', '-s', '-o', '/tmp/_tr.svg', '--turdsize', '20', '--alphamax', '1.0', '--opttolerance', '0.2', '--flat'], check=True)
svg = open('/tmp/_tr.svg').read()
N = b.shape[0]
body = svg[svg.index('<g '):svg.rindex('</svg>')]
body = re.sub(r'fill="#000000"', 'fill="currentColor"', body)
open(out, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {N} {N}" width="{N}" height="{N}" color="#000000">\n'
  f'<title>وَلَا تَحْسَبَنَّ الَّذِينَ قُتِلُوا فِي سَبِيلِ اللَّهِ أَمْوَاتًا ۚ بَلْ أَحْيَاءٌ عِندَ رَبِّهِمْ يُرْزَقُونَ — بسم الله الرحمن الرحيم</title>\n{body}</svg>\n')
print('size', N, 'ink', round(b.mean(), 3))
