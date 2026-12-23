# د هندوکش غږ: د اسعارو ورځنی لیست

پنځه ورژنونه، ټول په کوډ جوړ شوي (HTML/CSS، Python). اندازه: 2160×2700.

| ورژن | سبک |
|---|---|
| `1-glass-dark` | ستاسو اصلي جدول، په تیاره مایع شیشه کې |
| `2-glass-light` | روښانه مایع شیشه |
| `3-widgets` | د موبایل د ویجټونو په بڼه |
| `4-broadcast` | تلویزیوني خبري ګرافیک |
| `5-press` | ساده مطبوعاتي بڼه |

## هره ورځ

1. په `data.json` کې `day`، `date` (اختیاري) او نرخونه بدل کړئ.
2. `python3 build.py` (یا یوازې یو ورژن: `python3 build.py 1`)
3. انځورونه په `output/` کې دي (PNG او JPG).

## اړتیاوې

- Python: `numpy opencv-python-headless pillow segno`؛ Node: `playwright`
- د Modam فونټ (Regular, Bold, Black) په `fonts/` کې د `Modam-Regular.ttf`، `Modam-Bold.ttf`، `Modam-Black.ttf` په نومونو. دا تجارتي فونټ دی، نو په دې عامه ریپو کې نشته.
- بیرغونه: lipis/flag-icons (MIT)
