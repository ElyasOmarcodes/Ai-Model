# د هندوکش غږ: د ورځني تاریخ کارت (پښتو، فارسي، انګلیسي)

نېټه ورکړئ، چمتو انځور واخلئ. څو ډیزاینونه او درې ژبې. اندازه: 2160×2160، PNG یا JPG. د `stroke` کارت د ۱۲ ثانیو موشن ګرافیک (MP4) هم لري: ۴مه برخه.

| ډیزاین | کوډ | مفکوره |
|---|---|---|
| کشیده | `stroke` | د ورځې د نوم کشیده د سپوږمیزې نېټې بیرغ کېږي |
| کشیده، د Y لکۍ | `tail` | لکه `stroke`، خو په انګلیسي کې د بیرغ کرښه د Y توري لکۍ ده. پښتو او فارسي یې له `stroke` سره یو شان دي |
| کشیده، سمه څنډه | `level` | لکه `stroke`، خو د درې واړو کارتونو لاندې څنډه سمه ده او دواړه کونجونه یو شان دي؛ سپوږمۍ د کال لاندې په منځ کې ده |
| کارت | `plate` | د ادارې لومړنی کارت، پرمختللی: د ورځې تخته او درې کارتونه |
| څوکې | `peaks` | د لوګو له بیرغ څخه د هندوکش درې څوکې |

نمونې په `samples/` کې دي. `week-*.jpg` د یوې اونۍ اوه واړه ورځې ښيي: `week-ps`، `week-fa`، `week-en-line` (`stroke`) او `week-en-tail` (`tail`). `film-ps.jpg` د فلم دولس شېبې دي.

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
python run.py                                  # نن (کابل)، ټول ډیزاینونه او ژبې
python run.py stroke                           # یوازې یو ډیزاین
python run.py tail                             # انګلیسي کارت، کرښه د Y لکۍ
python run.py level                            # کارتونه د سمې څنډې سره
python run.py peaks fa en                      # یو ډیزاین، دوه ژبې
python run.py --date 2026-12-23 --lunar 13     # بله ورځ، او اعلان شوې سپوږمیزه نېټه
python run.py --ext jpg --size 1080            # کوچنی JPG
python run.py video ps                         # موشن ګرافیک (ffmpeg پکار دی)
```

انځورونه په `output/` کې جوړېږي.

## 3. له خپل بک‌اېنډ نه

د `date_card` پوښۍ د خپلې پروژې تر څنګ کېږدئ.

```python
from date_card import make_all, make_card

# درې واړه ژبې
paths = make_all("2026-12-23", design="stroke", lunar=13, folder="output")
# {"ps": "output/date-ps.png", "fa": "output/date-fa.png", "en": "output/date-en.png"}

