# Şeker Kamışı Yaprak Hastalıklarının Evrişimli Sinir Ağları ile Sınıflandırılması

YAZ20411 Derin Öğrenme Dönem Projesi · DATASET-4 Sugarcane Disease

Emine Kibar, Cemre Er · Aralık 2026

Kaynak kod: https://github.com/eminekibar/sugarcane-disease-classifier

## 1. Giriş

Bu çalışmada şeker kamışı yaprak görüntüleri beş sınıfa ayrılmıştır: Healthy (sağlıklı), Mosaic, RedRot, Rust ve Yellow. Sıfırdan tasarlanan bir evrişimli sinir ağının (CNN) hiperparametreleri Optuna ile aranmış, en iyi yapılandırmayla final model eğitilmiş ve Keras Applications kütüphanesinden seçilen dört önceden eğitilmiş model ile karşılaştırılmıştır. Tüm deneylerde aynı veri bölmesi, aynı giriş boyutu ve aynı değerlendirme kodu kullanılmıştır.

## 2. Veri Seti

### 2.1. Genel bakış

Veri seti 5 sınıfta toplam 2521 JPEG görüntüden oluşur. Görüntüler farklı çözünürlüklerde ve çoğunlukla dikey dikdörtgen biçimindedir.

### 2.2. Kopya ve yakın kopya analizi

Aynı görüntünün birden fazla kez bulunması, eğitim ve test kümelerine dağıldığında test başarısını yapay olarak yükseltir (veri sızıntısı). Bu nedenle bölmeden önce iki aşamalı bir kopya analizi yapılmıştır:

1. **Birebir kopyalar:** MD5 özeti aynı olan dosyalardan yalnızca biri tutulmuştur. 210 dosya çıkarılmış, 2311 görüntü kalmıştır.
2. **Yakın kopyalar:** Aynı yaprağın yeniden boyutlandırılmış veya yeniden sıkıştırılmış kopyaları algısal özet (perceptual hash) ile bulunmuştur. İki görüntü, pHash Hamming uzaklığı 8'den ve dHash uzaklığı 14'ten küçük ya da eşit olduğunda aynı gruba alınmıştır; gruplar union-find yapısıyla birleştirilmiştir. Eşik, uzaklığa göre sıralanmış görüntü çiftleri gözle incelenerek belirlenmiştir: uzaklığı 8 ve altındaki 32 çiftin tamamı aynı fotoğrafın kopyasıdır, 10 uzaklıkta ise bu oran %20'ye düşmektedir.

**Tablo 1.** Kopya analizi sonuçları

| Ölçüt | Değer |
|---|---|
| Toplam görüntü | 2521 |
| Çıkarılan birebir kopya | 210 |
| Kalan görüntü | 2311 |
| Grup sayısı | 2285 |
| Birden fazla görüntü içeren grup | 23 (49 görüntü) |
| En büyük grup | 5 görüntü |
| Farklı sınıflara yayılan grup | 0 |

### 2.3. Veri bölme

Veri, grupları bölmeden sınıf oranlarını koruyan `StratifiedGroupKFold` (10 kat) ile ayrılmıştır: 7 kat eğitim, 1 kat doğrulama, 2 kat test. Böylece bir yakın kopya grubunun tamamı tek bir alt kümede kalır. 50 farklı seed denenmiş, hedef oranlardan (%70 / %10 / %20) en az sapan bölme (seed 30) seçilmiştir. Bölme dosyası (`data/splits/split_v1.csv`) repoda sabitlenmiştir ve tüm modeller aynı listeyi kullanır.

**Tablo 2.** Sınıflara göre alt küme boyutları

| Sınıf | Eğitim | Doğrulama | Test | Toplam |
|---|---|---|---|---|
| Healthy | 333 | 48 | 95 | 476 |
| Mosaic | 263 | 37 | 76 | 376 |
| RedRot | 362 | 52 | 104 | 518 |
| Rust | 313 | 45 | 89 | 447 |
| Yellow | 347 | 49 | 98 | 494 |
| **Toplam** | **1618** | **231** | **462** | **2311** |

Bölmeden sonra sızıntı denetimi yapılmıştır: her test görüntüsü için eğitim kümesindeki en yakın görüntünün pHash uzaklığı hesaplanmıştır. En küçük uzaklık 12, medyan 18'dir; kopya eşiği olan 8 ve altında hiçbir çift yoktur.

## 3. Ön İşleme ve Veri Artırma

### 3.1. Giriş boyutu

Tüm modellerde giriş boyutu **224×224×3** seçilmiştir. Gerekçeler:

- Kullanılan dört transfer modelinin ImageNet ön eğitimi 224×224 çözünürlükte yapılmıştır.
- CNN ve transfer modellerinin aynı girişle eğitilmesi karşılaştırmayı adil kılar.
- 128×128 çözünürlükte pas (Rust) ve mozaik lekeleri gibi küçük lezyonlar belirsizleşir; 256×256 ise eğitim süresini artırırken bu veri boyutunda belirgin bir kazanç beklenmez.

