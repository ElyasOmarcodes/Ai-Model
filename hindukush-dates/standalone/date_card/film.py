"""The stroke card as a film: the first light on the Hindu Kush runs down to one contour line, the line is pulled tight and becomes the
stroke of the weekday, the cloth falls from it, and the days of the month are counted thread by thread.

make_video()    the finished MP4, drawn picture by picture in Chromium and encoded with ffmpeg
make_project()  the same film as a folder with a web page, for HyperFrames: the pieces of the card, the mountains, and film.js,
                which draws any moment of the film"""
import base64
import json
import os
import queue
import shutil
import subprocess
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from math import ceil, floor
from pathlib import Path

from .card import PLACE, SIDE, check, html
from .day import Day
from .designs import KINDS, STROKE_SIZE, stroke_group, stroke_parts
from .draw import AMBER, DARK, HERE, LIT, NAVY, WHITE, contour, dot, foot, halves_line, logo, moon_face, ribbon_edge, svg, threads, week_edge

SECONDS = 12                                                # length of the film ...
REST = 11.5                                                 # ... which stands still from here on: the finished card
SHEET = 2164                                                # width of the sheet with all pieces, in pixels of the card

# where the parts of a piece stand on the card: [x, y, width, height]
MEASURE = """() => { const out = {};
  document.querySelectorAll('.cell').forEach(cell => {
    const o = cell.getBoundingClientRect(), [x, y] = cell.dataset.at.split(',').map(Number), put = (n, r) => (out[n] ||= []).push([r.left-o.left+x, r.top-o.top+y, r.width, r.height]);
    cell.querySelectorAll('[data-part]').forEach(e => put(e.dataset.part, e.getBoundingClientRect()));
    cell.querySelectorAll('[data-word] span').forEach(e => { const s = e.textContent.replace(/\\u200d/g, '');
      if (!/^[A-Z]+$/.test(s)) return put('half', e.getBoundingClientRect());
      for (let i = 0; i < s.length; i++) { const r = document.createRange(); r.setStart(e.firstChild, i); r.setEnd(e.firstChild, i+1); put('letter', r.getBoundingClientRect()); } }); });
  return out; }"""


def _place(v, middle):
    return middle+(v-middle)*STROKE_SIZE


def _box(x, y, w, h, m=3):
    """a part of the weekday group -> whole pixels of the card around it, with a margin"""
    x0, y0 = floor(_place(x, 540))-m, floor(_place(y, 341))-m
    return x0, y0, ceil(_place(x+w, 540))+m-x0, ceil(_place(y+h, 341))+m-y0


def _pieces(day, p):
    """{name: (html, (x, y, width, height))}: every piece alone, and the part of the card it needs"""
    m = p["measures"]
    group = lambda inner: stroke_group(svg(p["defs"]+inner))
    out = {
        "over": (svg(p["ground"](False)), (0, 0, SIDE, SIDE)),
        "map": (svg(contour(WHITE, WHITE, 1)), (0, 0, SIDE, SIDE)),
        "flap": (svg(logo(42, 226, ("flap",))), (408, -24, 160, 166)),
        "letters": (svg(logo(42, 226, ("letters",))), (428, 30, 196, 94)),
        "he": (svg(logo(42, 226, ("he",))), (612, 64, 62, 60)),
        "foot": (foot(day, 1022, .86), (240, 996, 600, 52)),
        "strip": (svg(week_edge(day, 7, today="#1B4192")), (0, 1070, SIDE, 10)),
        "strip_on": (svg(week_edge(day, 7, rest=AMBER)), (0, 1070, SIDE, 10)),
        "cloth": (group(p["cloth"](False)), _box(m["a"], m["top"]-4, m["b"]-m["a"], m["end"]+17-m["top"], 12)),
        "shades": (group(p["shades"]), _box(m["a"]-10, m["top"], m["b"]-m["a"]+20, m["thick"], 1)),
        "line": (stroke_group(halves_line(m["x0"], m["x1"], m["y"], 133)) if day.rtl else group(p["line"]), _box(m["x0"], m["top"], m["x1"]-m["x0"], m["thick"])),
        "name": (stroke_group(p["name"]), _box(m["x0"], m["y"]-(150 if day.rtl else 190), m["x1"]-m["x0"], 215 if day.rtl else 200)),
    }
    for kind, shape in p["sides"].items():
        out[f"side:{kind}"] = group(shape), _box(*p["ribbons"][kind][0])
    for kind in KINDS:
        t, y = p["texts"][kind], m["y"]
        x = t["x"]
        flat = (lambda s: stroke_group(s)) if kind != "lunar" else group
        out[f"label:{kind}"] = flat(t["label"]), _box(x-140, y+50, 280, 64)
        out[f"month:{kind}"] = group(t["month"]), _box(x-140, y+318, 280, 80)
        out[f"year:{kind}"] = group(t["year"]), _box(x-80, y+394, 160, 60)
        for n in range(1, day.dates[kind][0]+1):
            out[f"{kind}:{n}"] = group(t["day"](day.digits(kind, n))), _box(x-138, y+94, 276, 222)
    x, y, r = p["moon"]
    disc = lambda inner: group(f'<g transform="translate({x} {y}) scale({r/100})" fill-rule="evenodd">{inner}</g>')
    out["moon"] = disc(dot(0, 0, 100, NAVY)), _box(x-r, y-r, 2*r, 2*r, 2)
    for name, tone in ("moon_dark", DARK), ("moon_lit", LIT):
        out[name] = disc(f'<g transform="scale(.76)">{moon_face(tone, 101)}</g>'), _box(x-.77*r, y-.77*r, 1.54*r, 1.54*r, 2)
    return out


