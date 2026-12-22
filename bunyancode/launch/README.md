# د بنیان کوډ پرانیستنه — Launch Carousel

| فایل | اندازه | چېرته |
|---|---|---|
| `output/png/01-launch … 11-contact` | 2160×2700 (4:5) | انسټاګرام / فېسبوک / لېنکډن کاروسېل — په همدې ترتیب پورته یې کړئ |
| `output/png/launch-banner-1920x1080` | 3840×2160 | وېب‌سایټ، فېسبوک، لېنکډن، یوټیوب |
| `output/png/launch-story-1080x1920` | 2160×3840 | سټوري (انسټاګرام، فېسبوک، واټساپ) |
| `output/jpg/` | همغه، JPG 95٪ | د چټک پورته کولو لپاره |

ترتیب: ۱ پرانیستنه (Swipe) ← ۲ د خدمتونو لنډیز ← ۳–۱۰ هر خدمت په تفصیل ← ۱۱ اړیکه.

- 3D انځورونه: Higgsfield (`images/*.jpg`، اصلي 4K په `images/raw/` کې، git ته نه دي ورکړل شوي)؛ پرامپټونه: `work/prompts.json`
- ډیزاین: `work/build.py` (HTML/CSS، د برانډ فونټونه، اصلي vector logo او icons) → `node work/render.js 2`
- متن بدلول: `SERVICES` په `work/build.py` کې، بیا دواړه کمانډونه.
