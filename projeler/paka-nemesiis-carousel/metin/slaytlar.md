# Slayt metinleri · Paka Teknoloji · NemesIIS kaydırmalı post

> Kaynaklar: `../brief.md` (onaylı slayt planı ve müşteri metni), `musteriler/paka-teknoloji/kurallar.md`, `referanslar/stil-rehberi.md`
> Kural: Tüm bilgiler müşteri metninden kısaltıldı. Yeni iddia, rakam veya bilgi eklenmedi. Tarih, CVE numarası, CVSS puanı ve ürün adları metindeki gibi yazıldı.
> Yazım: "NemesIIS" (iki büyük I), "CVSS 9,8/10" (virgüllü), "PAKA Teknoloji", ".NET Framework", "ASP.NET".
> Karakter sayıları boşluklar dahildir (tasarımcı için).

**Önerilen (işaretli) seçenekler her slaytta ★ ile gösterildi. Tasarımcı ★ olanları kullanır.**

---

## Slayt 1 · Kapak

| Alan | Metin | Karakter |
|---|---|---|
| Etiket | KRİTİK GÜVENLİK DUYURUSU | 24 |
| Başlık (satır 1) | NemesIIS | 8 |
| Başlık (satır 2) | (CVE-2026-142748) | 17 |
| Gövde | IIS üzerinde çalışan klasik ASP.NET uygulamalarını etkileyen kritik güvenlik açığı | 82 |
| Kaydırma ipucu | ★ Kaydırın → | 11 |

Kaydırma ipucu seçenekleri (sağ altta, küçük, mavi):
1. ★ **Kaydırın →** (en kısa ve "siz" diline uygun; uyarı tonunu bozmuyor)
2. Detaylar için kaydırın →
3. Ne yapmalı? Kaydırın →
4. Adımlar için kaydırın →
5. Devamı →

---

## Slayt 2 · Ne oldu?

| Alan | Metin | Karakter |
|---|---|---|
| Etiket | NE OLDU? | 8 |
| Başlık | ★ Microsoft güvenlik güncellemelerini yayımladı | 46 |
| Gövde | Microsoft, 8 Aralık 2026 tarihinde, IIS üzerinde çalışan klasik ASP.NET uygulamalarını etkileyen kritik açığa yönelik güvenlik güncellemeleri yayımladı. | 150 |

Vurgu önerisi: "8 Aralık 2026" ayrı bir küçük tarih bloğu olarak da kullanılabilir.

Başlık seçenekleri:
1. ★ Microsoft güvenlik güncellemelerini yayımladı (olayı doğrudan, metindeki fiille söylüyor)
2. 8 Aralık 2026: Güncellemeler yayımlandı
3. Klasik ASP.NET uygulamaları risk altında
4. IIS sunucularında kritik açık
5. Güvenlik güncellemeleri yayımlandı

---

## Slayt 3 · Risk

| Alan | Metin | Karakter |
|---|---|---|
| Etiket | RİSK DÜZEYİ | 11 |
| Büyük rakam (infografik) | 9,8/10 | 6 |
| Rakam altı küçük yazı | CVSS risk puanı | 15 |
| Başlık | ★ Kimlik doğrulaması gerekmeden uzaktan kod çalıştırma | 53 |
| Gövde | NemesIIS, saldırganların kimlik doğrulaması gerekmeksizin etkilenen sunucularda uzaktan kod çalıştırmasına olanak tanıyabiliyor. | 126 |

Not: Gövde, başlıkla kısmen örtüşüyor ama metne sadık kalmak için aynen bırakıldı. "Tanıyabiliyor" ihtiyatlı ifadesi korunmalı; kesin iddiaya ("çalıştırabiliyor") çevrilmemeli. Yer darsa gövde kaldırılıp yalnızca rakam ve başlık kullanılabilir.

Başlık seçenekleri:
1. ★ Kimlik doğrulaması gerekmeden uzaktan kod çalıştırma (riskin ne olduğunu tek cümlede, metnin kendi terimleriyle veriyor)
2. CVSS 9,8/10: Kritik risk
3. Kritik düzeyde risk puanı
4. Uzaktan kod çalıştırma riski
5. Risk puanı: CVSS 9,8/10

