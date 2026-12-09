# Sekom · Müşteri Kuralları

> Bu dosya müşterinin değişmez kurallarıdır. Tüm ekip her işte önce bunu okur.

## Künye
- **Sektör:** Teknoloji
- **Seriler:** Fun Fact Friday (haftalık bilgi videosu)
- **Kanallar:** Instagram / LinkedIn feed (4:5)

## Hazır varlıklar ve şablon
- `varliklar/sekom-logo-beyaz.png`: Müşterinin orijinal dosyası (845×153). Videoda konumu left 321, top 1208,5; boyutu 438,6 × 79,4.
- `varliklar/redhat-logo-reverse.svg`: Red Hat resmi logosu, koyu zemin versiyonu (müşteriden, 2026-12-09).
- `varliklar/redhat-logo-standard.svg`: Red Hat resmi logosu, standart (siyah yazılı) versiyon, açık zemin için (müşteriden, 2026-12-09).
- `varliklar/sekom-logo-mavi.ai` (müşterinin orijinal dosyası) ve ondan dönüştürülen `sekom-logo-mavi.svg` ile `sekom-logo-mavi.png` (3525×633, şeffaf). Açık zeminde kullanılır. Renkleri: yazı #2B77BC, dalgalar #2F67B0 ve #214496. (müşteriden, 2026-12-09)
- `varliklar/funfact-rozet.png`: Müşterinin orijinal dosyası (270×284). Videoda konumu left 820,6, top 57,8; boyutu 193,2 × 203,2; dönüşüm merkezi 96,4 px / 98,2 px.
- Hazır şablon: `sablon/funfact-sahne.html` (ilk SMS videosunun son hali). Yeni videoya `projeler/<proje>/video/sahne.html` olarak kopyalanır. Logo ve rozet kodu aynen kalır; arka plan, metin ve illüstrasyonlar yeniden yapılır.

## Marka kimliği
- **Kurumsal font:** **Poppins.** Tüm metinlerde yalnızca Poppins kullanılır. _(Kaynak: kullanıcı, 2026-12-07)_
- **Logo:** Sembol ve "sekom" yazısı birlikte kullanılır. Koyu zeminde beyaz versiyon (`varliklar/sekom-logo-beyaz.png`), açık zeminde mavi orijinal versiyon (`varliklar/sekom-logo-mavi.svg`).

## Fun Fact Friday serisi · Standartlar
_(Kaynak: kullanıcı, 2026-12-07. Referans: `referanslar/funfact-03-nasa-birim-karisikligi.mp4`)_

**Sekom logosu ve Fun Fact Friday rozetinin kullanım oranı, konumu ve animasyon stili her videoda aynıdır. Değiştirilmez.**

