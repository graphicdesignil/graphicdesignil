# Strateji · AB Market × LNC APAC dergi tam sayfa

Okunanlar: `brief.md`, `musteriler/ab-market/kurallar.md`, `referanslar/stil-rehberi.md`, müşteri örneği (`2026-musteri-yapay-zeka-lnc-apac-dergi-ornegi.jpg`), reddedilen ajans versiyonlarının önizlemeleri (`onizleme/v1–v4.jpg`), `varliklar/urunler/lnc-apac/` içindeki 4 ürün.

**Tek cümle:** Makine imalatçısına şunu söylüyor: "Tezgâhınızın beynini siz şekillendirirsiniz. LNC APAC bunun altyapısını, AB Market de Türkiye'deki desteğini sağlar."

## 1. Hedef kitle içgörüsü
Takım tezgâhı üreticisi ve otomasyon mühendisi kontrolörü bir kez seçer, sonra yıllarca onunla yaşar. En büyük korkusu kapalı bir sisteme mahkûm olmak: kendi servo markasını bağlayamamak, ekranı kendi makinesine göre uyarlayamamak, sorun çıktığında muhatap bulamamak. Bu yüzden "Kontrol Artık Tamamen Sizde." bir slogan olmaktan çok somut bir vaat. Sayfa bu vaadin üç kanıtını göstermeli.

## 2. Konumlandırma
LNC teknolojiyi, AB Market erişimi ve desteği sağlıyor. Sayfa iki markayı eşit ağırlıkta ama farklı görevlerde gösterir: üst bantta LNC ürünün sahibi olarak, alt bantta AB Market muhatap olarak (telefon, web, QR). Alt banttaki logonun yanına tek satır önerisi: "LNC Türkiye Çözüm Ortağı". *Varsayım: Bu ifade brief'teki amaçtan türetildi, müşteri onayı gerekiyor.*

## 3. Ton
**Kendinden emin:** "32 eksene kadar kontrol." gibi. "Üstün performans sunar!" gibi değil.
**Teknik ve net:** Protokol adları üreticinin yazdığı gibi yazılır (EtherCAT, RTEX, MECHATROLINK-II). "Gelişmiş bağlantı seçenekleri" gibi genel ifadeler kullanılmaz.
**Sakin ve kurumsal:** Ünlem, kıvılcım, "devrim" gibi abartılar yok. Boşluk, ölçü ve hizalama ile güven veriliyor.

## 4. Kreatif konsept: "Kontrol Hattı"
**Fikir:** Logodaki sarı→kırmızı gradyan, sayfanın üst bandından ürünün altındaki ışığa kadar uzanan tek bir "kontrol hattı"na dönüşüyor ve okurun gözünü başlıktan ürüne, oradan da iletişim bilgisine taşıyor.

**Müşteri örneğinden nasıl ayrışıyoruz:** İskelet aynı kalıyor (üst logo bandı, başlık, tek ürün, 3 özellik, alt iletişim bandı). Uygulama farklı:
- Lacivert üst bant ve düz kırmızı çizgi yerine **beyaz üst bant + gradyan kontrol hattı**. Bu sayede LNC logosu orijinal renkleriyle, ters çevrilmeden kullanılabiliyor.
- Kıvılcım saçan freze, iki ürün ve uydurma ekran içeriği yerine **tek gerçek ürün**, sakin bir zemin ve yansıma kullanılıyor.
- Kırmızı kutulu ikonlar yerine **ince, gradyan çizgili ikonlar** kullanılıyor; kutu yok, dikey ayraçlar ince ve gri.
- Logo sağ altta ve büyük duruyor (müşteri kuralı). Örnekte logo sol alttaydı.
- Futura her yerde kullanılıyor. Başlık Futura Bold, cümle düzeninde.

## 5. Öne çıkacak 3 özellik (6 maddeden)
| # | Kısa başlık (öneri) | Tek satır | Neden |
|---|---|---|---|
| 1 | Yüksek Performans | 2 eksen pulse, 32 eksene kadar destek. | Ölçülebilir bir kapasite. Mühendisin ilk baktığı rakam bu. |
| 2 | Esnek Entegrasyon | MECHATROLINK-II, RTEX, EtherCAT ve pulse/step. | Makine imalatçısının asıl itirazına cevap veriyor: "Kendi servomu bağlayabilir miyim?" |
| 3 | Size Özel Arayüz | QUI Designer ile sürükle-bırak ekran, DLL ile PC'den kontrol. | Başlıktaki "Sizde" vaadinin en doğrudan kanıtı. Üretici, ekranı kendi markasıyla tasarlıyor. |