Görüntüler önce EXIF yönüne göre düzeltilmiş ve uzun kenarı 512 piksel olacak şekilde (oran korunarak) bir kez küçültülüp önbelleğe alınmıştır. Eğitim sırasında 224×224 boyutuna getirme yöntemi C05 baseline deneyinde belirlenmiştir (Bölüm 5.3).

### 3.2. Normalizasyon

Normalizasyon her modelin içinde yapılır; veri hattı [0, 255] aralığında `float32` görüntü üretir. CNN'de `Rescaling(1/255)` katmanı, transfer modellerinde ise her modelin ön eğitimde kullandığı dönüşüm (ResNet50V2 için [-1, 1], DenseNet121 için ImageNet ortalama/standart sapma normalizasyonu, MobileNetV3Large ve EfficientNetV2B0 için modelin kendi ön işleme katmanı) kullanılmıştır. Bu dönüşümlerin Keras'ın `preprocess_input` fonksiyonlarıyla aynı sonucu verdiği birim testleriyle doğrulanmıştır.

### 3.3. Veri artırma

Veri artırma yalnızca eğitim kümesine, her epoch'ta yeniden rastgele olacak şekilde uygulanmıştır:

- Yatay ve dikey çevirme
- Döndürme (±%15 tur), yakınlaştırma (±%15), kaydırma (±%10); boş kalan alanlar yansıtma ile doldurulur
- Parlaklık ve kontrast (±%20)

Renk tonu ve doygunluk değiştirilmemiştir; çünkü Yellow ve Rust sınıflarını ayıran temel ipucu renktir. Doğrulama ve test görüntülerine yalnızca yeniden boyutlandırma uygulanmıştır.

**Şekil 1.** Aynı eğitim görüntüsünün sekiz farklı veri artırma çıktısı (`docs/wiki/img/E06-augmentation.jpg`)

![Şekil 1](../wiki/img/E06-augmentation.jpg)

## 4. CNN Mimarisi

Model dört evrişim bloğundan oluşur. Her blokta iki adet `Conv2D → BatchNormalization → ReLU` birimi ve ardından 2×2 `MaxPooling2D` bulunur. Filtre sayısı her blokta iki katına çıkar. Son blok çıktısı Global Average Pooling ile vektöre çevrilir; ardından `Dense → BatchNormalization → ReLU → Dropout` ve 5 nöronlu softmax çıkış katmanı gelir.

**Tablo 3.** Varsayılan parametrelerle CNN katman tablosu (base_filters=32, kernel 3×3, dense=128)

| Katman | Tür | Çıktı boyutu | Parametre |
|---|---|---|---|
| rescale | Rescaling (1/255) | 224×224×3 | 0 |
| Blok 1 | 2 × (Conv 3×3 → BN → ReLU) + MaxPool | 112×112×32 | 10.336 |
| Blok 2 | 2 × (Conv → BN → ReLU) + MaxPool | 56×56×64 | 55.808 |
| Blok 3 | 2 × (Conv → BN → ReLU) + MaxPool | 28×28×128 | 222.208 |
| Blok 4 | 2 × (Conv → BN → ReLU) + MaxPool | 14×14×256 | 887.808 |
| gap | GlobalAveragePooling2D | 256 | 0 |
| fc | Dense(128) → BN → ReLU → Dropout | 128 | 33.280 |
| predictions | Dense(5, softmax) | 5 | 645 |
| **Toplam** | | | **1.209.061** |

Tasarım kararları:

- **Global Average Pooling:** Flatten kullanılsaydı ilk tam bağlı katman 14×14×256×128 ≈ 6,4 milyon parametre içerirdi; bu, modelin geri kalanının beş katından fazladır ve yaklaşık 1600 eğitim görüntüsüyle aşırı öğrenmeye yol açar.
- **Blok başına iki 3×3 evrişim:** Havuzlamadan önce iki 3×3 evrişim, tek bir 5×5 evrişimle aynı alıcı alanı daha az parametre ve ek bir doğrusal olmayan katmanla sağlar.
- **Evrişimden sonra BatchNormalization:** Eğitimi kararlı kılar ve öğrenme oranına duyarlılığı azaltır. BatchNormalization kendi kaydırma parametresini içerdiğinden evrişim katmanlarında bias kullanılmamıştır.
- **Çıkış katmanı float32:** Karma hassasiyetli (mixed precision) eğitimde softmax'ın sayısal kararlılığı için.

## 5. Eğitim

### 5.1. Ortak eğitim ayarları

CNN ve transfer modellerinin tamamı aynı eğitim betiğiyle (`sugarcane.training.train`) ve yapılandırma dosyalarıyla eğitilmiştir.

