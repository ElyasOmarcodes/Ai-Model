"""python build.py            the six versions of the wheel in Pashto
python build.py 1 3 fa en   versions 1 and 3 in Persian and English
python build.py sheet       the numbered overview of all six (needs their Pashto pictures)

CARD_SCALE=1 in the environment draws quick 1080 x 1080 previews."""
import importlib
import multiprocessing as mp
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
NAMES = {1: "v1_day", 2: "v2_dial", 3: "v3_orbit", 4: "v4_side", 5: "v5_blue", 6: "v6_white"}
TITLES = {1: "روښانه څرخ", 2: "د ساعت مخ", 3: "شپه او ځمکه", 4: "اړخیز څرخ", 5: "آبي شیشه", 6: "سپین او نارنجي"}


def name(n, lang):
    return NAMES[n][1:].replace("_", "-")+("" if lang == "ps" else f"-{lang}")


def one(job):
    n, lang = job
    m = importlib.import_module(NAMES[n])
    m.save(name(n, lang), m.make(lang))
    return name(n, lang)


def sheet():
    """two columns, large numbers: easy to read on a phone"""
    import os

    from playwright.sync_api import sync_playwright

    from common import kit
    cells = "".join(f'<div class="card"><img src="{(HERE/"output"/(name(n, "ps")+".jpg")).as_uri()}"><div class="t"><b>{kit.digits(n, "ps", "solar")}</b><span>{TITLES[n]}</span></div></div>' for n in NAMES)
    css = '''html,body{height:auto;overflow:visible}body{background:linear-gradient(180deg,#fff,#DFE8FA);padding:36px;color:#021E45}#fg{position:static;overflow:visible;display:grid;grid-template-columns:1fr 1fr;gap:34px 32px}
.card img{width:488px;height:488px;display:block;border-radius:22px;box-shadow:0 10px 26px #14307a33,0 0 0 1px #14307a1c}.t{display:flex;align-items:center;gap:14px;padding:16px 6px 0;font:700 32px/1.2 Modam}
.t b{min-width:58px;height:58px;border-radius:18px;padding:0 10px 5px;display:grid;place-items:center;background:linear-gradient(150deg,#FFB71A,#FF7A00);color:#fff;font:900 36px/1 Modam}'''
    page = HERE/"output/sheet.html"
    page.write_text(kit.html("ps", "", cells, css), encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
        g = b.new_page(viewport={"width": 1080, "height": 800}, device_scale_factor=2)
        g.goto(page.as_uri())
        g.evaluate("document.fonts.ready.then(() => Promise.all([...document.images].map(i => i.decode()))).then(() => 1)")
        g.screenshot(path=str(HERE/"output/0-overview.jpg"), full_page=True, type="jpeg", quality=92)
        b.close()
    page.unlink()
    return "0-overview"


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["sheet"]:
        print(sheet())
        sys.exit()
    langs = [a for a in args if a in ("ps", "fa", "en")] or ["ps"]
    nums = [int(a) for a in args if a.isdigit()] or list(NAMES)
    with ProcessPoolExecutor(min(3, mp.cpu_count()), mp_context=mp.get_context("spawn")) as pool:
        for done in pool.map(one, [(n, k) for n in nums for k in langs]):
            print(done, flush=True)
