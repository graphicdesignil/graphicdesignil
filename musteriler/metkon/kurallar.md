# Metkon · Müşteri Kuralları

> Bu dosya müşterinin değişmez kurallarıdır. Tüm ekip her işte önce bunu okur.
> Yeni bir kural öğrenildiği anda buraya eklenir; tarih ve kaynak da yazılır.

## Künye
- **Sektör:** Metalografi ve numune hazırlama ekipmanları (kesme, kalıplama, taşlama/parlatma makineleri ve sarf malzemeleri). B2B, laboratuvarlara satış.
- **Hedef kitle:** Laboratuvar yöneticileri, malzeme/kalite mühendisleri, jeologlar (petrografi), havacılık ve otomotiv QA ekipleri.
- **Kanallar:** Sosyal medya feed'i (LinkedIn / Instagram), 1:1 kare.
- **İletişim kişisi ve onay süreci:** _(henüz bilinmiyor, sorulacak)_

## Hazır varlıklar
- `varliklar/metkon-logo-renkli.svg|.pdf|.png`: Açık zemin için. Çalışma dosyasından vektör olarak çıkarıldı.
- `varliklar/metkon-logo-beyaz.svg|.pdf|.png`: Koyu ya da fotoğraflı zemin için.
- `varliklar/fonts/`: Mic 32 New Stencil (Bold, Bold Italic, Italic, Light, Light Italic) ve Mic 32 New Rounded (Light, Light It, Italic, Bold, Bold It). **Git'e gönderilmez** (ticari lisans, depo açık). Her yeni oturumda kullanıcıdan yeniden istenir.
  - **Eksik fontlar:** Mic 32 New Rounded **Regular** ve **Medium**. Bunlar gelene kadar Medium yerine gövdede Light, vurguda Bold kullanılır.
  - **Teknik not:** Chromium, Stencil OTF'yi PDF'e Type 3 olarak gömüyor ve Illustrator bunu düzenlenebilir font olarak tanımıyor. Bu yüzden üretimde `Mic32NewStencil-Bold-TT.ttf` adlı TrueType kopyası kullanılır. Kopyayı `projeler/metkon-yeni-yil-2027/gorsel/otf2ttf.py` üretir, kopya da git dışındadır.
- Kaynak çalışma dosyası: `metkon ekim.ai` (Illustrator 30.8, 8 artboard, her biri 1080 × 1080 pt). Boyutu büyük olduğu için depoda yok.

## Üretim kuralları
_(Kaynak: kullanıcı, 2026-12-11)_
- **Kaynak içerik:** Müşteri, işlerin bilgilerini yapay zekâyla hazırladığı PDF'ler olarak gönderir. Bu PDF'ler tasarım değil, yalnızca bilgi kaynağıdır. Bilgiler alınır ve kullanıcının referans işlerindeki tasarım diliyle yeniden tasarlanır.
- **Format:** Bütün işler **kare** hazırlanır (1080 × 1080 pt artboard, 2000 × 2000 px teslim).
- **Renk çeşitliliği:** Tasarımlar farklı zemin renkleriyle üretilir: koyu (siyah), açık (beyaz / açık gri), **lacivert**, **koyu turkuaz**, **kırmızı**. Kırmızı çerçeve, Stencil başlık ve logo her renkte sabit kalır.
  - Carousel'de karelerin farklı renkte olması **zorunlu değil**. Bütün kareler tek renk de olabilir. Renk kurgusu içeriğe göre seçilir. _(Kaynak: kullanıcı, 2026-12-11)_
- **Teslim dosyası:** Kullanıcının düzenleyebileceği **.ai ve .pdf**. Metinler yazı olarak (outline edilmeden), vektörler vektör olarak kalır. Fontlar gömülür.
- **Görsel kaynağı:** Stock görsel gerekirse Magnific'te aranır. Ekip, aranacak görseli anahtar kelime ve tarifle kullanıcıya bildirir, kullanıcı indirip gönderir. Ekip görseli kendisi indirmez. Yapay zekâ ile görsel üretmek gerekirse önce kullanıcıya sorulur. _(Kaynak: kullanıcı, 2026-12-11)_
- **Fontlar:** Yalnızca Mic 32 New Stencil ve Mic 32 New Rounded ailesi kullanılır. Başka font kullanılmaz.

