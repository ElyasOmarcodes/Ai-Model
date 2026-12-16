# نړېدلي څلي — د کتاب پوښ (A5)

د لوګر ولایت د ۱۰۰ شهیدو اتلانو ژوندلیکونه

## د چاپ اندازې (Print spec)
| برخه | اندازه |
|---|---|
| د کتاب کچ (Trim) | A5 = 148 × 210 mm |
| Bleed (له هرې خوا) | 3 mm |
| Safe zone (متن له څنډې لرې) | 5 mm |
| Spine (عطف) | 15 mm — د ۳۲۰ مخونو او ۷۰ ګرامه offset کاغذ لپاره (۱۶۰ پاڼې × 0.09 mm + 0.6 mm پوښ) |
| Hinge / glue line | 6 mm د عطف له هرې خوا (متن او مهم شیان پکې نه دي) |
| د سند ټوله اندازه | 317 × 216 mm |
| Resolution | 300 dpi → 3744 × 2550 px |
| ترتیب | پښتو کتاب (له ښي چپ ته): مخ **چپ** لوري ته، شا **ښي** لوري ته، عطف منځ کې |

**د عطف فورمول:** `spine = (pages ÷ 2) × caliper + 0.6 mm`
که د مخونو شمېر یا کاغذ بدل شي، `work/spec.json` کې یې بدل کړئ او بیا جوړ یې کړئ.

## Guides (لارښود کرښې)
- آبي: Trim (د پرې کولو کرښه)
- ګلابي dashed: Safe zone
- شنه: د عطف دواړه څنډې
- ژېړ dashed: Hinge (6 mm)
- په PSD او XCF کې هم اصلي Photoshop/GIMP guides شته. `08 GUIDES` لایه په چاپ کې پټه پرېږدئ.

## فایلونه (`output/`)
- `nredali-tsali-cover.psd`: لایه لرونکی، 7 لایې، guides سره
- `nredali-tsali-cover.xcf`: د GIMP خام فایل
- `nredali-tsali-cover-print.pdf`: د چاپخونې لپاره، bleed سره
- `nredali-tsali-cover.png` / `.jpg`: ټول پوښ په 300 dpi
- `nredali-tsali-cover-guides.png`: پوښ له لارښود کرښو سره
- `nredali-tsali-front-A5.jpg`, `nredali-tsali-back-A5.jpg`, `nredali-tsali-spine.png`
- `nredali-tsali-mockup.jpg`: نندارتون
- `layers/`: هره لایه بېله، شفافه PNG

## فونټونه
- **Thmanyah Serif Display Black (ثمانیه)**: عنوان، له کشیدې سره.
  دا فونټ ړ، ې او څ نه لري. دا توري د همدې فونټ له ر/ى/ح او ټکو څخه جوړ شوي دي (`work/pashto_thmanyah.py`).
- **Qomra (قمره)**: فرعي عنوانونه، د شا متن او عطف.
- **Scheherazade New**: قرآني آیت.
- **Quds**: د بدیل سرلیکونو لپاره شته.

## عکسونه
Higgsfield Nano Banana 3، 4K. د سرویس بوټانو حوالې انځور `refs/` کې دی.

## ځای‌ناستي (ډک یې کړئ)
`[د ټولوونکي نوم]`, `[د خپرندویې ټولنې نوم]`, `[پته · ټیلیفون · برېښنالیک]`, او ISBN/بارکوډ: په `work/spec.json` کې.

## بیا جوړول
```
python3 work/build_cover.py
PDF=output/nredali-tsali-cover-print.pdf node work/render_cover.js output/nredali-tsali-cover.png 300
```

---

## نسخه ۲: روښانه سبک (`output/v2/`) — د لړۍ معیاري سبک
د دوهم حوالې پوښ (سپین شالید + رنګه عمودي پټۍ + بېل شوی انځور) پر بنسټ.
- **رنګونه:** ژور سور `#9B1B20` (د شهیدانو وینه)، تیاره رنګ `#2E2623`، کاغذي سپین `#F7F2EA`؛ نرم اسلامي ګرېه نقش (۸ کونجه ستوری).
- **مخ:** سره پټۍ، شفاف بېل شوی انځور (نړېدلی څلی، قرآن پر رحل، بوټونه، کلاشینکوف، غاټول، کوترې)، دوه رنګه عنوان (نړېدلي تور، څلي سور)، فرعي عنوان او ټولوونکی.
- **عطف:** سور، سپین عنوان، فرعي عنوان، ټولوونکی، د لوګو ځای.
- **شا:** د نقل نښه، عنوان، د آل عمران ۱۶۹ آیت، لنډه پېژندنه، کم رنګه انځور، او سور بکس (لوګو، خپرندویه ټولنه، دوه QR).

### فایلونه
- `nredali-tsali-v2.psd`: **بشپړ د سمون وړ** (۴۲ لایې په ۵ ګروپونو کې): ۱۵ Text layers (قمره، شهرزاد)، ۱۵ Vector shape layers (عنوان، پټۍ، بکسونه، دایرې، Gradient fills)، Layer masks، Drop shadow effect، Blend modes، Photoshop guides، 300 ppi
- `nredali-tsali-v2-editable-psd+fonts.zip`: همدا PSD + فونټونه + `لارښود-README.txt`
- `nredali-tsali-v2-print.pdf`، `.png`، `.jpg` (300 dpi)
- `nredali-tsali-v2-guides.png`
- `-front-A5.jpg`، `-back-A5.jpg`، `-spine.png`، `-mockup.jpg`
- `layers/`
- `scenes/scene-fallen-pillar-fixed.*`: سم شوی پرېوتی څلی (یو سر مات، بل سر هوار بنسټ)
- `scenes/hero-cutout-transparent.png`

### د نورو کتابونو لپاره
`work/build_cover_v2.py` په `work/spec.json` کې دا کیلي لولي: `palette` (رنګونه)، `hero` (انځور)، `out_html`، او متنونه. د نوي کتاب لپاره یوازې نوی spec، نوی انځور او نوی رنګ ورکړئ.
```
python3 work/build_cover_v2.py
COVER=cover-v2.html PDF=output/v2/nredali-tsali-v2-print.pdf node work/render_cover.js output/v2/nredali-tsali-v2.png 300
```

### د سمون وړ PSD بیا جوړول
```
cd work/psd && npm install && cd ../..
bash work/psd/make_psd_v2.sh
```
`render_elements.js` هر عنصر بېل رنډر او اندازه کوي؛ `build_psd_v2.js` (ag-psd) له هغو څخه Text، Shape، Mask او Effect لایې جوړوي.
عنوان Vector shape دی، ځکه ثمانیه فونټ ړ، ې، څ نه لري.
