# C08 · Transfer Learning Modelleri

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M2 · Modelleme |
| Planlanan tarih | 4–6 Aralık 2026 |
| Branch | `feat/<issue-no>-transfer-models` |
| Issue | [#20](https://github.com/eminekibar/sugarcane-disease-classifier/issues/20) |

## Amaç

keras.io/api/applications listesinden dört ön eğitimli modeli seçmek ve her birini kendi ön işlemesiyle birlikte, aynı sınıflandırma başlığıyla kuran fonksiyonu yazmak.

## Yönergedeki karşılığı

> "https://keras.io/api/applications/ adresinde yer alan modellerden en az dört model seçerek tasarladığınız CNN modeli ile performanslarını karşılaştırınız."

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E02 · Proje İskeleti ve Bağımlılıklar](E02-Proje-Iskeleti-ve-Bagimliliklar.md) (Emine)

Bu görevi bekleyenler:
- [C09 · Transfer Learning Eğitimleri](C09-Transfer-Learning-Egitimleri.md)

## Kapsam

1. Seçilen modeller ve seçim gerekçeleri:

   | Model | Aile | Neden seçildi |
   |---|---|---|
   | ResNet50V2 | Artık bağlantılı (residual) | Yaygın kabul gören karşılaştırma tabanı. |
   | DenseNet121 | Yoğun bağlantılı | Öznitelikleri katmanlar arasında yeniden kullanır; az veriyle iyi genelleme. Bitki hastalığı literatüründe sık kullanılır. |
   | MobileNetV3Large | Mobil, verimli | Düşük parametre ve hızlı çıkarım; uygulama için güçlü aday. |
   | EfficientNetV2B0 | Bileşik ölçekleme | Güncel aile; doğruluk ve verimlilik dengesi. |

   Dört farklı mimari aileden seçilerek karşılaştırmanın yalnızca model boyutunu değil mimari yaklaşımı da ölçmesi sağlanır.
2. `build_transfer_model(name, input_shape, num_classes, dropout, train_base)`:
   - Giriş → modelin kendi ön işleme katmanı → `base(training=False)` → `GlobalAveragePooling2D` → `Dropout(0.3)` → `Dense(5, softmax, dtype="float32")`.
   - `include_top=False`, `weights="imagenet"`.
   - `train_base=False` ise gövde dondurulur.
3. Ön işleme her model için Keras belgesinden doğrulanır ve modelin içine katman olarak eklenir:
   - EfficientNetV2B0 ve MobileNetV3Large: ön işleme modelin içinde gelir (`include_preprocessing=True`), giriş `[0, 255]`.
   - ResNet50V2: `[-1, 1]` aralığına ölçekleme.
   - DenseNet121: `[0, 1]` aralığına ölçekleme ve ImageNet ortalama/standart sapma normalizasyonu.
   - `Lambda` katmanı kullanılmaz; `Rescaling` ve `Normalization` katmanları kullanılır (model kaydetme ve yükleme sorunsuz olsun diye).
