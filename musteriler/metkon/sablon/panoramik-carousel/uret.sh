#!/usr/bin/env bash
# Tam uretim: HTML -> PDF/PNG -> kare PDF'leri + .ai   (tek varyant: VARYANT=A ./uret.sh)
set -euo pipefail
cd "$(dirname "$0")"
python3 otf2ttf.py
python3 gorsel_hazirla.py
python3 build.py
node render.js
python3 split.py
