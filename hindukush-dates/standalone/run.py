"""Draws the date cards into output/.

python run.py                         today in Kabul, all designs, all three languages
python run.py stroke fa               only this design and this language
python run.py tail                    the English card whose line is the tail of the Y
python run.py --date 2026-12-23 --lunar 13 --ext jpg --size 1080"""
import argparse
from pathlib import Path

from date_card import make_all
from date_card.day import LANGS
from date_card.designs import DESIGNS

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("what", nargs="*", metavar="what", help=f"any of: {' '.join([*DESIGNS, *LANGS])}")
p.add_argument("--date", help="like 2026-12-23; without it, today in Kabul")
p.add_argument("--lunar", help="the announced lunar day (13) or whole date (13/7/1448); without it, by reckoning")
p.add_argument("--ext", default="png", choices=("png", "jpg"))
p.add_argument("--size", type=int, default=2160, help="width and height in pixels")
a = p.parse_args()
if wrong := set(a.what)-{*DESIGNS, *LANGS}:
    p.error(f"unknown: {' '.join(sorted(wrong))}")
langs = [k for k in LANGS if k in a.what]
DRAWN = {"tail": ["en"]}                                    # in Pashto and Persian it is the same as stroke
output = Path(__file__).resolve().parent/"output"
try:
    for design in [k for k in DESIGNS if k in a.what] or DESIGNS:
        for path in make_all(a.date, design, a.lunar, output/design, a.ext, langs or DRAWN.get(design, list(LANGS)), a.size).values():
            print(path)
except (ValueError, FileNotFoundError) as e:
    p.error(str(e))
