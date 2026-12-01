# S01 · Arayüz Sözleşmesi

| Alan | Değer |
|---|---|
| Sorumlu | Emine (yazar) |
| Onaylayan | Cemre |
| Milestone | M1 · Altyapı ve veri |
| Planlanan tarih | 1 Aralık 2026 (30 dakikalık ortak toplantı) |
| Branch | `docs/<issue-no>-interface-contract` |
| Issue | [#24](https://github.com/eminekibar/sugarcane-disease-classifier/issues/24) |

## Amaç

Veri hattı, model, eğitim ve değerlendirme modülleri farklı kişiler tarafından aynı anda yazılıyor. Bu sayfa modüller arasındaki veri biçimlerini ve fonksiyon imzalarını sabitler. Böylece hiçbir üye diğerinin kodunun bitmesini beklemeden kendi kodunu ve testlerini yazabilir.

## Yönergedeki karşılığı

Doğrudan bir madde yok. Yönergedeki tüm aşamaların (4.1–4.5) aynı veri bölmesi ve aynı değerlendirme koduyla yapılmasını garanti eder; modeller arası karşılaştırmanın adil olması buna bağlıdır.

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E02 · Proje İskeleti ve Bağımlılıklar](E02-Proje-Iskeleti-ve-Bagimliliklar.md) (sayfanın repoya girmesi için; toplantı E02'yi beklemez)

Bu görevi bekleyenler:
- [E06 · Veri Hattı ve Augmentation](E06-Veri-Hatti-ve-Augmentation.md)
- [E07 · Değerlendirme Modülü](E07-Degerlendirme-Modulu.md)
- [E10 · Uygulama Geliştirme](E10-Uygulama-Gelistirme.md)
- [C04 · Eğitim Betiği](C04-Egitim-Betigi.md) (Cemre)

## Sözleşme (toplantıda onaylanacak taslak)

### Sınıflar

Sıra sabittir, indeksler bu sıraya göre verilir:

| İndeks | Klasör | Türkçe ad |
|---|---|---|
| 0 | Healthy | Sağlıklı |
| 1 | Mosaic | Mozaik |
| 2 | RedRot | Kırmızı çürüklük |
| 3 | Rust | Pas |
| 4 | Yellow | Sarı yaprak |

### Bölme listesi (`data/splits/split_v1.csv`)

Sütunlar: `path` (veri köküne göre göreli yol), `label` (klasör adı), `label_idx`, `md5`, `phash`, `group_id`, `split` (`train` / `val` / `test`).

### Veri hattı çıktısı

- Görüntü: `float32`, `[0, 255]` aralığı, şekil `(B, H, W, 3)`.
- Etiket: `int32`, şekil `(B,)`.
- Normalizasyon veri hattında yapılmaz. Her model kendi ön işleme katmanını içerir.

Neden: Transfer learning modellerinin her birinin ön işlemesi farklıdır. Ön işleme modelin içinde olursa eğitimde ve uygulamada aynı işlem garanti edilir, veri hattı tek tip kalır.

### Model çıktısı

- Son katman `softmax`, `float32` (mixed precision açık olsa da), şekil `(B, 5)`.

### Fonksiyon imzaları

```python
# sugarcane.data.pipeline
def build_dataset(manifest_path, split, img_size, batch_size, resize_method, augment, seed) -> tf.data.Dataset

# sugarcane.models.cnn
def build_cnn(input_shape, num_classes, base_filters, kernel_size, dropout, dense_units) -> keras.Model

# sugarcane.models.transfer
def build_transfer_model(name, input_shape, num_classes, dropout, train_base) -> keras.Model

# sugarcane.training.train
def train(config: dict, run_dir: Path, evaluate_test: bool = True) -> Path

# sugarcane.evaluation.evaluate
def evaluate_run(run_dir: Path) -> dict
```

### Çalıştırma klasörü (`artifacts/runs/<model>/<run_id>/`)

| Dosya | İçerik |
|---|---|
| `config.yaml` | Çalıştırmada kullanılan yapılandırmanın tamamı |
| `run.json` | Git commit SHA, tarih, seed, TensorFlow sürümü, GPU adı, eğitim süresi, en iyi epoch |
| `model.keras` | En iyi doğrulama kaybındaki ağırlıklar |
| `history.json` | Keras `History.history` sözlüğü |
| `predictions_train.npz` | Augmentation ve dropout olmadan eğitim kümesi tahminleri |
| `predictions_val.npz` | Doğrulama kümesi tahminleri |
| `predictions_test.npz` | Test kümesi tahminleri (HPO denemelerinde üretilmez) |
| `metrics_<split>.json` | E07 çıktısı |
| `figures/` | E07 çıktısı |

`npz` anahtarları: `y_true` (int, N), `y_prob` (float32, N×5), `paths` (str, N), `class_names` (str, 5).

### Değişiklik kuralı

Sözleşme değişikliği bu sayfayı güncelleyen bir PR ile yapılır ve iki üyenin onayını gerektirir.

## Kabul kriterleri

- Yukarıdaki taslak toplantıda gözden geçirildi, gerekli değişiklikler yapıldı.
- İki üye PR'ı onayladı.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Ön işleme model içinde | Veri hattında model bazlı ön işleme | Eğitim-uygulama tutarsızlığını önler; uygulama ham görüntüyü doğrudan modele verir |
| Tahminler dosyaya yazılır, metrikler ayrı hesaplanır | Metrikleri eğitim betiği içinde hesaplamak | Eğitim ve değerlendirme kodu bağımsız geliştirilir; metrik kodu değişirse model yeniden eğitilmez |
| Eğitim doğruluğu temiz eğitim tahminlerinden hesaplanır | Keras'ın eğitim sırasında raporladığı accuracy | Keras değeri augmentation ve dropout açıkken hesaplanır; yönergenin istediği "Train Accuracy" için modelin gerçek eğitim başarısı gerekir |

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

- Yazılım mimarisi şeması (modüller ve aralarındaki veri akışı), E12'deki "Yazılım süreci" bölümüne girer.
