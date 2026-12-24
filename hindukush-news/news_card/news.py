"""One piece of news: its photo, its texts, its place."""
import re
from dataclasses import dataclass, field

from .maps import DATA, LANGS, find, same
from .photo import Photo


def words(text, t):
    """The headline as a list of words. *...* marks the key phrase. A word is `tied` when no line may end after it: a short word that
    belongs to the next one, a number before its unit, a word before its postposition or auxiliary verb. A line break is kept"""
    out, strong, run = [], False, 0
    ahead, behind = set(t["tied_to_next"]), set(t["tied_to_last"])
    for n, row in enumerate(text.strip().split("\n")):
        if n and out:
            out[-1]["end"] = True
        for piece in row.split():
            opens, closes, bare = piece.startswith("*"), piece.count("*") > piece.startswith("*"), piece.replace("*", "")
            if opens:
                strong, run = not strong, run+1
            if bare:
                out.append({"text": bare, "strong": strong, "run": run})
            if closes:
                strong, run = not strong, run+1
    for a, b in zip(out, out[1:]):
        bare = lambda w: w["text"].strip("،.,:؛;«»\"'()").lower()
        a["tied"] = bare(a) in ahead or bare(b) in behind or bool(re.fullmatch(r"[$€£]?[\d۰-۹٠-٩.,٬٫]+", bare(a)))
        a["cut"] = -.15 if a["text"][-1:] in "،,؛;" else -.07 if bare(a) in behind or bare(b) in ahead else -.04 if a["strong"] != b["strong"] else 0    # a good place to end a line
    return out


@dataclass
class News:
    photo: object                                           # a file, its bytes, or a Photo that several cards share
    headline: str
    source: str
    lang: str = "ps"
    region: str = "afghanistan"
    place: object = None
    focus: tuple = None                                     # the point of the photo that matters most, (.5, .3) = middle, upper third
    t: dict = field(init=False)
    pic: Photo = field(init=False)
    tall: float = field(init=False, default=180)             # height of source and headline together, down to the last baseline, measured by layout.js
    low: float = field(init=False, default=14)               # so far the last line reaches below that

    def __post_init__(self):
        if self.lang not in LANGS:
            raise ValueError(f"Unknown language {self.lang!r}. Use: {', '.join(LANGS)}")
        if not (self.headline or "").replace("*", "").strip():
            raise ValueError("The headline is missing")
        if not (self.source or "").strip(" :"):
            raise ValueError("The source is missing")
        self.source = self.source.strip().rstrip(":").rstrip()+":"
        self.t = LANGS[self.lang]
        self.rtl = self.t["dir"] == "rtl"
        if self.region not in DATA["regions"]:
            names = {same(v): k for k, v in self.t["regions"].items()}
            if same(self.region) not in names:
                raise ValueError(f"Unknown region {self.region!r}. Use: {', '.join(DATA['regions'])}")
            self.region = names[same(self.region)]
        self.area = self.t["regions"][self.region]          # its name in the language of the card
        self.at, self.spot, self.land = find(self.place, self.lang)             # where it happened: degrees, name, letters of the country
        self.words = words(self.headline, self.t)
        self.pic = self.photo if isinstance(self.photo, Photo) else Photo(self.photo, self.focus)

    def flip(self, x, w=0):
        """designs are drawn for texts that run from right to left; for the others the place x (of something w wide) is mirrored"""
        return x if self.rtl else 1080-x-w
