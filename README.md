# graphicdesignil · Yapay Zekâ Kreatif Ajansı

Bu depo, Claude Code içinde çalışan bir kreatif ajans ekibi içerir. Ana oturum **Ajans Başkanı**dır (`CLAUDE.md`). Ekip ise `.claude/agents/` altındaki ajanlardan oluşur.

| Ajan | Rol |
|---|---|
| Ajans Başkanı (ana oturum) | Brief alır, planlar, işi dağıtır, teslim eder |
| `marka-stratejisti` | Hedef kitle, ton, konsept, renk ve tipografi yönü |
| `metin-yazari` | Slogan, sosyal medya metni, senaryo, seslendirme metni |
| `grafik-tasarimci` | Logo, afiş, sosyal medya görselleri, kurumsal kimlik |
| `motion-designer` | Logo animasyonu, kinetik tipografi, animasyonlu postlar |
| `video-editor` | Kurgu, reels/shorts, altyazı, müzik ve ses |
| `sanat-yonetmeni` | Teslim öncesi kalite kontrolü |

## Kullanım

Bu depoda bir Claude Code oturumu açın ve işi anlatın. Örneğin:

> "Kahve dükkanım için açılış kampanyası istiyorum: 3 Instagram postu ve 15 saniyelik bir reels."

Ajans Başkanı eksik bilgileri sorar. Sonra işi ekibe dağıtır ve çıktıları `projeler/<proje-adi>/` altında teslim eder.
