# C09 · Transfer Learning Eğitimleri

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M2 · Modelleme |
| Planlanan tarih | 6–9 Aralık 2026 |
| Branch | `docs/<issue-no>-transfer-learning-results` |
| Issue | [#21](https://github.com/eminekibar/sugarcane-disease-classifier/issues/21) |

## Amaç

Dört transfer learning modelini aynı veri, aynı giriş boyutu ve aynı sabit eğitim tarifiyle eğitmek, değerlendirmek.

## Yönergedeki karşılığı

> "en az dört model seçerek tasarladığınız CNN modeli ile performanslarını karşılaştırınız. Transfer Learning modellerini optimize etmeye gerek yoktur."

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [C02 · Eğitim Ortamı Seçimi](C02-Egitim-Ortami-Secimi.md)
- [C04 · Eğitim Betiği](C04-Egitim-Betigi.md)
- [C08 · Transfer Learning Modelleri](C08-Transfer-Learning-Modelleri.md)
- [E05 · Stratified Group Split](E05-Stratified-Group-Split.md) (Emine)
- [E06 · Veri Hattı ve Augmentation](E06-Veri-Hatti-ve-Augmentation.md) (Emine)
- [E07 · Değerlendirme Modülü](E07-Degerlendirme-Modulu.md) (Emine; eğitim beklemez, metrik ve grafik üretimi bekler)

C02'de paralel çalıştırma uygun bulunduysa bu görev [C06](C06-Hiperparametre-Optimizasyonu.md) ile aynı anda, farklı ortamda yürütülür.

Bu görevi bekleyenler:
- [C10 · Grad-CAM ve Hata Analizi](C10-Grad-CAM-ve-Hata-Analizi.md)
- [C11 · Rapor: Model Bölümleri ve Birleştirme](C11-Rapor-Model-Bolumleri-ve-Birlestirme.md)
- [E08 · Model Karşılaştırma ve İstatistiksel Testler](E08-Model-Karsilastirma-ve-Istatistiksel-Testler.md) (Emine)
- [S02 · Final Model Seçimi](S02-Final-Model-Secimi.md)

## Kapsam

1. Sabit tarif, dört modelde aynı (`configs/transfer.yaml`):
   - Giriş boyutu ve yeniden boyutlandırma yöntemi: [C05](C05-Baseline-CNN-ve-Yeniden-Boyutlandirma.md) kararı.
   - Augmentation: CNN ile aynı.
   - Batch 32, seed 42.
   - Aşama 1 (öznitelik çıkarma): gövde dondurulmuş, Adam `lr=1e-3`, en fazla 30 epoch, Early Stopping sabırı 5.
   - Aşama 2 (ince ayar): aşama 1'in en iyi ağırlıklarından devam; gövde açılır, BatchNormalization katmanları dondurulmuş kalır; Adam `lr=1e-5`, en fazla 20 epoch, Early Stopping sabırı 5.
2. Her aşamanın sonunda ayrı çalıştırma klasörü ve E07 çıktıları.
3. Her model için eğitim süresi ve en iyi epoch kaydedilir.
4. Dört modelin öğrenme eğrileri tek grafikte karşılaştırılır.
5. Çalıştırma klasörleri kalıcı alana kopyalanır; yolları günlüğe yazılır.

## Kabul kriterleri

- 4 model × 2 aşama = 8 çalıştırmanın tamamı E07 çıktılarıyla birlikte wiki'de.
- Tarifin dört modelde birebir aynı uygulandığı yapılandırma dosyasıyla gösterilmiş.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Sabit, ortak tarif | Her modele ayrı ayar | Yönerge transfer modellerinin optimize edilmesini istemiyor. Tek tarif karşılaştırmayı adil kılar. |
| İki aşamalı eğitim (dondurma, sonra ince ayar) | Yalnızca dondurulmuş gövde | Keras'ın önerdiği standart yöntem. ImageNet ile şeker kamışı yaprağı arasındaki alan farkı büyük olduğundan ince ayar genellikle belirgin kazanç sağlar. Hiperparametre araması yapılmadığı için yönerge dışına çıkılmaz. İki aşama da raporlanır. |
| İnce ayarda çok düşük öğrenme oranı (1e-5) | Aşama 1 ile aynı oran | Ön eğitilmiş ağırlıkların hızla bozulmasını önler. |
| BatchNorm ince ayarda donuk | BatchNorm'u da eğitmek | Küçük batch'lerde BatchNorm istatistiklerinin güncellenmesi ön eğitilmiş ağırlıkları bozar (Keras kılavuzu). |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### 14.12.2026 · Colab eğitimleri
- Yapılan: `notebooks/colab_transfer.ipynb` Colab T4 üzerinde çalıştırıldı (Python 3.13, TF 2.21, Keras 3.15). Çalıştırma klasörleri Drive'da `sugarcane/runs/<model>/<aşama>` altında, indirilen kopya `transfer_runs.zip`.
- Neden (planlanandan sapma): İlk aşama yaklaşık 17–21 dakika sürdü; sekiz eğitimin toplamı 3 saati aşacak ve CNN araması için GPU kalmayacaktı. Yönerge en az dört modeli istiyor, ince ayarı zorunlu tutmuyor. Bu nedenle ince ayar yalnızca EfficientNetV2B0 için yapıldı; MobileNetV3Large ince ayarı başladıktan sonra durduruldu (klasörde `run.json` yok, sonuçlarda kullanılmadı), DenseNet121 ve ResNet50V2 yalnızca dondurulmuş gövdeyle eğitildi.
- Sonuç / çıktı: Aşağıdaki tablo ve her klasörde E07 çıktıları.
- PR: rapor PR'ı

## Sonuçlar

| Model | Aşama | En iyi / çalışan epoch | Train Acc. | Val Acc. | Test Acc. | Test macro-F1 [%95 GA] | Test MCC | Test ROC AUC | Süre (dk) |
|---|---|---|---|---|---|---|---|---|---|
| EfficientNetV2B0 | frozen | 24/29 | 0,876 | 0,835 | 0,794 | 0,792 [0,756–0,825] | 0,746 | 0,966 | 17 |
| EfficientNetV2B0 | finetune | 20/20 | 0,936 | 0,918 | 0,900 | 0,897 [0,866–0,923] | 0,876 | 0,990 | 16 |
| MobileNetV3Large | frozen | 29/30 | 0,883 | 0,840 | 0,861 | 0,857 [0,824–0,888] | 0,827 | 0,975 | 19 |
| DenseNet121 | frozen | 30/30 | 0,886 | 0,840 | 0,855 | 0,852 [0,819–0,883] | 0,819 | 0,980 | 21 |
| ResNet50V2 | frozen | 26/29 | 0,874 | 0,814 | 0,820 | 0,820 [0,785–0,855] | 0,775 | 0,963 | 18 |

- İnce ayar EfficientNetV2B0'da test macro-F1'i 0,792'den 0,897'ye çıkardı; güven aralıkları örtüşmüyor.
- DenseNet121 (30/30) ve EfficientNetV2B0 ince ayarı (20/20) en iyi sonuca son epoch'ta ulaştı; epoch sınırı bu modelleri sınırladı.
- En iyi transfer modeli (doğrulama macro-F1'e göre): EfficientNetV2B0 finetune.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Eğitim tarifi tablosu.
- Her modelin iki aşama sonuçları ve öğrenme eğrileri.
- İnce ayarın kazandırdığı fark.

## Kaynaklar

- [Keras: Transfer learning & fine-tuning](https://keras.io/guides/transfer_learning/)