def _shelves(boxes, gap=2):
    """places for boxes {name: (width, height)} on a sheet: {name: (x, y)} and its height"""
    x = y = row = 0
    places = {}
    for name, (w, h) in sorted(boxes.items(), key=lambda i: -i[1][1]):
        if x+w > SHEET:
            x, y, row = 0, y+row+gap, 0
        places[name] = x, y
        x, row = x+w+gap, max(row, h)
    return places, y+row


def _sheet(day, p):
    """web page with all pieces side by side, places on that page, places on the card"""
    pieces = _pieces(day, p)
    at, high = _shelves({k: box[2:] for k, (_, box) in pieces.items()})
    cells = "".join(f'<div class="cell" data-at="{x},{y}" style="left:{at[k][0]}px;top:{at[k][1]}px;width:{w}px;height:{h}px">'
                    f'<div style="left:{-x}px;top:{-y}px">{inner}</div></div>' for k, (inner, (x, y, w, h)) in pieces.items())
    more = (f"body{{width:{SHEET}px;height:{high}px;background:none}}svg{{overflow:visible}}.cell{{position:absolute;overflow:hidden}}"
            f".cell>div{{position:absolute;width:{SIDE}px;height:{SIDE}px}}")
    return html(cells, more), high, {k: [*box, *at[k]] for k, (_, box) in pieces.items()}


def _data(day, p, high, places, parts):
    """everything film.js has to know about this day"""
    ribbons = {}
    for kind, (box, tones) in p["ribbons"].items():
        x, y, w, h = box
        edge = ribbon_edge(*box)
        ribbons[kind] = {"box": box, "edge": [round(edge(x+w*i/80), 2) for i in range(81)], "tones": tones, "today": day.dates[kind][0],
                         "threads": [[round(v, 2) for v in q] for q in threads(day, kind, *box)]}
    return {"seconds": SECONDS, "rest": REST, "rtl": day.rtl, "scale": STROKE_SIZE, "measures": p["measures"], "ribbons": ribbons, "sheet": [SHEET, high],
            "pieces": places, "parts": parts, "week": day.week, "moon": [*p["moon"], day.phase],
            "terrain": json.loads((HERE/"assets/terrain.json").read_text(encoding="utf-8"))}