# یوه ژبه، نننۍ ورځ
make_card(lang="fa", design="peaks", out="fa.jpg")
png = make_card("2026-12-23", lang="ps", lunar=(13, 7, 1448), out=None)     # د PNG بایټونه، د بوټ یا API لپاره
```

په async کوډ کې (FastAPI، د ټلګرام بوټ):

```python
cards = await asyncio.to_thread(make_all, design="stroke", folder=None)
```

| نوم | معنا | که ونه لیکل شي |
|---|---|---|
| `date` | `datetime.date` یا `"2026-12-23"` | د کابل نننۍ ورځ |
| `design` | `"stroke"`، `"tail"`، `"level"`، `"plate"` یا `"peaks"` | `"stroke"` |
| `lunar` | اعلان شوې سپوږمیزه نېټه: یوازې ورځ (`13`) یا پوره (`(13, 7, 1448)`) | په حساب، لاندې وګورئ |
| `lang` | `"ps"`، `"fa"` یا `"en"` (یوازې `make_card`) | `"ps"` |
| `out` | د فایل نوم (`.png` یا `.jpg`)، یا `None` د بایټونو لپاره (یوازې `make_card`) | `date.png` |
| `folder` | د انځورونو پوښۍ، یا `None` چې `{ژبه: بایټونه}` درکړي (یوازې `make_all`) | `output` |
| `ext` | `"png"` یا `"jpg"` (یوازې `make_all`) | `"png"` |
| `langs` | کومې ژبې (یوازې `make_all`) | `("ps", "fa", "en")` |
| `size` | پلنوالی او لوړوالی په پکسل | `2160` |

## 4. ویډیو (موشن ګرافیک)

د `stroke` کارت په حرکت کې، ۱۲ ثانیې، 1080×1080، په ثانیه کې ۶۰ انځورونه، بې غږه:

1. لومړۍ رڼا د هندوکش پر څوکو لوېږي؛ د لوګو بیرغ پر نوشاخ رپېږي. غرونه د سیمې له رښتینو لوړوالو جوړ دي.
2. کمره پورته کېږي او غرونه د کارت د شالید نقشه کېږي.
3. د ۵۷۰۰ مترو د لوړوالي کرښه راکاږل کېږي او د ورځې د نوم کشیده ترې جوړېږي.
4. بیرغ له کشیدې راپرانیستل کېږي؛ د میاشتې ورځې یوه یوه شمېرل کېږي، او هره ورځ خپل تار روښانوي.
5. وروستی انځور هماغه کارت دی.

ffmpeg پکار دی (Linux: ‏`apt install ffmpeg`). فونټ، نېټې او لیکنې هماغه د کارت دي، نو هره ورځ یې پخپله جوړولای شئ:

```bash
python run.py video                                       # نن، درې واړه ژبې: output/video/
python run.py video ps --date 2026-12-23 --lunar 13
python run.py video ps --fps 30                           # کوچنی فایل، ژر جوړېږي
python run.py video ps --size 2160                        # 4K
```

```python
from date_card import make_video