| | Logo | FUN FACT FRIDAY rozeti |
|---|---|---|
| Konum | Alt orta | Sağ üst köşe |
| Boyut (1080 px genişlikte) | Yaklaşık 436 × 76 px (genişliğin %40'ı). Yazı alanı x 322–758, y 1210–1286. | Yaklaşık 195 × 185 px kare. Yazı alanı x 832–1006, y 70–226. |
| Kenar boşluğu | Alttan yaklaşık 64 px | Sağdan yaklaşık 65 px, üstten yaklaşık 55 px |
| Animasyon | Videonun ilk karesinden itibaren sabit, animasyonsuz | 0,2. sn'de merkezden 0'dan büyümeye başlar, 0,6 sn içinde tam boyuta ulaşır (yavaşlayarak: sine.out, taşma yok, opaklık geçişi yok), sonra sabit kalır |
| Not | **Logo videonun tamamında görünür kalır, hiçbir sahnede kaybolmaz.** Büyük illüstrasyonlar logonun arkasında kalır. _(Müşteri geri bildirimi, 2026-12-07)_ | Video boyunca görünür kalır |

**Rozet renkleri:** Lacivert ve mavi tonları (#1818A0, #2020B0, #3840D0). "FUN" ve "FRIDAY" beyaz, "FACT" turkuaz (#00F8F8). Sağ üstte beyaz ışın ikonu var.

## Video formatı (Fun Fact Friday)
- 1080 × 1350 (4:5), 30 fps, yaklaşık 15 sn, **sessiz** (ses parçası yok)
- **Arka plan:** Derin uzay mavisi gradyan; üst açık mavi (yaklaşık #5A98D1), alt gece mavisi (yaklaşık #091837). Üzerinde yıldız ve nebula dokusu var.
- **Her videonun arka planı yeni olmalı.** Referans videonun görüntüsü veya arka planı kullanılmaz; yalnızca stili örnek alınır. _(Müşteri geri bildirimi, 2026-12-07)_
- **Yapı:** 3 sahne. (1) Kancalı başlık cümlesi, (2) açıklama ve illüstrasyon, (3) sonuç ya da veri ve illüstrasyon.
- **Başlık:** Poppins Bold, beyaz, ortalı, 2–3 satır. Anahtar kelimeler turuncu (#E86030).
- **Gövde metni:** Poppins Regular, beyaz, ortalı, kısa (en fazla 2 satır).
- **Bilgi kutusu:** Turuncu (#F86808) çizgili, köşeleri yuvarlatılmış kutu. İçinde karşılaştırma ve ikon/ok var. Ölçüsü yaklaşık 820 × 200 px.
- **Metin animasyonu:** Satır satır, bulanıktan nete gelerek (blur-in ve fade) görünür. Çıkış da bulanıklaşarak olur.
- **İllüstrasyon:** Düz (flat) vektör stil, turuncu–mavi palet. Nesneler hafif hareket eder (yüzme, dönme, uçuş).
- **Geçişler:** Yumuşak. Elemanlar bulanıklaşıp kaybolur, yenileri büyüyerek ya da kayarak gelir.

## Sekom × Red Hat ortak paylaşımları
_(Kaynak: kullanıcı, 2026-12-09. Referans: `referanslar/redhat-openshift-virtualization-2027-post.jpg`)_

**Değişmez kurallar (kullanıcı, 2026-12-09):**
- **Logoların yeri ve büyüklüğü her çalışmada aynıdır.** 1080 × 1350 ölçüsünde referanstan ölçülen değerler şöyle: Sekom logosu x 76–432, y 1185–1248 (yaklaşık 356 × 63 px). Red Hat logosu x 699–1010, y 1176–1249 (yaklaşık 311 × 73 px). Yan boşluklar yaklaşık 70–76 px, alttan boşluk yaklaşık 100 px. İki logo aynı yatay hizadadır.
- **Renkler Red Hat paletine uyumlu olur.** Ana vurgu Red Hat kırmızısı #EE0000.
- **Koyu zeminli çalışmalarda** Sekom beyaz logosu ile Red Hat reverse (beyaz yazılı) logosu kullanılır: `varliklar/sekom-logo-beyaz.png`, `varliklar/redhat-logo-reverse.svg`.
- **Açık zeminli çalışmalarda** Sekom mavi orijinal logosu ile Red Hat standart (siyah yazılı) logosu kullanılır: `varliklar/sekom-logo-mavi.svg`, `varliklar/redhat-logo-standard.svg`.
- Red Hat logosu çizilmez, değiştirilmez; yalnızca bu resmi dosyalar kullanılır.
- İllüstrasyonlarda kırmızı şapka takan (fötr) figür kullanılabilir. Şapka figürün kıyafeti olarak durur; Red Hat logosundaki şapka çizimi ayrı bir ikon olarak kopyalanmaz. _(Kullanıcı, 2026-12-09)_

**Koyu stil referansındaki gözlemler:**
- Format 1080 × 1350 (4:5).
- Zemin neredeyse siyah lacivert (üst yaklaşık #060A15, alt #1C1D22), hafif perspektif ızgara ve kırmızı ışık parlaması.
- Başlık Poppins Bold, beyaz, sola hizalı, sol boşluk yaklaşık 75 px, üstten yaklaşık 130 px. Alt başlık Poppins Regular, 2 satır.
- Merkezde 3B izometrik teknoloji sahnesi, kırmızı neon halkalar, süreç adımlarını bağlayan kesikli kırmızı daire, küçük büyük harfli adım etiketleri.
- Sağ altta, logoların üstünde koyu kırmızı (yaklaşık #950407) yuvarlak köşeli vurgu kutusu; beyaz metin ve ince ok çizgisi.

## Kurumsal takvim işleri (köprü izin takvimi)
_(Kaynak: kullanıcı, 2026-12-09. Referans: `referanslar/2026-kopru-izin-takvimi.jpg`)_
- Hazır şablon: `sablon/kopru-izin-takvimi.html` (2027 takviminin son hali). Yeni yılda `projeler/<proje>/gorsel/takvim.html` olarak kopyalanır (font ve logo yolları bu konuma göre yazılı). Baştaki `AYAR` nesnesinde yıl, işaretli günler ve sayaçlar değiştirilir. Vektör PDF Playwright `page.pdf()` ile alınır ve AI olarak da teslim edilir.
- Bayram sayacında aynı güne denk gelen bayramlar bir kez sayılır (2027'de 19 Mayıs + Kurban Bayramı 4. günü). _(Kullanıcı, 2026-12-09)_
- Her yıl geçen yılın formatında hazırlanır. Ölçü 1356 × 2000, beyaz zemin.
- Sol üst köşede açık mavi–lila dalga bandı vardır (#95ACD8, #8A97CC tonları). Mavi Sekom logosu üstte ortalıdır. Başlıkta "2026 Yılı" Bold, "Köprü İzin Takvimi" Medium ağırlıktadır; renk lacivert #104F9F.
- 3 × 4 ay ızgarası kullanılır. Ay başlıkları lacivert (#0E4FA1) bant üzerinde beyaz Bold büyük harftir. Gün kısaltmaları Pt Sa Ça Pe Cu Ct Pa şeklindedir. Hafta içi günler gri, Ct ve Pa günleri mavi yazılır.
- **Renk anlamları:** Resmi ve dini bayramlar açık mavi (#039BDE), köprü izinleri koyu lacivert. Yarım gün arife + köprü olan hücreler çapraz bölünür: sol yarısı lacivert (köprü), sağ yarısı açık mavi (arife). Ardışık günler yuvarlak köşeli tek bir şerit olarak birleşir.
- En altta ince gri çizgi ve iki ikonlu sayaç bulunur: "X Gün / Resmi ve Dini Bayram Sayısı" (açık mavi) ve "X Gün / Planlanan Köprü İzin Gün Sayısı" (lacivert).

## Teslim formatı
- Kullanıcı düzenleme yapabilmek için işleri **vektörel AI** dosyası olarak istiyor (PDF ve PNG önizleme de verilir). PSD yerine AI tercih edilir. _(Kullanıcı, 2026-12-09)_

## Dil ve ton
- Meraklı, eğlenceli, bilgilendirici. Kısa cümleler.

## ❌ Asla yapılmayacaklar
- Poppins dışında yazı tipi kullanmak.
- Logo ya da rozetin yerini, boyutunu veya animasyonunu değiştirmek.
- Logoyu herhangi bir sahnede gizlemek, soldurmak ya da üstünü kapatmak.
- Referans videonun görsellerini (arka plan, illüstrasyon) yeni videoda tekrar kullanmak.
- Hareketli öğeleri metne değecek kadar oynatmak. Öğelerle metin arasında her zaman boşluk kalmalı.
- İllüstrasyonları logoya çok yaklaştırmak. Arada rahat bir boşluk bırakılmalı.
- Tarih gibi ikincil bilgileri kutu ya da büyük puntoyla vurgulamak. Vurgu yalnızca ana mesaja yapılır.

## ✅ Mutlaka yapılacaklar
- Her Fun Fact Friday videosunda logo ve rozet referanstaki gibi kullanılır.

## Geçmiş geri bildirimler
| Tarih | İş | Müşterinin söylediği | Çıkarılan kural |
|---|---|---|---|
| 2026-12-07 | İlk SMS v1 | Arka plan NASA videosuyla aynı olmuş, sadece stili örnek alınmalı | Her videoda yeni arka plan |
| 2026-12-07 | İlk SMS v1 | İlk sahnedeki mesaj kutucukları daha görünür olabilir | Dekoratif öğeler soluk kalmamalı, net görünmeli |
| 2026-12-07 | İlk SMS v1 | Telefon bir tık küçük olmalı, logoya çok yaklaşıyor | İllüstrasyonlarla logo arasında rahat boşluk |
| 2026-12-07 | İlk SMS v1 | "3 Aralık 1992" daha ufak olmalı, vurgulamaya gerek yok | İkincil bilgiler vurgulanmaz |
| 2026-12-07 | İlk SMS v1 | İkonlar yukarı hareket edince yazıya değiyor | Hareketli öğeler metne değmez |
| 2026-12-07 | İlk SMS v1 | Son sahnede logo kaybolmuş, logo hep kalmalı | Logo videonun tamamında görünür |
| 2026-12-07 | İlk SMS v1 | Dilek cümlesi daha küçük; "2027'ye daha güçlü bağlantılarla" daha büyük ve kalın olmalı | Kapanışta en büyük ve kalın metin son dilek/çağrı cümlesidir |
