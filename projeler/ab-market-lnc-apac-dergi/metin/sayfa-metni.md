# Sayfa metni · AB Market × LNC APAC dergi tam sayfa

Okunanlar: `../brief.md`, `../strateji.md`, `musteriler/ab-market/kurallar.md`, `referanslar/stil-rehberi.md`.
Font: Jost (Futura yerine). İnç işareti için düz tırnak (") kullanılır; ″ Jost'ta yok.
Karakter sayıları boşluk ve noktalama dahildir.

---

## 1. Başlık (sabit, değişmez)

**Kontrol Artık Tamamen Sizde.**

Kontrol: "Artık" ile "Tamamen" arasında boşluk var, sonda nokta var, cümle düzeni (tamamı büyük harf değil). 28 karakter.

---

## 2. Ürün adı satırları

Satır 1: **LNC APAC Serisi** (15 karakter · lacivert)
Satır 2: **CNC Kontrolör** (13 karakter · logo kırmızısı)

---

## 3. Üç özellik (ikon + kısa başlık + tek satır açıklama)

Açıklamalar sayfada iki kısa satıra bölünür; önerilen bölme noktası `/` ile gösterildi (`/` sayfaya basılmaz).

### Özellik 1 · Eksen kapasitesi

| | Kısa başlık | Açıklama | Karakter |
|---|---|---|---|
| **A (önerilen)** | Geniş Eksen / Desteği | 2 eksen pulse, / 32 eksene kadar destek. | 38 |
| B | Yüksek / Performans | 2 eksen pulse, / 32 eksene kadar destek. | 38 |

Neden A: "Yüksek performans" brief'teki onaylı verilerle kanıtlanamayan genel bir ifade; "Geniş Eksen Desteği" ise doğrudan altındaki rakama dayanıyor.

### Özellik 2 · Bağlantı / protokoller

| | Kısa başlık | Açıklama | Karakter |
|---|---|---|---|
| **A (önerilen)** | Esnek / Entegrasyon | MECHATROLINK-II, RTEX, / EtherCAT desteği. | 40 |
| B | Esnek / Entegrasyon | MECHATROLINK-II, RTEX, / EtherCAT ve pulse/step. | 46 |

Neden A: 40 karakter sınırına sığıyor ve üç ağ protokolü tek bakışta okunuyor. B, "pulse/step" bilgisini de taşıyor ama sınırı 6 karakter aşıyor; tasarımda yer varsa B kullanılabilir. Not: "pulse" bilgisi Özellik 1'de zaten geçiyor.

### Özellik 3 · Özel arayüz

| | Kısa başlık | Açıklama | Karakter |
|---|---|---|---|
| **A (önerilen)** | Size Özel / Arayüz | Ekranı QUI Designer ile / siz tasarlayın. | 39 |
| B | Size Özel / Arayüz | QUI Designer ile / sürükle-bırak ekran. | 37 |

Neden A: Başlıktaki "Sizde" vaadini "siz tasarlayın" ile doğrudan tekrar ediyor. "DLL ile PC'den kontrol" bilgisi 40 karaktere sığmadığı için iki seçenekte de yok; gerekirse küçük punto bir dipnot olarak eklenebilir: "DLL ile PC'den kontrol." (23 karakter).

### Önerilen set (tasarıma gidecek hâli)

| # | Kısa başlık | Açıklama |
|---|---|---|
| 1 | Geniş Eksen Desteği | 2 eksen pulse, 32 eksene kadar destek. |
| 2 | Esnek Entegrasyon | MECHATROLINK-II, RTEX, EtherCAT desteği. |
| 3 | Size Özel Arayüz | Ekranı QUI Designer ile siz tasarlayın. |

Yazım notları: "MECHATROLINK-II" tamamen büyük harf ve tireli; "EtherCAT" büyük E, sonu büyük CAT; "RTEX" tamamen büyük harf; "QUI Designer" (QUI büyük, Designer büyük D). Satır kırılırken "MECHATROLINK-II" tireden bölünmez (yazılımda bölünmez tire veya tireleme kapalı).

---

## 4. Alt bant metni

**www.abmarketotomasyon.com**

Tamamı küçük harf, "http://" yok, sonda nokta yok. 25 karakter. QR aynı adrese gider. Telefon yok. "LNC Türkiye Çözüm Ortağı" ifadesi kullanılmıyor.

---

## 5. Destek satırı (opsiyonel, başlık/ürün adı altında)

| | Metin | Kelime | Karakter |
|---|---|---|---|
| **A (önerilen)** | Tezgâhınızın beynini siz şekillendirin. | 4 | 39 |
| B | Linux tabanlı, 10.4" dokunmatik ekranlı kontrolör. | 6 | 50 |
| C | Kapalı sisteme değil, kendi tercihinize bağlı kalın. | 7 | 52 |

Neden A: Stratejinin tek cümlesinden geliyor, "siz" hitabını sürdürüyor ve yeni teknik iddia içermiyor. Sayfa sade kalsın diye destek satırı hiç kullanılmayabilir; başlık tek başına yeterli. B kullanılırsa inç işareti düz tırnak (") olmalı.

İsteğe bağlı ürün notu (stratejideki ince çizgiyle ekrana bağlanan küçük etiket): **10.4" dokunmatik ekran** (22 karakter).
