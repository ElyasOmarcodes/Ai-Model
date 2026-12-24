# د هندوکش غږ: د خبر کارت (پښتو، دري، انګلیسي)

انځور، سرلیک، سرچینه او ځای ورکړئ، چمتو کارت واخلئ. له انځور نه هیڅ شی نه پرې کېږي: هر عکس لکه څنګه چې دی په کار راځي، نو د ورځې ۳۰ راپورونه هم پخپله جوړېږي. اندازه: 2160×2160، JPG یا PNG.

| ډیزاین | کوډ | بڼه |
|---|---|---|
| شنه تخته | `plate` | شنه تخته د نارنجي څنډې سره؛ سرچینه پر نارنجي پټۍ، د خبر نقشه د تختې په دننه کې |
| سپین کارت | `card` | سپین کارت د انځور پر سر؛ نقشه، سرلیک، سایټ او پته ټول په کارت کې |

نمونې په `samples/` کې دي.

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

د Modam درې فایلونه (`Modam-Regular.ttf`، `Modam-Bold.ttf`، `Modam-Black.ttf`) په `news_card/fonts/` کې کېږدئ.

## 2. ژر ازموینه

```bash
python run.py                                  # د news.json ټول خبرونه، په درې ژبو
python run.py today.json --design card         # بل فایل، ټول په یو ډیزاین
python run.py --langs ps fa --ext png          # یوازې دوه ژبې، PNG
python run.py --photo a.jpg --headline "په کابل کې *نوې لار* پرانیستل شوه" --source "ښاروالي" --place کابل
```

انځورونه په `output/` کې جوړېږي. د `news.json` نمونه د `photos/` پوښۍ عکسونه غواړي؛ خپل عکسونه پکې کېږدئ، یا یې له لاندې سرچینو (۱۰مه برخه) واخلئ.

## 3. د ورځې خبرونه: `news.json`

```json
[
  {
    "name": "herat",
    "photo": "photos/tower.jpg",
    "region": "afghanistan",
    "place": "هرات",
    "design": "plate",
    "ps": {"source": "د هرات ولایت مقام رسنیو دفتر", "headline": "د هرات پل هاشمي برېښنا سب‌سټېشن لپاره د *۲۵ میلیون ډالرو* په ارزښت تجهیزات پېرل شوي"},
    "fa": {"source": "…", "headline": "…"},
    "en": {"source": "…", "headline": "…"}
  }
]
```

| نوم | معنا | که ونه لیکل شي |
|---|---|---|
| `photo` | د عکس فایل (jpg، png، webp)؛ لاره یې د JSON له ځایه شمېرل کېږي | باید وي |
| `ps`، `fa`، `en` | سرچینه او سرلیک؛ یوازې هغه ژبې جوړېږي چې لیکل شوې وي | لږ تر لږه یوه |
| `region` | نقشه: `afghanistan`، `middle_east`، `asia`، `europe`، `africa`، `america`، `world` | `afghanistan` |
| `place` | د خبر ځای: ۵مه برخه | یوازې د سیمې نقشه، بې نښې |
| `design` | `plate` یا `card` | `plate` |
| `name` | د فایل نوم: `herat-ps.jpg` | `01`، `02`، … |
| `focus` | د عکس مهم ټکی، لکه `[0.5, 0.3]` (په منځ کې، پورته درېیمه) | پخپله موندل کېږي |

## 4. له خپل بک‌اېنډ نه

د `news_card` پوښۍ د خپلې پروژې تر څنګ کېږدئ.

```python
from news_card import make_many, make_news

# یو کارت
make_news("a.jpg", "د سوریې حکومت د *بهرنیو اسعارو پر کارولو بندیز* ولګاوه", "سانا",
          lang="ps", region="middle_east", place="SYR", design="card", out="syria.jpg")

jpg = make_news(photo_bytes, headline, source, lang="fa", place="هرات", out=None)      # بایټونه، د بوټ یا API لپاره

# د ورځې ټول خبرونه: فایل، یا هماغسې لېست
done, wrong = make_many("news.json", "output")
# done:  [{"ps": "output/herat-ps.jpg", "fa": "output/herat-fa.jpg", "en": "output/herat-en.jpg"}, ...]
# wrong: ["02-ps: This photo cannot be read: none.jpg"]    یو خراب خبر نور نه دروي
```

په async کوډ کې (FastAPI، د ټلګرام بوټ):

```python
done, wrong = await asyncio.to_thread(make_many, news, "output")
```

| نوم | معنا | که ونه لیکل شي |
|---|---|---|
| `photo` | فایل، یا د هغه بایټونه | باید وي |
| `headline`، `source` | سرلیک او سرچینه؛ د سرچینې وروسته `:` پخپله لیکل کېږي | باید وي |
| `lang` | `"ps"`، `"fa"` یا `"en"` | `"ps"` |
| `region`، `place`، `design`، `focus` | لکه په ۳مه برخه کې | لکه په ۳مه برخه کې |
| `out` | د فایل نوم (`.jpg` یا `.png`)، یا `None` د JPG بایټونو لپاره | `news.jpg` |
| `size` | پلنوالی او لوړوالی په پکسل | `2160` |
| `browsers` | څو براوزرونه یو ځای رسم کوي (یوازې `make_many`) | د کمپیوټر د هستو نیمایي، تر ۴ پورې |

سرعت: ۳۰ راپورونه په درې ژبو (۹۰ انځورونه، 2160×2160) په ۴ هستو کې ۱۰۹ ثانیې ونیولې.

