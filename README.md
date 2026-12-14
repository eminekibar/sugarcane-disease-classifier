# Sugarcane Disease Classifier

[![CI](https://github.com/eminekibar/sugarcane-disease-classifier/actions/workflows/ci.yml/badge.svg)](https://github.com/eminekibar/sugarcane-disease-classifier/actions/workflows/ci.yml)

YAZ20411 Derin Öğrenme dönem projesi. Şeker kamışı yaprak görüntülerini beş sınıfa ayıran, sıfırdan tasarlanmış bir CNN ile dört transfer learning modelinin eğitimi ve karşılaştırması.

| Sınıf | Açıklama |
|---|---|
| Healthy | Sağlıklı |
| Mosaic | Mozaik |
| RedRot | Kırmızı çürüklük |
| Rust | Pas |
| Yellow | Sarı yaprak |

## Sonuçlar

Test kümesi: 462 görüntü. Modeller eğitim sırasında ve model seçiminde test kümesini görmemiştir.

| Model | Accuracy | Macro F1 | MCC | ROC AUC |
|---|---|---|---|---|
| Özel CNN (Optuna ile ayarlanmış) | **0,920** | **0,918** | **0,900** | **0,993** |
| EfficientNetV2B0 (ince ayar) | 0,900 | 0,897 | 0,876 | 0,990 |
| MobileNetV3Large (dondurulmuş) | 0,861 | 0,857 | | |
| DenseNet121 (dondurulmuş) | 0,855 | 0,852 | | |
| ResNet50V2 (dondurulmuş) | 0,820 | 0,820 | | |
| EfficientNetV2B0 (dondurulmuş) | 0,794 | 0,792 | | |

Özel CNN ile EfficientNetV2B0 (ince ayar) arasındaki fark McNemar testine göre anlamlı değildir (Holm düzeltmeli p = 0,298). Diğer üç transfer modeliyle fark anlamlıdır. Ayrıntılar, güven aralıkları, Confusion Matrix, ROC eğrileri ve Grad-CAM analizi [teslim defterindedir](notebooks/teslim.ipynb).

## Yöntem

- **Veri temizliği:** MD5 ile birebir kopyalar, pHash ve dHash ile yakın kopyalar bulundu. 2521 görüntüden 2311 benzersiz görüntü kaldı.
- **Bölme:** %70 / %10 / %20, `StratifiedGroupKFold` ile. Yakın kopya grupları aynı alt kümede tutuldu, sınıf oranları korundu.
- **Ön işleme:** 224×224 giriş. Veri artırma yalnızca eğitim kümesinde uygulandı.
- **Özel CNN:** Dört blok (2 × Conv–BN–ReLU + MaxPool), Global Average Pooling ve tam bağlı katman. Optuna (TPE + MedianPruner) ile sekiz hiperparametre doğrulama kümesindeki macro F1'e göre arandı.
- **Transfer learning:** EfficientNetV2B0, MobileNetV3Large, DenseNet121 ve ResNet50V2 ImageNet ağırlıklarıyla. Önce taban dondurularak, EfficientNetV2B0 için ardından ince ayarla eğitildi.
- **Değerlendirme:** Accuracy, Balanced Accuracy, MCC, Precision, Recall, F1, ROC AUC, bootstrap %95 güven aralıkları ve McNemar testi.

## Repo yapısı

```
src/sugarcane/
  data/         kopya tespiti, bölme, tf.data hattı
  models/       özel CNN ve transfer modelleri
  training/     eğitim betiği ve Optuna araması
  evaluation/   metrikler, karşılaştırma, McNemar
  explain/      Grad-CAM ve hata analizi
  predict.py    tek fotoğraf için tahmin
configs/        eğitim yapılandırmaları
data/splits/    sabit bölme listesi (görüntüler repoda değil)
notebooks/      Colab eğitim defterleri ve teslim defteri
docs/           rapor ve wiki kaynağı
tests/          birim ve entegrasyon testleri
```

## Kurulum ve çalıştırma

Python 3.10 veya üstü gerekir.

```bash
pip install -e ".[tf,dev]"
```

Veri setini `data/raw/` altına sınıf klasörleriyle (`Healthy/`, `Mosaic/`, ...) yerleştirdikten sonra:

```bash
python -m sugarcane.cli dedup                 # kopya analizi
python -m sugarcane.cli prepare               # görüntüleri hazırla
python -m sugarcane.training.train --config configs/cnn_baseline.yaml
python -m sugarcane.training.hpo --base configs/cnn_baseline.yaml --out artifacts/runs/cnn_hpo --trials 30
python -m sugarcane.cli evaluate --run <eğitim klasörü>
python -m sugarcane.predict --run <eğitim klasörü> foto.jpg
pytest
```

Eğitimler Google Colab'da (T4 GPU) [`colab_transfer.ipynb`](notebooks/colab_transfer.ipynb) ve [`colab_cnn.ipynb`](notebooks/colab_cnn.ipynb) ile yapıldı.

## Dokümantasyon

Proje planı, görevler ve her görevde alınan kararların gerekçeleri [wiki](https://github.com/eminekibar/sugarcane-disease-classifier/wiki) üzerindedir. Wiki'nin kaynağı `docs/wiki/` klasörüdür. Rapor: [`docs/report/rapor.md`](docs/report/rapor.md).

Katkı kuralları: [Çalışma Kuralları](docs/wiki/Calisma-Kurallari.md)

## Ekip

Emine, Cemre
