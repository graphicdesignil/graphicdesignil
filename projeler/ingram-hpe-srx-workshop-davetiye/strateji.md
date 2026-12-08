# Strateji · Ingram Micro × HPE · SRX Firewall Hands-on Workshop davetiyesi

Kaynaklar: `brief.md`, `musteriler/ingram/kurallar.md`, `referanslar/stil-rehberi.md`, `musteriler/ingram/referanslar/2026-ingram-ofis-ekip-post-1080.jpg`

## 1. Özet
Bayi ve iş ortaklarının network ve güvenlik mühendislerine şunu söylüyor: "Teoriyi bırakın, 16 Mart'ta SRX'i kendi elinizle kurun, koruyun ve izleyin. Kontenjan yalnızca 20 kişilik."

## 2. Hedef kitle
- **Kim:** Ingram bayilerinde çalışan network ve güvenlik mühendisleri. Varsayım: 25–45 yaş, sahada firewall kuran ve yöneten kişiler.
- **İhtiyaç:** Müşteriye satıp kuracakları ürünü gerçek senaryolarla denemek. Slayt değil, lab istiyorlar.
- **İtiraz:** "Yine bir ürün sunumu, bütün günüm gider." Cevabı görselde olmalı: dört sanal lab, gerçek senaryolar, kendi laptopunuz, 20 kişi.

**Ana mesaj:** Bir günde SRX'i uygulamalı öğrenin. Yer sınırlı, hemen yerinizi ayırtın.

## 3. Önerilen konsept: "Güvenli Hat"
**Fikir:** Görsel, bir ağ topolojisi şeması gibi kurulur. Soldan gelen mavi veri hatları, ortadaki dikey yeşil bir "firewall" çizgisinden geçer; geçen trafik düzenli ve mavi devam eder. Workshop'un söylediği şey (Configure. Secure. Monitor.) tek bir resimde görünür olur. Ingram'ın sağdaki kenar grafiği de bu hattın çıkış noktası gibi okunur.

**Atmosfer:** Koyu lacivert bir NOC/konsol ekranı hissi. İnce ızgara, düğüm noktaları, ince çizgiler. Fotoğraf, stok görsel ve üretim kredisi yok. Her şey HTML/CSS ve satır içi SVG ile kurulur:
- Izgara: `linear-gradient` ile 40 px aralık, beyaz %4 opaklık.
- Topoloji: SVG `line` ve `circle`. Düğümler 6 px, çizgiler 1.5 px. Sağ üst çeyrekte, başlığın arkasında %35–50 opaklıkta durur.
- İkonlar (takvim, saat, konum, laptop): 2 px çizgili SVG ikonlar. Emoji kullanılmaz.

**Neden işe yarar:** Mühendis kitlesi şemayı "bizim dilimiz" diye okur. Koyu zemin feed'de kurumsal mavi-beyaz postlardan ayrışır. Kurumsallığı ise Inter tipografi, sıkı ızgara ve Ingram kenar grafiği korur.

**Ajans imzası:** Stil rehberindeki "yarı saydam dev rakam" burada dev bir **"20"** olur. CTA bandının üstünde, yeşil kontur ve %10 opaklıkla durur.

## 4. Renk ve tipografi
| Rol | Renk | Kullanım |
|---|---|---|
| Zemin | `#0B1622` | Tüm alan, yaklaşık %70 |
| Ingram mavisi | `#0078BC` / `#2376BC` | Kenar grafiği (mavi kalır, değişmez), topoloji hatları, slogan çipi çerçeveleri. Yaklaşık %20 |
| Açık mavi | `#4DAEF8` | Küçük vurgular ve ikonlar (koyu zeminde okunurluk için) |
| HPE yeşili | `#01A982` | Başlığın 2. satırı, firewall çizgisi, "20" vurgusu, CTA butonu. Yaklaşık %10 |
| Metin | `#FFFFFF` / `#C9D6E3` | Başlık / gövde |
| CTA bandı | `#000000` | Kuraldaki siyah alt bant. Üstünde 2 px yeşil çizgi |