4. Birim testleri (`weights=None` ile, CI'da ağırlık indirilmez):
   - Dört model için çıktı şekli `(None, 5)`.
   - `train_base=False` iken gövdedeki eğitilebilir parametre sayısı 0.
   - Modelin içindeki ön işleme katmanının çıktısı, `keras.applications.<model>.preprocess_input` fonksiyonunun aynı rastgele girişteki çıktısıyla `np.allclose` ile eşit.
   - Model kaydedilip yeniden yüklendiğinde aynı tahmini veriyor.

## Kabul kriterleri

- Dört model kuruluyor, testler CI'da geçiyor.
- Her modelin parametre sayısı ve ön işlemesi bu sayfada tablo halinde.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Ön işleme modelin içinde | `preprocess_input`'u veri hattında çağırmak | [S01](S01-Arayuz-Sozlesmesi.md) kararı. Yanlış modelin ön işlemesinin kullanılması sessiz ve sık görülen bir hatadır; testle denetlenir. |
| `base(training=False)` | Varsayılan çağrı | Keras transfer learning kılavuzuna göre BatchNormalization katmanları ince ayar sırasında da çıkarım modunda kalmalıdır; aksi halde ön eğitilmiş istatistikler bozulur. |
| GAP + Dropout + Dense başlığı | Flatten + birden fazla Dense | Az veriyle aşırı öğrenme riskini düşürür; dört modelde de aynı başlık, karşılaştırma adil. |
| Dört farklı aile | Aynı aileden farklı boyutlar | Karşılaştırma mimari yaklaşımların etkisini gösterir. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### 14.12.2026 · Model kurucusu
- Yapılan: `sugarcane.models.transfer.build_transfer_model(name, input_shape, num_classes, dropout, train_base, weights)` yazıldı. Yapı: giriş → modele özgü ön işleme katmanı → ön eğitilmiş gövde (`include_top=False`, `weights="imagenet"`, `training=False` ile çağrılır) → `GlobalAveragePooling2D` → `Dropout(0.3)` → `Dense(5, softmax, float32)`. İnce ayar için `set_base_trainable(model, True)` ve gövdeye erişmek için `base_model(model)` eklendi.
- Neden: Gövde `training=False` ile çağrıldığı için ince ayarda gövde açıldığında da BatchNormalization katmanları çıkarım modunda kalır; Keras transfer learning kılavuzunun önerdiği yöntem budur. Gövdenin ayrı bir alt model olarak tutulması dondurma/açma işlemini tek satıra indirir ve Grad-CAM'de ([C10](C10-Grad-CAM-ve-Hata-Analizi.md)) gövdenin son öznitelik haritasına erişimi kolaylaştırır.
- Sonuç / çıktı: Dört model 224×224 girişte kuruldu:

| Model | Toplam parametre | Gövde | Eğitilen (dondurulmuş gövdeyle) | Ön işleme (model içinde) |
|---|---|---|---|---|
| ResNet50V2 | 23.575.045 | 23.564.800 | 10.245 | `Rescaling(1/127.5, offset=-1)` → [-1, 1] |
| DenseNet121 | 7.042.629 | 7.037.504 | 5.125 | `Rescaling(1/255)` + ImageNet ortalama/std `Normalization` |
| MobileNetV3Large | 3.001.157 | 2.996.352 | 4.805 | Ağın içinde (`include_preprocessing=True`), giriş [0, 255] |
| EfficientNetV2B0 | 5.925.717 | 5.919.312 | 6.405 | Ağın içinde (`include_preprocessing=True`), giriş [0, 255] |

- PR: bu görevin PR'ı

### 14.12.2026 · Testler
- Yapılan: `weights=None` ile 15 birim testi (CI'da ağırlık indirilmez): dört modelde çıktının olasılık dağılımı olması; dondurulmuş gövdede eğitilebilir ağırlık olmaması ve yalnızca sınıflandırma katmanının eğitilmesi; gövdeye giren değerin `keras.applications.<model>.preprocess_input` çıktısıyla aynı olması (dört model için); gövde açıldığında eğitilebilir ağırlık sayısının artması; kaydedilip yeniden yüklenen modelin aynı tahmini vermesi; bilinmeyen model adında hata.
- Neden: Yanlış ön işleme hata vermez, yalnızca doğruluğu sessizce düşürür. Bu yüzden her model için Keras'ın kendi fonksiyonuyla karşılaştırılır. `Lambda` katmanı kullanılmadığı için model `.keras` biçiminde sorunsuz kaydedilip yükleniyor.
- Sonuç / çıktı: 15 test geçti.
- PR: bu görevin PR'ı


## Sonuçlar

Görev kapanırken doldurulur.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Model seçim tablosu ve gerekçeleri.
- Her modelin parametre sayısı ve ön işlemesi.

## Kaynaklar

- [Keras Applications](https://keras.io/api/applications/)
- [Keras: Transfer learning & fine-tuning](https://keras.io/guides/transfer_learning/)
- [Keras EfficientNetV2](https://keras.io/api/applications/efficientnet_v2/)
- [Keras MobileNet](https://keras.io/api/applications/mobilenet)
