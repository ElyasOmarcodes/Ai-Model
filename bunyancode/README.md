# BunyanCode Technologies — Brand Kit v2.0

**Brand:** BunyanCode · **Company:** BunyanCode Technologies · **Short:** BC
**Slogan:** «محکم بنیاد، هوسا مدیریت» · English: *A solid foundation, effortless management.*

## Contents
| Folder | What |
|---|---|
| `logo/*.svg` | Clean vector logos (text converted to outlines — no fonts needed) |
| `logo/png/` | Transparent PNGs (horizontal 4000 px, mark/stacked 2000 px, app icons 1024 px) |
| `logo/favicon/` | favicon.ico, favicon.svg, PNG icons 16–512 px |
| `brand/BunyanCode-Brand-Guidelines.pdf` | 19-page brand book, English and Pashto |
| `brand/guidelines/` | Book source (HTML) + every page as PNG |
| `brand/assets/` | Business card (PNG + print PDF 91×61 mm with 3 mm bleed) and A4 letterhead (PNG + PDF) |
| `brand/patterns/` | "Bunyan wall" backgrounds from v1, optional |
| `blocks/` | The 3D blocks (WebP, transparent): the logo, the eight services, and all of them together |
| `social/` | Profile pictures, covers, posts, carousel, story, web images (SVG + PNG) |
| `launch/` | Launch carousel, banner, story, two A3 posters, ready captions |
| `brand/fonts/` | Sora, Manrope, JetBrains Mono, Vazirmatn (SIL OFL) |
| `work/` | Build scripts (regenerate everything) |

## Logo files
`bunyancode-{horizontal|horizontal-nodesc|stacked|mark}-{color|ondark|navy|white|black}.svg`, `bunyancode-appicon-{light|dark|green}.svg`

## Colours
| Name | HEX | RGB |
|---|---|---|
| Bunyan Green | `#009458` | 0 148 88 |
| Deep Navy | `#013543` | 1 53 67 |
| Code Mint | `#0FE8B3` | 15 232 179 |
| Deep Teal | `#0A5B6B` | 10 91 107 |
| Ink / Slate / Mist / Paper | `#0B1F26` `#5B6B70` `#D7E1DE` `#F4F7F6` | |

## Typography
Sora 700 (display and wordmark) · Manrope (text) · JetBrains Mono (code and labels) · Vazirmatn (Pashto, Dari and Arabic)

## Rebuild
```
python3 work/build_logo.py        # mark geometry -> work/geom.json
python3 work/build_lockups.py     # all logo SVGs
node work/export_png.js           # PNG + favicons
python3 work/stationery.py && node work/assets.js      # card, letterhead
python3 work/social.py && node work/social_png.js && node work/social_png.js 2
(cd launch && python3 work/build.py && node work/render.js 2)
python3 work/book.py && node work/book.js               # brand book, last: it shows the others
# only when a 3D scene changes (needs bpy, shapely, opencv):
python work/blocks.py OUT 1800 40 && python work/pack.py OUT
```
Contacts: `BunyanCodes@gmail.com` · `bunyan.codes` · `@BunyanCodes` on Facebook, Instagram, X, LinkedIn, YouTube and TikTok.
`Your Name` on the stationery is a placeholder.
Network icons (`work/networks.json`): Font Awesome Free, CC BY 4.0, https://fontawesome.com/license/free
