"""make_card(): prices + day in, finished PNG/JPG (2160x2700) out."""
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
WEEK = ["شنبه", "یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه"]          # Saturday first
ALIASES = [("saturday",), ("یوشنبه", "sunday"), ("دوه‌شنبه", "monday"), ("درېشنبه", "tuesday"),
           ("څلورشنبه", "wednesday"), ("پنځشنبه", "پنځه‌شنبه", "thursday"), ("friday",)]
DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫", "01234567890123456789.", "٬,")


def _plain(text):
    return "".join(c for c in str(text).lower() if c.isalpha()).replace("ي", "ی").replace("ك", "ک")


DAY_INDEX = {_plain(name): i for i, d in enumerate(WEEK) for name in (d, *ALIASES[i])}


def _day(day):
    """None -> today in Kabul; also accepts a date or a weekday name. Returns 0 (Saturday) .. 6 (Friday)."""
    if day is None or day == "":
        day = dt.datetime.now(KABUL)
    if isinstance(day, dt.date):
        return (day.weekday() + 2) % 7
    if _plain(day) not in DAY_INDEX:
        raise ValueError(f"Unknown weekday {day!r}. Use one of: " + "، ".join(WEEK))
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


def _rows(prices, currencies):
    known, given = [c["code"] for c in currencies], {str(k).upper(): v for k, v in prices.items()}
    if unknown := set(given) - set(known):
        raise ValueError(f"Not in currencies.json: {', '.join(sorted(unknown))}")
    if missing := [k for k in known if k not in given]:
        raise ValueError(f"No price given for: {', '.join(missing)}")
    rows = []
    for c in currencies:
        v = given[c["code"]]
        buy, sell = (v["buy"], v["sell"]) if isinstance(v, dict) else v
        rows.append({**c, "buy": _price(buy, c["code"] + " buy"), "sell": _price(sell, c["code"] + " sell")})
    return rows


SHAPES = """() => [...document.querySelectorAll('[data-glass]')].map(e => {
  const r = e.getBoundingClientRect(), c = parseFloat(getComputedStyle(e).borderTopLeftRadius) || 0;
  return {x: r.x, y: r.y, w: r.width, h: r.height, r: Math.min(c, r.height / 2, r.width / 2), style: e.dataset.glass}; })"""


def _shoot(html):
    """Chromium lays the page out: backdrop picture, transparent text picture, and the outlines of the glass panes."""
    from playwright.sync_api import sync_playwright
    fd, name = tempfile.mkstemp(suffix=".html")
    page_file = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(html)
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
            try:
                page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
                page.goto(page_file.as_uri())
                page.evaluate("document.fonts.ready.then(() => 1)")
                shapes = page.evaluate(SHAPES)
                page.evaluate("document.getElementById('fg').style.display = 'none'")
                back = page.screenshot()
                page.evaluate("""() => { document.getElementById('fg').style.display = '';
                    document.getElementById('bg').style.display = 'none';
                    document.documentElement.style.background = document.body.style.background = 'transparent'; }""")
                front = page.screenshot(omit_background=True)
            finally:
                browser.close()
    finally:
        page_file.unlink(missing_ok=True)
    return back, front, shapes


def _decode(png):
    return cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED)


def make_card(prices, day=None, date="", out="rates.png"):
    """
    prices  {"USD": ("67.30", "67.35"), ...}  or  {"USD": {"buy": 67.30, "sell": 67.35}, ...}
    day     "جمعه", a datetime.date, or None for today in Kabul
    date    optional text under the weekday
    out     .png / .jpg path (the path is returned), or None to get the PNG as bytes
    """
    if missing := [f for f in layout.FONT_FILES.values() if not (HERE / "fonts" / f).exists()]:
        raise FileNotFoundError(f"Put the Modam fonts in {HERE / 'fonts'}: {', '.join(missing)}")
    currencies = json.loads((HERE / "currencies.json").read_text(encoding="utf-8"))
    html = layout.page(_rows(prices, currencies), WEEK, _day(day), date)
    # its own thread: Playwright's sync API refuses to run inside an asyncio loop (FastAPI, Telegram bots, ...)
    with ThreadPoolExecutor(1) as pool:
        back, front, shapes = pool.submit(_shoot, html).result()
    img = glass.compose(_decode(back), _decode(front), shapes, layout.STYLES, layout.CALM)
    ext = ".png" if out is None else Path(out).suffix.lower()
    if ext not in (".png", ".jpg", ".jpeg"):
        raise ValueError("out must end in .png or .jpg")
    ok, data = cv2.imencode(ext, img, [] if ext == ".png" else [cv2.IMWRITE_JPEG_QUALITY, 95])
    if not ok:
        raise RuntimeError("Could not encode the image")
    if out is None:
        return data.tobytes()
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data.tobytes())
    return str(out)
