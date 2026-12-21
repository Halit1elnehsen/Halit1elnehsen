# Profil tasarımının mantığı

Bu profil, referans videodaki karelerden oluşan portre, isim ve terminal düzeninin Halid Elnehsen için hazırlanmış özgün uyarlamasıdır. Ana profil fotoğrafı GitHub'da korunur; README içinde aynı fotoğrafa dayalı kırmızı piksel portre kullanılır. Portre yapay zekâ ile stilize edilmiştir.

## Nasıl görünüyor?

GitHub, kullanıcı adıyla aynı adı taşıyan herkese açık bir depodaki `README.md` dosyasını profilin üstünde gösterir. Bu depo `Halit1elnehsen/Halit1elnehsen` adını taşır. Dashboard, GitHub'ın kişisel ana sayfasıdır; profil tasarımı profil sayfasında görünür.

1. `assets/hero.gif`: portre ve ismin kareler halinde belirdiği, arada uzun duraklama bulunan animasyon.
2. `assets/hero.png`: hareket azaltma tercihine uygun sabit sürüm.
3. `assets/about.svg`: gerçek commit kimlikleri ve tarihleriyle Git grafiği biçiminde tanıtım.
4. `assets/stack.svg`: iki sırada 12 teknoloji logosu.
5. `assets/metrics.svg`: solda beş kare sütun, sağda 100 karelik dil dağılımı.
6. `assets/activity.svg`: solda katkı takvimi, sağda toplam katkı ve seri bilgileri.
7. Dört hareketli proje kartı, iki bağlantı düğmesi ve kareli terminal kapanışı.

GitHub README içinde JavaScript çalışmaz. Başlık hareketi GIF ile, alt bölümlerin hareketi ise SVG içine gömülü CSS `@keyframes` ile hazırlanır. Kareler gecikmeli görünür, bir süre okunaklı kalır ve tekrar dağılır. Döngü 22 saniyedir. SVG dosyaları kendi içinde tamamdır; haricî resim veya script yüklemez. Hareketi azaltma tercihi olan ziyaretçiye başlıkta sabit PNG sunulur; alt panellerde `prefers-reduced-motion` animasyonu durdurur.

## Günlük veriler

`scripts/update_profile.py` standart Python kütüphanesiyle GitHub GraphQL API'den herkese açık depoları, yıldızları, commit kimliklerini ve son 12 aylık commit/PR/issue katkı sayılarını alır. `scripts/render_sections.py` bunları hareketli SVG dosyalarına dönüştürür. Veriye ulaşılamazsa işlem hata verir; son doğru görseller korunur. Dil dağılımı fork olmayan, herkese açık depolardaki kod baytlarından hesaplanır. Bu profil deposu dağılıma ve proje yıldız sayılarına katılmaz. Kod boyutu bir yetkinlik puanı değildir. İstatistik sütunlarının yüksekliği açıkça belirtilen logaritmik ölçeği kullanır; üstlerindeki sayılar tam değerlerdir. Sıfır değerinde sütun çizilmez.

Takvim, GitHub'ın döndürdüğü günlük katkılardır; özel depo içerikleri sorgulanmaz. Güncel seri, son takvim gününden geriye doğru kesintisiz katkı günlerinin sayısıdır. Bugün katkı yoksa dün kontrol edilir. En uzun seri yalnızca gösterilen son 12 ay içinde hesaplanır. Kareler katkı yoğunluğunu gösterir.

Teknoloji ikonları, MIT lisanslı [Devicon](https://github.com/devicons/devicon) projesinden alınmıştır. Kaynak revizyonu ve lisans `assets/icons/` altında saklanır. Logolar SVG panellerine doğrudan gömülür.

GitHub Actions her gün 06:23 UTC civarında panelleri yeniler. Zamanlanmış işler GitHub yoğunluğuna göre gecikebilir. `Actions → Update profile data → Run workflow` ile elle de çalıştırılabilir. İş akışı yalnızca bu depoya yazma izni kullanır; kişisel erişim anahtarı gerektirmez. Uzun süre etkinlik olmayan depolarda GitHub zamanlanmış işleri durdurabilir; bu durumda Actions ekranından yeniden etkinleştirilebilir.

## Değiştirmek için

- Tanıtım ve teknoloji metinleri: `scripts/render_sections.py` içindeki `summaries` ve `logos` alanları.
- Proje kartları: aynı dosyadaki `projects` listesi ve README bağlantıları.
- Portfolyo bağlantısı: `README.md`.
- Yerelde verileri yenilemek: GitHub CLI ile oturum açtıktan sonra `python scripts/update_profile.py`.
- Başlık animasyonunu yeniden üretmek: `pip install Pillow resvg-py`, ardından `python scripts/build_hero.py`. Windows'ta Consolas, diğer sistemlerde DejaVu Sans Mono kullanılır. Bu bağımlılıklar sadece başlık üretimi içindir; günlük veri güncellemesi standart Python ile çalışır.

## Portre üretim notu

Portre, yerleşik Imagegen aracıyla mevcut GitHub profil fotoğrafı referans alınarak üretildi. Kullanılan istem: “Preserve the same man's facial proportions, short black hair, neatly trimmed beard, dark suit, white shirt and tie. Render the man as a recognizable grid of small red LED squares with narrow black gaps on near-black #0d1117. Centered head and upper torso. No text, logos, frames or extra objects.”

Görsel paleti: `#0d1117` zemin, `#ff554f` vurgu, `#f0f3f6` ana metin, `#a6afba` ikincil metin. Başlıktaki büyük kare harfler ve portre videonun görsel dilini taşır; alt metinler okunaklı kalır.