Kalan üç madde (Linux/10.4" ekran, G/M kod + PLC + Motion Macro, 2 path) sayfaya eklenmiyor. İstenirse yalnızca "10.4" dokunmatik ekran" ifadesi, ürünün ekranına ince bir gradyan çizgiyle bağlanan küçük bir not olarak kullanılabilir. Metin yazarı başlıkları kesinleştirecek.

## 6. Görsel hiyerarşi ve kahraman ürün
**Okuma sırası:** başlık → ürün → "LNC APAC Serisi / CNC Kontrolör" → 3 özellik → iletişim bandı.
**Yaklaşık dikey yerleşim (280 mm net):** Üst bant 0–26 mm. Başlık ve ürün adı 36–80 mm, sola hizalı. Ürün 88–170 mm, ortada. Özellikler 182–232 mm. Alt bant 244–280 mm.

**Kahraman ürün: `lnc-apac-panel-gri-on.webp`**
- Koyu gri gövdesi açık zeminde en net silueti veriyor.
- Üstünde LNC logosu görünüyor, bu da marka bağını ürünün kendisinde kuruyor.
- Alttaki fiziksel tuş sırası ürünün endüstriyel olduğunu hemen gösteriyor.
- Turuncu ok tuşları, logo gradyanıyla doğal bir renk akrabalığı kuruyor.

**Elenenler:**
- *Beyaz panel:* Açık zeminde kayboluyor.
- *Lacivert panel:* LNC logosu görünmüyor ve petrol rengi paletin dışına çıkıyor.
- *Arka ünite:* Etiketleri bulanık. Kurala göre bu ürün büyütülmüyor.

**Çözünürlük:** Ürün yaklaşık 977 px genişliğinde. Bu nedenle ürünü en fazla **105 mm** genişliğe büyütüyoruz (≈ 236 dpi, ≥ 230 dpi sınırının içinde). Daha büyük bir kahraman ürün istenirse müşteriden yüksek çözünürlüklü dosya istenecek.
**Ekran:** Ekran siyah ve boş kalıyor; içine arayüz yerleştirilmiyor (birebir kullanım kuralı). Siyah, parlak ekranı zemindeki hafif yansıma ve ürünün altındaki yumuşak gölge taşıyacak.

## 7. Logo gradyanının kullanımı (sarı C2 M9 Y100 K0 → kırmızı C0 M99 Y97 K0, soldan sağa)
Gradyan sayfada tam üç yerde kullanılıyor, daha fazla değil:
1. **Kontrol hattı:** Üst bandın altında, taşma payından taşma payına uzanan 1,5 mm'lik yatay şerit. Müşteri örneğindeki kırmızı çizginin yerini alıyor.
2. **Ürün ışığı:** Ürünün tabanında, yansımanın üstünde ince ve yumuşak bir ışık çizgisi (v3'teki parlayan çizginin aydınlık versiyonu). Ürünün kendisine dokunmuyor.
3. **İkonlar:** 3 özellik ikonu yaklaşık 0,5 pt kontur ve gradyan dolgu ile çiziliyor.

Başlık, LNC lacivertinde (≈ #034A8A, koyu bir ton tercih edilebilir) yazılıyor. Ürün adının ikinci satırı ("CNC Kontrolör") kurala göre logo kırmızısıyla yazılıyor. Gövde metni AB Market grisinde (C45 M36 Y35 K1) veya bir tık koyusunda. Palet bunun dışına çıkmıyor.

## 8. Arka plan atmosferi
Aydınlık ve temiz bir CNC atölyesi fotoğrafı kullanılıyor: yüksek anahtar ışık, güçlü alan derinliği bulanıklığı, nötr-soğuk beyazlar. Fotoğraf yalnızca sayfanın üst üçte ikisinde görünüyor. Üzerine yukarıdan aşağı %55'ten %100'e çıkan beyaz bir örtü bindiriliyor; ürünün durduğu zemin saf beyaz, parlak bir yüzeye dönüşüyor (yansıma ve gölge serbest). Kıvılcım, freze yakın planı, robot kol, dijital ızgara ve mavi ton bindirmesi kullanılmıyor. Fotoğrafta okunur logo ya da başka bir marka görünmüyor. *Varsayım: Fotoğraf lisanslı stoktan seçilecek; kaynak brief'te açık. Yapay zeka ile üretilecekse yalnızca bulanık zemin için üretilir, üründe asla kullanılmaz; bu durumda maliyet onayı alınır.*

**Açık konular (brief'ten devam):** Futura font dosyası, telefon teyidi, "LNC Türkiye Çözüm Ortağı" ifadesinin onayı, yüksek çözünürlüklü ürün dosyası (isteğe bağlı), son tarih.