| Ayar | Değer | Gerekçe |
|---|---|---|
| Kayıp fonksiyonu | Sparse categorical cross-entropy | Tek etiketli çok sınıflı sınıflandırma; etiketler tamsayı. |
| Optimizer | Adam (CNN için HPO ile seçildi) | Uyarlamalı öğrenme oranı; varsayılan ayarlarla kararlı. |
| Batch size | 32 (CNN için HPO ile seçildi) | T4 GPU belleğine sığar, BatchNorm istatistikleri için yeterli. |
| Early Stopping | val_loss, sabır 8, en iyi ağırlıklara dönüş | Aşırı öğrenme başladığında eğitimi durdurur. |
| Model Checkpoint | val_loss'a göre en iyi model `model.keras` | En iyi ağırlıklar diske kaydedilir. |
| ReduceLROnPlateau | val_loss, çarpan 0,5, sabır 3 | Doğrulama kaybı durduğunda öğrenme oranını düşürür. |
| Kayıp takibi | Her epoch'ta eğitim ve doğrulama kaybı ile doğruluk (`history.csv`) | Öğrenme eğrileri bu kayıttan çizilir. |

Test kümesi yalnızca son değerlendirmede kullanılmıştır. Hiperparametre araması ve model seçimi yalnızca doğrulama kümesiyle yapılmıştır; arama sırasında test verisini okuyan fonksiyonun hiç çağrılmadığı birim testiyle doğrulanmıştır.

### 5.2. Eğitim ortamı

CNN ve transfer modelleri Google Colab üzerinde NVIDIA Tesla T4 GPU (15 GB) ile eğitilmiştir (Python 3.13, TensorFlow 2.21, Keras 3.15). Baseline CNN eğitimi yerel bilgisayarda (Intel i7-1255U, GPU yok) CPU üzerinde yapılmıştır.

### 5.3. Baseline CNN

Hiperparametre aramasından önce CNN varsayılan parametrelerle (base_filters=32, kernel 3×3, dense=128, dropout 0,3, Adam, öğrenme oranı 1e-3, batch 32) yerel CPU'da 15 epoch eğitilmiştir. Bu çalıştırma test kümesini hiç yüklemez.

**Tablo 4.** Baseline CNN sonuçları (yeniden boyutlandırma: stretch)

| Ölçüt | Değer |
|---|---|
| En iyi epoch / çalışan epoch | 13 / 15 |
| Validation Accuracy | 0,870 |
| Validation macro-F1 | 0,857 |
| Validation MCC | 0,842 |
| En düşük validation loss | 0,355 |
| Epoch süresi (CPU, i7-1255U) | yaklaşık 205 sn |

İlk denemede doğrulama doğruluğu altı epoch boyunca şans düzeyinde (0,16–0,19) kalırken eğitim doğruluğu 0,75'e çıkmıştır. Aynı ağırlıklar doğrulama kümesinde BatchNormalization eğitim modunda 0,632, çıkarım modunda 0,346 doğruluk vermiştir; yani sorun, BatchNormalization hareketli ortalamalarının (Keras varsayılanı momentum 0,99) hızla değişen ağırlıkların gerisinde kalmasıdır. Momentum 0,9'a indirildikten sonra doğrulama doğruluğu Tablo 4'teki düzeye ulaşmıştır.

Planlanan üç yeniden boyutlandırma yönteminin (stretch, pad, center crop) karşılaştırması zaman kısıtı nedeniyle yapılamamış, tüm modellerde stretch kullanılmıştır. Stretch, en-boy oranını bozarak lezyon şeklini bir miktar değiştirir; ancak görüntünün tamamını korur ve kenardaki lezyonları kesmez.

### 5.4. Hiperparametre optimizasyonu

Yönergedeki sekiz hiperparametrenin tamamı Optuna ile aranmıştır.

**Tablo 5.** Arama uzayı

| Hiperparametre | Aralık |
|---|---|
| Learning rate | log-uniform 1e-4 – 1e-2 |
| Batch size | {16, 32, 64} |
| Optimizer | {Adam, SGD (Nesterov momentum 0,9), RMSprop} |
| Dropout | {0,2, 0,3, 0,5} |
| Kernel size | {3×3, 5×5} |
| Number of filters (ilk blok) | {16, 32, 64}; sonraki bloklarda ×2, ×4, ×8 |
| Dense layer neurons | {64, 128, 256} |
| Weight decay | {0, 1e-4, 1e-3} |

- **Yöntem:** Optuna, TPE örnekleyici (`multivariate=True`, seed 42). TPE, önceki denemelerin sonuçlarından olasılık modeli kuran bir Bayesian optimizasyon yöntemidir; tam ızgara araması 4374 deneme gerektirirken aynı bütçede daha iyi bölgelere yönelir.
- **Budama:** MedianPruner. Doğrulama doğruluğu aynı epoch'taki önceki denemelerin medyanının altında kalan denemeler erken durdurulur.
- **Hedef:** En düşük doğrulama kaybındaki ağırlıklarla hesaplanan doğrulama macro-F1 değeri.
- **Bütçe:** 45 dakika, deneme başına en fazla 15 epoch, Early Stopping sabrı 5. Planlanan bütçe 30 denemeydi; teslim günü yaşanan zaman kısıtı nedeniyle süre sınırı kullanılmıştır.

Arama Colab T4 üzerinde 45 dakika sürmüş ve 5 deneme tamamlanmıştır (her deneme yaklaşık 10 dakika). MedianPruner ilk 5 denemeyi budamadan referans olarak kullandığından hiçbir deneme budanmamıştır.

