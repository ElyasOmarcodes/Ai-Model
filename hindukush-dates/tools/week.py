"""Draws a whole week, Saturday to Friday, to judge a design on every weekday: samples/week-<name>.jpg.

python tools/week.py [first day, a Saturday]        without it, the week of 23 December 2026"""
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent.parent/"standalone"
sys.path.insert(0, str(HERE))
from date_card import card  # noqa: E402
from date_card.day import Day  # noqa: E402

SHEETS = {"ps": ("stroke", "ps"), "fa": ("stroke", "fa"), "en-line": ("stroke", "en"), "en-tail": ("tail", "en")}
SIDE, GAP = 1080, 36


def sheet(name, first):
    design, lang = SHEETS[name]
    days = [Day.of(lang, first+timedelta(n)) for n in range(7)]
    out = np.full((3*SIDE+4*GAP, 3*SIDE+4*GAP, 3), 255, np.uint8)
    for i, data in enumerate(card.shoot([card.page(design, d) for d in days], size=SIDE)):
        row, col = divmod(i, 3)
        col = 1 if i == 6 else col if lang == "en" else 2-col                                # Friday in the middle of the last row
        x, y = GAP+col*(SIDE+GAP), GAP+row*(SIDE+GAP)
        out[y:y+SIDE, x:x+SIDE] = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    path = HERE/"samples"/f"week-{name}.jpg"
    cv2.imwrite(str(path), out, [cv2.IMWRITE_JPEG_QUALITY, 90])
    return path


if __name__ == "__main__":
    first = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date(2026, 12, 19)
    with ThreadPoolExecutor(4) as pool:
        for path in pool.map(lambda n: sheet(n, first), SHEETS):
            print(path)