## Marka kimliği
_(Kaynak: kullanıcının örnek işleri ve `metkon ekim.ai` çalışma dosyası, 2026-12-11. Değerler dosyadan okundu.)_

### Renkler (kesin)
| Renk | HEX | Kullanım |
|---|---|---|
| Tasarım kırmızısı | `#F20000` | Başlıklar, çerçeve çizgileri, kırmızı bloklar, oklar, etiketler |
| Logo kırmızısı | `#EC1C24` | **Yalnızca logoda.** Grafikteki "final" değeri gibi küçük vurgularda da geçiyor. |
| Antrasit | `#3A3D49` | Tablo hücreleri, logodaki gri noktalar ve slogan |
| Siyah | `#000000` / `#1D1D1B` | Açık zeminde metin |
| Beyaz | `#FFFFFF` | Koyu zeminde metin |
| Açık gri | `#DADADA` | Tablonun veri sütunu |
| Bej / hardal | `#DAD4C7` / `#E9C46B` | Yalnızca grafik çubuklarında |
| Koyu turkuaz | ≈ `#0E5A5A` – `#1F7A78` | Zemin seçeneği. Fotoğraf turkuaz tonla renklendirilir (duotone). (Sertlik tablosu duyurusu) |
| Açık gri zemin | ≈ `#B4B4B4` | Ürün karelerinde düz zemin, üzerinde koyu gri küre deseni |
| Lacivert | `#0B1A3A` | Zemin seçeneği (ilk kez yeni yıl 2027 carousel'inde kullanıldı) |

### Yazı tipleri (kesin)
- **Başlık:** **Mic 32 New Stencil Bold.** Başlıklarda, kapak başlığında, 01/02/03 numaralarında ve "SCAN HERE" yazısında kullanılır.
- **Gövde:** **Mic 32 New Rounded.** Metinde Medium, alt başlıkta Bold, tablo metninde Light, grafik açıklamalarında Light Italic kullanılır.
- Hiçbir yerde başka font kullanılmaz. Çalışma dosyasında bir notta Myriad Pro kalmış, bu bir hata. Yerine Mic 32 kullanılır.

### Punto ölçeği
1080 pt artboard ölçüsüdür. Parantez içi değerler 2000 px teslim boyutunun karşılığıdır (× 1,852).
| Öğe | Font | Punto |
|---|---|---|
| Sözlük terimi (GRAIN SIZE) | Stencil Bold | 110 pt (≈204 px) |
| Ana başlık | Stencil Bold | 67 pt (≈124 px) |
| Kapak / fotoğraflı kare başlığı | Stencil Bold | 55 pt (≈102 px) |
| #metkondictionary etiketi | Stencil Bold, beyaz (referans görselde Stencil) | 43 pt (≈80 px) |
| Adım numarası (01–03) | Stencil Bold | 38 pt |
| Kart / adım alt başlığı | Rounded Bold | 34–35 pt |
| Gövde metni, ürün hapı | Rounded Medium / Regular | 29 pt (≈54 px) |
| Tablo metni, grafik açıklaması | Rounded Light / Bold, Light Italic | 26 pt (≈48 px) |
| Ok altı kısa not | Rounded Medium | 21 pt |

### Izgara ve ölçüler (1080 pt artboard)
- **Kırmızı çerçeve:** 8 pt kalınlığında `#F20000` çizgi. Standart kutu x 64 → 991, y 107 → 927. Sol kenar boşluğu 64 pt (%5,9).
- **Kırmızı dikey blok (kapaklarda):** Sol kenara yapışık, yaklaşık 40 × 130 pt, y 94 → 223. Başlıkla aynı hizada durur.
- **#metkondictionary etiketi:** x 64 → 458, y 0 → 79. Üst kenara yapışıktır.
- **Logo:** x ≈118 → 456, y ≈963 → 1037 (yaklaşık 340 pt genişlik). Her zaman sol altta.
- **Format:** 1080 × 1080 pt'de tasarlanıp 2000 × 2000 px'e çıkarılır.

### Logo
Noktalı küre sembolü + "metkon" + "Technology behind Specimen" sloganı. Koyu zeminde beyaz versiyon, açık zeminde renkli versiyon (kırmızı ve antrasit küre, kırmızı yazı, antrasit slogan) kullanılır.

## Tasarım sistemi (imza öğeler)
1. **Kırmızı çerçeve çizgisi:** İçeriği L ya da köşe biçiminde sarar, bir ucu tuval kenarından taşar.
2. **~~Carousel'ler kesintisiz (panoramik) tasarlanır~~ (İPTAL, 2026-12-11).** Kullanıcı: "şu dolaşan çizgiden vazgeç artık hepsinde kullanmayacağız onu". Kırmızı çizgi artık kareden kareye geçmez. Her kare kendi içinde tamamlanır: kırmızı çerçeve çizgisi (8 pt) o karenin içinde başlar ve biter, şablonun kendi köşe/L biçimini kullanır. Carousel'lerde kareler ayrı artboard olarak tasarlanır; panoramik dosya üretilmez. _(Eski kural: ince kesit serisinde çizgi 1. kareden 2. ve 3. kareye kesintisiz uzanıyordu; yeni yıl 2027, app note SPC-028-026 ve Lack of Fusion işleri bu eski kuralla yapıldı.)_
3. **Kırmızı dikey blok:** Kapak karelerinde başlığın solunda durur.
4. **Yarı saydam beyaz nokta deseni:** Logodaki küreden türer. Fotoğraflı karelerde sağ tarafta yer alır.
5. **Açık gri küre deseni:** Beyaz zeminli karelerde sağ üstten taşan filigran.
6. **Numaralı daireler (01–03):** Stencil font. Koyu zeminde beyaz daire ve kırmızı rakam, açık zeminde kırmızı daire ve beyaz rakam. Adımlar dikey kırmızı çizgiyle birbirine bağlanır.
7. **Siyah hap (pill) etiket:** Ürün model adı için. Beyaz, büyük harf.
8. **Yarı saydam kırmızı, yuvarlak köşeli kartlar:** Koyu fotoğraf üzerinde.
9. **"SCAN HERE >>>" QR rozeti:** Sağ altta, yalnızca serinin son karesinde.
10. **Tablo:** Kırmızı (ürün) | antrasit (özellik) | açık gri (süre/veri), üç sütun.
11. **Ölçeksiz grafiklerde** "Illustration not to scale" notu küçük puntoyla eklenir.

## Fotoğraf dili
- Makro kaya/mineral dokuları, çoğu zaman siyah-beyaza yakın, düşük doygunluk. Metnin okunması için koyu ya da açık gradyan uygulanır.
- Havacılık işlerinde koyu, sıcak tonlu türbin/motor görselleri.
- Ürün fotoğrafı (ör. VELOX 102-JR) gri, bulanık laboratuvar zemininde, çerçevenin içine yerleştirilmiş.
- Dekupe ürün fotoğrafı çoğu zaman kırmızı çerçeveyi kırar, çerçevenin önüne taşar. Bu derinlik hissi veren bir imza öğe.

## Dil ve ton
- **Dil:** İngilizce.
- **Ton:** Teknik, net, kendinden emin. Abartı yok, sayılarla konuşur (µm, mm, dakika).
- **Başlık kalıbı:** 1–2 satır, kısa cümleler, **nokta ile biter.** Ör. "One workflow. Three purpose-built stages." / "Verified on real samples."
- Okura "your lab" diye doğrudan seslenir.
- Ürün adları her zaman BÜYÜK HARF ve tam model koduyla yazılır (GEOCUT 302-S, FORCIPOL-TS, VELOX 102-JR…). **Model adları ve teknik değerler asla uydurulmaz, müşteriden teyit alınır.**

## İçerik serileri ve şablonlar

### ⭐ STANDART ŞABLON (beyaz zemin) — Velox.ai örneği
_(Kaynak: kullanıcı, 2026-12-11: "bu örnek çalışma standart olarak bu şablonu kullanıyoruz." Dosya: Velox.ai, 2 artboard, 1080×1080 pt. Görüntüler: `referanslar/metkon-standart-sablon-eloprep-sozluk-1.png`, `-2.png`.)_
Kullanıcı "standart şablon" dediğinde bu düzen kullanılır. Grain Size düzeninden farkları: **üstte kırmızı #metkondictionary sekmesi YOK**; yerine sol kenarda kırmızı dikey blok ve iki satırlı kırmızı Stencil başlık var.
- **Zemin:** Beyaz. Sağdan taşan açık gri küre filigranı (büyük elips noktalar).
- **Kırmızı dikey blok:** Sol kenara yapışık, x 0 → 39, y 23 → 152 (başlık bloğu yüksekliğinde).
- **Başlık:** x 62'den başlar. 1. satır (üst/kicker) Stencil Bold 49 pt kırmızı #F20000, y ≈ 33–90 (ör. "Metallography Dictionary – Term of the Day:"). 2. satır Stencil Bold 64,6 pt kırmızı, y ≈ 92–167 (ör. "ELECTROLYTIC POLISHING"). Ya da iki satırın ikisi de 64,6 pt başlık ("Metkon Sample / Preparation Solutions"). Başlık karışık ya da büyük harf olabilir.
- **Gövde:** Rounded Medium 32 pt siyah, x 62, satır aralığı ≈ 33 pt, y 175'ten başlar. (Medium elimizde yok → Rounded Bold daha hafif görünmesi için gerekirse Light ile denge; kural: gövde Light/Bold, bkz. fontlar.)
- **Çerçeve:** 8 pt #F20000. Sağ dikey x 991, y 107 → 927; alt yatay y 927, x 64 → 991 (L). Başlık metni çerçevenin üstüne/soluna taşar, çerçeveye bağlı değildir.
- **Görseller:** Gerçek ürün ve laboratuvar fotoğrafları (metkon.com). Ana ürün dekupe ve büyük, sağ altta, çerçevenin altından/sağından taşar (ör. x 362 → 1070, y 517 → 1000). Solda küçük fotoğraflar dikey sütun (≈266 pt genişlik, aralarında ince beyaz boşluk), ya da üstte 3'lü fotoğraf sırası + altta geniş fotoğraf.
- **Fayda sütunları:** 3 kısa fayda, ortalı, Rounded Regular 22 pt siyah, aralarında ince dikey gri ayırıcı.
- **Logo:** Renkli, sol alt. **Son kare:** Application Note indirme ikonu sağ altta (kırmızı), altında "Application Note".

### #metkondictionary — STANDART ŞABLON
_(Kaynak: kullanıcı, 2026-12-11: "bu şablon standart, genelde bu şekilde kullanıyorum.")_
Terim sözlüğü serisi. Tek kare, beyaz zemin. Yerleşim her seferinde aynıdır:
- **Sol üst:** Tuvalin üst kenarına yapışık kırmızı dikdörtgen etiket, içinde beyaz "#metkondictionary" (stencil font).
- **Başlık:** Terim BÜYÜK HARFLE, çok büyük, kırmızı, stencil font (ör. "GRAIN SIZE").
- **Altında:** 1–2 satırlık siyah tanım cümlesi (gövde fontu, kalın).
- **Orta alan:** Kavramı anlatan siyah-beyaz, çizgisel bir **karşılaştırma illüstrasyonu.** Ör. iki daire (Coarse · Low G → Fine · High G) arasında kırmızı ok ve okun altında kısa sonuç ("Higher strength & toughness"). Daire altı etiketlerde "·" ayırıcı kullanılır.
- **Çerçeve:** Sağda dikey kırmızı çizgi (sağ üstten), logonun üstünde yatay kırmızı çizgi; sağ alt köşede birleşir.
- **Arka plan:** Sağdan taşan açık gri küre deseni.
- **Logo:** Sol alt, renkli versiyon.
- Referans dosyalar: `referanslar/metkon-dictionary-grain-size-ai.png` (çalışma dosyasından alındı).
- **Çok kareli sözlük (carousel):** Kaynak birden çok sayfaysa her sayfa aynı şablonla bir kare olur. Her kare kendi çerçevesiyle tek başına tamamlanır (kareler arası dolaşan çizgi yok, bkz. imza öğe 2). Küre filigranı her karede tek bir büyük küre olarak sağdan taşar; metin ve illüstrasyon alanının arkası temiz kalır.
- **Fonetik yazım:** Mic 32'de IPA glifleri (ə ˈ ʒ ː) ve → oku yok. Fonetik satırlar çıkarılır, oklar vektör çizilir.
- ❓ Çalışma dosyasında daireler **çokgen tane sınırı çizimi** olarak yapılmış. Kullanıcının gönderdiği son hâlde ise **nokta dokusu** kullanılmış. Hangisinin güncel olduğu kullanıcıya sorulacak.

### Tek kare ürün tanıtımı
Açık gri düz zemin ve hafif küre deseni. Sol üstte kırmızı blok ile soru-cevap başlığı ("Hardened Steel? Challenge Accepted."). Altında ürün adı **siyah, Stencil, büyük**. Arka planı temizlenmiş ürün fotoğrafı sağda durur ve çerçeveden taşar.

### Duyuru karesi
Ürün renkli zemin fotoğrafı üzerinde dekupe edilmiş hâlde durur ve çerçeveden taşar. Kırmızı Stencil başlık, beyaz alt başlık (Rounded Medium) ve 3 maddelik liste (Rounded Light) kullanılır. Örnek: "New Hardness Conversion Table is Live!" (DUROLINE-M, koyu turkuaz).

### Özel gün kareleri
Metalografik bir görüntü özel güne uyarlanır (ör. dendrit yapısından yılbaşı ağacı). Sol üstte büyük kırmızı kutu içinde beyaz Stencil mesaj yer alır. Kırmızı çerçeve ve renkli logo standart kalır.

### Application Note (uygulama notu) postları
_(Kaynak: kullanıcı, 2026-12-11. Referans: `referanslar/metkon-app-note-fren-diski-kolaj.jpg`)_
- İndirme çağrısı için QR yerine **indirme ikonu + "Application Note"** yazısı kullanılır. İkon sağ altta, çerçeve köşesinin hemen dışında durur. Kırmızı çerçevenin sağ dikey çizgisi ikonun içine iner, ikon çizginin devamı gibi okunur.
- İkon: `varliklar/application-note-indir-ikonu.png`. Kırmızı tepsi, aşağı ok ve üstte yuvarlak köşeli kısa bir çubuk. PNG dosyasındaki yazı Myriad fontunda. Tasarımda ikon vektör olarak yeniden çizilir, "Application Note" yazısı **Mic 32 New Rounded Bold** ile yazılır (referans postta da böyle).
- Tek kare app note düzeni: açık zemin, kırmızı Stencil başlık, siyah açıklama, altında fotoğraf kolajı (makine, kesim, numuneler, mikroyapı). Fotoğraflar arasında ince beyaz boşluk var.
- Fotoğraflar müşterinin PDF'inden ya da metkon.com'dan alınır.

### Carousel (kaydırmalı) seriler
Örnekler 2–3 karelik kampanyalar hâlinde:
- **Kapak karesi:** Büyük stencil başlık + kısa alt metin + güçlü fotoğraf.
- **İç kareler:** Adım adım süreç, tablo, kart veya veri grafiği.
- **Son kare:** Kanıt/destek mesajı + "SCAN HERE" QR rozeti.

## ❌ Asla yapılmayacaklar
- Logonun yerini değiştirmek (sol alt dışında bir yere koymak).
- Ürün model adı veya teknik değer uydurmak.

## ✅ Mutlaka yapılacaklar
- Her karede kırmızı çerçeve çizgisi veya kırmızı blok gibi en az bir kırmızı yapı öğesi bulunur.
- Zemine göre doğru logo versiyonu (koyu zeminde beyaz, açık zeminde renkli) kullanılır.

## Geçmiş geri bildirimler
| Tarih | İş | Müşterinin söylediği | Çıkarılan kural |
|---|---|---|---|
| 2026-12-11 | Yeni yıl 2027 carousel, revizyon 1 | "Kapak tasarımı için daha yaratıcı bir uygulama yapmalısın." | Kapak ve özel gün karelerinde düz tipografi ve desen yetmez. Metalografiyle konuyu birleştiren yaratıcı bir görsel fikir aranır (ör. yılbaşı postundaki dendrit ağaç). |
| 2026-12-11 | #metkondictionary "Grain Size" | "Bu şablon standart, genelde bu şekilde kullanıyorum." | #metkondictionary yerleşimi sabit şablondur (yukarıda). |
| 2026-12-11 | Carousel işleri (genel) | "Şu dolaşan çizgiden vazgeç, artık hepsinde kullanmayacağız onu." | Kareler arası kesintisiz (panoramik) kırmızı çizgi kullanılmaz. Her kare kendi çerçevesiyle tamamlanır (imza öğe 2).

## Referans işler
| Dosya | Seri | Kare | İçerik |
|---|---|---|---|
| `referanslar/metkon-ince-kesit-1-kapak.jpg` | İnce kesit (petrografi) | 1/3 | Kapak: kırmızı stencil başlık, makro kaya fotoğrafı, nokta deseni |
| `referanslar/metkon-ince-kesit-2-is-akisi-adimlar.jpg` | İnce kesit | 2/3 | 01–03 süreç adımları, siyah hap ürün etiketleri |
| `referanslar/metkon-ince-kesit-3-dogrulama-grafik-qr.jpg` | İnce kesit | 3/3 | Kalınlık azalma bar grafiği (1,9 mm → 80 µm → 25–50 µm) + QR |
| `referanslar/metkon-otomasyon-1-kapak-velox-urun.jpg` | Otomasyon seviyeleri | 1/2 | VELOX 102-JR ürün fotoğrafı, kırmızı blok başlık |
| `referanslar/metkon-otomasyon-2-karsilastirma-tablosu.jpg` | Otomasyon seviyeleri | 2/2 | 3 satırlık ürün / özellik / süre tablosu |
| `referanslar/metkon-havacilik-1-uygulama-kartlari.jpg` | Havacılık | 1/2 | 3 kırmızı kart (01–03), türbin fotoğrafı |
| `referanslar/metkon-havacilik-2-destek-qr.jpg` | Havacılık | 2/2 | Laboratuvar ve servis desteği kartları + QR |
| `referanslar/metkon-dictionary-grain-size-ai.png` | #metkondictionary | tek | Standart sözlük şablonu |
| `referanslar/metkon-urun-servocut-602-ax-r-acik-gri.jpg` | Ürün | tek | Açık gri zemin, dekupe ürün, siyah Stencil ürün adı |
| `referanslar/metkon-ozel-gun-yilbasi-dendrit-agac.jpg` | Özel gün | tek | Dendrit ağaç fotoğrafı, kırmızı kutuda mesaj |
| `referanslar/metkon-yeni-yil-2027-carousel-serit.png` | Ajans işi: Yeni yıl 2027 | 4 kare | Kapakta numune kalıbı yılbaşı süsü olarak kullanıldı, kurdele panoramik çizgiye dönüşüyor. Zemin sırası koyu, açık, lacivert, kırmızı. Şablon: `sablon/panoramik-carousel/` |
| `referanslar/metkon-app-note-spc-028-026-carousel-serit.png` | Ajans işi: Application Note SPC-028-026 | 6 kare | Bütün kareler koyu. Kapakta çizgi OES spektrumuna dönüşüyor, sonda indirme ikonunda bitiyor. Sertlik ve süre aralıkları yatay ölçek çubuklarıyla anlatıldı. Kaynak: `projeler/` (geçici) |
| `referanslar/metkon-dictionary-lack-of-fusion-carousel-serit.png` | Ajans işi: #metkondictionary Lack of Fusion | 5 kare | Açık zeminli standart sözlük şablonu carousel olarak uygulandı. Çizgi kareler arasında zikzak yapıyor, son karede adımlara iniyor. Kaynak: `projeler/` (geçici) |
| `referanslar/metkon-blog-trends-2027-onizleme.png` | Ajans işi: Blog "7 metallography trends 2027" | 4 kare | 10 sayfalık taslak 4 kareye sığdırıldı. Lacivert zemin, AI ile üretilmiş uyumlu fotoğraflar (aynı lacivert→kırmızı ışık), her karede kendi L çerçevesi (dolaşan çizgi yok), trend başına çizgisel ikon, son karede QR. |
| `referanslar/metkon-app-note-fren-diski-kolaj.jpg` | Application note | tek | Açık zemin, fotoğraf kolajı, sağ altta indirme ikonu |
| `referanslar/metkon-duyuru-sertlik-tablosu-koyu-turkuaz.jpg` | Duyuru | tek | Koyu turkuaz duotone zemin, ürün + ekran, maddeli liste |