**Tablo 6.** Optuna denemeleri (hedef: doğrulama macro-F1)

| Deneme | Val macro-F1 | Learning rate | Batch | Optimizer | Dropout | Kernel | Filtre | Dense | Weight decay |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0,823 | 5,6e-4 | 16 | Adam | 0,2 | 5×5 | 16 | 256 | 1e-3 |
| 1 | 0,804 | 1,9e-4 | 64 | Adam | 0,5 | 3×3 | 32 | 256 | 1e-3 |
| 2 | 0,890 | 1,2e-4 | 16 | RMSprop | 0,3 | 3×3 | 32 | 256 | 1e-3 |
| **3** | **0,907** | **5,2e-4** | **32** | **RMSprop** | **0,2** | **3×3** | **32** | **256** | **0** |
| 4 | 0,836 | 4,2e-4 | 32 | Adam | 0,3 | 3×3 | 16 | 256 | 1e-3 |

En iyi yapılandırma (deneme 3) final eğitimde kullanılmıştır: RMSprop, öğrenme oranı 5,2e-4, batch 32, dropout 0,2, 3×3 çekirdek, ilk blokta 32 filtre, 256 nöronlu tam bağlı katman, weight decay yok. Baseline'a göre (Tablo 4) doğrulama macro-F1 0,857'den 0,907'ye yükselmiştir.

En iyi iki deneme RMSprop ve ilk blokta 32 filtre kullanmaktadır; 16 filtreli denemeler (0 ve 4) daha düşük kalmıştır. Ancak 5 deneme, hiperparametrelerin etkisi hakkında genelleme yapmak için azdır: TPE ilk denemelerde rastgele örnekleme yapar ve dense katman için beş denemede de 256 seçilmiştir. Bu nedenle parametre önemi grafiği yorumlanmamış, yalnızca bilgi amacıyla verilmiştir.

### 5.5. Transfer learning

Keras Applications'tan dört model seçilmiştir: EfficientNetV2B0, MobileNetV3Large, DenseNet121 ve ResNet50V2. Seçimde farklı mimari aileleri (ölçeklenmiş verimli ağ, mobil ağ, yoğun bağlantılı ağ, artık bağlantılı ağ) ve farklı boyutlar (3,0 – 23,6 milyon parametre) temsil edilmiştir.

Her modelde ImageNet ağırlıklı gövde dondurulmuş, üzerine `GlobalAveragePooling2D → Dropout(0,3) → Dense(5, softmax)` başlığı eklenmiştir. Yönerge transfer modellerinin optimize edilmesini istemediğinden dört modele aynı sabit tarif uygulanmıştır:

- **Aşama 1 (frozen):** Gövde dondurulmuş, yalnızca başlık eğitilir. Adam, öğrenme oranı 1e-3, en fazla 30 epoch, Early Stopping sabrı 5.
- **Aşama 2 (finetune):** Aşama 1'in en iyi ağırlıklarından devam edilir, gövde açılır (BatchNormalization katmanları çıkarım modunda kalır). Adam, öğrenme oranı 1e-5, en fazla 20 epoch.

**Tablo 7.** Transfer modellerinin parametre sayıları (224×224)

| Model | Toplam parametre | Aşama 1'de eğitilen |
|---|---|---|
| ResNet50V2 | 23.575.045 | 10.245 |
| DenseNet121 | 7.042.629 | 5.125 |
| EfficientNetV2B0 | 5.925.717 | 6.405 |
| MobileNetV3Large | 3.001.157 | 4.805 |

Zaman kısıtı nedeniyle Aşama 2 yalnızca EfficientNetV2B0 ve MobileNetV3Large için uygulanmıştır; DenseNet121 ve ResNet50V2 Aşama 1 sonuçlarıyla karşılaştırılmıştır.

## 6. Değerlendirme Yöntemi

Tüm modeller aynı test kümesinde (462 görüntü) aynı kodla değerlendirilmiştir (`sugarcane.cli evaluate`).

