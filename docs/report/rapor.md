# Şeker Kamışı Yaprak Hastalıklarının Evrişimli Sinir Ağları ile Sınıflandırılması

YAZ20411 Derin Öğrenme Dönem Projesi · DATASET-4 Sugarcane Disease

Emine Kibar, Cemre Er · Aralık 2026

Kaynak kod: https://github.com/eminekibar/sugarcane-disease-classifier

## 1. Giriş

Bu çalışmada şeker kamışı yaprak görüntüleri beş sınıfa ayrılmıştır: Healthy (sağlıklı), Mosaic, RedRot, Rust ve Yellow. Sıfırdan tasarlanan bir evrişimli sinir ağının (CNN) hiperparametreleri Optuna ile aranmış, en iyi yapılandırma üç farklı seed ile eğitilmiş ve Keras Applications kütüphanesinden seçilen dört önceden eğitilmiş model ile karşılaştırılmıştır. Tüm deneylerde aynı veri bölmesi, aynı giriş boyutu ve aynı değerlendirme kodu kullanılmıştır.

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

[SONUÇ BEKLENİYOR: Train / Validation / Test Accuracy tablosu, test metrikleri ve %95 güven aralıkları, 3 seed ortalama ± standart sapma, öğrenme eğrileri, confusion matrix, classification report, ROC eğrileri]

### 7.2. Transfer learning modelleri

**Tablo 8.** Transfer learning modellerinin sonuçları (test: 462 görüntü; köşeli parantez içinde bootstrap %95 güven aralığı)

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

[SONUÇ BEKLENİYOR: karşılaştırma tablosu, McNemar sonuçları, çıkarım süreleri]

### 7.4. Grad-CAM ve hata analizi

Grad-CAM, sınıf skorunun son evrişim çıktısına göre gradyanlarını kullanarak modelin karar verirken görüntünün hangi bölgelerine baktığını gösterir. Her sınıftan bir doğru ve (varsa) bir yanlış test örneği için ısı haritaları üretilmiştir.

EfficientNetV2B0 (finetune) için doğru sınıflandırılan Rust, Yellow ve RedRot örneklerinde ısı haritası lezyonların bulunduğu bölgelerde yoğunlaşmaktadır: pas lekeleri, sararmış yaprak kenarı ve kırmızı çürüklük bölgesi. Healthy örneğinde ise etkinliğin bir kısmı yaprak dışındaki arka plana düşmektedir; bu, modelin sağlıklı sınıfında kısmen arka plan ipuçlarını kullanabildiğini göstermektedir. Yanlış sınıflandırılan örneklerin güven değerleri düşüktür (%47–%63); model bu görüntülerde kararsızdır. Hatalı RedRot → Rust tahmininde ısı haritası kırmızı lezyon çizgisi üzerindedir: iki hastalık da kırmızı-kahverengi renk taşıdığından karışmaktadır.

## 8. Tartışma ve Sınırlılıklar

[SONUÇLARDAN SONRA YAZILACAK]

## 9. Sonuç

[SONUÇLARDAN SONRA YAZILACAK]

## Ek A. Yazılım Süreci

- **Proje yönetimi:** Her görev bir GitHub issue'su, proje panosunda bir kart ve bir wiki sayfasıdır. Her iş ayrı bir dalda yapılmış, pull request ile ana dala alınmıştır.
- **Commit kuralı:** Conventional Commits (`feat`, `fix`, `docs`, `ci` vb.); commitlint ile denetlenir.
- **Sürekli entegrasyon:** Her pull request'te GitHub Actions ile kod stili (ruff), birim testleri, entegrasyon testleri, wiki bağlantı denetimi ve commit mesajı denetimi çalışır.
- **Testler:** Veri bölme, sızıntı denetimi, veri hattı, modeller, eğitim betiği, hiperparametre araması, metrikler ve Grad-CAM için birim ve entegrasyon testleri.
- **Yeniden üretilebilirlik:** Bağımlılıklar `uv.lock` ile sabitlenmiştir. Her eğitim klasörü kullanılan yapılandırmayı, git commit kimliğini, kütüphane sürümlerini ve GPU bilgisini içerir.
