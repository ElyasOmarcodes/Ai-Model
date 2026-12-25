"""News in, finished pictures out: make_news() for one card, make_many() for all the news of a day."""
import json
import os
import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from queue import Empty, SimpleQueue

from .designs import DESIGNS as FIRST
from .looks import LOOKS
from .draw import FONTS, HERE, NAVY
from .news import LANGS, News
from .photo import Photo

DESIGNS = {**FIRST, **LOOKS}
SIDE = 1080                                                 # all positions in the designs count on this size
LAYOUT = (HERE/"assets"/"layout.js").read_text(encoding="utf-8")


def html(body):
    """a web page with the fonts of the cards"""
    fonts = "".join(f"@font-face{{font-family:Modam;src:url('{(HERE/'fonts'/f).as_uri()}');font-weight:{w}}}" for w, f in FONTS.items())
    return (f'<!doctype html><meta charset="utf-8"><style>{fonts}*{{box-sizing:border-box;margin:0;padding:0}}'
            f'body{{position:relative;width:{SIDE}px;height:{SIDE}px;overflow:hidden;background:{NAVY};text-rendering:geometricPrecision}}.a{{position:absolute}}'
            f'.strong{{color:var(--strong)}}</style>{body}')


@contextmanager
def studio(ext=".jpg", size=2160):
    """A browser that draws card after card: with studio() as draw: picture = draw("plate", News(...))"""
    from playwright.sync_api import sync_playwright
    if ext not in (".png", ".jpg", ".jpeg"):
        raise ValueError("The picture must be .jpg or .png")
    if missing := [f for f in FONTS.values() if not (HERE/"fonts"/f).exists()]:
        raise FileNotFoundError(f"Put the Modam fonts in {HERE/'fonts'}: {', '.join(missing)}")
    kind = {} if ext == ".png" else {"type": "jpeg", "quality": 95}
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
        tab = browser.new_page(viewport={"width": SIDE, "height": SIDE}, device_scale_factor=size/SIDE)
        file = Path(folder).resolve()/"card.html"

        def lay(design, news, scale):
            news.pic.scale = scale
            file.write_text(html(DESIGNS[design](news)), encoding="utf-8")
            tab.goto(file.as_uri())
            tab.evaluate("Promise.all([...document.fonts].map(f => f.load())).then(() => 1)")
            tab.evaluate(LAYOUT)
            return tab.evaluate("JSON.parse(document.querySelector('[data-set]').dataset.set)")

        def draw(design, news):
            for _ in range(4):                              # every design is built on the height of its texts; it is found with a tiny copy of the photo
                found = lay(design, news, .2)
                if abs(found["tall"]-news.tall)+abs(found["low"]-news.low) < .5:
                    break
                news.tall, news.low = found["tall"], found["low"]
            if found["small"]:
                raise ValueError(f"This headline is too long for the design {design!r}: {news.headline}")
            lay(design, news, size/SIDE)
            return tab.screenshot(**kind)
        try:
            yield draw
        finally:
            browser.close()


def _known(design):
    if design not in DESIGNS:
        raise ValueError(f"Unknown design {design!r}. Use: {', '.join(DESIGNS)}")
    return design


def make_news(photo, headline, source, lang="ps", region="afghanistan", place=None, design="plate", out="news.jpg", size=2160, focus=None):
    """
    One card.
    photo     a file (jpg, png, webp) or its bytes; nothing has to be cut out of it
    headline  the text; *...* marks the key phrase, a line break in the text is kept
    source    who says it, "سانا"
    lang      "ps", "fa" or "en"
    region    the map: "afghanistan", "middle_east", "asia", "europe", "africa", "america" or "world"
    place     where it happened: a province, a country or a place in places.json in any of the three languages, "SYR", (lon, lat),
              (name, lon, lat), or None
    design    "plate" (royal blue), "card" (white), or one of the looks: "horizon", "spot", "desk", "sheet", ... (README.md shows all of them)
    out       .jpg / .png path (the path is returned), or None to get the JPG as bytes
    size      width and height in pixels
    focus     the point of the photo that matters most, (.5, .3) = in the middle, in the upper third; None = it is found
    """
    _known(design)

    def work():                                             # its own thread: Playwright's sync API refuses to run inside an asyncio loop (FastAPI, bots, ...)
        news = News(photo, headline, source, lang, region, place, focus)
        with studio(".jpg" if out is None else Path(out).suffix.lower(), size) as draw:
            return draw(design, news)
    with ThreadPoolExecutor(1) as pool:
        data = pool.submit(work).result()
    if out is None:
        return data
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(data)
    return str(out)


def make_many(news="news.json", folder="output", design=None, langs=None, ext="jpg", size=2160, browsers=None):
    """
    All the news of a day, each in all its languages.
    news      a JSON file, or a list like it: {"photo", "region", "place", "ps": {"headline", "source"}, "fa": {...}, "en": {...}} and, if
              needed, "design", "focus", "name" (of the files; without it their number)
    design    one design for all; without it that of each piece of news, or else "plate"
    langs     only these languages
    browsers  how many draw side by side; without it half as many as the computer has cores, at most 4 (each needs about 1 GB)
    Returns ([{"ps": path, "fa": path, "en": path}, ...], [what went wrong, ...]). One bad piece of news does not stop the others.
    """
    home = Path()
    if isinstance(news, (str, Path)):
        home, news = Path(news).resolve().parent, json.loads(Path(news).read_text(encoding="utf-8"))
    if design:
        _known(design)
    folder, ext = Path(folder), "."+ext.lower().lstrip(".")
    folder.mkdir(parents=True, exist_ok=True)
    done, wrong, wait = [{} for _ in news], [], SimpleQueue()
    for i in range(len(news)):
        wait.put(i)

    def work():
        with studio(ext, size) as draw:
            while True:
                try:
                    i = wait.get_nowait()
                except Empty:
                    return
                n, name, pic = news[i], str(news[i].get("name") or f"{i+1:02}"), None
                for lang in (k for k in LANGS if k in n and k in (langs or LANGS)):
                    try:
                        pic = pic or Photo(home/n["photo"], n.get("focus"))
                        card = News(pic, n[lang].get("headline"), n[lang].get("source"), lang, n.get("region", "afghanistan"), n.get("place"))
                        data = draw(_known(design or n.get("design", "plate")), card)
                        (folder/f"{name}-{lang}{ext}").write_bytes(data)
                        done[i][lang] = str(folder/f"{name}-{lang}{ext}")
                    except (ValueError, KeyError, OSError) as e:
                        wrong.append(f"{name}-{lang}: {'missing: ' if isinstance(e, KeyError) else ''}{e}")
    browsers = min(browsers or min(4, max(1, (os.cpu_count() or 2)//2)), max(1, len(news)))
    with ThreadPoolExecutor(browsers) as pool:
        for job in [pool.submit(work) for _ in range(browsers)]:
            job.result()
    return done, sorted(wrong)
