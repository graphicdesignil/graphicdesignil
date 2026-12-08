# Sanat yönetmeni incelemesi 1 · AB Market × LNC APAC dergi tam sayfa

**Tarih:** 2026-12-08
**İncelenen:** `teslim/ab-market-lnc-apac-dergi-210x280.pdf`, `teslim/onizleme.jpg` (betik: `gorsel/uret_dergi_sayfasi.py`)
**Karar: REVİZYON.** Müşteri kurallarının hiçbiri ihlal edilmemiş, teknik dosya sağlam. Yön doğru ve müşteri örneğinden belirgin biçimde daha profesyonel. Ama "hatasız" beklentisini bozan bir görsel hata var, atmosfer de müşterinin istediği "parlak fabrika" hissini vermiyor. Tek tur, tek ajan: `grafik-tasarimci`.

## Teknik kontrol (geçti)
- Kutular: TrimBox 210 × 280 mm, BleedBox +5 mm, medya her yanda 12 mm. Kesim işaretleri 0,25 pt registration, kesimden 5–11 mm dışarıda, taşmaya girmiyor.
- `pdffonts`: font yok, tüm metin eğri.
- `pdfimages`: zemin 2598 × 3425 CMYK, 300 ppi. Ürün karosu 981 × 743 CMYK, 240 ppi (≈ 104 mm), brief'teki ≥ 230 dpi sınırının içinde.
- Renk uzayı: DeviceCMYK ve FOGRA39 ICC (AB logo gradyanı). RGB öğe yok. QR K100.
- Toplam mürekkep: ürün karosunda en fazla %317, zeminde %116. FOGRA39 için uygun. Dergi heatset rotatifte %300 sınırı istiyorsa ürün koyu alanları yeniden dönüştürülmeli. Dergiden teknik şartname istenmeli.
- Ürün birebir: karo, zemin örneklenip üstüne orijinal ürün pikselleri yapıştırılarak üretilmiş. Üründe değişiklik yok. Ekran boş. Ekrandaki ince parlama orijinal fotoğrafta da var.

## Kural kontrolü (kurallar.md, tek tek)
Dikey AB Market logosu sağ altta ve büyük, açık zeminde gri yazı, gradyan simge: tamam. LNC logosu sol üstte, orijinal renklerinde: tamam. Logo gradyanı 3 yerde tasarım öğesi olarak kullanılmış (kontrol hattı, ürün ışığı, ikonlar): tamam. Jost (onaylı) kullanılmış, başlık Bold ve cümle düzeninde: tamam. Yazım ve boşluk ("Kontrol Artık Tamamen Sizde.") ve teknik terimler (MECHATROLINK-II, RTEX, EtherCAT, QUI Designer): tamam. Telefon yok, web ve QR var: tamam. Gerçek ürün birebir kullanılmış: tamam. Ölçü, taşma, CMYK ve eğri: tamam. Palet logo ve LNC lacivertinin dışına çıkmıyor: tamam.

## Revizyon listesi (öncelik sırasıyla) · hepsi `grafik-tasarimci`

### 1. KRİTİK · Ürün ışık çizgisinin uçlarında beyaz "çubuk" kalıyor
**Sorun:** Ürün altındaki gradyan çizgi (satır ~484–491) `BEYAZ → SARI → KIRMIZI → BEYAZ` ile bitiyor. Beyaz opak olduğu için çizgi şeffaflaşmıyor, gri zeminin üstünde kenarı keskin beyaz bir çubukla bitiyor. Çizgi ürünün iki yanından ≈ 3,4 mm taşıyor. 800 dpi yakın planda net görünüyor, baskıda da görünür. "Hatasız" talebine doğrudan aykırı.
**Neden önemli:** Sayfanın odak noktasında, ürünün hemen altında bir üretim hatası gibi okunuyor.
**Düzeltme:** Çizgiyi ürün genişliğiyle sınırla (gx0 + 2 mm ile gx1 − 2 mm arası). Uçları beyazla değil saydamlıkla söndür: soft mask ya da raster ışığın içinde alfa rampası, uçlarda %0 → %100 opaklık, 6–8 mm. Alternatif olarak çizgiyi uçlarda keskin bitir ve gradyanı yalnızca SARI → KIRMIZI yap.

