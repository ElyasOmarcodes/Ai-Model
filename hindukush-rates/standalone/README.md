# د هندوکش غږ: د اسعارو ورځنی کارت (پښتو، فارسي، انګلیسي)

قیمتونه او ورځ ورکړئ، په درې ژبو چمتو انځورونه واخلئ. اندازه: 2160×2700 (4:5)، PNG یا JPG.

| ژبه | کوډ | سایټ او QR | پته | نمونه |
|---|---|---|---|---|
| پښتو | `ps` | hindukushpa.com | @hindukush_o | `samples/rates-ps.jpg` |
| فارسي | `fa` | hindokosh.com | @s_hindokosh | `samples/rates-fa.jpg` |
| انګلیسي | `en` | hindukushen.com | @v_hindukush | `samples/rates-en.jpg` |

## 1. نصب (یو ځل)

Python 3.9 یا نوی پکار دی.

```bash
pip install -r requirements.txt
playwright install chromium
```

په Linux سرور کې که Chromium پیل نه شو:

```bash
playwright install --with-deps chromium
```

## 2. ژر ازموینه

```bash
python run.py            # درې واړه ژبې
python run.py fa         # یوازې فارسي
python run.py ps en      # پښتو او انګلیسي
```

`run.py` له `rates.json` نه قیمتونه لولي او انځورونه په `output/` کې ږدي. په `rates.json` کې:

- `"day"`: د ورځې نوم. که تش (`""`) وي، د کابل نننۍ ورځ پخپله راځي.
- `"date"`: اختیاري لیکنه د ورځې لاندې. که تشه وي، نه ښکاري.
- `"prices"`: د هر اسعار `buy` (پېر) او `sell` (پلور).

## 3. له خپل بک‌اېنډ نه

د `rate_card` پوښۍ د خپلې پروژې تر څنګ کېږدئ.

### درې واړه ژبې په یو ځل

```python
from rate_card import make_all

prices = {
    "USD": ("67.45", "67.50"),      # (پېر، پلور)
    "EUR": ("72.20", "72.40"),
    "GBP": ("86.00", "86.30"),
    "CNY": ("10.06", "10.07"),
    "SAR": ("17.93", "17.95"),
    "AED": ("18.37", "18.38"),
    "CHF": ("78.00", "78.06"),
    "IRT": ("0.23", "0.24"),
    "INR": ("727.00", "728.00"),
    "PKR": ("236.00", "236.00"),
}

paths = make_all(prices, day="جمعه", folder="output")
# {"ps": "output/rates-ps.png", "fa": "output/rates-fa.png", "en": "output/rates-en.png"}
```

### یوازې یوه ژبه

```python
from rate_card import make_card

make_card(prices, day="جمعه", lang="fa", out="fa.jpg")
png = make_card(prices, lang="en", out=None)        # د PNG بایټونه، د بوټ یا API لپاره
```

### ټول انتخابونه

| نوم | معنا | که ونه لیکل شي |
|---|---|---|
| `prices` | `{"USD": (پېر، پلور)}` یا `{"USD": {"buy": ..., "sell": ...}}` | لازمي |
| `day` | د ورځې نوم په هره ژبه (`"جمعه"`، `"Friday"`) یا `datetime.date` | د کابل نننۍ ورځ |
| `date` | لیکنه د ورځې لاندې. په `make_all` کې د هرې ژبې بېله هم کېدای شي: `{"ps": "...", "fa": "...", "en": "..."}` | نه ښکاري |
| `lang` | `"ps"`، `"fa"` یا `"en"` (یوازې `make_card`) | `"ps"` |
| `out` | د فایل نوم (`.png` یا `.jpg`)، یا `None` د بایټونو لپاره (یوازې `make_card`) | `rates.png` |
| `folder` | د انځورونو پوښۍ، یا `None` چې `{ژبه: بایټونه}` درکړي (یوازې `make_all`) | `output` |
| `ext` | `"png"` یا `"jpg"` (یوازې `make_all`) | `"png"` |
| `langs` | کومې ژبې (یوازې `make_all`) | `("ps", "fa", "en")` |

د ورځې نوم یو ځل په هره ژبه ولیکئ؛ په هر کارت کې د هماغې ژبې نوم ښکاري.

### په async کوډ کې (FastAPI، د ټلګرام بوټ)

```python
cards = await asyncio.to_thread(make_all, prices, folder=None)
```

