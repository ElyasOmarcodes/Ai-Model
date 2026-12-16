#!/bin/bash
# Builds the fully editable PSD of cover v2 (text layers, vector shapes, effects, groups, guides).
# Needs: node, playwright (pre-installed), `npm install` in this folder (ag-psd, pngjs).
set -e
cd "$(dirname "$0")/../.."
python3 work/build_cover_v2.py
COVER=cover-v2.html node work/render_cover.js output/v2/nredali-tsali-v2.png 300
COVER=cover-v2.html node work/render_cover.js output/v2/layers/guides.png 300 guides 1
node work/psd/render_elements.js cover/cover-v2.html work/psd/.elements
node work/psd/build_psd_v2.js work/psd/.elements output/v2/nredali-tsali-v2.png output/v2/layers/guides.png output/v2/nredali-tsali-v2.psd
