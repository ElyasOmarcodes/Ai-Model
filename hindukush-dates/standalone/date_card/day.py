"""One day in three calendars (solar Hijri, lunar Hijri, Gregorian) with its names in one language, and the phase of the Moon."""
import calendar
import datetime as dt
import json
import re
from math import radians, sin
from pathlib import Path

LANGS = json.loads((Path(__file__).resolve().parent/"languages.json").read_text(encoding="utf-8"))
KABUL = dt.timezone(dt.timedelta(hours=4, minutes=30))
LOCAL = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
BEFORE = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)                   # days before each month
LEAP = {1, 5, 9, 13, 17, 22, 26, 30}                        # leap years of the solar calendar, year % 33


def gregorian(given=None):
    """None = today in Kabul; or a date, a datetime, or a text like "2026-12-23" """
    if given is None or given == "":
        return dt.datetime.now(KABUL).date()
    if isinstance(given, dt.datetime):
        return (given.astimezone(KABUL) if given.tzinfo else given).date()
    return given if isinstance(given, dt.date) else dt.date(*map(int, re.findall(r"\d+", str(given))))


def solar(d):
    """date -> (day, month, year) of the solar Hijri calendar; right for the years 1800 to 2250"""
    y = d.year+(d.month > 2)
    n = 355666+365*d.year+(y+3)//4-(y+99)//100+(y+399)//400+d.day+BEFORE[d.month-1]
    year, n = -1595+33*(n//12053), n % 12053
    year, n = year+4*(n//1461), n % 1461
    if n > 365:
        year, n = year+(n-1)//365, (n-1) % 365
    return (n % 31+1, n//31+1, year) if n < 186 else ((n-186) % 30+1, (n-186)//30+7, year)


def reckoned(d, shift=0):
    """date -> (day, month, year) of the reckoned lunar calendar, in which the months have 30 and 29 days by turns"""
    n = d.toordinal()-227015+shift                          # days since 1 Muharram 1
    year = (30*n+10646)//10631
    left = n-((year-1)*354+(3+11*year)//30)
    month = min(12, (2*left)//59+1)
    return left-(59*(month-1)+1)//2+1, month, year


def lunar(d, given=None):
    """The true lunar month begins when the Moon has been seen, so the reckoned date may be a day or two off. given is what was
    announced: only the day (13; month and year follow by themselves) or the whole date (13, 7, 1448). None = the reckoned date"""
    near = [reckoned(d, s) for s in (0, -1, 1, -2, 2)]
    if given is None or given == "":
        return near[0]
    n = [int(x) for x in re.findall(r"\d+", str(given))]
    if len(n) == 3:
        n = n[::-1] if n[0] > 31 else n
        if 1 <= n[0] <= 30 and 1 <= n[1] <= 12:
            return tuple(n)
    elif len(n) == 1:
        for q in near:
            if q[0] == n[0]:
                return q
        if n[0] == 30:                                      # the reckoned month ended with its 29th day
            for q in near:
                if q[0] == 29:
                    return 30, q[1], q[2]
    raise ValueError(f"Lunar date {given!r} does not fit {d}: by reckoning it is {near[0][0]}/{near[0][1]}/{near[0][2]}. Give the day, or (day, month, year)")


def phase(d, hour=20):
    """angle Sun-Earth-Moon on that evening in Kabul: 0 new, 90 first quarter, 180 full (Meeus, chapter 48; good to half a degree)"""
    when = dt.datetime(d.year, d.month, d.day, hour, tzinfo=KABUL)
    t = (when-dt.datetime(2000, 1, 1, 12, tzinfo=dt.timezone.utc)).total_seconds()/86400/36525
    e, m, n = (radians(a % 360) for a in (297.8501921+445267.1114034*t, 357.5291092+35999.0502909*t, 134.9633964+477198.8675055*t))
    return (297.8501921+445267.1114034*t+6.289*sin(n)-2.1*sin(m)+1.274*sin(2*e-n)+.658*sin(2*e)+.214*sin(2*n)+.11*sin(e)) % 360


class Day:
    """week: 0 = Saturday .. 6 = Friday; every date is (day, month, year); phase in degrees"""

    def __init__(self, lang, week, solar, lunar, greg, phase):
        self.lang, self.t, self.week = lang, LANGS[lang], week
        # around the new Moon the announced month decides: its first days show the young crescent, its last days the old one
        self.phase = 1 if lunar[0] < 4 and phase > 180 else 359 if lunar[0] > 26 and phase < 180 else phase
        self.rtl, self.name = self.t["dir"] == "rtl", self.t["week"][week]
        self.dates = {"solar": tuple(solar), "lunar": tuple(lunar), "greg": tuple(greg)}

    @classmethod
    def of(cls, lang, date=None, lunar_date=None):
        d = gregorian(date)
        return cls(lang, (d.weekday()+2) % 7, solar(d), lunar(d, lunar_date), (d.day, d.month, d.year), phase(d))

    def digits(self, kind, n):
        """Pashto and Persian cards have their own digits for the two Hijri dates and Latin digits for the Gregorian one"""
        return str(n).translate(LOCAL) if self.rtl and kind != "greg" else str(n)

    def __getitem__(self, kind):
        """texts of one date"""
        d, m, y = self.dates[kind]
        return {"label": self.t[kind]["label"], "day": self.digits(kind, d), "month": self.t[kind]["months"][m-1], "year": self.digits(kind, y)}

    def length(self, kind):
        """days of the month; a lunar month has 29 or 30, nobody knows before the Moon is seen"""
        _, m, y = self.dates[kind]
        if kind == "greg":
            return calendar.monthrange(y, m)[1]
        if kind == "lunar":
            return 30
        return 31 if m < 7 else 30 if m < 12 or y % 33 in LEAP else 29

    def cols(self, xs):
        """places from left to right -> in reading order"""
        return xs[::-1] if self.rtl else xs
