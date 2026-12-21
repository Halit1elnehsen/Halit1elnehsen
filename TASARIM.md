# Profil tasarımının mantığı

Bu profil, referans videodaki karelerden oluşan portre, isim ve terminal düzeninin Halid Elnehsen için hazırlanmış özgün uyarlamasıdır. Ana profil fotoğrafı GitHub'da korunur; README içinde aynı fotoğrafa dayalı kırmızı piksel portre kullanılır. Portre yapay zekâ ile stilize edilmiştir.

## Nasıl görünüyor?

GitHub, kullanıcı adıyla aynı adı taşıyan herkese açık bir depodaki `README.md` dosyasını profilin üstünde gösterir. Bu depo `Halit1elnehsen/Halit1elnehsen` adını taşır. Dashboard, GitHub'ın kişisel ana sayfasıdır; profil tasarımı profil sayfasında görünür.

1. `assets/hero.gif`: portre ve ismin kareler halinde belirdiği, arada uzun duraklama bulunan animasyon.
2. `assets/hero.png`: hareket azaltma tercihine uygun sabit sürüm.
3. `assets/about.svg`, `stack.svg`: metin ve karelerden oluşan keskin vektör paneller.
4. `assets/stats.svg`, `languages.svg`, `activity.svg`: gerçek GitHub verilerinden üretilen paneller.
5. Dört proje kartı README içindeki gerçek depo bağlantılarına gider.

GitHub README içinde JavaScript çalışmaz. Hareket, GIF görselinin içinde hazırlanır. Böylece animasyon için tarayıcıda kod çalıştırılması gerekmez. SVG panellerde metin ve basit şekiller bulunur; haricî görsel ya da script kullanılmaz. Hareketi azaltma tercihi olan ziyaretçiye sabit PNG sunulur.

## Günlük veriler

`scripts/update_profile.py` standart Python kütüphanesiyle GitHub GraphQL API'den herkese açık depoları, yıldızları, takipçi sayısını ve katkı takvimini alır. Veriye ulaşılamazsa işlem hata verir; son doğru görseller korunur. Dil dağılımı fork olmayan, herkese açık depolardaki kod baytlarından hesaplanır. Bu profil deposu dağılıma ve proje yıldız sayılarına katılmaz. Kod boyutu bir yetkinlik puanı değildir. Takvim, GitHub'ın döndürdüğü katkı sayılarıdır; özel depo içerikleri sorgulanmaz.

GitHub Actions her gün 06:23 UTC civarında panelleri yeniler. Zamanlanmış işler GitHub yoğunluğuna göre gecikebilir. `Actions → Update profile data → Run workflow` ile elle de çalıştırılabilir. İş akışı yalnızca bu depoya yazma izni kullanır; kişisel erişim anahtarı gerektirmez. Uzun süre etkinlik olmayan depolarda GitHub zamanlanmış işleri durdurabilir; bu durumda Actions ekranından yeniden etkinleştirilebilir.

## Değiştirmek için

- Tanıtım ve teknoloji metinleri: `scripts/update_profile.py` içindeki `items` ve `stack` alanları.
- Proje kartları: aynı dosyadaki `projects` listesi ve README bağlantıları.
- Portfolyo bağlantısı: `README.md`.
- Yerelde verileri yenilemek: GitHub CLI ile oturum açtıktan sonra `python scripts/update_profile.py`.
- Başlık animasyonunu yeniden üretmek: `pip install Pillow resvg-py`, ardından `python scripts/build_hero.py`. Windows'ta Consolas, diğer sistemlerde DejaVu Sans Mono kullanılır. Bu bağımlılıklar sadece başlık üretimi içindir; günlük veri güncellemesi standart Python ile çalışır.

## Portre üretim notu

Portre, yerleşik Imagegen aracıyla mevcut GitHub profil fotoğrafı referans alınarak üretildi. Kullanılan istem: “Preserve the same man's facial proportions, short black hair, neatly trimmed beard, dark suit, white shirt and tie. Render the man as a recognizable grid of small red LED squares with narrow black gaps on near-black #0d1117. Centered head and upper torso. No text, logos, frames or extra objects.”

Görsel paleti: `#0d1117` zemin, `#ff554f` vurgu, `#f0f3f6` ana metin, `#a6afba` ikincil metin. Başlıktaki büyük kare harfler ve portre videonun görsel dilini taşır; alt metinler okunaklı kalır.
