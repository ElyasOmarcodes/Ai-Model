# BunyanCode Technologies — Brand Kit v1.0

**Brand:** BunyanCode · **Company:** BunyanCode Technologies · **Short:** BC
**Tagline:** *Engineering solid software.* · Pashto: «محکم بنیاد، هوسا سبا» (a solid foundation, an easy tomorrow)

## Contents
| Folder | What |
|---|---|
| `logo/*.svg` | Clean vector logos (text converted to outlines — no fonts needed) |
| `logo/png/` | Transparent PNGs (horizontal 4000 px, mark/stacked 2000 px, app icons 1024 px) |
| `logo/favicon/` | favicon.ico, favicon.svg, PNG icons 16–512 px |
| `brand/BunyanCode-Brand-Guidelines.pdf` | 17-page brand book (story, values, logo, colour, type, misuse, applications) |
| `brand/guidelines/` | Book source (HTML) + every page as PNG |
| `brand/assets/` | LinkedIn/X cover 1584×396, profile, 1080 post, business card (PNG + print PDF 91×61 mm with 3 mm bleed) |
| `brand/patterns/` | "Bunyan wall" backgrounds (navy / light / green) |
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
node work/book.js                 # guidelines PDF + pages
node work/assets.js               # social + business card
```
Contacts: `BunyanCodes@gmail.com` · `bunyan.codes` · `@BunyanCodes` on Facebook, Instagram, X, LinkedIn, YouTube and TikTok.
`Your Name` on the stationery is a placeholder.
Network icons (`work/networks.json`): Font Awesome Free, CC BY 4.0, https://fontawesome.com/license/free
