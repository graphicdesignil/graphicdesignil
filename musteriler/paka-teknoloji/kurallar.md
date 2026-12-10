# Paka Teknoloji · Müşteri Kuralları

> Bu dosya müşterinin değişmez kurallarıdır. Tüm ekip her işte önce bunu okur.
> Yeni bir kural öğrenildiği anda buraya eklenir; tarih ve kaynak da yazılır.

## Künye
- **Sektör:** BT altyapı hizmetleri (bulut sunucu, fiziksel/sanal sunucu, colocation, yedekleme, siber güvenlik, network, lisanslama)
- **Kanallar:** Instagram/LinkedIn feed (4:5, blog postları), e-posta (mailing)

## Hazır varlıklar
- `varliklar/paka-logo-beyaz.png`: Müşterinin orijinal dosyası (350×121, şeffaf, beyaz). Altıgen "P" sembolü + "PAKA" + altında "TEKNOLOJİ". Yalnızca koyu/mavi zeminde kullanılır.

## Hazır şablonlar
- `sablon/mailing/mailing.html`: Hizmet tanıtım mailing şablonu (1200×2400 @2x; fontlar ve logo içinde). İlk kullanım 2026-12-08.
- `sablon/carousel/slaytlar.html`: 6 slaytlık kaydırmalı post şablonu (1080×1350; sayfa no, "Kaydırın" ipucu, slaytlar arası kesintisiz ışık çizgisi; `render.js` ile PNG). İlk kullanım: NemesIIS duyurusu, 2026-12-10.

## Marka kimliği
- **Font:** **Montserrat.** _(Kaynak: kullanıcı, 2026-12-08, mailing işi)_
- **Logo:** Beyaz logo, sol altta, zeminin en açık (elektrik mavisi) bölümünde. _(Referans posttan gözlem)_
- **Renkler (referans posttan gözlem):** Gece lacivert (~#06122E / #0A1A3F) → elektrik/kraliyet mavisi (~#1E5BFF / #2F6BFF). Vurgu: neon mavi ışık (~#3FA9FF), çok az sıcak turuncu parlama.
- **Görsel dil:** Gece, koyu lacivert atmosfer; cam (glassmorphism) bulut, sunucu kuleleri, parlayan veri akışı çizgileri, cam küp içinde ince çizgili ikonlar (bulut, kalkan-kilit, dişli, sunucu, grafik). Gerçekçi 3B render hissi.
- **Etiket/rozet:** Mavi çerçeveli, içi koyu, yuvarlatılmış hap (pill) kutu; içinde geniş harf aralıklı, kalın, mavi büyük harf (ör. "BLOG").
- **Başlık:** Beyaz, kalın (Bold/ExtraBold), sola dayalı, 2 satır, sol üstte.

## Dil ve ton
- **Hitap:** Siz (kurumsal, resmî ve nazik). _(Mail metninden)_
- **Ton:** Kurumsal, güven veren, çözüm odaklı.
- **İmza:** "Saygılarımızla, Paka Teknoloji"

## ❌ Asla yapılmayacaklar
-

## ❌ (ek)
- İstenmeyen ek format üretme: "post" denirse yalnızca post hazırlanır; mailing vb. ancak açıkça istenirse yapılır. _(Kaynak: kullanıcı, 2026-12-10)_

## ✅ Mutlaka yapılacaklar
- Rakamsal öğeler (puan, istatistik) dev boyutta kullanılmaz; başlıkla dengeli, ölçülü boyutta olur. _(Kaynak: kullanıcı, 2026-12-10, NemesIIS postundaki 9,8)_
- Montserrat kullan.
- **Mailing görseli ölçüsü: 1200 × 2400 px** (600 × 1200 @2x). Aşağı çok uzayan mailing istenmiyor. _(Kaynak: kullanıcı, 2026-12-08)_



## Geçmiş geri bildirimler
| Tarih | İş | Müşterinin söylediği | Çıkarılan kural |
|---|---|---|---|
| 2026-12-08 | Hizmet tanıtım mailing'i | "Çalışma boyutunu daha kısa yapabilir miyiz, çok aşağı doğru iniyor. 1200×2400 px daha uygun olabilir." | Mailing görselleri 1200 × 2400 px |
| 2026-12-10 | NemesIIS kaydırmalı post | "Post olarak belirttiklerimi sadece post olarak hazırla, mailing dersem yaparsın." | Yalnızca istenen format üretilir |
| 2026-12-10 | NemesIIS kaydırmalı post | "Bazı rakamsal öğeleri çok büyük kullanmışsın, onları düzeltirsin." "Daha profesyonel hazırla." | Rakamlar ölçülü boyutta; AI görsellerle daha profesyonel görünüm |