make_video("2026-12-23", lang="ps", lunar=13, out="date-ps.mp4")
await asyncio.to_thread(make_video, lang="ps", out="date-ps.mp4")      # په async کوډ کې
```

| نوم | معنا | که ونه لیکل شي |
|---|---|---|
| `date`، `lang`، `lunar` | لکه په `make_card` کې | نن، `"ps"`، په حساب |
| `out` | د فایل نوم (`.mp4`) | `date.mp4` |
| `size` | پلنوالی او لوړوالی په پکسل | `1080` |
| `fps` | په ثانیه کې څو انځورونه | `60` |
| `browsers` | څو براوزرونه یو ځای رسم کوي | د کمپیوټر د هستو په شمېر، تر ۴ پورې |

په ۴ هستو کې د رینډر وخت: 1080×1080 نږدې ۲ نیمې دقیقې، 2160×2160 نږدې ۷ دقیقې.

### له HyperFrames سره

همدا فلم د HyperFrames پروژه هم ده (Node.js 22.19 یا نوی):

```bash
python run.py project ps                                  # output/project-ps/
npx hyperframes render output/project-ps -o date-ps.mp4 -f 60
```

په همدې کمپیوټر کې د فلم یوه پخوانۍ نسخه په HyperFrames ۵ دقیقې او ۳۶ ثانیې، او په `make_video` ۲ دقیقې او ۲ ثانیې ونیوله.

## 5. نېټې

- **ورځ، لمریزه او زېږدیزه نېټه** له `date` نه په دقیق حساب جوړېږي (کبیسه کالونه هم).
- **سپوږمیزه نېټه** د سپوږمۍ په لیدو پورې تړلې ده، نو حساب یې یوه یا دوه ورځې توپیر کولای شي. اعلان شوې ورځ په `lunar` کې ورکړئ؛ میاشت او کال پخپله ورسره برابرېږي (د میاشتې په ۲۹، ۳۰ او ۱ هم). که ورکړې ورځ له حساب سره تر دوو ورځو زیات توپیر ولري، `ValueError` راځي او انځور نه جوړېږي.

## 6. هر جز څه ښيي

| جز | معنا |
|---|---|
| د بیرغ تارونه (`stroke`، `level`)، د میاشتې کرښه (`plate`، `peaks`) | د روانې میاشتې هره ورځ یوه ټوټه: تېرې ورځې روښانه، نن اوږده |
| سپوږمۍ | د هماغې شپې رښتینې بڼه (هلال، نیمه، پوره)؛ ډېر نری هلال لږ پلن ښودل کېږي چې ولیدل شي |
| لمر | دولس وړانګې، دولس میاشتې؛ روانه میاشت په بل رنګ |
| ځمکه | لکه له کابل نه چې پورته وکتل شي |
| شالید او د بیرغ کرښې | د نوشاخ او تریچ‌میر د سیمې رښتینې نقشه، هره کرښه ۱۵۰ متره لوړوالی |
| د اونۍ کرښه | اوه ورځې؛ نن نارنجي |

## 7. فایلونه

| فایل | کار |
|---|---|
| `run.py` | د کمانډ له لارې د انځورونو او ویډیو جوړول |
| `date_card/card.py` | `make_card`، `make_all`، انځور اخیستل |
| `date_card/film.py` | `make_video`، `make_project`: د فلم انځورونه رسموي او MP4 ترې جوړوي |
| `date_card/designs.py` | ډیزاینونه: ځایونه، اندازې، رنګونه |
| `date_card/lettering.py` | د انګلیسي ورځو نومونه، د کوډ په زور رسم شوي توري: لوړوالی او پنډوالی ثابت، پلنوالی د نوم له اوږدوالي سره بدلېږي |
| `date_card/draw.py` | ګډې ټوټې: لوګو، بیرغ، نقشه، سپوږمۍ، تارونه، سر او پای |
| `date_card/day.py` | درې جنترۍ او د سپوږمۍ بڼه |
| `date_card/languages.json` | د هرې ژبې ټولې لیکنې، سایټ، پته، ورځې، میاشتې |
| `date_card/assets/film.js` | فلم پخپله (WebGL): غرونه، کمره، کرښه، ټوکر، شمېرنه. وختونه د فایل په سر کې په `T` کې دي |
| `date_card/assets/terrain.png`، `terrain.json` | د نوشاخ او تریچ‌میر د سیمې لوړوالی |
| `date_card/assets/` | لوګو، نقشه، سپوږمۍ، ځمکه، د ټولنیزو شبکو نښې |
| `date_card/fonts/` | د Modam فونټ |

لیکنې، سایټ او پته په `languages.json` کې بدلېږي. اصلي رنګونه د `draw.py` په سر کې دي. د `stroke` د بیرغونو او د ورځې د نوم کچه په `designs.py` کې `STROKE_SIZE` ده (`20/27` کوچنی، `24/27` لوی). د `level` د کارتونو اوږدوالی په `LEVEL` کې دی. د `stroke` د شالید د نقشې تېزوالی په `designs.py` کې د `ground(…, quiet, inside, fill)` په رنګونو ټاکل کېږي. اوږد نومونه پخپله کوچني کېږي چې له خپل ځای ونه وځي.

## 8. که ستونزه راشي

| پیغام | حل |
|---|---|
| `Executable doesn't exist` | `playwright install chromium` وچلوئ |
| `error while loading shared libraries` | `playwright install --with-deps chromium` |
| `Put the Modam fonts in ...` | درې فایلونه (`Modam-Regular.ttf`، `Modam-Bold.ttf`، `Modam-Black.ttf`) په `date_card/fonts/` کې کېږدئ |
| `Lunar date ... does not fit ...` | سپوږمیزه ورځ سمه ولیکئ |
| `ffmpeg is missing` | ffmpeg نصب کړئ |

که خپل Chrome یا Chromium کاروئ، لاره یې د چاپېریال په متغیر `CHROMIUM_PATH` کې ولیکئ.

## 9. سرچینې او جوازونه

- Modam تجارتي فونټ دی: دا zip یا فونټونه په عامه ځای کې مه خپروئ.
- د غرونو لوړوالی: Terrain Tiles, https://registry.opendata.aws/terrain-tiles (Mapzen). SRTM terrain data courtesy of the U.S. Geological Survey.
- سپوږمۍ: NASA's Scientific Visualization Studio, CGI Moon Kit. ځمکه: Natural Earth. دواړه عامه ملکیت دي.
