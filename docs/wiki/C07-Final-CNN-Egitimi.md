# C07 · Final CNN Eğitimi

| Alan | Değer |
|---|---|
| Sorumlu | Cemre |
| Gözden geçiren | Emine |
| Milestone | M2 · Modelleme |
| Planlanan tarih | 8–9 Aralık 2026 |
| Branch | `docs/<issue-no>-final-cnn-results` |
| Issue | [#19](https://github.com/eminekibar/sugarcane-disease-classifier/issues/19) |

## Amaç

En iyi hiperparametrelerle CNN modelini üç farklı seed ile eğitmek ve yönergenin istediği tüm sonuçları üretmek.

## Yönergedeki karşılığı

> "Eğitilen CNN modelinin aşağıdaki sonuçları gösterilmelidir: Train Accuracy, Validation Accuracy, Test Accuracy, Train Loss ve Validation Loss grafikleri, Accuracy ve Loss değişim grafikleri"

> "Test veri seti üzerinde aşağıdaki performans metrikleri hesaplanmalıdır" ve "Confusion Matrix, Classification Report, ROC Curve, ROC AUC Score"

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [C06 · Hiperparametre Optimizasyonu](C06-Hiperparametre-Optimizasyonu.md)
- [E07 · Değerlendirme Modülü](E07-Degerlendirme-Modulu.md) (Emine; eğitim beklemez, metrik ve grafik üretimi bekler)

Bu görevi bekleyenler:
- [C10 · Grad-CAM ve Hata Analizi](C10-Grad-CAM-ve-Hata-Analizi.md)
- [C11 · Rapor: Model Bölümleri ve Birleştirme](C11-Rapor-Model-Bolumleri-ve-Birlestirme.md)
- [E08 · Model Karşılaştırma ve İstatistiksel Testler](E08-Model-Karsilastirma-ve-Istatistiksel-Testler.md) (Emine)
- [S02 · Final Model Seçimi](S02-Final-Model-Secimi.md)

## Kapsam

1. `configs/best_cnn.yaml` ile seed 42, 43, 44 için üç eğitim. Eğitim yalnızca eğitim kümesiyle; doğrulama kümesi Early Stopping ve Checkpoint için kullanılır.
2. Her çalıştırmada E07 komutu: tüm metrikler, confusion matrix, classification report, ROC eğrileri, öğrenme eğrileri.
3. Üç seed'in ortalama ± standart sapma tablosu.
4. Temsilci model: en yüksek val macro-F1'e sahip seed. Seçim test sonuçlarına bakılmadan yapılır ve günlüğe test sonuçlarından önce yazılır.
5. Öğrenme eğrilerinin yorumu: eğitim ve doğrulama kaybı arasındaki fark, en iyi epoch, aşırı öğrenme belirtisi.
6. Train, Validation ve Test Accuracy farklarının yorumu.
7. Çalıştırma klasörleri kalıcı alana (Drive veya Kaggle çıktısı) kopyalanır; yolları günlüğe yazılır.

## Kabul kriterleri

- Üç seed'in sonuçları ve ortalama tablosu wiki'de.
- Temsilci modelin tüm grafikleri wiki'de.
- Temsilci seçiminin tarihi test sonuçlarının yazıldığı tarihten önce.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| 3 seed | Tek eğitim | Ağırlık başlatma ve veri sırasına bağlı değişkenliği gösterir; tek sonucun şans eseri olmadığını kanıtlar. Küçük CNN'de maliyeti düşüktür. |
| Eğitim ve doğrulama birleştirilmez | Final eğitimde train+val | Doğrulama kümesi Early Stopping ve Checkpoint için gerekli; yönergenin istediği Validation Accuracy da bu kümeden gelir. |
| Temsilci modeli val ile seçmek | Test ile | Yönerge kuralı. |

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

- Train / Validation / Test Accuracy tablosu.
- Öğrenme eğrileri, confusion matrix, classification report, ROC eğrileri.
- 3 seed ortalama tablosu ve yorumu.
