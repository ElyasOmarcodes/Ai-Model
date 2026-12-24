"""python build.py            the six flat designs in Pashto, and the numbered overview
python build.py 2 4 fa en   designs 2 and 4 in Persian and English
python build.py compare PICTURE   the six beside the present card, at the size of a phone screen"""
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cv2  # noqa: E402
from common import html, kit  # noqa: E402
from designs import DESIGNS  # noqa: E402

NAMES = {1: "1-card", 2: "2-stroke", 3: "3-peaks", 4: "4-board", 5: "5-poster", 6: "6-dots"}
TITLES = {1: "خپل کارت، منظم", 2: "کشیده", 3: "څوکې", 4: "تخته", 5: "پوستر", 6: "درې ټکي"}
OUT = HERE/"designs"


def name(n, lang="ps"):
    return NAMES[n]+("" if lang == "ps" else f"-{lang}")


def photo(cells, css, out):
    """a sheet of finished pictures, 1080 wide and as long as needed"""
    out.parent.mkdir(exist_ok=True)
    from playwright.sync_api import sync_playwright
    base = "html,body{height:auto;overflow:visible}body{background:#E9EDF5;padding:32px;color:#021E45}#fg{position:static;overflow:visible}img{display:block;width:100%;border-radius:14px}"
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
        f = Path(folder)/"sheet.html"
        f.write_text(html("ps", "", cells, base+css), encoding="utf-8")
        b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
        g = b.new_page(viewport={"width": 1080, "height": 800}, device_scale_factor=2)
        g.goto(f.as_uri())
        g.evaluate("document.fonts.ready.then(() => Promise.all([...document.images].map(i => i.decode()))).then(() => 1)")
        g.screenshot(path=str(out), full_page=True, type="jpeg", quality=92)
        b.close()
    print(out.name)


def number(n):
    return kit.digits(n, "ps", "solar")


def sheet():
    cells = "".join(f'<div><img src="{(OUT/(name(n)+".jpg")).as_uri()}"><p><b>{number(n)}</b>{TITLES[n]}</p></div>' for n in NAMES)
    photo(cells, "#fg{display:grid;grid-template-columns:1fr 1fr;gap:30px 28px}p{display:flex;align-items:center;gap:14px;padding:14px 4px 0;font:700 32px/1 Modam}"
                 "b{width:54px;height:54px;border-radius:50%;background:#021E45;color:#fff;display:grid;place-items:center;padding-bottom:4px;font:900 34px/1 Modam}", OUT/"0-overview.jpg")


def compare(picture):
    now = f'<div class="now"><img src="{Path(picture).resolve().as_uri()}"><p>اوسنی کارت</p></div>'
    cells = "".join(f'<div><img src="{(OUT/(name(n)+".jpg")).as_uri()}"><p>{number(n)}</p></div>' for n in NAMES)
    photo(now+cells, "#fg{display:grid;grid-template-columns:repeat(3,1fr);gap:22px 20px}.now{grid-column:1/-1;width:calc((100% - 40px)/3);margin:0 auto}p{padding:12px 0 4px;text-align:center;font:900 32px/1 Modam}", HERE/"output/compare.jpg")


if __name__ == "__main__":
    args = sys.argv[1:]
    OUT.mkdir(exist_ok=True)
    if args[:1] == ["compare"]:
        sys.exit(compare(args[1]))
    langs = [a for a in args if a in ("ps", "fa", "en")] or ["ps"]
    nums = [int(a) for a in args if a.isdigit()] or list(NAMES)
    jobs = [(n, k) for n in nums for k in langs]
    for (n, k), img in zip(jobs, kit.render([(html(k, "", DESIGNS[n-1](k)), None, None) for n, k in jobs])):
        cv2.imwrite(str(OUT/f"{name(n, k)}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 95])
        print(name(n, k))
    if not args:
        sheet()
