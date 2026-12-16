# C06 · Hiperparametre Optimizasyonu

| Alan | Değer |
|---|---|
| Sorumlu | Emine (14.12.2026 tarihinde Cemre'den devralındı) |
| Gözden geçiren | Cemre |
| Milestone | M2 · Modelleme |
| Planlanan tarih | 5–8 Aralık 2026 |
| Branch | `feat/<issue-no>-optuna-hpo` |
| Issue | [#18](https://github.com/eminekibar/sugarcane-disease-classifier/issues/18) |

## Amaç

CNN modelinin hiperparametrelerini Optuna ile, yalnızca doğrulama kümesini kullanarak optimize etmek.

## Yönergedeki karşılığı

> "Aşağıdaki hiperparametrelerden en az dört tanesi optimize edilmelidir: Learning Rate, Batch Size, Optimizer, Dropout Rate, Kernel Size, Number of Filters, Dense Layer Neurons, Weight Decay"

> "Aşağıdaki yöntemlerden en az biri kullanmalıdır: Grid Search, Random Search, Bayesian Optimization, Optuna"

> "Test veri seti, hiperparametre optimizasyonu veya model seçiminde kullanılmamalıdır."

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [C05 · Baseline CNN ve Yeniden Boyutlandırma Yöntemi](C05-Baseline-CNN-ve-Yeniden-Boyutlandirma.md)

HPO kodu C04 bittikten sonra sentetik veriyle yazılmaya başlanabilir; gerçek çalıştırma C05'i bekler.

Bu görevi bekleyenler:
- [C07 · Final CNN Eğitimi](C07-Final-CNN-Egitimi.md)

Bu görev projenin en uzun GPU işidir ve kritik yoldadır.

## Kapsam

1. Arama uzayı (yönergedeki 8 hiperparametrenin tamamı):

   | Hiperparametre | Aralık |
   |---|---|
   | Learning rate | log-uniform 1e-4 – 1e-2 |
   | Batch size | {16, 32, 64} |
   | Optimizer | {Adam, SGD, RMSprop} |
   | Dropout | {0.2, 0.3, 0.5} |
   | Kernel size | {3, 5} |
   | Number of filters (`base_filters`) | {16, 32, 64} |
   | Dense neurons | {64, 128, 256} |
   | Weight decay | {0, 1e-4, 1e-3} |

   `base_filters=128` ile 4 blokta son katman 1024 filtreye çıkar ve bellek yetmeyebilir; bu nedenle aralıktan çıkarılmıştır. Yönergedeki 128 değeri modelin 2. bloğunda zaten kullanılır.
2. Sampler: `TPESampler(seed=42, multivariate=True)`. Pruner: `MedianPruner(n_startup_trials=5, n_warmup_steps=5)`.
3. Hedef: en iyi epoch'taki (val loss'a göre geri yüklenen ağırlıklarla) doğrulama macro-F1'i, en büyükleme.
4. Budama için her epoch sonunda `val_accuracy` değeri `trial.report` ile bildirilir; `trial.should_prune()` doğruysa deneme durdurulur.
5. Deneme başına en fazla 40 epoch, Early Stopping sabırı 6.
6. Deneme sayısı: [C05](C05-Baseline-CNN-ve-Yeniden-Boyutlandirma.md)'teki epoch süresinden, toplam 10 GPU saati bütçesine göre hesaplanır; en az 30 deneme hedeflenir. Hesap günlüğe yazılır.
7. Study SQLite'ta (`optuna.db`) kalıcı alanda saklanır; `load_if_exists=True` ile oturum koparsa kaldığı yerden devam eder.
8. Her denemeden sonra `keras.backend.clear_session()` ve `gc.collect()`.
9. Denemeler `evaluate_test=False` ile çalışır.
10. Çıktılar:
    - `configs/best_cnn.yaml` (repoda).
    - `trials.csv`.
    - Optimizasyon geçmişi, parametre önemi (fANOVA), paralel koordinat ve slice grafikleri (`docs/wiki/img/C06-*.png`).
11. Birim testi: HPO amaç fonksiyonu çalıştırılırken test verisini yükleyen fonksiyon çağrılırsa test başarısız olur (mock ile).
12. Entegrasyon testi: sentetik veriyle 2 denemelik study tamamlanıyor, `best_cnn.yaml` oluşuyor.

## Kabul kriterleri

- Study tamamlandı; deneme sayısı, budanan deneme sayısı ve toplam süre yazıldı.
- En iyi parametreler ve 4 grafik wiki'de.
- Testler CI'da geçiyor.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Optuna, TPE sampler | Grid Search, Random Search | 8 hiperparametrenin tam ızgarası 3×3×3×3×2×3×3×3 = 4374 deneme eder, imkânsız. TPE önceki denemelerden öğrenen Bayesian bir yöntemdir; aynı bütçede rastgele aramadan daha iyi bölgeleri bulur. Optuna yönergede açıkça sayılıyor. |
| 8 hiperparametrenin hepsi | Yönergedeki en az 4 | Aynı bütçeyle daha geniş arama; parametre önemi grafiği hangi hiperparametrenin önemli olduğunu gösterir. |
| `multivariate=True` | Bağımsız TPE | Learning rate ile batch size ve optimizer arasındaki etkileşimi modeller. |
| MedianPruner | Budama yok | Kötü giden denemeleri erken durdurarak aynı sürede daha fazla deneme yapılır. |
| Hedef val macro-F1 | Val loss, val accuracy | Raporlanan ana metrikle uyumlu ve sınıf dengesine duyarlı. |
| SQLite'ta kalıcı study | Bellekte | Ücretsiz GPU oturumları kopabilir; denemeler kaybolmaz. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### 14.12.2026 · Arama betiği ve Colab defteri
- Yapılan: `src/sugarcane/training/hpo.py` yazıldı. Arama uzayı Kapsam tablosundaki 8 hiperparametredir. `TPESampler(seed=42, multivariate=True)`, `MedianPruner(n_startup_trials=5, n_warmup_steps=5)`, SQLite study (`load_if_exists=True`). Her deneme `train(..., evaluate_test=False)` çağırır; hedef doğrulama macro-F1'idir. `notebooks/colab_cnn.ipynb` aramayı ve ardından C07 final eğitimini çalıştırır.
- Neden (planlanandan sapmalar): Görev teslim günü devralındı. Yerel CPU'da varsayılan CNN'in bir epoch'u 215 saniye sürdü; arama yalnızca Colab T4 üzerinde, transfer eğitimlerinden sonra yapılabilir. Bu nedenle planlanan 10 GPU saati ve en az 30 deneme yerine **45 dakikalık süre sınırı** (`--minutes 45`), deneme başına **en fazla 15 epoch** ve Early Stopping sabrı 5 kullanıldı. Deneme sayısı bu süreye sığan kadardır ve sonuçta yazılır. Deneme ağırlıkları (`model.keras`) yeniden kullanılmadığı için silinir.
- Sonuç / çıktı: `tests/test_hpo.py`: arama uzayında 8 hiperparametre olduğu; sentetik veriyle 2 denemelik study'nin tamamlandığı, `best_cnn.yaml`, `trials.csv`, `summary.json` oluştuğu; arama sırasında test kümesini yükleyen fonksiyonun hiç çağrılmadığı (monkeypatch ile); aynı hedefle yeniden çalıştırınca deneme eklenmediği.
- PR: bu PR

## Sonuçlar

5 deneme, 5 tamamlandı, 0 budandı; süre 50 dakika (Colab T4, deneme başına yaklaşık 10 dakika).

| Deneme | Val macro-F1 | lr | Batch | Optimizer | Dropout | Kernel | Filtre | Dense | Weight decay |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0,823 | 5,6e-4 | 16 | adam | 0,2 | 5 | 16 | 256 | 1e-3 |
| 1 | 0,804 | 1,9e-4 | 64 | adam | 0,5 | 3 | 32 | 256 | 1e-3 |
| 2 | 0,890 | 1,2e-4 | 16 | rmsprop | 0,3 | 3 | 32 | 256 | 1e-3 |
| 3 | **0,907** | 5,2e-4 | 32 | rmsprop | 0,2 | 3 | 32 | 256 | 0 |
| 4 | 0,836 | 4,2e-4 | 32 | adam | 0,3 | 3 | 16 | 256 | 1e-3 |

En iyi parametreler (`best_cnn.yaml`, Drive'da `runs/cnn_hpo`): deneme 3. Kabul kriterindeki "en az 30 deneme" sağlanamadı; neden Uygulama günlüğünde. Beş denemeyle parametre önemi güvenilir değildir, grafikler yalnızca bilgi amaçlıdır.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Arama uzayı tablosu, yöntem ve gerekçesi.
- En iyi parametreler tablosu.
- Optimizasyon geçmişi ve parametre önemi grafikleri, yorumuyla.

## Kaynaklar

- [Optuna belgeleri](https://optuna.readthedocs.io/)
