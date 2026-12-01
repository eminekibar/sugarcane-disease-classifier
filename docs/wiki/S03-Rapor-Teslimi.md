# S03 · Rapor Teslimi

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Onaylayan | Cemre |
| Milestone | M4 · Rapor ve teslim |
| Planlanan tarih | Taslak yükleme 12 Aralık, final yükleme 13 Aralık 2026 (son tarih 14 Aralık 23:59) |
| Branch | Yok (teslim Teams üzerinden) |
| Issue | [#26](https://github.com/eminekibar/sugarcane-disease-classifier/issues/26) |

## Amaç

Raporun yönergedeki tüm zorunlu maddeleri içerdiğini doğrulamak ve son tarihten önce, yedek süre bırakarak yüklemek.

## Yönergedeki karşılığı

> "Hazırlayacağınız rapor dosyasını PDF formatında yüklemeniz gerekmektedir."

Ödev sayfasında "Birden fazla başvuruya izin verilir" yazıyor; taslak erken yüklenip final sonradan güncellenebilir.

Bahaneler listesindeki ilgili maddeler: "Ödevi verilen linke yükleyemedik!", "Daha iyi ve eksiksiz bir proje sunmak için uğraşırken zamanı geçirdik!", "Projeyi/raporu göndermedik, sunumdan sonra gönderebilir miyiz?"

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [C11 · Rapor: Model Bölümleri ve Birleştirme](C11-Rapor-Model-Bolumleri-ve-Birlestirme.md) (Cemre)
- Hocanın rapor taslağı (dış bağımlılık, henüz gelmedi)

Bu görevi bekleyenler:
- [S04 · Sunum Hazırlığı](S04-Sunum-Hazirligi.md)

## Kapsam

1. Aşağıdaki kontrol listesi PDF üzerinde tek tek işaretlenir; her maddenin rapordaki sayfa numarası yazılır.
2. 12 Aralık: o ana kadarki PDF taslak olarak Teams'e yüklenir.
3. 13 Aralık: final PDF yüklenir. Teams'te "Çalışmam" bölümünde dosyanın göründüğü ve açıldığı ekran görüntüsüyle doğrulanır.
4. PDF dosya adı: hocanın taslağında bir kural varsa ona uyulur.
5. PDF'in bir kopyası GitHub Release'e eklenir.

## Zorunlu madde kontrol listesi

| # | Yönergedeki madde | Rapordaki yeri |
|---|---|---|
| 1 | %70 / %10 / %20 bölme, stratified | |
| 2 | Aynı görüntü veya türevi train-test arasında yok | |
| 3 | Augmentation yalnızca eğitimde | |
| 4 | Val/test yalnızca yeniden boyutlandırma ve normalizasyon | |
| 5 | Test HPO ve model seçiminde kullanılmadı | |
| 6 | Giriş boyutu ve tercih nedeni | |
| 7 | CNN katmanları, en az iki Conv katmanı | |
| 8 | Optimizer, loss, batch size, epoch | |
| 9 | Early Stopping | |
| 10 | Model Checkpoint | |
| 11 | Eğitim ve doğrulama kaybı takibi | |
| 12 | Train, Validation, Test Accuracy | |
| 13 | Train/Val Loss grafikleri, Accuracy ve Loss değişim grafikleri | |
| 14 | Accuracy, Balanced Accuracy, MCC, Precision, Recall, F1 | |
| 15 | Confusion Matrix | |
| 16 | Classification Report | |
| 17 | ROC Curve | |
| 18 | ROC AUC Score | |
| 19 | En az 4 hiperparametre optimize edildi | |
| 20 | Grid / Random / Bayesian / Optuna yöntemlerinden en az biri | |
| 21 | keras.io/api/applications modellerinden en az 4 transfer learning modeli | |
| 22 | Transfer modelleri ile CNN karşılaştırması | |
| 23 | En az bir model kullanıcı uygulamasına dönüştürüldü | |
| 24 | Dosya PDF | |

## Kabul kriterleri

- Kontrol listesindeki 24 maddenin her birine sayfa numarası yazıldı.
- Final PDF 13 Aralık'ta yüklendi ve Teams'te görüldüğü doğrulandı.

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

Yok; bu görev raporun kendisini denetler.
