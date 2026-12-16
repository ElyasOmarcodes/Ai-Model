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
