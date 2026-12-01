# E06 · Veri Hattı ve Augmentation

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M1 · Altyapı ve veri |
| Planlanan tarih | 3–4 Aralık 2026 |
| Branch | `feat/<issue-no>-tf-data-pipeline` |
| Issue | [#6](https://github.com/eminekibar/sugarcane-disease-classifier/issues/6) |

## Amaç

Bölme listesinden eğitim, doğrulama ve test için `tf.data` veri setleri üretmek. Augmentation yalnızca eğitim kümesine uygulanır; doğrulama ve test kümelerine yalnızca yeniden boyutlandırma yapılır.

## Yönergedeki karşılığı

> "Data Augmentation işlemleri yalnızca eğitim verisine uygulanmalıdır."

> "Validation ve Test görüntülerine rastgele dönüşüm uygulanmamalıdır. Yalnızca gerekli yeniden boyutlandırma ve normalizasyon işlemleri yapılmalıdır."

> "Öğrenciler model mimarisine göre görüntü giriş boyutlarını belirleyebilir."

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E02 · Proje İskeleti ve Bağımlılıklar](E02-Proje-Iskeleti-ve-Bagimliliklar.md)
- [S01 · Arayüz Sözleşmesi](S01-Arayuz-Sozlesmesi.md)

Kod sentetik veriyle yazılır ve test edilir. Gerçek veriyle kullanım için [E05 · Stratified Group Split](E05-Stratified-Group-Split.md) çıktısı gerekir.

Bu görevi bekleyenler:
- [C05 · Baseline CNN ve Yeniden Boyutlandırma Yöntemi](C05-Baseline-CNN-ve-Yeniden-Boyutlandirma.md) (Cemre)
- [C09 · Transfer Learning Eğitimleri](C09-Transfer-Learning-Egitimleri.md) (Cemre)

## Kapsam

1. Ön işleme önbelleği (`python -m sugarcane.data.prepare`):
   - Her görüntüyü EXIF yönüne göre düzelt, RGB'ye çevir.
   - En-boy oranını koruyarak uzun kenarı 512 piksele indir.
   - `data/processed/` altına JPEG kalite 95 ile kaydet.
   - Bu adım rastgelelik içermez ve tüm alt kümelere aynı uygulanır.
2. `build_dataset(...)` ([S01](S01-Arayuz-Sozlesmesi.md) imzası):
   - Listeyi oku, ilgili alt kümeyi filtrele.
   - Görüntüyü oku, `resize_method` parametresine göre hedef boyuta getir: `stretch` (oranı bozarak), `pad` (`tf.image.resize_with_pad`), `center_crop` (kısa kenara göre ölçekleyip ortadan kırpma). Hangisinin kullanılacağına [C05](C05-Baseline-CNN-ve-Yeniden-Boyutlandirma.md) karar verir.
   - `float32`, `[0, 255]` aralığında çıktı.
   - Eğitim: her epoch'ta seed'li karıştırma, augmentation, batch, prefetch.
   - Doğrulama ve test: `cache`, batch, prefetch. Karıştırma yok.
   - `augment=True` ve alt küme `train` değilse `ValueError`.
3. Augmentation (Keras ön işleme katmanları, veri hattının `map` adımında):
   - Yatay ve dikey çevirme.
   - Döndürme (±%15 tur), yakınlaştırma (±%15), kaydırma (±%10).
   - Parlaklık ve kontrast (±%20).
   - Renk tonu (hue) ve doygunluk değiştirilmez.
4. Hız ölçümü: eğitim ortamında saniyede işlenen görüntü sayısını ölç, günlüğe yaz.
5. Augmentation örnek görseli: aynı eğitim görüntüsünün 8 farklı augmentation çıktısı.
6. Birim testleri:
   - Şekil, veri tipi, değer aralığı.
   - Doğrulama kümesi iki kez okunduğunda birebir aynı çıktı.
   - `augment=True` doğrulama ve test için hata veriyor.
   - Etiket eşlemesi [S01](S01-Arayuz-Sozlesmesi.md) sırasıyla aynı.
   - Veri setindeki örnek sayısı listedeki sayıyla aynı.
   - Aynı seed ile eğitim sırası tekrarlanabilir.
   - Üç yeniden boyutlandırma yöntemi doğru boyut üretiyor.

## Kabul kriterleri

- Testler CI'da geçiyor.
- Augmentation örnek görseli ve hız ölçümü wiki'de.
- Cemre fonksiyonu kendi eğitim betiğinde değişiklik yapmadan kullanabiliyor.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Augmentation eğitim sırasında, bellekte | Artırılmış görüntüleri diske yazmak | Diske yazılan türev görüntüler yanlışlıkla başka alt kümeye karışabilir; yönergenin yasakladığı durum yapısal olarak engellenir. Her epoch farklı türev görülür. |
| Augmentation veri hattında, modelde değil | Augmentation katmanlarını modele eklemek | Kaydedilen model yalnızca çıkarım katmanlarını içerir; uygulamada augmentation'ın yanlışlıkla çalışma riski yoktur. |
| Renk tonu ve doygunluk değiştirilmez | Renk augmentation'ı | Sınıfları ayıran bilgi büyük ölçüde renkte (sarı yaprak, pas, kırmızı çürüklük). Renk tonunu değiştirmek sınıf bilgisini bozar. |
| Dikey çevirme ve döndürme var | Yalnızca yatay çevirme | Görüntülerde hem dikey hem yatay çekim var; yaprağın yönü sınıfı belirlemez. |
| Ön işleme önbelleği | Her epoch'ta 1040 piksellik JPEG çözmek | Çözme ve küçültme maliyeti bir kez ödenir; eğitim hızlanır, GPU kotası korunur. Önbellek rastgelelik içermediği için yönergeye uygundur. |
| Normalizasyon modelin içinde | Veri hattında | [S01](S01-Arayuz-Sozlesmesi.md) kararı; her modelin kendi ön işlemesi var. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### GG.AA.YYYY · Adım başlığı
- Yapılan:
- Neden:
- Sonuç / çıktı:
- PR:

## Sonuçlar

Görev kapanırken doldurulur.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Ön işleme adımları ve augmentation parametre tablosu.
- Renk augmentation'ının neden kullanılmadığı.
- Augmentation örnek görseli.
