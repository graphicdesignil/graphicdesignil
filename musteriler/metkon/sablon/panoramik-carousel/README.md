# Metkon panoramik carousel şablonu

Kaynak: Yeni yıl 2027 carousel'i (2026-12-11). Teslim edilip onaylanan son hâlinin üretim betikleri.

- `build.py`: 4320 × 1080 pt'lik panoramik tuvali HTML/SVG olarak kurar. Kırmızı çizgi tek bir global yol olarak tanımlıdır ve kare sınırlarında hizası assert ile kontrol edilir.
- `render.js`: Playwright ile PDF ve PNG üretir.
- `split.py`: Sayfaları ayırır ve .ai kopyasını oluşturur (.ai = panoramik tek sayfalık PDF).
- `otf2ttf.py`: Stencil OTF'nin TrueType kopyasını üretir. Chromium aksi hâlde fontu Type 3 olarak gömer ve Illustrator onu düzenleyemez.
- `gorsel_hazirla.py`: Kapak fotoğrafı için yerel rötuş, kurdele rengi ve ön katman. Projeye özgüdür, örnek olarak duruyor.
- `uret.sh`: Hepsini sırayla çalıştırır.

Yeni projede: Bu klasörü `projeler/<proje>/gorsel/` altına kopyala, metinleri ve kare içeriklerini `build.py` içinde değiştir. Fontlar `musteriler/metkon/varliklar/fonts/` altında olmalı; git'te yoklar, kullanıcıdan istenir.

> ⚠️ 2026-12-11: Kullanıcı kareler arası dolaşan (panoramik) çizgiden vazgeçti. Bu şablon yalnızca üretim altyapısı (HTML → vektör PDF, TT font, bölme) için referanstır; kareler artık ayrı artboard ve kendi çerçeveleriyle tasarlanır.
