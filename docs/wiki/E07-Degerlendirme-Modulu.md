# E07 · Değerlendirme Modülü

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M2 · Modelleme |
| Planlanan tarih | 4–6 Aralık 2026 |
| Branch | `feat/<issue-no>-evaluation-module` |
| Issue | [#7](https://github.com/eminekibar/sugarcane-disease-classifier/issues/7) |

## Amaç

Tüm modeller için aynı kodla, yönergenin istediği tüm metrik, tablo ve grafikleri üretmek.

## Yönergedeki karşılığı

> "Eğitilen CNN modelinin aşağıdaki sonuçları gösterilmelidir: Train Accuracy, Validation Accuracy, Test Accuracy, Train Loss ve Validation Loss grafikleri, Accuracy ve Loss değişim grafikleri"

> "Test veri seti üzerinde aşağıdaki performans metrikleri hesaplanmalıdır: Accuracy, Balanced Accuracy, Matthews Correlation Coefficient (MCC), Precision, Recall, F1-Score"

> "Ayrıca aşağıdaki görsel ve raporların sunulması zorunludur: Confusion Matrix, Classification Report, ROC Curve, ROC AUC Score"

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E02 · Proje İskeleti ve Bağımlılıklar](E02-Proje-Iskeleti-ve-Bagimliliklar.md)
- [S01 · Arayüz Sözleşmesi](S01-Arayuz-Sozlesmesi.md)

Bu görevi bekleyenler:
- [E08 · Model Karşılaştırma ve İstatistiksel Testler](E08-Model-Karsilastirma-ve-Istatistiksel-Testler.md)
- [E12 · Rapor: Veri, Değerlendirme, Uygulama Bölümleri](E12-Rapor-Veri-Degerlendirme-Uygulama-Bolumleri.md)
- [C07 · Final CNN Eğitimi](C07-Final-CNN-Egitimi.md) (Cemre)
- [C09 · Transfer Learning Eğitimleri](C09-Transfer-Learning-Egitimleri.md) (Cemre)

Cemre eğitimleri bu modül bitmeden çalıştırabilir; tahminler dosyaya yazıldığı için metrikler sonradan hesaplanır. Bu görev 6 Aralık'ta bitmezse C07 ve C09'un raporlanabilir çıktıları gecikir.

## Kapsam

1. `compute_metrics(y_true, y_prob) -> dict`:
   - Accuracy, Balanced Accuracy, MCC.
   - Precision, Recall, F1: macro, weighted ve sınıf bazında.
   - ROC AUC: one-vs-rest, macro ve sınıf bazında.
2. `bootstrap_ci(y_true, y_prob, metric, n_resamples=1000, seed=42)`: %95 yüzdelik güven aralığı. Accuracy, Balanced Accuracy, macro-F1, MCC ve macro ROC AUC için.
3. Grafikler (300 dpi PNG, Türkçe eksen etiketleri, sınıf adları [S01](S01-Arayuz-Sozlesmesi.md) tablosundan):
   - Confusion matrix: sayı ve satır bazında normalize edilmiş iki versiyon.
   - ROC eğrileri: her sınıf için one-vs-rest eğrisi, micro ve macro ortalama eğrisi, AUC değerleri lejantta.
   - Eğitim grafikleri: accuracy (eğitim/doğrulama) ve loss (eğitim/doğrulama) ayrı panellerde; en iyi epoch dikey çizgiyle işaretli.
4. Classification report: metin ve CSV.
5. Train / Validation / Test Accuracy tablosu. Train Accuracy, `predictions_train.npz` dosyasından (augmentation ve dropout kapalı) hesaplanır.
6. Komut: `python -m sugarcane.evaluation.evaluate --run <çalıştırma-klasörü>` → `metrics_train.json`, `metrics_val.json`, `metrics_test.json`, `figures/`.
7. Birim testleri:
   - Tam doğru tahminde tüm metrikler 1.
   - Elle hesaplanmış küçük örnekte MCC, balanced accuracy ve macro-F1 değerleri doğru.
   - Bilinen bir örnekte ROC AUC değeri doğru.
   - Bootstrap aynı seed ile aynı aralığı veriyor, aralık nokta tahminini içeriyor.
   - Grafik dosyaları oluşuyor.
8. Entegrasyon testi: sentetik veriyle eğitilmiş küçük modelin çalıştırma klasöründe komut tüm çıktıları üretiyor.

## Kabul kriterleri

