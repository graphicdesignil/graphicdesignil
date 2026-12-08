# Sanat yönetmeni incelemesi 2 · AB Market × LNC APAC dergi tam sayfa

**Tarih:** 2026-12-08
**İncelenen:** `teslim/ab-market-lnc-apac-dergi-210x280.pdf`, `teslim/onizleme.jpg` (13:54, PDF ile aynı üretimden)
**Karar: ONAY.** İnceleme 1'deki 6 maddenin hepsi uygulanmış. Yeni bir sorun çıkmadı. Müşteri kuralları yeniden kontrol edildi, ihlal yok.

## Madde madde kontrol

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| 1 | Işık çizgisi uçları | Tamam | 800 dpi'da iki uçta da çizgi ürün genişliği içinde kalıyor ve yumuşakça sönüyor. Beyaz çubuk ve keskin uç yok. |
| 2 | Arka plan atmosferi | Tamam | Genel aydınlatma kaldırılmış, blur 4, örtü 0.15→0.30 ve 165–205 mm'de beyaza geçiş, başlık arkası örtüsü 0.50, `ofy = px(14)`. Robot ve karoser hattı ürünün iki yanında net okunuyor. Sayfa artık "parlak fabrika" diye okunuyor. |
| 3 | İkonlar | Tamam | 14 mm, `w = 0.55`. Sarı uçlar turuncuya kaymış, üç ikon da beyazda okunuyor. |
| 4 | Boşluk dengesi | Tamam | `OZ_UST = 197`. Blok ≈ 232 mm'de bitiyor, alt çizgiye ≈ 12 mm kalıyor. Görsel denge oturmuş. |
| 5 | Gövde metni ve çizgiler | Tamam | Açıklamalar Jost Medium 10 pt, satır aralığı 4,7 mm. İçerik akışında `0 0 0 .8 k` (K80) ve `0 0 0 .25 K` (K25, 0,5 pt) var. Küçük metin ve çizgilerde dört renk kalmadı. |
| 6 | Sol hiza | Tamam | Başlık 12 mm (≈ 11,9 mm mürekkep), LNC logosu ≈ 12,5 mm, QR 12 mm. Alt çizgi 12–198 mm. |
| + | Web 14 pt | Tamam | Alt bandın orta boşluğu dengelenmiş. |

## Başlık okunurluğu
Atmosfer güçlendiği hâlde lacivert başlık (C100 M78 Y18 K22) açık gri çatı makaslarının üstünde net okunuyor. Sol örtü işini yapıyor. Ürün adı ve kırmızı "CNC Kontrolör" de net.

## Teknik
- `pdffonts`: font yok, metinler eğri.
- Kutular değişmemiş: Trim 210 × 280 mm, Bleed +5 mm, kesim işaretleri taşmanın dışında.
- `pdfimages`: zemin 300 ppi CMYK JPEG. Ürün karosu 240 ppi CMYK, kayıpsız Flate.
- Toplam mürekkep (TAC): ürün karosunda en fazla %300, zeminde en fazla %204. %300 sınırı tutuyor.
- Ürünün görünümü değişmemiş. TAC sınırı için yapılan yeniden ayrıştırma bir baskı renk dönüşümü, ürüne müdahale değil.

## Açık kalanlar (Ajans Başkanı, tasarımla ilgili değil)
- Müşteriye arka planın yapay zeka ile üretildiği bilgisi verilmeli (stratejideki not).
- Dergiden PDF standardı (X-1a/X-4) ve TAC teyidi istenmeli. Dosya %300'e göre hazır.
- İsteğe bağlı: yüksek çözünürlüklü ürün dosyası gelirse ürün 130–140 mm'ye büyütülebilir.
