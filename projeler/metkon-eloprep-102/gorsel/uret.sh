#!/usr/bin/env bash
# Tam uretim: site gorselleri -> HTML -> PDF/PNG -> kare PDF'leri + .ai + onizleme + kontroller
set -euo pipefail
cd "$(dirname "$0")"
python3 otf2ttf.py
python3 hazirla.py
python3 build.py
node render.js
python3 split.py
python3 kontrol.py
