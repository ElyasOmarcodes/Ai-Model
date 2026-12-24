"""The photo of a card. Nothing is cut out of it: any photo can be put in as it is. The part that matters (faces, or what stands out most)
is found, so that it is not hidden by the texts; light and shade are worked into the pixels, in floating point and with a trace of grain,
so that no gradient shows steps."""
from base64 import b64encode
from pathlib import Path

import cv2
import numpy as np

FACES = Path(__file__).resolve().parent/"assets"/"faces.onnx"                      # YuNet, MIT licence, 230 KB
LONG = 2800                                                 # the longer side of the working copy of a photo


def bgr(colour):
    return np.float32([int(colour[i:i+2], 16) for i in (5, 3, 1)])/255


def ease(v, a, b):
    """0 up to a, 1 from b on, very smooth in between"""
    t = ((v-a)/(b-a)).clip(0, 1)
    return t*t*t*(t*(6*t-15)+10)


def mix(a, b, t):
    return a*(1-t)+b*t if np.isscalar(t) else a*(1-t[..., None])+b*t[..., None]


def soft(a, s):
    """a blur; wide ones are computed on a smaller copy"""
    if s < 6:
        return cv2.GaussianBlur(a, (0, 0), s)
    k = 4/s
    small = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(small, (0, 0), 4), a.shape[1::-1], interpolation=cv2.INTER_CUBIC)


def uri(a, kind="jpg", quality=96):
    """pixels (0..1, BGR or BGRA) -> a data address for the page"""
    way = [cv2.IMWRITE_JPEG_QUALITY if kind == "jpg" else cv2.IMWRITE_WEBP_QUALITY, quality]
    data = cv2.imencode("."+kind, (a.clip(0, 1)*255).round().astype(np.uint8), way)[1]
    return f"data:image/{'jpeg' if kind == 'jpg' else kind};base64,"+b64encode(data).decode()


def picture(a, extra=""):
    """pixels of the whole card as a layer"""
    noise = np.random.default_rng(7).normal(0, .0042, a.shape[:2]).astype(np.float32)[..., None]
    return f'<img class="a" src="{uri(a+noise)}" style="left:0;top:0;width:1080px;height:1080px;{extra}">'


# ------------------------------------------------------------------------------------------------ what matters in the photo
def faces(image):
    """[(x, y, w, h), ...] of the faces that are large enough to matter"""
    k = 960/max(image.shape[:2])
    small = cv2.resize(image, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
    log = cv2.utils.logging
    level = log.setLogLevel(log.LOG_LEVEL_ERROR)            # OpenCV 5 warns about something that does not matter here
    found = cv2.FaceDetectorYN.create(str(FACES), "", small.shape[1::-1], .8).detect(small)[1]
    log.setLogLevel(level)
    if found is None:
        return []
    big = max(f[3] for f in found)
    return [tuple(f[:4]/k) for f in found if f[3] > max(16, .4*big)]


def stands_out(image):
    """how much every part of a picture differs from what surrounds it, 0..1, on a small copy (spectral residual; the middle counts more)"""
    k = 128/max(image.shape[:2])
    small = cv2.resize(image, None, fx=k, fy=k, interpolation=cv2.INTER_AREA).astype(np.float32)
    out = np.zeros(small.shape[:2], np.float32)
    for c in cv2.split(cv2.cvtColor(small/255, cv2.COLOR_BGR2LAB)):
        f = np.fft.fft2(c)
        size, turn = np.log(np.abs(f)+1e-6), np.angle(f)
        out += cv2.GaussianBlur((np.abs(np.fft.ifft2(np.exp(size-cv2.blur(size, (3, 3))+1j*turn)))**2).astype(np.float32), (0, 0), 3)
    h, w = out.shape
    y, x = np.mgrid[0:h, 0:w]
    out = out/out.max()*np.exp(-((x/w-.5)**2+(y/h-.5)**2)/.18)
    return out/out.sum()


class Photo:
    def __init__(self, file, focus=None):
        """file: its path or its bytes. focus: the point that matters most, as fractions of width and height, if it is not to be found automatically"""
        name = "the bytes given" if isinstance(file, (bytes, bytearray)) else file
        data = np.frombuffer(file, np.uint8) if name != file else np.fromfile(str(file), np.uint8) if Path(file).is_file() else np.empty(0, np.uint8)
        a = cv2.imdecode(data, cv2.IMREAD_COLOR) if data.size else None
        if a is None:
            raise ValueError(f"This photo cannot be read: {name}")
        k = min(1, LONG/max(a.shape[:2]))
        a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else a
        self.h, self.w = a.shape[:2]
        self.scale = 2                                      # pixels of the finished picture per unit of the card
        self.faces = [] if focus else faces(a)
        if focus:
            self.box = [(focus[0]-.12)*self.w, (focus[1]-.12)*self.h, (focus[0]+.12)*self.w, (focus[1]+.12)*self.h]
        elif self.faces:                                    # the heads with some air above, the shoulders below
            x0, y0 = min(f[0]-.4*f[2] for f in self.faces), min(f[1]-.55*f[3] for f in self.faces)
            self.box = [x0, y0, max(f[0]+1.4*f[2] for f in self.faces), max(f[1]+1.9*f[3] for f in self.faces)]
        else:
            m = stands_out(a)
            xs, ys = np.cumsum(m.sum(0)), np.cumsum(m.sum(1))
            at = lambda s, q, n: np.searchsorted(s, q)/len(s)*n
            self.box = [at(xs, .12, self.w), at(ys, .12, self.h), at(xs, .88, self.w), at(ys, .88, self.h)]
        self.a = a.astype(np.float32)/255

    def lay(self, x, y, w, h, mid=(.5, .5)):
        """The photo covers the box x, y, w, h and no more: as much of it as possible is seen, and what matters stands at `mid` of the box.
        Returns all pixels of the card; below its lower edge a blur of the photo goes on"""
        k = max(w/self.w, h/self.h)
        a, b, c, d = self.box
        ox, oy = x+w*mid[0]-k*(a+c)/2, y+h*mid[1]-k*(b+d)/2
        if self.faces and k*(d-b) > h:
            oy = y+.06*h-k*b
        ox, oy = min(x, max(ox, x+w-k*self.w)), min(y, max(oy, y+h-k*self.h))
        self.k, self.ox, self.oy = k, ox, oy
        q, n = k*self.scale, round(1080*self.scale)
        v = cv2.resize(self.a, None, fx=q, fy=q, interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_LANCZOS4)
        if q > 1.15:                                        # a small photo: its edges are made a little crisper
            v = (v+.45*(v-cv2.GaussianBlur(v, (0, 0), 1.1*q))).clip(0, 1)
        v = cv2.warpAffine(v, np.float32([[1, 0, ox*self.scale], [0, 1, oy*self.scale]]), (n, n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        end = oy+k*self.h
        return mix(v, soft(v, 26*self.scale), ease(self.grid()[1], end-30, end+14)) if end < 1080 else v

    def grid(self):
        """where the pixels of the card lie: x as one row, y as one column"""
        v = (np.arange(round(1080*self.scale), dtype=np.float32)+.5)/self.scale
        return v[None, :], v[:, None]