---

## Slayt 4 · Ne yapmalı?

| Alan | Metin | Karakter |
|---|---|---|
| Etiket | NE YAPMALI? | 11 |
| Başlık | ★ Önceliklendirmeniz gereken 5 adım | 34 |

Maddeler (ikonlu liste). İki seçenek:

**A ★ Müşteri metnine sadık (isim hâli):** metindeki ifadeler korunuyor, onay riski en düşük.

| # | Madde | Karakter | İkon önerisi |
|---|---|---|---|
| 1 | Microsoft IIS ve ASP.NET altyapılarının değerlendirilmesi | 56 | Sunucu kulesi / katmanlar |
| 2 | Windows Server ve .NET Framework sürümlerinin kontrolü | 53 | Dişli + onay işareti |
| 3 | İnternete açık sunucuların öncelikli incelenmesi | 48 | Küre + büyüteç |
| 4 | Güvenlik güncellemelerinin gecikmeden uygulanması | 49 | Kalkan + aşağı ok (güncelleme) |
| 5 | Sistem kayıtlarının ve şüpheli aktivitelerin izlenmesi | 54 | Göz / nabız grafiği |

**B · Emir kipi ("siz" dili, daha aksiyon odaklı):**

| # | Madde | Karakter |
|---|---|---|
| 1 | IIS ve ASP.NET altyapınızı değerlendirin | 40 |
| 2 | Windows Server ve .NET Framework sürümlerini kontrol edin | 56 |
| 3 | İnternete açık sunucuları öncelikle inceleyin | 45 |
| 4 | Güvenlik güncellemelerini gecikmeden uygulayın | 46 |
| 5 | Sistem kayıtlarını ve şüpheli aktiviteleri izleyin | 50 |

B seçilirse başlık: "Atmanız gereken 5 adım" (22).

Başlık seçenekleri:
1. ★ Önceliklendirmeniz gereken 5 adım (metindeki "önceliklendirmesi" fiiline dayanıyor, "siz" dilinde)
2. Atmanız gereken 5 adım
3. Şimdi ne yapmalısınız?
4. Öncelikli 5 adım
5. Sistemlerinizi korumak için 5 adım

---

## Slayt 5 · PAKA Teknoloji desteği

| Alan | Metin | Karakter |
|---|---|---|
| Etiket | PAKA DESTEĞİ | 12 |
| Başlık | ★ Uzmanlığımızla yanınızdayız | 28 |
| Gövde | PAKA Teknoloji olarak, siber güvenlik risklerinizi yönetmeniz, açıklara karşı önlem almanız ve BT altyapınızı güçlendirmeniz için uzmanlığımızla destek sağlıyoruz. | 160 |

Gövde alternatifi (metindeki "kurumların" bakış açısıyla): "PAKA Teknoloji olarak, kurumların siber güvenlik risklerini yönetmeleri ve BT altyapılarını güçlendirmeleri için uzmanlığımızla destek sağlıyoruz." (142)

Başlık seçenekleri:
1. ★ Uzmanlığımızla yanınızdayız (sıcak ama kurumsal; metindeki "uzmanlığımızla destek" fikrini taşıyor)
2. Uzmanlığımızla destek sağlıyoruz
3. Siber güvenlikte PAKA Teknoloji desteği
4. BT altyapınızın güvenliği için
5. Riskleri birlikte yönetelim

---

## Slayt 6 · İletişim

| Alan | Metin | Karakter |
|---|---|---|
| Etiket | İLETİŞİM | 8 |
| Başlık | Detaylı bilgi için bize ulaşın | 30 |
| Gövde | Güvenlik açığına ilişkin teknik değerlendirme ve güncelleme süreçleri hakkında | 78 |
| E-posta (büyük, vurgulu) | info@paka.com.tr | 16 |
| Logo | `musteriler/paka-teknoloji/varliklar/paka-logo-beyaz.png` (sol alt) | — |

Not: Başlık ve e-posta brief gereği sabittir; alternatif üretilmedi.
