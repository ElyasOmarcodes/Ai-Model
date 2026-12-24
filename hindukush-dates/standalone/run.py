"""Draws the date cards into output/, and the film of the stroke card.

python run.py                         today in Kabul, all designs, all three languages
python run.py stroke fa               only this design and this language
python run.py tail                    the English card whose line is the tail of the Y
python run.py level                   the cards with a level lower edge
python run.py --date 2026-12-23 --lunar 13 --ext jpg --size 1080
python run.py video ps                the film (needs ffmpeg), 1080 x 1080 and 60 pictures per second
python run.py video --fps 30          all three languages, smaller files
python run.py project ps              the film as a folder for HyperFrames"""
import argparse
from pathlib import Path

from date_card import make_all, make_project, make_video
from date_card.day import LANGS
from date_card.designs import DESIGNS

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("what", nargs="*", metavar="what", help=f"any of: {' '.join([*DESIGNS, *LANGS])}, or video or project with languages")
p.add_argument("--date", help="like 2026-12-23; without it, today in Kabul")
p.add_argument("--lunar", help="the announced lunar day (13) or whole date (13/7/1448); without it, by reckoning")
p.add_argument("--ext", default="png", choices=("png", "jpg"))
p.add_argument("--size", type=int, help="width and height in pixels; without it 2160, for the film 1080")
p.add_argument("--fps", type=int, default=60, help="pictures per second of the film")
a = p.parse_args()
film = {"video", "project"} & set(a.what)
if wrong := set(a.what)-{*LANGS, *(film or DESIGNS)}:
    p.error(f"unknown: {' '.join(sorted(wrong))}")
langs = [k for k in LANGS if k in a.what]
DRAWN = {"tail": ["en"]}                                    # in Pashto and Persian it is the same as stroke
output = Path(__file__).resolve().parent/"output"
try:
    for lang in (langs or LANGS) if film else ():
        if "video" in film:
            print(make_video(a.date, lang, a.lunar, output/f"video/date-{lang}.mp4", a.size or 1080, a.fps))
        if "project" in film:
            print(make_project(a.date, lang, a.lunar, output/f"project-{lang}", a.fps))
    for design in () if film else [k for k in DESIGNS if k in a.what] or DESIGNS:
        for path in make_all(a.date, design, a.lunar, output/design, a.ext, langs or DRAWN.get(design, list(LANGS)), a.size or 2160).values():
            print(path)
except (ValueError, FileNotFoundError) as e:
    p.error(str(e))
