"""Draws the news of a day into output/

python run.py                                  everything in news.json, in all its languages
python run.py today.json --design card         another file, all in one design
python run.py --langs ps fa --ext png --size 1080
python run.py --photo a.jpg --headline "... *...* ..." --source "..." --place هرات --lang ps        a single card"""
import argparse
import time
from pathlib import Path

from news_card import DESIGNS, make_many, make_news
from news_card.maps import DATA
from news_card.news import LANGS

HERE = Path(__file__).resolve().parent
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("news", nargs="?", default=HERE/"news.json", help="a JSON file like news.json")
p.add_argument("--design", choices=DESIGNS, help="without it: what the file says, or else plate")
p.add_argument("--langs", nargs="+", choices=LANGS, help="only these languages")
p.add_argument("--ext", default="jpg", choices=("jpg", "png"))
p.add_argument("--size", type=int, default=2160, help="width and height in pixels")
p.add_argument("--out", default=HERE/"output", help="the folder for the pictures")
one = p.add_argument_group("a single card")
for name, text in (("photo", "a jpg, png or webp"), ("headline", "*...* marks the key phrase"), ("source", "who says it"), ("place", "a province, a country or its three letters: SYR")):
    one.add_argument("--"+name, help=text)
one.add_argument("--region", default="afghanistan", choices=DATA["regions"])
one.add_argument("--lang", default="ps", choices=LANGS)
a = p.parse_args()
start = time.time()
try:
    if a.photo:
        print(make_news(a.photo, a.headline, a.source, a.lang, a.region, a.place, a.design or "plate", Path(a.out)/f"news-{a.lang}.{a.ext}", a.size))
    else:
        done, wrong = make_many(a.news, a.out, a.design, a.langs, a.ext, a.size)
        paths = [path for item in done for path in item.values()]
        print(*paths, *(f"NOT DRAWN  {w}" for w in wrong), f"{len(paths)} pictures in {time.time()-start:.0f} s", sep="\n")
except (ValueError, OSError) as e:
    p.error(str(e))
