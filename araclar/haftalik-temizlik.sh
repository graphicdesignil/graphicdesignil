#!/usr/bin/env bash
# Haftalık depo temizliği.
#
# Siler: projeler/ altındaki her şey (brief, metin, video, teslim dosyaları).
# Korur: CLAUDE.md, .claude/ (ekip), musteriler/ (kurallar, varlıklar, şablonlar,
#        referanslar), referanslar/, araclar/.
#
# Silinen dosyalar Git geçmişinden de çıkar: main, mevcut dosyalardan oluşan tek
# bir commit'e indirilir ve zorla gönderilir. Bu işlem GERİ ALINAMAZ.
# Kullanıcı gerekli dosyaları hafta içinde kendisi indirir.
#
# Kullanım: araclar/haftalik-temizlik.sh [--gonderme]
#   --gonderme : her şeyi yerelde yapar ama GitHub'a göndermez (deneme için)

set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

GONDER=1
[ "${1:-}" = "--gonderme" ] && GONDER=0

git fetch -q origin main
git checkout -q -B main origin/main

ONCE=$(du -sh .git | cut -f1)
SILINEN=$(find projeler -mindepth 1 -maxdepth 1 ! -name .gitkeep | wc -l)

find projeler -mindepth 1 -maxdepth 1 ! -name .gitkeep -exec rm -rf {} +
mkdir -p projeler && touch projeler/.gitkeep

TARIH=$(TZ=Europe/Istanbul date +%Y-%m-%d)
git checkout -q --orphan temizlik
git add -A
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "Haftalık temizlik ($TARIH)

projeler/ boşaltıldı ($SILINEN klasör) ve Git geçmişi sıfırlandı.
Ekip, müşteri kuralları, varlıklar, şablonlar ve araçlar korundu."
git branch -q -D main
git branch -q -m main

if [ "$GONDER" = 1 ]; then
  git push -q --force origin main
  # Eski geçmişi tutan diğer branch'leri de sil (varsayılan branch silinemez, o zaman uyarı verir).
  for b in $(git ls-remote --heads origin | awk '{print $2}' | sed 's#refs/heads/##' | grep -v '^main$' || true); do
    git push -q origin --delete "$b" || echo "UYARI: '$b' silinemedi (varsayılan branch olabilir)."
  done
fi

git reflog expire --expire=now --all && git gc -q --prune=now
echo "Silinen proje klasörü: $SILINEN | .git önce: $ONCE, sonra: $(du -sh .git | cut -f1) | Gönderildi: $GONDER"
