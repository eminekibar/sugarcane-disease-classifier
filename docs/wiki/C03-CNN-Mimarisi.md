# C03 · CNN Mimarisi

| Alan | Değer |
|---|---|
| Sorumlu | Emine (14.12.2026 tarihinde Cemre'den devralındı) |
| Gözden geçiren | Cemre |
| Milestone | M2 · Modelleme |
| Planlanan tarih | 2–4 Aralık 2026 |
| Branch | `feat/15-cnn-builder` |
| Issue | [#15](https://github.com/eminekibar/sugarcane-disease-classifier/issues/15) |

## Amaç

Hiperparametreleri dışarıdan verilebilen, yönergedeki katman türlerini kullanan kendi CNN mimarimizi tasarlamak ve test etmek.

## Yönergedeki karşılığı

> "CNN modeli tasarlarken aşağıdaki katmanlardan uygun olanları kullanmalıdır: Convolutional Layer, Activation Function (ReLU vb.), Pooling Layer (MaxPooling vb.), Batch Normalization, Dropout, Flatten veya Global Average Pooling, Fully Connected Layer, Output Layer (Softmax)"

> "Tasarlanan CNN mimarisinde en az iki Convolutional Layer bulunmalıdır. Katman sayısı ve filtre boyutları sizlerin tercihine bırakılmıştır."

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E02 · Proje İskeleti ve Bağımlılıklar](E02-Proje-Iskeleti-ve-Bagimliliklar.md) (Emine)

Bu görevi bekleyenler:
- [C04 · Eğitim Betiği](C04-Egitim-Betigi.md)

## Kapsam

1. `build_cnn(...)` ([S01](S01-Arayuz-Sozlesmesi.md) imzası):
   - Giriş: `Rescaling(1/255)`.
   - 4 blok. Her blok: `Conv2D → BatchNormalization → ReLU → Conv2D → BatchNormalization → ReLU → MaxPooling2D`. Filtre sayısı blok başına iki katına çıkar (`base_filters`, ×2, ×4, ×8).
   - `GlobalAveragePooling2D → Dense(dense_units) → BatchNormalization → ReLU → Dropout(dropout) → Dense(5, softmax, dtype="float32")`.
   - `kernel_size` tüm konvolüsyon katmanlarına uygulanır.
2. Blok sayısı 224×224 girişte son öznitelik haritası 14×14 olacak şekilde 4'tür; giriş boyutu C01'de değişirse yeniden hesaplanır ve günlüğe yazılır.
3. Model özeti ve mimari şeması (katman tablosu: çıktı boyutu ve parametre sayısı). Şema rapora girecek kalitede.
4. Birim testleri:
   - Çıktı şekli `(None, 5)`, satır toplamı 1.
   - En az iki `Conv2D` katmanı var; BatchNormalization, Dropout, GlobalAveragePooling2D var.
   - HPO aralığındaki tüm `base_filters`, `kernel_size`, `dense_units` birleşimleri hatasız kuruluyor.
   - Tek bir küçük batch'te 30 adımda kayıp en az %50 düşüyor (modelin öğrenebildiğinin kontrolü).
   - Mixed precision açıkken çıktı `float32`.

## Kabul kriterleri

- Testler CI'da geçiyor.
- Mimari şeması ve katman tablosu wiki'de.
- Varsayılan parametrelerle toplam parametre sayısı yazılmış.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Global Average Pooling | Flatten | Flatten 14×14×512 girdiyle Dense katmanında milyonlarca parametre oluşturur; yaklaşık 1600 eğitim görüntüsüyle aşırı öğrenmeye yol açar. GAP parametre sayısını büyük ölçüde azaltır. |
| Blok başına iki konvolüsyon | Blok başına bir konvolüsyon | Havuzlamadan önce iki 3×3 konvolüsyon, daha az parametreyle 5×5 alıcı alan sağlar (VGG yaklaşımı). |
| BatchNorm konvolüsyondan sonra, aktivasyondan önce | Aktivasyondan sonra | Özgün BatchNorm makalesindeki sıralama; eğitimi hızlandırır ve öğrenme oranına duyarlılığı azaltır. |
| Normalizasyon modelin içinde (`Rescaling`) | Veri hattında | [S01](S01-Arayuz-Sozlesmesi.md) kararı. |
| Weight decay optimizer üzerinden | Katmanlara L2 düzenlileştirme | Keras 3 optimizer'larının `weight_decay` parametresi tüm optimizer seçenekleriyle aynı biçimde çalışır; HPO'da tek bir parametre olarak aranır. |
| Çıkış katmanı `float32` | Varsayılan dtype | Mixed precision açıkken softmax'ın sayısal kararlılığı için Keras'ın önerisi. |

## Uygulama günlüğü

### 14.12.2026 · Görev devri
- Yapılan: Görev Cemre'den Emine'ye geçti.
- Neden: Teslim günü saat 18:10 itibarıyla main dalında CNN kodu yoktu; C05, C06 ve C07 bu göreve bağlı.
- PR: —

### 14.12.2026 · `build_cnn` ve birim testleri
- Yapılan: `src/sugarcane/models/cnn.py` içinde Kapsam maddesindeki mimari yazıldı. Konvolüsyon katmanlarında `use_bias=False` kullanıldı. Son havuzlama katmanının adı `gap`, çıkış katmanı `float32`.
- Neden: BatchNormalization kendi kaydırma (beta) parametresini eklediği için konvolüsyon biası gereksizdir. `gap` adı C10 Grad-CAM fonksiyonunun varsayılan katmanıdır.
- Sonuç / çıktı: `tests/test_cnn.py` içinde 25 test: çıktı şekli ve olasılık toplamı, zorunlu katman türleri, blok başına filtre artışı, 224 pikselde 14×14 son öznitelik haritası ve parametre sayısı, HPO aralığının 18 birleşimi, tek batch'te kaybın yarıdan fazla düşmesi, mixed precision'da `float32` çıktı, Grad-CAM uyumu.
- PR: bu PR

## Sonuçlar

Varsayılan parametrelerle (`base_filters=32`, `kernel_size=3`, `dense_units=128`) 224×224 girişte toplam **1.209.061** parametre; bunun 2.176'sı BatchNormalization hareketli ortalamalarıdır (eğitilmez).

| Katman | Tür | Çıktı boyutu | Parametre |
|---|---|---|---|
| rescale | Rescaling (1/255) | (224, 224, 3) | 0 |
| block1_1 / block1_2 | Conv2D 3×3 → BN → ReLU (×2) | (224, 224, 32) | 864 + 9.216 (+256 BN) |
| block1_pool | MaxPooling2D 2×2 | (112, 112, 32) | 0 |
| block2_1 / block2_2 | Conv2D → BN → ReLU (×2) | (112, 112, 64) | 18.432 + 36.864 (+512 BN) |
| block2_pool | MaxPooling2D | (56, 56, 64) | 0 |
| block3_1 / block3_2 | Conv2D → BN → ReLU (×2) | (56, 56, 128) | 73.728 + 147.456 (+1.024 BN) |
| block3_pool | MaxPooling2D | (28, 28, 128) | 0 |
| block4_1 / block4_2 | Conv2D → BN → ReLU (×2) | (28, 28, 256) | 294.912 + 589.824 (+2.048 BN) |
| block4_pool | MaxPooling2D | (14, 14, 256) | 0 |
| gap | GlobalAveragePooling2D | (256,) | 0 |
| fc → fc_bn → ReLU → dropout | Dense(128) → BN → ReLU → Dropout(0.3) | (128,) | 32.768 (+512 BN) |
| predictions | Dense(5, softmax, float32) | (5,) | 645 |

Aynı son öznitelik haritası Flatten ile kullanılsaydı ilk Dense katmanı 14×14×256×128 ≈ 6,4 milyon parametre içerirdi; bu, modelin geri kalanının beş katından fazladır.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|
| 14.12.2026 | Baseline eğitiminde 6 epoch boyunca eğitim doğruluğu 0,49'dan 0,75'e çıkarken doğrulama doğruluğu 0,16–0,19'da (şans düzeyi) kaldı; tahminler tek sınıfa toplandı. Girdi aralıkları eğitim ve doğrulamada aynıydı. Aynı ağırlıklar doğrulamada BatchNorm eğitim modunda 0,632, çıkarım modunda 0,346 doğruluk verdi: sorun BatchNorm hareketli ortalamalarının gecikmesiydi. | BatchNormalization `momentum` değeri 0,99'dan 0,9'a indirildi. 96 piksel, 4 epoch kontrol deneyinde doğrulama doğruluğu 0,99 ile 0,16–0,21, 0,9 ile 0,43–0,60 oldu. Test eklendi. |

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Mimari şeması ve katman tablosu.
- Her tasarım kararının gerekçesi (yukarıdaki tablo).
