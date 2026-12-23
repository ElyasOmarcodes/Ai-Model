"""Prices + day in, finished PNG/JPG cards (2160x2700) out: make_card() for one language, make_all() for all."""
import datetime as dt
import json
import os
import tempfile
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, InvalidOperation
from pathlib import Path

import cv2
import numpy as np

from . import glass, layout

HERE = Path(__file__).resolve().parent
KABUL = dt.timezone(dt.timedelta(hours=4, minutes=30))
# extra spellings that are understood, Saturday first; the names shown on the card are in languages.json
ALIASES = [(), ("یوشنبه",), ("دوه‌شنبه",), ("درېشنبه",), ("څلورشنبه",), ("پنځشنبه", "پنځه‌شنبه"), ()]
DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫", "01234567890123456789.", "٬,")


def _plain(text):
    return "".join(c for c in str(text).lower() if c.isalpha()).replace("ي", "ی").replace("ك", "ک")


DAY_INDEX = {_plain(name): i for i in range(7) for name in (*(L["week"][i] for L in layout.LANGS.values()), *ALIASES[i])}


def _day(day):
    """None -> today in Kabul; also accepts a date or a weekday name. Returns 0 (Saturday) .. 6 (Friday)."""
    if day is None or day == "":
        day = dt.datetime.now(KABUL)
    if isinstance(day, dt.date):
        return (day.weekday() + 2) % 7
    if _plain(day) not in DAY_INDEX:
        raise ValueError(f"Unknown weekday {day!r}. Use one of: " + "، ".join(layout.LANGS["ps"]["week"]) + " / Saturday .. Friday")
    return DAY_INDEX[_plain(day)]


def _price(value, where):
    """At least two decimals; extra decimals are kept, never silently rounded away."""
    try:
        d = Decimal(str(value).strip().translate(DIGITS))
    except InvalidOperation:
        raise ValueError(f"{where}: {value!r} is not a number") from None
    if not d.is_finite() or d <= 0:
        raise ValueError(f"{where}: the price must be greater than zero, got {value!r}")
    d = d.quantize(Decimal(1).scaleb(-4)) if d.as_tuple().exponent < -4 else d     # float noise only
    whole, _, frac = format(d, "f").partition(".")
    return f"{whole}.{frac.rstrip('0').ljust(2, '0')}"


def _rows(prices, currencies, lang):
    known, given = [c["code"] for c in currencies], {str(k).upper(): v for k, v in prices.items()}
    if unknown := set(given) - set(known):
        raise ValueError(f"Not in currencies.json: {', '.join(sorted(unknown))}")
    if missing := [k for k in known if k not in given]:
        raise ValueError(f"No price given for: {', '.join(missing)}")
    rows = []
    for c in currencies:
        v = given[c["code"]]
        buy, sell = (v["buy"], v["sell"]) if isinstance(v, dict) else v
        rows.append({**c, "name": c["name"][lang], "buy": _price(buy, c["code"] + " buy"), "sell": _price(sell, c["code"] + " sell")})
    return rows


SHAPES = """() => [...document.querySelectorAll('[data-glass]')].map(e => {
  const r = e.getBoundingClientRect(), c = parseFloat(getComputedStyle(e).borderTopLeftRadius) || 0;
  return {x: r.x, y: r.y, w: r.width, h: r.height, r: Math.min(c, r.height / 2, r.width / 2), style: e.dataset.glass}; })"""


def _shoot(pages):
    """Chromium lays the pages out; for each one: backdrop picture, transparent text picture, and the outlines of the glass panes."""
    from playwright.sync_api import sync_playwright
    shots = []
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
        try:
            page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
            for i, html in enumerate(pages):
                file = Path(folder) / f"{i}.html"
                file.write_text(html, encoding="utf-8")
                page.goto(file.resolve().as_uri())
                page.evaluate("document.fonts.ready.then(() => 1)")
                shapes = page.evaluate(SHAPES)
                page.evaluate("document.getElementById('fg').style.display = 'none'")
                back = page.screenshot()
                page.evaluate("""() => { document.getElementById('fg').style.display = '';
                    document.getElementById('bg').style.display = 'none';
                    document.documentElement.style.background = document.body.style.background = 'transparent'; }""")
                shots.append((back, page.screenshot(omit_background=True), shapes))
        finally:
            browser.close()
    return shots


def _decode(png):
    return cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED)


def _draw(prices, day, date, langs, ext):
    """{lang: encoded picture}"""
    if missing := [f for f in layout.FONT_FILES.values() if not (HERE / "fonts" / f).exists()]:
        raise FileNotFoundError(f"Put the Modam fonts in {HERE / 'fonts'}: {', '.join(missing)}")
    if unknown := [k for k in langs if k not in layout.LANGS]:
        raise ValueError(f"Unknown language {unknown}. Use: {', '.join(layout.LANGS)}")
    if ext not in (".png", ".jpg", ".jpeg"):
        raise ValueError("The picture must be .png or .jpg")
    currencies, now = json.loads((HERE / "currencies.json").read_text(encoding="utf-8")), _day(day)
    pages = [layout.page(_rows(prices, currencies, k), k, now, date.get(k, "") if isinstance(date, dict) else date) for k in langs]
    # its own thread: Playwright's sync API refuses to run inside an asyncio loop (FastAPI, Telegram bots, ...)
    with ThreadPoolExecutor(1) as pool:
        shots = pool.submit(_shoot, pages).result()

    def finish(shot):
        back, front, shapes = shot
        img = glass.compose(_decode(back), _decode(front), shapes, layout.STYLES, layout.CALM)
        ok, data = cv2.imencode(ext, img, [] if ext == ".png" else [cv2.IMWRITE_JPEG_QUALITY, 95])
        if not ok:
            raise RuntimeError("Could not encode the image")
        return data.tobytes()

    with ThreadPoolExecutor(3) as pool:
        return dict(zip(langs, pool.map(finish, shots)))


def make_card(prices, day=None, date="", out="rates.png", lang="ps"):
    """
    One card.
    prices  {"USD": ("67.45", "67.50"), ...}  or  {"USD": {"buy": 67.45, "sell": 67.50}, ...}
    day     "جمعه", "Friday", a datetime.date, or None for today in Kabul
    date    optional text under the weekday
    out     .png / .jpg path (the path is returned), or None to get the PNG as bytes
    lang    "ps", "fa" or "en"
    """
    data = _draw(prices, day, date, [lang], ".png" if out is None else Path(out).suffix.lower())[lang]
    if out is None:
        return data
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    return str(out)


def make_all(prices, day=None, date="", folder="output", ext="png", langs=("ps", "fa", "en")):
    """The same rates in several languages: folder/rates-ps.png, rates-fa.png, rates-en.png. Returns {lang: path}.
    folder=None returns {lang: bytes}. date is a text, or {lang: text} for a different one per language."""
    ext, folder = "." + ext.lower().lstrip("."), folder and Path(folder)
    done = _draw(prices, day, date, list(langs), ext)
    if folder is None:
        return done
    folder.mkdir(parents=True, exist_ok=True)
    paths = {}
    for k, data in done.items():
        (folder / f"rates-{k}{ext}").write_bytes(data)
        paths[k] = str(folder / f"rates-{k}{ext}")
    return paths
