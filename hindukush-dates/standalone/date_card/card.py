"""A day in, finished pictures out: make_card() for one card, make_all() for all languages."""
import os
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .day import LANGS, Day
from .designs import DESIGNS
from .draw import FONTS, HERE, NAVY

SIDE = 1080                                                 # all positions in the designs count on this size

# Everything is placed by what is really drawn, not by the box around the type: each text is drawn once on a canvas and measured.
PLACE = """() => {
  const canvas = document.createElement('canvas'), g = canvas.getContext('2d', {willReadFrequently: true}), K = 2, P = 60;
  const bearings = e => {                                    // empty space left and right of the drawn shape
    const s = getComputedStyle(e), size = parseFloat(s.fontSize)*K, font = `${s.fontWeight} ${size}px Modam`;
    const set = () => { g.font = font; g.direction = s.direction; g.textAlign = 'left'; };
    set(); const wide = g.measureText(e.textContent).width;
    canvas.width = Math.ceil(wide)+2*P; canvas.height = Math.ceil(size*1.7);
    set(); g.fillText(e.textContent, P, size*1.15);
    const d = g.getImageData(0, 0, canvas.width, canvas.height).data, n = canvas.width; let a = n, b = 0;
    for (let i = 3, x = 0; i < d.length; i += 4, x = x+1 == n ? 0 : x+1) if (d[i] > 127) { if (x < a) a = x; if (x >= b) b = x+1; }
    return [(a-P)/K, (wide-(b-P))/K]; };
  document.querySelectorAll('[data-fit]').forEach(e => {     // long names are set smaller instead of spilling over
    let size = parseFloat(getComputedStyle(e).fontSize);
    while (e.getComputedTextLength() > +e.dataset.fit && size > 12) e.style.fontSize = (size -= .5)+'px'; });
  document.querySelectorAll('[data-ink]').forEach(e => {     // the middle of the shape, not of its box
    const [l, r] = bearings(e); e.style.transform = `translateX(${(r-l)/2}px)`; });
  document.querySelectorAll('[data-word]').forEach(e => {    // a weekday fills its measure exactly from edge to edge
    const p = e.querySelectorAll('span'), l = e.dataset.word.includes('l') ? bearings(p[p.length-1])[0] : 0, r = e.dataset.word.includes('r') ? bearings(p[0])[1] : 0;
    e.style.left = parseFloat(e.style.left)-l+'px'; e.style.width = parseFloat(e.style.width)+l+r+'px'; }); }"""


def html(body, more=""):
    """a web page with the fonts of the cards; more = further styles"""
    fonts = "".join(f"@font-face{{font-family:Modam;src:url('{(HERE/'fonts'/f).as_uri()}');font-weight:{w}}}" for w, f in FONTS.items())
    return (f'<!doctype html><meta charset="utf-8"><style>{fonts}*{{box-sizing:border-box;margin:0;padding:0}}'
            f'body{{position:relative;width:{SIDE}px;height:{SIDE}px;overflow:hidden;background:{NAVY}}}.a{{position:absolute}}{more}</style>{body}')


def page(design, day):
    """the card as a web page"""
    return html(DESIGNS[design](day))


def shoot(pages, ext=".png", size=2160):
    """web pages -> pictures as bytes, size x size"""
    from playwright.sync_api import sync_playwright
    kind = {} if ext == ".png" else {"type": "jpeg", "quality": 95}
    pictures = []
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
        try:
            tab = browser.new_page(viewport={"width": SIDE, "height": SIDE}, device_scale_factor=size/SIDE)
            for i, html in enumerate(pages):
                file = Path(folder).resolve()/f"{i}.html"
                file.write_text(html, encoding="utf-8")
                tab.goto(file.as_uri())
                tab.evaluate("document.fonts.ready.then(() => 1)")
                tab.evaluate(PLACE)
                pictures.append(tab.screenshot(**kind))
        finally:
            browser.close()
    return pictures


def check(langs):
    """the fonts are there and the languages are known"""
    if missing := [f for f in FONTS.values() if not (HERE/"fonts"/f).exists()]:
        raise FileNotFoundError(f"Put the Modam fonts in {HERE/'fonts'}: {', '.join(missing)}")
    if unknown := [k for k in langs if k not in LANGS]:
        raise ValueError(f"Unknown language {unknown}. Use: {', '.join(LANGS)}")


def _draw(date, design, lunar, langs, ext, size):
    """{lang: picture as bytes}"""
    check(langs)
    if design not in DESIGNS:
        raise ValueError(f"Unknown design {design!r}. Use: {', '.join(DESIGNS)}")
    if ext not in (".png", ".jpg", ".jpeg"):
        raise ValueError("The picture must be .png or .jpg")
    pages = [page(design, Day.of(k, date, lunar)) for k in langs]
    # its own thread: Playwright's sync API refuses to run inside an asyncio loop (FastAPI, Telegram bots, ...)
    with ThreadPoolExecutor(1) as pool:
        return dict(zip(langs, pool.submit(shoot, pages, ext, size).result()))


def make_card(date=None, lang="ps", design="stroke", lunar=None, out="date.png", size=2160):
    """
    One card.
    date    a datetime.date, "2026-12-23", or None for today in Kabul
    lang    "ps", "fa" or "en"
    design  "stroke", "tail" (stroke with the drawn English weekday), "level" (stroke with level banners), "plate" or "peaks"
    lunar   the announced lunar day (13) or whole date (13, 7, 1448); None = by reckoning, which may be a day off
    out     .png / .jpg path (the path is returned), or None to get the PNG as bytes
    size    width and height in pixels
    """
    data = _draw(date, design, lunar, [lang], ".png" if out is None else Path(out).suffix.lower(), size)[lang]
    if out is None:
        return data
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    return str(out)


def make_all(date=None, design="stroke", lunar=None, folder="output", ext="png", langs=("ps", "fa", "en"), size=2160):
    """The same day in several languages: folder/date-ps.png, date-fa.png, date-en.png. Returns {lang: path};
    folder=None returns {lang: bytes}. The other options are those of make_card."""
    ext = "."+ext.lower().lstrip(".")
    done = _draw(date, design, lunar, list(langs), ext, size)
    if folder is None:
        return done
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    paths = {}
    for k, data in done.items():
        (folder/f"date-{k}{ext}").write_bytes(data)
        paths[k] = str(folder/f"date-{k}{ext}")
    return paths
