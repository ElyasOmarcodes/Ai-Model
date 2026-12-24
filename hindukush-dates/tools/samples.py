"""Draws the pictures of standalone/samples/: every design in three languages, and two sheets.
python tools/samples.py      needs numpy and opencv besides the package itself"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/"standalone"))
from date_card import make_all  # noqa: E402

DAY = ("2026-12-23", (13, 7, 1448))
OTHERS = (("2027-01-15", None), ("2027-01-30", None), ("2027-02-08", None))        # first quarter, last quarter, first of Ramadan
GAP, SHEET = 24, 720
DESIGNS = ("stroke", "plate", "peaks")


def pictures(date, lunar, design, langs):
    done = make_all(date, design, lunar, None, "png", langs)
    return [cv2.imdecode(np.frombuffer(done[k], np.uint8), cv2.IMREAD_COLOR) for k in langs]


def small(im, side):
    return cv2.resize(im, (side, side), interpolation=cv2.INTER_AREA)


def sheet(rows):
    """rows of pictures on white, all with the same distance"""
    n, m = len(rows), len(rows[0])
    out = np.full((n*SHEET+(n+1)*GAP, m*SHEET+(m+1)*GAP, 3), 255, np.uint8)
    for i, row in enumerate(rows):
        for j, im in enumerate(row):
            y, x = GAP+i*(SHEET+GAP), GAP+j*(SHEET+GAP)
            out[y:y+SHEET, x:x+SHEET] = small(im, SHEET)
    return out


if __name__ == "__main__":
    folder = ROOT/"standalone/samples"
    folder.mkdir(exist_ok=True)
    save = lambda name, im: cv2.imwrite(str(folder/name), im, [cv2.IMWRITE_JPEG_QUALITY, 92])
    with ThreadPoolExecutor(3) as pool:
        langs = list(pool.map(lambda k: pictures(*DAY, k, ["ps", "fa", "en"]), DESIGNS))
        days = list(pool.map(lambda k: [pictures(*d, k, ["ps"])[0] for d in OTHERS], DESIGNS))
    for design, row in zip(DESIGNS, langs):
        for lang, im in zip(("ps", "fa", "en"), row):
            save(f"{design}-{lang}.jpg", small(im, 1080))
    save("tail-en.jpg", small(pictures(*DAY, "tail", ["en"])[0], 1080))
    save("0-languages.jpg", sheet(langs))
    save("0-other-days.jpg", sheet(days))