## 4. د قیمتونو قاعدې

- شمېره یا لیکنه دواړه منل کېږي: `67.45`، `"67.45"`، `"۶۷٫۴۵"`، `"1,234.50"`.
- لږ تر لږه دوه اعشاري ښکاري (`67.3` ← `67.30`). تر دوو زیات اعشاري نه غورځول کېږي، ښکاره پاتې کېږي؛ یوازې تر څلورو زیات ګردېږي.
- د `currencies.json` د ټولو اسعارو قیمتونه لازم دي.
- که قیمت پاتې، ناسم، صفر یا منفي وي، یا ورځ ناسمه وي، `ValueError` راځي او انځور نه جوړېږي، چې ناسم نرخ خپور نه شي.

## 5. فایلونه

| فایل | کار |
|---|---|
| `run.py` | له `rates.json` نه د انځورونو جوړول |
| `rates.json` | ورځ او قیمتونه |
| `requirements.txt` | د Python اړین کتابتونونه |
| `rate_card/card.py` | `make_card`، `make_all`، د قیمتونو او ورځې کتنه |
| `rate_card/layout.py` | ځایونه، اندازې، رنګونه، شالید |
| `rate_card/glass.py` | د شیشې افکټ |
| `rate_card/languages.json` | د هرې ژبې ټولې لیکنې، سایټ، پته، ورځې |
| `rate_card/currencies.json` | د اسعارو نومونه په درې ژبو، بیرغ، اندازه، ترتیب |
| `rate_card/assets/` | لوګو، بیرغونه، آیکنونه |
| `rate_card/fonts/` | د Modam فونټ |
| `samples/` | چمتو نمونې |

## 6. څه چېرته بدلېږي

**لیکنې، سایټ، پته:** `rate_card/languages.json`

- QR پخپله له `site` نه جوړېږي؛ بېل انځور ته اړتیا نشته.
- په `title` کې `[blue:پېر]` کلمه آبي کوي او `[orange:پلور]` یې نارنجي کوي.
- `columns` د قیمتونو ترتیب دی، له نومونو څخه بهر خوا ته. په انګلیسي کې اوس لومړی Sell بیا Buy دی، لکه ستاسو په اصلي انګلیسي انځور کې.
- که لیکنه اوږده شي، `title_px`، `org_px`، `day_px` یا `amount_px` کم کړئ.

**اسعار:** `rate_card/currencies.json`

- د کرښو ترتیب د کارت ترتیب دی.
- د نوي اسعار لپاره کرښه ورزیاته کړئ او بیرغ یې (مربع SVG، لکه `tr.svg`) په `rate_card/assets/flags/` کې کېږدئ. تر ۱۲ پورې کرښې ښې ځایېږي.

```json
{"code": "TRY", "flag": "tr", "qty": "1", "name": {"ps": "ترکي لېره", "fa": "لیره ترکیه", "en": "Turkish Lira"}}
```

**بڼه:** `rate_card/layout.py`

- `CALM`: د شالید سپینوالی، 0 تر 1.
- `BLUE` او `AMBER`: د آبي او نارنجي شیشې رنګونه.
- `STYLES`: د هرې شیشې بڼه. `a` = سپینوالی، `blur` = ګردوالی، `bezel` = د څنډې پلنوالی، `bend` = د څنډې کږوالی، `shadow` = سیوری.

## 7. که ستونزه راشي

| پیغام | حل |
|---|---|
| `Executable doesn't exist` | `playwright install chromium` وچلوئ |
| `error while loading shared libraries` | `playwright install --with-deps chromium` |
| `Put the Modam fonts in ...` | درې فایلونه (`Modam-Regular.ttf`، `Modam-Bold.ttf`، `Modam-Black.ttf`) په `rate_card/fonts/` کې کېږدئ |
| `No price given for: ...` | د هماغو اسعارو قیمت ورکړئ، یا یې کرښه له `currencies.json` نه لرې کړئ |
| `Unknown weekday ...` | د ورځې نوم سم ولیکئ |

که خپل Chrome یا Chromium کاروئ، لاره یې د چاپېریال په متغیر `CHROMIUM_PATH` کې ولیکئ.

## 8. جوازونه

- Modam تجارتي فونټ دی: دا zip یا فونټونه په عامه ځای کې مه خپروئ.
- بیرغونه: lipis/flag-icons (MIT). آیکنونه: Phosphor Icons (MIT).