- **Metrikler:** Accuracy, Balanced Accuracy, Matthews Correlation Coefficient (MCC), Precision, Recall ve F1-Score (macro ve weighted ortalama), one-vs-rest macro ROC AUC. Sınıflar arasında hafif dengesizlik (376 – 518) bulunduğundan ana ölçüt olarak macro-F1 ve MCC kullanılmıştır.
- **Görseller:** Confusion matrix, classification report, sınıf bazında ROC eğrileri, eğitim ve doğrulama kaybı ile doğruluk eğrileri.
- **Güven aralığı:** Test görüntüleri 1000 kez yerine koyarak yeniden örneklenmiş (bootstrap), metrikler için %95 güven aralığı verilmiştir.
- **İstatistiksel karşılaştırma:** CNN ile her transfer modeli arasında McNemar testi uygulanmıştır (uyumsuz çift sayısı 25'in altındaysa kesin binom testi, değilse süreklilik düzeltmeli ki-kare). Dört karşılaştırma için Holm düzeltmesi yapılmıştır.
- **Çıkarım süresi:** CPU'da tek görüntü için, 10 ısınma çalıştırmasından sonra 100 tekrarın medyanı.

## 7. Sonuçlar

### 7.1. CNN

Optuna'nın en iyi yapılandırması (Bölüm 5.4) seed 42 ile en fazla 40 epoch, Early Stopping sabrı 8 ile eğitilmiştir. Eğitim 38. epoch'ta durmuş, en düşük doğrulama kaybı 30. epoch'ta elde edilmiş ve bu epoch'un ağırlıkları geri yüklenmiştir (süre 23 dakika, Colab T4). Planlanan üç seed'li tekrar zaman kısıtı nedeniyle yapılamamıştır; bu nedenle aşağıdaki sonuçlar tek bir eğitime aittir.

**Tablo 8.** Final CNN: Train, Validation ve Test Accuracy

| Ölçüt | Değer |
|---|---|
| Train Accuracy | 0,953 |
| Validation Accuracy | 0,913 |
| Test Accuracy | 0,920 |

**Tablo 9.** Final CNN test metrikleri (462 görüntü, bootstrap %95 güven aralığı)

| Metrik | Değer | %95 GA |
|---|---|---|
| Accuracy | 0,920 | 0,894 – 0,944 |
| Balanced Accuracy | 0,919 | 0,892 – 0,944 |
| MCC | 0,900 | 0,868 – 0,930 |
| Precision (macro) | 0,919 | |
| Recall (macro) | 0,919 | |
| F1-Score (macro) | 0,918 | 0,891 – 0,943 |
| ROC AUC (macro, one-vs-rest) | 0,993 | 0,989 – 0,997 |

**Tablo 10.** Final CNN classification report (test)

| Sınıf | Precision | Recall | F1-Score | Destek |
|---|---|---|---|---|
| Healthy | 0,926 | 0,916 | 0,921 | 95 |
| Mosaic | 0,805 | 0,921 | 0,859 | 76 |
| RedRot | 0,935 | 0,962 | 0,948 | 104 |
| Rust | 0,941 | 0,899 | 0,920 | 89 |
| Yellow | 0,989 | 0,898 | 0,941 | 98 |
| Macro ortalama | 0,919 | 0,919 | 0,918 | 462 |

Sınıf bazında ROC AUC değerleri 0,987 (Mosaic) ile 0,998 (RedRot) arasındadır. Öğrenme eğrileri, confusion matrix ve ROC eğrileri teslim defterinde ilgili hücrelerin çıktısındadır.

Öğrenme eğrilerinin yorumu: İlk 12 epoch'ta doğrulama kaybı dalgalı seyretmiştir (0,39 ile 1,56 arası). Bunun nedeni, BatchNormalization istatistiklerinin ve öğrenme oranının (5,2e-4) eğitimin başında görece yüksek olmasıdır. ReduceLROnPlateau öğrenme oranını adım adım 4e-6'ya indirdikçe doğrulama kaybı 0,23 civarında kararlı hâle gelmiştir. En iyi epoch'ta eğitim kaybı 0,160, doğrulama kaybı 0,226'dır; eğitim ve doğrulama doğruluğu arasındaki fark (0,946 – 0,913) yaklaşık 3 puandır. Bu fark sınırlı bir aşırı öğrenmeye işaret eder; Early Stopping ve veri artırma bunu kontrol altında tutmuştur. Test doğruluğunun (0,920) doğrulama doğruluğuna (0,913) yakın olması, modelin doğrulama kümesine aşırı uyum sağlamadığını göstermektedir.

En zayıf sınıf Mosaic'tir (F1 0,859): recall yüksek (0,921) ancak precision düşüktür (0,805), yani model diğer sınıflardaki bazı görüntüleri Mosaic olarak etiketlemektedir.

### 7.2. Transfer learning modelleri

**Tablo 11.** Transfer learning modellerinin sonuçları (test: 462 görüntü; köşeli parantez içinde bootstrap %95 güven aralığı)

| Model | Aşama | En iyi / çalışan epoch | Train Acc. | Val Acc. | Test Acc. | Test Balanced Acc. | Test macro-F1 | Test MCC | Test ROC AUC | Süre (dk) |
|---|---|---|---|---|---|---|---|---|---|---|
| EfficientNetV2B0 | frozen | 24/29 | 0,876 | 0,835 | 0,794 | 0,794 | 0,792 [0,756–0,825] | 0,746 | 0,966 | 17 |
| EfficientNetV2B0 | finetune | 20/20 | 0,936 | 0,918 | **0,900** | **0,895** | **0,897** [0,866–0,923] | **0,876** | **0,990** | 16 |
| MobileNetV3Large | frozen | 29/30 | 0,883 | 0,840 | 0,861 | 0,855 | 0,857 [0,824–0,888] | 0,827 | 0,975 | 19 |
| DenseNet121 | frozen | 30/30 | 0,886 | 0,840 | 0,855 | 0,851 | 0,852 [0,819–0,883] | 0,819 | 0,980 | 21 |
| ResNet50V2 | frozen | 26/29 | 0,874 | 0,814 | 0,820 | 0,822 | 0,820 [0,785–0,855] | 0,775 | 0,963 | 18 |

Gözlemler:

- **İnce ayarın etkisi:** EfficientNetV2B0'da gövdenin açılması test doğruluğunu 0,794'ten 0,900'e, macro-F1'i 0,792'den 0,897'ye çıkarmıştır. İki aşamanın güven aralıkları örtüşmemektedir. ImageNet fotoğrafları ile yaprak lezyonları arasındaki alan farkı büyük olduğundan yalnızca sınıflandırıcı başlığının eğitilmesi yetersiz kalmaktadır.
- **Dondurulmuş gövdelerde sıralama:** MobileNetV3Large (0,857) ve DenseNet121 (0,852) birbirine yakındır; ResNet50V2 en büyük model olmasına rağmen en düşük sonucu vermiştir (0,820). Model boyutu tek başına başarıyı belirlememektedir.
- **Epoch sınırı:** DenseNet121 (30/30) ve EfficientNetV2B0 ince ayar aşaması (20/20) en iyi sonuca son epoch'ta ulaşmıştır; bu modeller daha uzun eğitilirse sonuçların artması beklenir.
- **Sınıf bazında (EfficientNetV2B0 finetune):** En düşük recall Mosaic (0,789) ve Yellow (0,847) sınıflarındadır. En sık hata Mosaic görüntülerinin Healthy olarak tahmin edilmesidir (9 görüntü). Mozaik belirtisi açık yeşil ince çizgilerden oluştuğundan erken evrede sağlıklı yaprağa çok benzer.

### 7.3. Karşılaştırma

Karşılaştırmada her transfer modelinin doğrulama macro-F1'i en yüksek aşaması kullanılmıştır (EfficientNetV2B0 için ince ayar, diğerleri için dondurulmuş gövde).

**Tablo 12.** Modellerin test kümesi karşılaştırması

| Model | Val Acc. | Test Acc. | Balanced Acc. | MCC | Precision | Recall | F1 | ROC AUC | Parametre | Dosya (MB) |
|---|---|---|---|---|---|---|---|---|---|---|
| **Özel CNN** | 0,913 | **0,920** | **0,919** | **0,900** | **0,919** | **0,919** | **0,918** | **0,993** | 1.242.981 | 9,6 |
| EfficientNetV2B0 (finetune) | 0,918 | 0,900 | 0,895 | 0,876 | 0,903 | 0,895 | 0,897 | 0,990 | 5.925.717 | 68,4 |
| MobileNetV3Large (frozen) | 0,840 | 0,861 | 0,855 | 0,827 | 0,860 | 0,855 | 0,857 | 0,975 | 3.001.157 | 12,1 |
| DenseNet121 (frozen) | 0,840 | 0,855 | 0,851 | 0,819 | 0,858 | 0,851 | 0,852 | 0,980 | 7.042.629 | 28,4 |
| ResNet50V2 (frozen) | 0,814 | 0,820 | 0,822 | 0,775 | 0,819 | 0,822 | 0,820 | 0,963 | 23.575.045 | 90,7 |

**Tablo 13.** CNN ile transfer modelleri arasında McNemar testi (test kümesi, Holm düzeltmeli)

| Karşılaştırma | Yalnız CNN doğru | Yalnız diğer model doğru | p | p (Holm) |
|---|---|---|---|---|
| CNN – EfficientNetV2B0 (finetune) | 34 | 25 | 0,298 | 0,298 |
| CNN – MobileNetV3Large (frozen) | 49 | 22 | 0,002 | 0,004 |
| CNN – DenseNet121 (frozen) | 55 | 25 | 0,001 | 0,004 |
| CNN – ResNet50V2 (frozen) | 72 | 26 | < 0,001 | < 0,001 |

Özel CNN, test kümesindeki tüm metriklerde en yüksek değeri almıştır. Dondurulmuş gövdeli üç transfer modeline göre fark istatistiksel olarak anlamlıdır (Holm düzeltmeli p < 0,01). EfficientNetV2B0 ince ayar modeline göre ise CNN'in 2 puanlık doğruluk üstünlüğü anlamlı değildir (p = 0,298): iki modelin yalnızca birinin doğru bildiği 59 görüntünün 34'ünü CNN, 25'ini EfficientNetV2B0 doğru sınıflandırmıştır ve bu dağılım tesadüfle açıklanabilir. Ayrıca doğrulama kümesinde EfficientNetV2B0 (0,918) CNN'den (0,913) biraz yüksektir. Bu nedenle iki model arasında kesin bir üstünlük iddia edilmemektedir; CNN aynı test başarısını yaklaşık beş kat daha az parametre ve yedi kat daha küçük model dosyasıyla sağlamaktadır. Ancak Bölüm 7.5'teki veri seti dışı denemede EfficientNetV2B0 daha iyi genellemiştir.

Planlanan CPU çıkarım süresi ölçümü teslim öncesinde tamamlanamamıştır.

### 7.4. Grad-CAM ve hata analizi

Grad-CAM, sınıf skorunun son evrişim çıktısına göre gradyanlarını kullanarak modelin karar verirken görüntünün hangi bölgelerine baktığını gösterir. Her sınıftan bir doğru ve (varsa) bir yanlış test örneği için ısı haritaları üretilmiştir.

EfficientNetV2B0 (finetune) için doğru sınıflandırılan Rust, Yellow ve RedRot örneklerinde ısı haritası lezyonların bulunduğu bölgelerde yoğunlaşmaktadır: pas lekeleri, sararmış yaprak kenarı ve kırmızı çürüklük bölgesi. Healthy örneğinde ise etkinliğin bir kısmı yaprak dışındaki arka plana düşmektedir; bu, modelin sağlıklı sınıfında kısmen arka plan ipuçlarını kullanabildiğini göstermektedir. Yanlış sınıflandırılan örneklerin güven değerleri düşüktür (%47–%63); model bu görüntülerde kararsızdır. Hatalı RedRot → Rust tahmininde ısı haritası kırmızı lezyon çizgisi üzerindedir: iki hastalık da kırmızı-kahverengi renk taşıdığından karışmaktadır.

Özel CNN'de ısı haritaları büyük ölçüde yaprak yüzeyi üzerindedir; Healthy, Rust ve Yellow örneklerinde etkinlik yaprağın orta damarı boyunca ve lekeli bölgelerde yoğunlaşmaktadır. Arka plan etkisi EfficientNetV2B0'a göre daha azdır. Yanlış örneklerden Rust → Yellow tahmini (%96 güven) dikkat çekicidir: görüntüdeki yaprak hem pas lekeleri hem de belirgin sararma taşımaktadır ve model sararmış kenarlara odaklanmıştır. Bu örnek, tek etiketli sınıflandırmanın birden fazla belirti taşıyan yapraklarda yetersiz kalabileceğini göstermektedir. Diğer yanlış örneklerde güven düşüktür (%57–%75).

### 7.5. Veri seti dışı fotoğraflarla deneme

Test kümesi, eğitim verisiyle aynı kaynaktan gelir. Modellerin farklı kaynaktaki fotoğraflarda nasıl davrandığını görmek için internetteki görsel aramasından her sınıf için bir fotoğraf indirilmiş (arama terimleri: "sugarcane rust leaf", "sugarcane red rot leaf", "sugarcane mosaic virus leaf", "sugarcane yellow leaf disease", "healthy sugarcane leaf") ve özel CNN ile en iyi transfer modeli olan EfficientNetV2B0'a verilmiştir. Tahmin için kullanıcı uygulamasında da kullanılacak `sugarcane.predict` modülü kullanılmıştır.

**Tablo 14.** Veri seti dışı fotoğraflarda tahminler

| Gerçek sınıf (arama terimi) | Özel CNN | EfficientNetV2B0 (finetune) |
|---|---|---|
| Rust | RedRot (%72,6) ✗ | Rust ✓ |
| RedRot | RedRot (%97,9) ✓ | RedRot ✓ |
| Mosaic | RedRot (%92,9) ✗ | Rust ✗ |
| Yellow | RedRot (%63,6) ✗ | Yellow ✓ |
| Healthy | Mosaic (%47,4) ✗ | RedRot ✗ |
| **Doğru** | **1 / 5** | **3 / 5** |

Test kümesinde en yüksek başarıyı gösteren özel CNN, veri seti dışındaki fotoğrafların beşinden yalnızca birini doğru sınıflandırmış ve dördüne RedRot demiştir. EfficientNetV2B0 beş fotoğraftan üçünü doğru bilmiştir. İnternetten alınan fotoğraflar veri setindekilerden farklıdır: küçük (225–480 piksel), çoğunlukla kare kırpılmış, yakın çekim ve farklı ışık koşullarındadır. Bu bir alan kayması (domain shift) örneğidir. Sıfırdan eğitilen CNN yalnızca bu veri setinin çekim koşullarını öğrenmişken, milyonlarca ImageNet görüntüsüyle ön eğitilmiş model daha genel özellikler taşımaktadır. Beş fotoğraf kesin bir sonuç için yetersizdir ve etiketler uzman tarafından doğrulanmamıştır; yine de bu deneme, test kümesi başarısının gerçek kullanım koşullarına doğrudan aktarılamayacağını göstermektedir.

## 8. Tartışma ve Sınırlılıklar

**Sıfırdan eğitilen CNN'in transfer modelleriyle yarışabilmesi.** Veri setinde yaklaşık 1600 eğitim görüntüsü olmasına rağmen 1,2 milyon parametreli CNN, dondurulmuş gövdeli transfer modellerini anlamlı biçimde geçmiştir. Olası nedenler: (1) Hastalık belirtileri renk ve doku gibi düşük seviyeli özelliklerdir; bunlar için ImageNet'in nesne düzeyindeki özellikleri gerekli değildir. (2) Dondurulmuş gövdelerde yalnızca 5–10 bin parametre eğitilmiş, özellikler yeni alana uyarlanmamıştır. Gövde açıldığında (EfficientNetV2B0 ince ayar) transfer modeli CNN ile aynı düzeye çıkmıştır. (3) CNN için hiperparametre araması yapılmış, transfer modelleri yönerge gereği optimize edilmemiştir; karşılaştırma bu açıdan CNN lehinedir.

**Veri sızıntısının önlenmesi.** Yakın kopyaların gruplanması ve grup bazlı bölme sayesinde test sonuçları, eğitimde görülen fotoğrafların kopyalarıyla şişirilmemiştir. Test ile eğitim arasındaki en küçük algısal uzaklığın kopya eşiğinin üzerinde olması bunu doğrulamaktadır.

**Hata türleri.** İki modelde de en çok karışan sınıflar Mosaic ile Healthy ve Rust ile RedRot'tur. Mozaik belirtisi erken evrede sağlıklı yaprağa benzeyen açık yeşil çizgilerden, pas ve kırmızı çürüklük ise benzer kırmızı-kahverengi lekelerden oluşur. Grad-CAM haritaları, doğru tahminlerde modelin lezyon bölgelerine baktığını; bazı sağlıklı yaprak örneklerinde ise arka planı da kullandığını göstermektedir.

**Sınırlılıklar.**

- Hiperparametre araması 45 dakikayla sınırlı kalmış, yalnızca 5 deneme yapılabilmiştir. Daha uzun bir arama daha iyi bir yapılandırma bulabilir; parametre önemi bu kadar az denemeyle güvenilir değildir.
- Final CNN tek seed ile eğitilmiştir. Ağırlık başlatmaya bağlı değişkenlik ölçülmemiştir; CNN ile EfficientNetV2B0 arasındaki küçük fark farklı bir seed ile tersine dönebilir.
- İnce ayar yalnızca EfficientNetV2B0'a uygulanmıştır. Diğer üç modelin ince ayarlı sonuçları bilinmemektedir.
- DenseNet121 ve EfficientNetV2B0 ince ayar aşaması en iyi sonuca son epoch'ta ulaşmıştır; epoch sınırı bu modelleri sınırlamış olabilir.
- Yeniden boyutlandırma yöntemi (stretch) deneyle seçilmemiştir.
- Görüntüler tek bir veri setinden gelmektedir. Bölüm 7.5'teki küçük denemede özel CNN veri seti dışındaki beş fotoğraftan yalnızca birini doğru sınıflandırmıştır; farklı kaynaklardan toplanmış, etiketleri doğrulanmış bir dış test kümesiyle sistematik bir değerlendirme yapılmamıştır.

## 9. Sonuç

Şeker kamışı yaprak görüntülerinin beş sınıfa ayrılması için sıfırdan tasarlanan bir CNN ve dört transfer learning modeli aynı veri bölmesi ve aynı değerlendirme koduyla karşılaştırılmıştır. Optuna ile seçilen hiperparametrelerle eğitilen CNN, test kümesinde 0,920 doğruluk, 0,918 macro-F1, 0,900 MCC ve 0,993 ROC AUC elde etmiştir. CNN, dondurulmuş gövdeli MobileNetV3Large, DenseNet121 ve ResNet50V2'den istatistiksel olarak anlamlı biçimde daha başarılıdır; gövdesi ince ayarlanmış EfficientNetV2B0 ile (test doğruluğu 0,900) arasındaki fark anlamlı değildir. Transfer modellerinde ince ayarın etkisi belirgindir (EfficientNetV2B0'da doğruluk 0,794'ten 0,900'e). İnternetten alınan beş fotoğrafla yapılan denemede ise EfficientNetV2B0 (3/5) özel CNN'den (1/5) daha iyi sonuç vermiştir; bu nedenle kullanıcı uygulaması için EfficientNetV2B0 daha güvenli bir seçimdir. Daha uzun hiperparametre araması, çok seed'li tekrar ve tüm transfer modellerine ince ayar uygulanması sonraki çalışma olarak önerilmektedir.

## Ek A. Yazılım Süreci

- **Proje yönetimi:** Her görev bir GitHub issue'su, proje panosunda bir kart ve bir wiki sayfasıdır. Her iş ayrı bir dalda yapılmış, pull request ile ana dala alınmıştır.
- **Commit kuralı:** Conventional Commits (`feat`, `fix`, `docs`, `ci` vb.); commitlint ile denetlenir.
- **Sürekli entegrasyon:** Her pull request'te GitHub Actions ile kod stili (ruff), birim testleri, entegrasyon testleri, wiki bağlantı denetimi ve commit mesajı denetimi çalışır.
- **Testler:** Veri bölme, sızıntı denetimi, veri hattı, modeller, eğitim betiği, hiperparametre araması, metrikler ve Grad-CAM için birim ve entegrasyon testleri.
- **Yeniden üretilebilirlik:** Bağımlılıklar `uv.lock` ile sabitlenmiştir. Her eğitim klasörü kullanılan yapılandırmayı, git commit kimliğini, kütüphane sürümlerini ve GPU bilgisini içerir.
