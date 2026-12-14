# Sugarcane Disease Classifier

[![CI](https://github.com/eminekibar/sugarcane-disease-classifier/actions/workflows/ci.yml/badge.svg)](https://github.com/eminekibar/sugarcane-disease-classifier/actions/workflows/ci.yml)

YAZ20411 Derin Öğrenme dönem projesi. Şeker kamışı yaprak görüntülerini beş sınıfa ayıran derin öğrenme modelleri ve bu modellerden birini kullanan uygulama.

| Sınıf | Açıklama |
|---|---|
| Healthy | Sağlıklı |
| Mosaic | Mozaik |
| RedRot | Kırmızı çürüklük |
| Rust | Pas |
| Yellow | Sarı yaprak |

## Kapsam

- Kopya ve yakın kopya görüntüleri ayrı alt kümelere düşürmeyen, sınıf oranlarını koruyan %70 / %10 / %20 bölme
- Kendi tasarımımız CNN ve Optuna ile hiperparametre optimizasyonu
- Dört transfer learning modeli ile karşılaştırma
- Accuracy, Balanced Accuracy, MCC, Precision, Recall, F1, Confusion Matrix, Classification Report, ROC eğrisi ve ROC AUC
- Grad-CAM açıklamalı sınıflandırma uygulaması

## Dokümantasyon

Proje planı, görevler ve her görevde alınan kararların gerekçeleri [wiki](https://github.com/eminekibar/sugarcane-disease-classifier/wiki) üzerindedir. Wiki'nin kaynağı bu repodaki `docs/wiki/` klasörüdür.

Katkı kuralları: [Çalışma Kuralları](docs/wiki/Calisma-Kurallari.md)

## Ekip

Emine, Cemre
