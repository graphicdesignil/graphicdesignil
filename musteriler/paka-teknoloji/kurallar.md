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
- `sablon/carousel/slaytlar.html`: 6 slaytlık kaydırmalı post şablonu, müşterinin post tasarım sistemine göre (1080×1350; AI sahne görseli + sol üst başlık + cam kartlar + sol alt sabit logo; `render.js` ile PNG). Görseller her işte yeniden üretilip `img/` klasörüne konur. İlk kullanım: NemesIIS duyurusu v2, 2026-12-10.

## Post tasarım sistemi (müşterinin kendi işlerinden, 2026-12-10)
_Kaynak: `referanslar/` altındaki 6 post. Yeni postlar bu sisteme göre yapılır._
- **Görsel:** Kadrajı tamamen dolduran, sinematik, fotogerçekçi AI sahnesi (kale, sunucu odası, ofis, 3B cam kalkan). Vektör/flat illüstrasyon değil. Gece lacivert atmosfer + mavi neon ışık; **turuncu (#FF8A1F civarı) ikincil vurgu** (ikon detayı, kalkan kenarı, saat halkası). Bir örnekte gündüz/açık gökyüzü versiyonu var (koyu lacivert başlıkla).
- **Alt bant:** Görsel, altta ~y 1050'den itibaren elektrik mavisine (#0074FD civarı) erir. Logo her zaman sol altta, sabit: x≈78, y≈1185, genişlik ≈270 px (1080 genişlikte).
- **Metin:** Sol üstte, sol kenar ≈78 px. Başlık Montserrat Bold, beyaz (veya kraliyet mavisi #1E6BFF), ~56–60 px, 2–3 satır. Alt başlık Montserrat Regular/Medium beyaz ~32–36 px.
- **Etiket:** Mavi çerçeveli hap, mavi metin ("BLOG" geniş harf aralıklı; seri adı ise normal aralık, ör. "Dijital Dünyanın Mitleri #01").
- **Bilgi kartları:** Cam (glassmorphism) yuvarlatılmış kartlar, ince mavi parlak kenar, solda çizgisel ikon (mavi + turuncu detay), beyaz 2 satır metin ~24 px. Dikey liste (sağda bağlantı çizgili) ya da 4'lü yatay sıra. Bazen etiketler sahnenin içine yerleşik.
- **Rakamlar:** Sahnenin içinde bir obje olarak (ör. 7/24 saat kadranı), dev tipografi olarak değil.
- **Sayfada metin az:** başlık + kısa alt başlık + en fazla 4–6 kısa kart.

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
