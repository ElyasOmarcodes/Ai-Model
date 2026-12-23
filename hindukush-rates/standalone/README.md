# د هندوکش غږ: د اسعارو کارت (Python)

قیمتونه او ورځ ورکړئ، چمتو انځور (2160×2700) واخلئ.

## نصب (یو ځل)

```bash
pip install -r requirements.txt
playwright install chromium
```

په Linux سرور کې که Chromium پیل نه شو: `playwright install --with-deps chromium`

## له خپل بک‌اېنډ نه

د `rate_card` پوښۍ د خپلې پروژې تر څنګ کېږدئ:

```python
from rate_card import make_card

prices = {
    "USD": ("67.30", "67.35"),      # (پېر، پلور)
    "EUR": ("72.20", "72.40"),
    "GBP": ("86.00", "86.30"),
    "CNY": ("10.04", "10.04"),
    "SAR": ("17.89", "17.91"),
    "AED": ("18.33", "18.34"),
    "CHF": ("77.66", "77.71"),
    "IRT": ("0.23", "0.24"),
    "INR": ("728.00", "729.00"),
    "PKR": ("236.00", "236.00"),
}

make_card(prices, day="جمعه", out="rates.png")   # فایل جوړوي (.png یا .jpg)
data = make_card(prices, out=None)               # د PNG بایټونه، د بوټ یا API لپاره
```

- `{"USD": {"buy": 67.30, "sell": 67.35}}` هم منل کېږي.
- `day`: د ورځې نوم یا `datetime.date`. که یې ونه لیکئ، د کابل نننۍ ورځ پخپله ټاکل کېږي.
- `date`: اختیاري لیکنه د ورځې لاندې، لکه `date="23 - 12 - 2026"`.
- که کوم قیمت پاتې وي یا ناسم وي، کوډ `ValueError` ورکوي او انځور نه جوړوي، چې ناسم نرخ خپور نه شي.
- په async کوډ کې: `await asyncio.to_thread(make_card, prices)`

## بې له کوډه

`rates.json` بدل کړئ، بیا `python run.py`. که `"day"` تش (`""`) وي، د کابل نننۍ ورځ راځي.

## فایلونه

| فایل | کار |
|---|---|
| `rate_card/card.py` | `make_card` او د قیمتونو کتنه |
| `rate_card/layout.py` | ځایونه، لیکنې، رنګونه |
| `rate_card/glass.py` | د شیشې افکټ |
| `rate_card/currencies.json` | د اسعارو نومونه، بیرغونه، اندازه او ترتیب |

د نوي اسعار لپاره: په `currencies.json` کې یې کرښه ورزیاته کړئ او بیرغ یې (SVG) په `rate_card/assets/flags/` کې کېږدئ.

`CHROMIUM_PATH`: که خپل Chrome/Chromium کاروئ، لاره یې په دې متغیر کې ولیکئ.

د Modam فونټ (Regular, Bold, Black) باید په `rate_card/fonts/` کې وي. تجارتي فونټ دی؛ په عامه ځای کې یې مه خپروئ.
بیرغونه: lipis/flag-icons (MIT). آیکنونه: Phosphor Icons (MIT).
