# C07 · Final CNN Eğitimi

| Alan | Değer |
|---|---|
| Sorumlu | Emine (14.12.2026 tarihinde Cemre'den devralındı) |
| Gözden geçiren | Cemre |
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

### 14.12.2026 · Final eğitim (tek seed)
- Yapılan: `notebooks/colab_cnn.ipynb` 5. hücresi, `runs/cnn_hpo/best_cnn.yaml` ile seed 42, en fazla 40 epoch, Early Stopping sabrı 8 (Colab T4). Ardından E07 değerlendirmesi.
- Neden (planlanandan sapma): Bir eğitim 23 dakika sürdü; üç seed teslim saatine yetişmeyecekti. Seed 43 başladıktan sonra durduruldu, seed 43 ve 44 klasörleri yarım ve kullanılmadı. Temsilci model seçimi tek çalıştırma olduğu için gerekmedi.
- Sonuç / çıktı: Drive `runs/cnn_final/seed42`, yerel kopya `cnn_runs.zip`.
- PR: rapor PR'ı

## Sonuçlar

| Ölçüt | Değer |
|---|---|
| En iyi / çalışan epoch | 30 / 38 |
| Train / Validation / Test Accuracy | 0,953 / 0,913 / 0,920 |
| Test Balanced Accuracy | 0,919 [0,892–0,944] |
| Test macro-F1 | 0,918 [0,891–0,943] |
| Test MCC | 0,900 [0,868–0,930] |
| Test ROC AUC (macro OvR) | 0,993 [0,989–0,997] |
| Parametre | 1.242.981 |

En zayıf sınıf Mosaic (precision 0,805, recall 0,921). Öğrenme eğrilerinde ilk 12 epoch dalgalı; öğrenme oranı düştükçe doğrulama kaybı 0,23 civarında kararlı. Eğitim ve doğrulama doğruluğu farkı yaklaşık 3 puan. Kabul kriterindeki "üç seed'in ortalama tablosu" sağlanamadı.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Train / Validation / Test Accuracy tablosu.
- Öğrenme eğrileri, confusion matrix, classification report, ROC eğrileri.
- 3 seed ortalama tablosu ve yorumu.
