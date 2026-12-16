# د آل عمران ۱۶۹ آیت ګردې خطاطي — Vector (SVG) او PNG، بې له شالیده

د کارن له JPG (736×736) څخه په دقیق ډول Vector شوې. توري او ټکي نه دي بدل شوي؛ یوازې څنډې پاکې او صافې شوې دي.

## فایلونه (`output/`)
| فایل | څه شی |
|---|---|
| `ayah-169-roundel-black.svg` | اصلي Vector، تور، شفاف |
| `ayah-169-roundel-{white,gold,crimson}.svg` | سپین، طلايي (#B8892E)، سور (#9B1B20) |
| `ayah-169-roundel-black-8000px.png` | 8000×8000 شفاف PNG (د لوی چاپ لپاره) |
| `ayah-169-roundel-*-4000px.png` | 4000×4000 شفاف PNG په څلورو رنګونو |
| `preview-all-colours.jpg` | نندارتون |

SVG یوه لاره (path) ده چې `fill="currentColor"` لري: په Illustrator / Inkscape / Figma کې یې رنګ په یوه کلیک بدلېږي، او په هر اندازه بې له کیفیت له لاسه ورکولو کارېدای شي.

## بیا جوړول
```
python3 work/vectorize.py work/source-137145.jpg output/ayah-169-roundel.svg   # potrace ته اړتیا لري
node work/svg2png.js output/ayah-169-roundel-black.svg out.png 4000
```