### 2. YÜKSEK · Fabrika atmosferi fazla soluk (Başkan gözlemi: doğru)
**Ölçüm:** Başlık arkası (36–80 mm, sol) ortalama luminans 245/255, sağ taraf 224. Görüntünün tamamı ≈ 200–255 aralığına sıkışmış. Robot hattı ve karoserler ürünün arkasında, %55 → %100 örtünün altında kalıyor. Yalnızca sağda hayalet gibi bir kol görünüyor. Müşteri örneğinde atmosfer net ve "parlak fabrika" diye okunuyor. Bizde "gri sis" diye okunuyor.
**Düzeltme (betik değerleri):**
- Genel aydınlatma `a = 1 - (1 - a) * 0.92` kaldırılsın (1.0).
- Blur `GaussianBlur(7)` değeri `4` olsun (alan derinliği kalsın, yapı okunsun).
- Üst örtü `rampa(yy, 40, 150, 0.40, 0.55)` yerine `rampa(yy, 40, 150, 0.15, 0.30)` kullanılsın. Beyaza geçiş `rampa(yy, 150, 200, …)` yerine `rampa(yy, 165, 205, 0.30, 1.0)` olsun.
- Başlık arkasındaki sol örtü (`sol`, 0.42) korunsun, gerekirse 0.50'ye çıkarılsın. Başlık kontrastı buna bağlı.
- Fotoğraf ≈ 20 mm yukarı kaydırılsın (`ofy` ≈ `px(14)`). Böylece robot/karoser hattı ≈ 90–170 mm bandına, ürünün iki yanına gelir. Parlak beyaz zemin ürünün altında kalır ve yansıma konseptiyle örtüşür.
- Hedef: 90–150 mm bandında ürün dışındaki alanda luminans aralığı ≈ 150–250. Başlık arkasında ise ≥ 225 ortalama korunmalı.
- Not: Strateji "robot kol yok" diyordu. Ancak kurallar.md'deki görsel dil (otomotiv hattı, robot kollar) ve derginin otomotiv odağı nedeniyle robotlu hat daha doğru seçim. Korunsun. Görüntüde marka ya da logo yok.

