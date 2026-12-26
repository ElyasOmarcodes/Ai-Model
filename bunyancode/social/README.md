# BunyanCode — Social & Web Kit

هر ډیزاین په دوو بڼو دی:
- `svg/`: متن او لوګو vector دي (فونټ ته اړتیا نشته)، او درې‑بُعدي بلاکونه پکې د انځور په توګه ځای پر ځای دي.
- `png/`: د هر پلاتفارم سمه اندازه. `png@2x/`: دوه چنده کیفیت (Retina).

| فایل | اندازه | چېرته |
|---|---|---|
| `profile-navy` / `profile-light` / `profile-green` | 1080×1080 | د ټولو شبکو پروفایل (Facebook, Instagram, X, LinkedIn, YouTube, TikTok, WhatsApp, Telegram). ګردې کړکۍ ته هم سم دی |
| `facebook-cover` | 1640×624 | د فیسبوک پاڼې پوښ. مهم متن د موبایل په خوندي ساحه کې دی، او ښکته-چپ ګوټ د پروفایل تصویر لپاره خالي دی |
| `x-header` | 1500×500 | د X (ټویټر) سرپاڼه. ښکته-چپ ګوټ د پروفایل لپاره خالي دی |
| `linkedin-company-cover` | 1128×191 | د لینکډاین شرکت پاڼه |
| `linkedin-personal-cover` | 1584×396 | د لینکډاین شخصي پروفایل (د کارکوونکو لپاره) |
| `youtube-banner` | 2560×1440 | د یوټیوب بینر. ټول متن د 1546×423 خوندي ساحه کې دی |
| `website-hero` | 1920×1080 | د وېب‌سایټ لومړۍ برخه (Hero) |
| `website-og-image` | 1200×630 | کله چې د سایټ لینک شریکېږي (WhatsApp, Facebook, X, Telegram) |
| `website-services` | 1920×1200 | د سایټ د خدمتونو برخه (۸ خدمتونه، انګلیسي + پښتو) |
| `instagram-post-intro` | 1080×1080 | د معرفي پوسټ |
| `instagram-post-services` | 1080×1080 | ټول خدمتونه په یوه پوسټ کې |
| `carousel-00…08` | 1080×1350 | د خدمتونو کاروسېل په انګلیسي او پښتو: پوښ + ۸ خدمتونه |
| `instagram-story-services` | 1080×1920 | Story / Status (Instagram, Facebook, WhatsApp) |
| `email-signature-banner` | 600×200 | د برېښنالیک لاسلیک |

`preview-sheet.jpg`: د ټولو ډیزاینونو کتنه.

**بیا جوړول:** `python3 work/social.py && node work/social_png.js && node work/social_png.js 2`
(خدمتونه او وېب‌پته د `work/social.py` په سر کې بدلېږي؛ شعار او رنګونه په `work/theme.py` کې.)
وېب‌پته: `bunyan.codes`