- **Kontrast:** Yeşil zeminde yaklaşık 6:1, `#0078BC` zeminde yaklaşık 3.8:1. Bu yüzden `#0078BC` küçük metinde kullanılmaz, sadece grafik ve büyük öğelerde kullanılır.
- **Font:** Yalnızca Inter (`araclar/fonts/inter/inter.css`). Başlık ExtraBold 800, slogan SemiBold 600, bilgiler Bold 700, gövde Regular 400.
- **Logolar:** Koyu zeminde HPE'nin "HP" kısmı `#FFFFFF`, "E" `#01A982` olur. SVG'de `path` fill'i değiştirilir. Ingram logosu, örnek ekip postundaki gibi beyaz kullanılır. Bunun için mavi PNG'ye `filter: brightness(0) invert(1)` uygulanır.

## 5. 1080×1080 yerleşim (1080 birim; kaynak 2160'ta ×2)
Kenar grafiği x 999–1080 arasında, tam yükseklikte (55×736 oranı, yaklaşık 81 px genişlik). Saydam boşluklarından zemin görünür. İçerik alanı x 64–940.

| Sıra | y | Öğe | Ölçü |
|---|---|---|---|
| 1 | 56–100 | **Logolar yan yana:** Ingram (beyaz), 1 px dikey ayraç (%30 beyaz), HPE. Aynı görsel ağırlıkta. | Ingram h 40, HPE h 38 |
| 2 | 170–330 | **Başlık:** "HPE SRX Firewall" beyaz / "Hands-on Workshop" yeşil | 72 px, 800, satır aralığı 1.05 |
| 3 | 360–440 | **Slogan:** "Configure." "Secure." "Monitor." üç ayrı çipte (mavi çerçeve). Altında "Experience SRX in Action!" | 26 px, 600 |
| 4 | 470–580 | **Gövde:** 2. paragraf tam metin | 21 px, 400, `#C9D6E3`, maks. 780 px genişlik |
| 5 | 620–720 | **Bilgi satırı (3 sütun, ikonlu):** 16 March 2027 · 09:00–16:00 · Ingram Micro Türkiye Office, Istanbul | 26 px, 700, ikonlar `#4DAEF8` |
| 6 | 750–810 | **Laptop notu** (laptop ikonu ile, tam cümle) | 19 px, 400 |
| 7 | 870–1080 | **Siyah CTA bandı.** Solda "Places are limited to" (22 px) ve altında **"20 participants!"** (56 px, yeşil "20"). Sağda yeşil buton: "Reserve your spot today!" ve ok. | Buton h 64, 22 px, 700, metin `#0B1622` |

Topoloji grafiği x 560–990, y 120–600 aralığında, metnin arkasında kalır. Çizgiler kenar grafiğine doğru akar.

## 6. Uzun paragraflar: karar
- **Görselde tam:** 2. paragraf ("Guided by the Ingram Micro technical team… four virtual lab exercises based on real-world security scenarios."). Kitlenin itirazına doğrudan cevap veren somut içerik bu.
- **Görselde yok, post açıklamasına tam olarak gider:** 1. paragraf ("We invite you to join…") ve kapanış cümlesinin ilk kısmı ("Go beyond theory, experience real-world security scenarios, and strengthen your technical expertise.").
- **Görselde CTA olur:** "Reserve your spot today!" ayrı bir cümle, birebir kullanılır.
- Görseldeki her ifade müşteri metniyle harfi harfine aynıdır. Kısaltma yok, sadece seçim ve hiyerarşi var.
- **Post açıklaması:** Müşteri metninin tamamı, orijinal sırasıyla ve emojileriyle. Emojiler açıklamada kalabilir, görselde kullanılmaz.

## 7. Kanal notları
- **Kare post:** 1080×1080 JPG/PNG. 2160'ta render edilir, 1080'e küçültülür. Varsayım: LinkedIn ve Instagram. Kayıt linki ya da QR yok, gelirse CTA bandına eklenir.

## Ajans Başkanı'na notlar
- Kurallarda "logolar üstte beyaz şeritte, Ingram sol üst, partner sağ üst" diye bir çıkarım var (teyit bekliyor). Yeni kural "yan yana" ve konsept koyu zemin. Bu yüzden logolar beyaz şerit olmadan, koyu zeminde yan yana duruyor. Çelişki varsa müşteriye sorulmalı.
- Ingram logosunun beyaz kullanımı örnek ekip postuna dayanıyor. Ayrı bir beyaz logo dosyası yok, CSS filtresiyle yapılacak.