### 3. YÜKSEK · İkonlar küçük ve zayıf (Başkan gözlemi: doğru)
**Sorun:** İkon 11 mm, kontur ≈ 0,46 mm, iç çizgiler ≈ 0,37 mm. 63 mm'lik sütunda ve 12,5 pt SemiBold başlığın üstünde hafif kalıyor. C2 M9 Y100 sarısı beyazda kontrastı en düşük renk. Eksen ikonunun sol alt oku ve ağ ikonunun sol halkaları kayboluyor.
**Düzeltme:** `ikon_ciz(..., 11.0)` değeri `14.0` olsun. `w = 0.42` değeri `0.55` olsun (14 mm'de ≈ 0,77 mm), iç çizgilerde `w * 0.8` korunsun. Gradyan, ikon kutusunun ≈ %20 solundan başlasın (`linearGradient(x0 - 0.2*gen, …, x0 + gen, …)`): palet aynı kalır, ikonun görünen en açık ucu sarı-turuncuya kayar. Alternatif: gradyan yönü sol alttan sağ üste, çapraz. Başlık ve açıklama ikonun büyümesine göre aşağı kaydırılsın (bkz. madde 4).

### 4. ORTA · Özellikler ile alt bant arasındaki boşluk dengesi (Başkan gözlemi: kısmen doğru)
**Ölçüm:** Geometrik olarak eşit: ürün tabanı 181 → ikon 196 (15 mm), açıklama sonu ≈ 229 → alt çizgi 244 (15 mm). Ama üstteki boşluğu yansıma ve gölge doldurduğu için görsel olarak üst sıkışık, alt boş görünüyor.
**Düzeltme:** Madde 3 ile birlikte: `OZ_UST` 196 → 197, başlık `+20.5` → `+23.5`, açıklamalar `+27.5` / `+32` → `+30.5` / `+35`. Blok ≈ 233 mm'de biter, alt çizgiye ≈ 11 mm kalır. Dikey ayraçlar yeni bloğa göre uzatılsın (`OZ_UST + 1` ile `OZ_UST + 37` arası).

### 5. ORTA · Gövde metni baskı riski (Başkan gözlemi: boyut değil, renk asıl sorun)
**Sorun:** 9,6 pt Jost Regular dergi için sınırda ama kabul edilebilir. Asıl risk renk: `GRI_METIN` = C55 M46 Y44 K32. İnce ve küçük harfte 4 renkli gri, rotatif baskıda kayıt kaymasıyla bulanık ve renkli kenarlı çıkar. Ayraçlar (`GRI_CIZGI` C20 M15 Y15, 0,4 pt) ve alt çizgi için de aynı risk geçerli.
**Düzeltme:** Açıklamalar 10 pt Jost Medium (kural Book/Medium'a izin veriyor), renk tek kanal **K80** (C0 M0 Y0 K80). Ayraç ve alt çizgi tek kanal **K25**, 0,5 pt. Satır aralığı 4,5 → 4,7 mm.

### 6. DÜŞÜK · Sol hiza tutarsızlığı
**Sorun:** LNC logosu ve QR 12 mm'de, başlık ve ürün adı 14 mm'de (optik olarak ≈ 2,5 mm içeride), alt çizgi 10–200 mm. Üç farklı sol kenar var.
**Düzeltme:** `BASLIK_X` = 12.0 (Jost "K" yan boşluğu için gerekirse 11.6, optik hiza). Alt çizgi 12–198 mm olsun ki logo ve QR kenarlarıyla aynı hizaya gelsin.

## Başkanın sorusu: AB Market logosu iki kez
**Karar: kalsın.** kurallar.md'deki sayfa düzeni (üst bantta partner solda + AB Market sağda, altta iletişim bandında AB Market logosu) ve müşteri örneği bunu açıkça istiyor. Kaldırmak müşteri yönünden sapmak olur. Mevcut ölçek farkı (üstte 14 mm, altta 21 mm) doğru hiyerarşiyi kuruyor. Üstteki tanıtım, alttaki imza ve muhatap olarak okunuyor.

## İsteğe bağlı (zevk ve sonraki adım)
- Alt bantta web adresiyle logo arasında ≈ 60 mm boşluk var. Web 13 → 14 pt yapılabilir. İstenirse `metin-yazari`dan web adresinin üstüne kısa bir satır (ör. teknik doküman ve teklif için) alınabilir. Şart değil, sade hâli de doğru.
- Kahraman ürün sayfa genişliğinin ≈ %50'si. Müşteri örneğinde bu oran ≈ %70. Çözünürlük 105 mm'de sınırda. Müşteriden yüksek çözünürlüklü ürün dosyası alınırsa 130–140 mm'ye büyütmek sayfayı belirgin şekilde güçlendirir (Ajans Başkanı → müşteri).
- Arka plan yapay zeka ile üretilmiş (commit 05e6631). Kural ihlali değil, ürün değil zemin. Ancak stratejide "üretilecekse maliyet onayı alınır" notu vardı. Müşteriye zeminin üretim olduğu bilgisi verilsin (Ajans Başkanı).
- Dergiden TAC limiti ve teslim standardı (PDF/X-1a ya da X-4) teyit edilsin. Gerekirse ürün karosu %300'e göre yeniden dönüştürülür.

## Revizyon sonrası kontrol edilecekler
1. Işık çizgisi uçları 800 dpi'da gri zemin üstünde.
2. 90–150 mm bandında atmosfer okunurluğu ve başlık kontrastı.
3. İkonlar %100 ölçekte basılı A4 provasında.
4. `pdfinfo -box`, `pdffonts`, `pdfimages -list` sonuçları değişmemeli.