def _browser(p):
    return p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None, args=["--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])


def _draw_sheet(day):
    from playwright.sync_api import sync_playwright
    p = stroke_parts(day)
    page, high, places = _sheet(day, p)
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as play:
        browser = _browser(play)
        try:
            tab = browser.new_page(viewport={"width": SHEET, "height": high}, device_scale_factor=2)
            file = Path(folder).resolve()/"sheet.html"
            file.write_text(page, encoding="utf-8")
            tab.goto(file.as_uri())
            tab.evaluate("document.fonts.ready.then(() => 1)")
            tab.evaluate(PLACE)
            parts = tab.evaluate(MEASURE)
            picture = tab.screenshot(omit_background=True)
        finally:
            browser.close()
    return picture, _data(day, p, high, places, parts)


PAGE = """<!doctype html>
<html lang="{lang}" data-composition-duration="{seconds}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>html,body{{margin:0;background:#021E45}}#root{{position:relative;width:1080px;height:1080px;overflow:hidden}}#film{{position:absolute;left:0;top:0;width:1080px;height:1080px;display:block}}</style>
</head>
<body>
<div id="root" data-composition-id="root" data-no-timeline data-start="0" data-duration="{seconds}" data-width="1080" data-height="1080" data-fps="{fps}">
<canvas id="film" class="clip" data-start="0" data-duration="{seconds}" data-track-index="0"></canvas>
</div>
<script src="data.js"></script>
<script src="film.js"></script>
<script src="play.js"></script>
</body>
</html>
"""


def make_project(date=None, lang="ps", lunar=None, folder="film", fps=60):
    """
    The film as a folder for HyperFrames: npx hyperframes render film -o date.mp4
    date, lang, lunar   as in make_card
    folder              where it is written; the path is returned
    """
    check([lang])
    day = Day.of(lang, date, lunar)
    with ThreadPoolExecutor(1) as pool:                     # its own thread, as in card.py
        picture, data = pool.submit(_draw_sheet, day).result()
    inline = lambda b: "data:image/png;base64,"+base64.b64encode(b).decode()
    data |= {"fps": fps, "images": {"sheet": inline(picture), "terrain": inline((HERE/"assets/terrain.png").read_bytes())}}
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    (folder/"data.js").write_text(f"window.FILM = {json.dumps(data, ensure_ascii=False, separators=(',', ':'))};\n", encoding="utf-8")
    for name in "film.js", "play.js":
        shutil.copyfile(HERE/"assets"/name, folder/name)
    title = " ".join([day.name, *(day["greg"][k] for k in ("day", "month", "year"))])
    (folder/"index.html").write_text(PAGE.format(lang=lang, seconds=SECONDS, fps=fps, title=title), encoding="utf-8")
    return str(folder)


def _frames(page, size, times, browsers):
    """the pictures of the film at these times, in this order, each as planes of brightness and colour (yuv420p, BT.709).
    Several browsers draw at the same time, every one of them each n-th picture"""
    lanes, stop = [queue.Queue(2) for _ in range(browsers)], threading.Event()

    def put(n, item):
        while not stop.is_set():
            try:
                return lanes[n].put(item, timeout=.5)
            except queue.Full:
                pass

    def draw(n):
        from playwright.sync_api import sync_playwright
        try:
            with sync_playwright() as play:
                browser = _browser(play)
                try:
                    tab = browser.new_page(viewport={"width": SIDE, "height": SIDE})
                    tab.goto(f"{page}?size={size}", timeout=120000)
                    tab.evaluate("filmReady")
                    for t in times[n::browsers]:
                        if stop.is_set():
                            break
                        put(n, base64.b64decode(tab.evaluate("t => film.frame(t)", t)))
                finally:
                    browser.close()
        except BaseException as e:                          # the thread that waits for the pictures has to know
            put(n, e)

    with ThreadPoolExecutor(browsers) as pool:
        for n in range(browsers):
            pool.submit(draw, n)
        try:
            for i in range(len(times)):
                item = lanes[i % browsers].get()
                if isinstance(item, BaseException):
                    raise item
                yield item
        finally:
            stop.set()


def make_video(date=None, lang="ps", lunar=None, out="date.mp4", size=1080, fps=60, browsers=None):
    """
    The stroke card of one day as a film of 12 seconds, without sound. Returns the path.
    date, lang, lunar   as in make_card
    out       .mp4 path (H.264, plays everywhere)
    size      width and height in pixels: 1080, or 2160 for the large screen
    fps       pictures per second: 60, or 30 for a smaller file
    browsers  how many draw at the same time; None = as many as this computer has cores, at most 4
    """
    if not shutil.which("ffmpeg"):
        raise FileNotFoundError("ffmpeg is missing: install it (Linux: apt install ffmpeg)")
    if size % 8:
        raise ValueError("size must be a multiple of 8, like 1080 or 2160")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    times = [i/fps for i in range(SECONDS*fps)]
    moving = [t for t in times if t < REST]+[REST]
    color = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
    with tempfile.TemporaryDirectory() as folder:
        page, ready = Path(make_project(date, lang, lunar, folder, fps)).resolve()/"index.html", Path(folder)/"ready.mp4"
        coder = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{size}x{size}", "-r", str(fps), *color, "-i", "-",
                                  "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-g", str(len(times)), "-x264-params", "aq-mode=3", *color, "-movflags", "+faststart", str(ready)], stdin=subprocess.PIPE)
        try:
            for picture in _frames(page.as_uri(), size, moving, browsers or min(4, os.cpu_count() or 1)):
                coder.stdin.write(picture)
            for _ in range(len(times)-len(moving)):
                coder.stdin.write(picture)
            coder.stdin.close()
        except BrokenPipeError:                             # ffmpeg has stopped; what it said is on the screen
            pass
        except BaseException:
            coder.kill()
            raise
        finally:
            failed = coder.wait()
        if failed:
            raise RuntimeError("ffmpeg could not write the film")
        shutil.move(ready, out)                             # only a whole film gets its name
    return str(out)
