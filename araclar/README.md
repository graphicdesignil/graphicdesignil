# Ajans Araçları (ücretsiz)

| Araç | Ne işe yarar |
|---|---|
| `render.mjs` | HTML/CSS/SVG + GSAP animasyonunu kare kare MP4'e çevirir (Playwright + ffmpeg) |
| `fonts/` | Poppins (SIL OFL, ücretsiz) – Türkçe karakter destekli |
| GSAP | Animasyon zaman çizelgesi (ücretsiz) |
| lottie-web | Lottie (JSON) animasyonlarını oynatma |
| ffmpeg, ImageMagick, Pillow | Video/görsel kesme, dönüştürme, kare çıkarma |

## Kurulum (yeni oturumda bir kez)
```bash
cd araclar && npm install
```

## Video üretme
```bash
node araclar/render.mjs projeler/<proje>/video/sahne.html projeler/<proje>/teslim/<ad>.mp4
```
Sahne sayfası `window.seek(saniye)` ve `window.SURE` tanımlar. Tarayıcıda açınca önizleme olarak oynar.
