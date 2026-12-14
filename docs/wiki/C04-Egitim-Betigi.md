# C04 · Eğitim Betiği

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M2 · Modelleme |
| Planlanan tarih | 3–5 Aralık 2026 |
| Branch | `feat/<issue-no>-training-script` |
| Issue | [#16](https://github.com/eminekibar/sugarcane-disease-classifier/issues/16) |

## Amaç

CNN ve transfer learning modellerinin hepsini aynı kodla, yapılandırma dosyasından okunan ayarlarla eğiten ve çıktıları [S01](S01-Arayuz-Sozlesmesi.md) biçiminde kaydeden betiği yazmak.

## Yönergedeki karşılığı

> "Uygun optimizer seçimi (Adam, SGD vb.). Uygun loss function belirlenmesi. Batch size ve epoch değerlerinin belirlenmesi. Early Stopping uygulanması. Model Checkpoint kullanılarak en iyi model ağırlıklarının kaydedilmesi. Eğitim sürecinde eğitim ve doğrulama kayıplarının takibi."

> "Test veri seti, hiperparametre optimizasyonu veya model seçiminde kullanılmamalıdır."

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E02 · Proje İskeleti ve Bağımlılıklar](E02-Proje-Iskeleti-ve-Bagimliliklar.md) (Emine)
- [S01 · Arayüz Sözleşmesi](S01-Arayuz-Sozlesmesi.md)
- [C03 · CNN Mimarisi](C03-CNN-Mimarisi.md)

Bu görevi bekleyenler:
- [C05 · Baseline CNN ve Yeniden Boyutlandırma Yöntemi](C05-Baseline-CNN-ve-Yeniden-Boyutlandirma.md)
- [C09 · Transfer Learning Eğitimleri](C09-Transfer-Learning-Egitimleri.md)

## Kapsam

1. Komut: `python -m sugarcane.training.train --config configs/cnn.yaml [anahtar=değer ...]`
2. Model fabrikası: `cnn` veya `transfer:<model_adı>`.
3. Optimizer fabrikası: `adam`, `sgd` (momentum 0.9, Nesterov), `rmsprop`; `learning_rate` ve `weight_decay` parametreleri.
4. Loss: `SparseCategoricalCrossentropy`. Metrik: `accuracy`.
5. Callback'ler:
   - `EarlyStopping(monitor="val_loss", patience=8, min_delta=1e-4, restore_best_weights=True)`
   - `ModelCheckpoint(monitor="val_loss", save_best_only=True)` → `model.keras`
   - `ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3, min_lr=1e-6)`
   - `CSVLogger`, `TerminateOnNaN`
6. En fazla 100 epoch; durma Early Stopping ile.
7. Eğitim sonrası, en iyi ağırlıklarla eğitim (augmentation kapalı), doğrulama ve test tahminleri `npz` olarak yazılır.
8. `evaluate_test=False` modunda (HPO) test kümesi hiç yüklenmez.
9. `run.json` ve `config.yaml` her çalıştırmada yazılır ([S01](S01-Arayuz-Sozlesmesi.md)).
10. Mixed precision, [C02](C02-Egitim-Ortami-Secimi.md) kararına göre yapılandırmadan açılır.
11. Testler:
    - Birim: optimizer fabrikası doğru sınıfı ve parametreleri döndürüyor; yapılandırma üzerine yazma çalışıyor; `evaluate_test=False` iken test verisi yükleme fonksiyonu hiç çağrılmıyor (mock ile).
    - Entegrasyon: sentetik veriyle 1 epoch eğitim, çalıştırma klasöründeki tüm dosyalar oluşuyor, `model.keras` yeniden yüklenip aynı tahmini veriyor.

## Kabul kriterleri

- Testler CI'da geçiyor.
- Aynı betik CNN ve en az bir transfer modeliyle sentetik veride çalışıyor.
- Seçilen eğitim ortamındaki çalıştırıcı notebook'tan betik çalıştırılabiliyor.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Early Stopping ve Checkpoint `val_loss` izler | `val_accuracy` | Kayıp sürekli ve daha az gürültülüdür; doğrulama kümesi yaklaşık 230 görüntü olduğundan doğruluk birkaç görüntüyle sıçrar. |
| `restore_best_weights=True` | Son epoch ağırlıkları | Değerlendirme en iyi doğrulama noktasındaki modelle yapılır. |
| ReduceLROnPlateau | Sabit öğrenme oranı | Kayıp durduğunda öğrenme oranını düşürmek, Early Stopping tetiklenmeden önce ek iyileşme sağlar. HPO'da aranan değer başlangıç öğrenme oranıdır. |
| Sparse categorical cross-entropy | One-hot ile categorical | Etiketler tamsayı; one-hot dönüşümüne gerek kalmaz, sonuç aynıdır. |
| Sınıf ağırlığı yok | `class_weight` | Sınıflar 462–522 arasında, dengeye yakın. Gerekçe raporda belirtilir. |
| HPO modunda test hiç yüklenmez | Test tahmini üretip bakmamak | Yönergenin kuralı kod düzeyinde garanti edilir ve testle denetlenir. |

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

- Eğitim ayarları tablosu (optimizer, loss, batch, epoch, callback parametreleri) ve gerekçeleri.