## 5. د خبر ځای

`place` په هره ژبه لیکل کېدای شي، او په کارت کې د هغه کارت په ژبه راځي:

- ولایت: `"هرات"`، `"Herat"`، `"قندهار"`
- هېواد: `"سوریه"`، `"Syria"` یا درې توري یې `"SYR"`
- بندرونه او ښارونه: `"تورخم"`، `"سپین بولدک"`، `"اسلام‌کلا"`، … دا نومونه په `news_card/places.json` کې دي؛ نور ځایونه په هماغه بڼه ور زیات کړئ
- بل هر ځای: `["خیرخانه", 69.13, 34.57]` (نوم، طول، عرض)

د افغانستان په نقشه کې ولایت، او په نورو نقشو کې هېواد نارنجي کېږي. که هېواد کوچنی وي، نقشه پخپله ورنژدې کېږي.

## 6. سرلیک

- مهمه برخه د دوو ستوریو په منځ کې ولیکئ: `*۲۵ میلیون ډالرو*`. هغه په نارنجي راځي.
- کرښې پخپله ویشل کېږي: داسې چې «د»، «په»، «کې» یا «شوي» له خپلې کلمې بېل نه شي. که خپله یې ویشئ، په متن کې نوې کرښه (`\n`) ولیکئ.
- تر نږدې ۱۳۰ تورو پورې سرلیک ځایېږي (تر څلورو کرښو). که تر دې ډېر اوږد وي، انځور نه جوړېږي او پیغام راځي.

## 7. عکس

- هره اندازه په کار راځي. د ښه کیفیت لپاره لږ تر لږه 1600 پکسله پلن عکس غوره دی.
- مخونه، یا د عکس تر ټولو څرګنده برخه، پخپله موندل کېږي او د لیکنو لاندې نه پټېږي. که بل ځای مهم وي، `focus` ولیکئ.
- د لوګو شاته سیوری د عکس له روښانتیا سره سم زیاتېږي یا کمېږي.

## 8. فایلونه

| فایل | کار |
|---|---|
| `run.py` | د کمانډ له لارې د کارتونو جوړول |
| `news.json` | د خبرونو نمونه |
| `news_card/card.py` | `make_news`، `make_many`، انځور اخیستل |
| `news_card/designs.py` | دوه ډیزاینونه: ځایونه، اندازې، رنګونه |
| `news_card/draw.py` | ګډې ټوټې: لوګو، نقشه، نښه، سرچینه، سرلیک، پته |
| `news_card/photo.py` | عکس: د مهمې برخې موندل، برابرول، سیوری |
| `news_card/maps.py` | نقشې، ولایتونه، هېوادونه |
| `news_card/news.py` | د یوه خبر معلومات او د هغو کتنه |
| `news_card/languages.json` | د هرې ژبې سایټ، پته، د سیمو او هېوادونو نومونه |
| `news_card/places.json` | بندرونه او ښارونه |
| `news_card/assets/` | لوګو، د شبکو نښې، نقشې، د غرونو سیوري، `layout.js` (د سرلیک کرښې) |
| `tools/` | له سرچینو نه د نقشو بیا جوړول (د ورځني کار لپاره پکار نه دي) |

سایټ او پته په `languages.json` کې بدلېږي. د شالید د نقشې تېزوالی په `designs.py` کې د `quiet(…, .5)` وروستی عدد دی: کوچنی عدد لا کم رنګ.

## 9. که ستونزه راشي

| پیغام | حل |
|---|---|
| `Executable doesn't exist` | `playwright install chromium` وچلوئ |
| `error while loading shared libraries` | `playwright install --with-deps chromium` |
| `Put the Modam fonts in ...` | درې واړه فونټونه په `news_card/fonts/` کې کېږدئ |
| `This photo cannot be read` | د عکس لاره وګورئ؛ jpg، png یا webp پکار دی |
| `Unknown place ...` | ۵مه برخه وګورئ |
| `This headline is too long ...` | سرلیک لنډ کړئ |

که خپل Chrome یا Chromium کاروئ، لاره یې د چاپېریال په متغیر `CHROMIUM_PATH` کې ولیکئ.

## 10. سرچینې او جوازونه

- Modam تجارتي فونټ دی: فونټونه په عامه ځای کې مه خپروئ.
- د نمونو عکسونه له PxHere (CC0) نه دي او یوازې د مثال لپاره دي: [د برېښنا پایه](https://pxhere.com/en/photo/638423)، [سب‌سټېشن](https://pxhere.com/en/photo/872551)، [کانتېنرونه](https://pxhere.com/en/photo/1177716)، [بکسونه](https://pxhere.com/en/photo/1070638)، [لارۍ](https://pxhere.com/en/photo/592606)، [د ډالرو بکس](https://pxhere.com/en/photo/1349794)، [د ډالرو بکس ۲](https://pxhere.com/en/photo/613440).
- نقشې: Natural Earth (عامه ملکیت). چېرې چې د پولو په اړه اختلاف وي (کریمیا، ګولان، لویدیځه صحرا، سومالیلنډ، شمالي قبرس)، نقشې د ملګرو ملتونو له دریځ سره سمې دي.
- د غرونو لوړوالی: Terrain Tiles, https://registry.opendata.aws/terrain-tiles (Mapzen). SRTM and GMTED2010 terrain data courtesy of the U.S. Geological Survey; ETOPO1 by NOAA.
- د مخونو موندل: YuNet، د MIT جواز (`news_card/assets/faces-LICENSE.txt`).
