# C03 · CNN Mimarisi

| Alan | Değer |
|---|---|
| Sorumlu | Cemre |
| Gözden geçiren | Emine |
| Milestone | M2 · Modelleme |
| Planlanan tarih | 2–4 Aralık 2026 |
| Branch | `feat/<issue-no>-cnn-builder` |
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

- Mimari şeması ve katman tablosu.
- Her tasarım kararının gerekçesi (yukarıdaki tablo).