- Yönergedeki her metrik ve görsel komutun çıktısında var.
- Testler CI'da geçiyor.
- Sentetik çalıştırmanın örnek çıktıları wiki'de.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Ana ortalama macro | Weighted, micro | Macro her sınıfa eşit ağırlık verir; azınlık sınıftaki kötü performansı gizlemez. Weighted değerler de ayrıca raporlanır. |
| ROC one-vs-rest | One-vs-one | Çok sınıflı problemde her sınıf için ayrı ve yorumlanabilir eğri verir; scikit-learn'ün `roc_auc_score(multi_class="ovr")` ile doğrudan hesaplanır. |
| Train Accuracy temiz tahminden | Keras `history["accuracy"]` | Keras değeri augmentation ve dropout açıkken hesaplanır, gerçek eğitim başarısını düşük gösterir. Grafikte Keras değerleri, tabloda temiz değer kullanılır; fark raporda açıklanır. |
| Bootstrap güven aralığı | Yalnızca nokta tahmini | Test kümesi yaklaşık 460 görüntü; modeller arasındaki küçük farkların rastlantısal olup olmadığı ancak aralıkla görülebilir. |
| Metrik kodu eğitimden bağımsız | Eğitim betiği içinde hesap | Metrik kodu düzeltilirse modeller yeniden eğitilmez. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### 14.12.2026 · Metrik fonksiyonları
- Yapılan: `sugarcane.evaluation.metrics.compute_metrics(y_true, y_prob)` yazıldı: Accuracy, Balanced Accuracy, MCC; macro ve weighted Precision, Recall, F1; one-vs-rest macro ROC AUC. `bootstrap_ci` test görüntülerini 1000 kez yerine koyarak yeniden örnekler ve Accuracy, Balanced Accuracy, macro-F1, MCC, macro ROC AUC için %95 yüzdelik aralık verir (seed 42).
- Neden: Sınıflar arasında görüntü sayısı farklı (Mosaic 376, RedRot 518). Accuracy tek başına büyük sınıfları öne çıkarır; Balanced Accuracy, macro-F1 ve MCC her sınıfa eşit ağırlık verir. Güven aralığı, 462 görüntülük test kümesinde iki model arasındaki küçük farkların anlamlı olup olmadığını gösterir.
- Sonuç / çıktı: Elle hesaplanmış örnekte değerler doğrulandı (accuracy 0,8; balanced accuracy 0,85; MCC sklearn ile aynı).
- PR: bu görevin PR'ı

### 14.12.2026 · Çalıştırma klasörünün değerlendirilmesi
- Yapılan: `sugarcane.evaluation.evaluate.evaluate_run(run_dir)` ve `python -m sugarcane.cli evaluate --run <klasör>` yazıldı. [S01](S01-Arayuz-Sozlesmesi.md) çalıştırma klasöründeki `predictions_*.npz`, `history.json`, `run.json` dosyalarını okur; şunları üretir:
  - `metrics_train.json`, `metrics_val.json`, `metrics_test.json` (test için güven aralıklarıyla)
  - `classification_report.txt` ve `.csv`
  - `accuracy_table.csv` (Train / Validation / Test Accuracy)
  - `figures/history.png` (accuracy ve loss, en iyi epoch işaretli), `figures/confusion_matrix.png` (sayı ve satır oranı), `figures/roc.png` (sınıf bazında, macro ve micro ortalama)
- Neden: Eğitim kodu yalnızca tahminleri yazar, metrikler ayrı hesaplanır. Metrik kodu değişirse model yeniden eğitilmez; beş model aynı kodla değerlendirildiği için karşılaştırma adildir. Train Accuracy, augmentation ve dropout kapalıyken alınan `predictions_train.npz` dosyasından hesaplanır; Keras'ın eğitim sırasında raporladığı değer augmentation açıkken ölçüldüğü için kullanılmaz.
- Sonuç / çıktı: Sentetik tahminlerle üretilen örnek grafikler kontrol edildi; eksen etiketleri ve sınıf adları Türkçe.
- PR: bu görevin PR'ı

### 14.12.2026 · Testler
- Yapılan: Metrikler için 6, çalıştırma klasörü değerlendirmesi için 4 test. Model eğitmeden, S01 biçiminde sahte tahmin dosyaları üretilerek tüm çıktı dosyalarının oluştuğu, accuracy tablosunun metriklerle tuttuğu, güven aralıklarının yazıldığı ve test tahmini olmayan klasörün (HPO denemesi) hatasız işlendiği doğrulandı.
- Neden: Değerlendirme kodu Cemre'nin eğitimleri bitmeden test edilebilmeli.
- Sonuç / çıktı: 10 test geçti.
- PR: bu görevin PR'ı


## Sonuçlar

Görev kapanırken doldurulur.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Her metriğin tanımı ve formülü (kısa).
- Macro ortalama ve bootstrap tercihinin gerekçesi.
- Train Accuracy'nin nasıl hesaplandığı.
