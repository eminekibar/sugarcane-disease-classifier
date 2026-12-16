# E08 · Model Karşılaştırma ve İstatistiksel Testler

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M3 · Değerlendirme ve uygulama |
| Planlanan tarih | 9–10 Aralık 2026 |
| Branch | `feat/<issue-no>-model-comparison` |
| Issue | [#8](https://github.com/eminekibar/sugarcane-disease-classifier/issues/8) |

## Amaç

Kendi CNN modelimizi 4 transfer learning modeliyle aynı test kümesi üzerinde karşılaştırmak; farkların istatistiksel olarak anlamlı olup olmadığını ve modellerin uygulama için maliyetini göstermek.

## Yönergedeki karşılığı

> "Geliştirilen modellerin performansları çeşitli değerlendirme metrikleri kullanılarak karşılaştırılacak"

> "en az dört model seçerek tasarladığınız CNN modeli ile performanslarını karşılaştırınız."

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E07 · Değerlendirme Modülü](E07-Degerlendirme-Modulu.md)
- [C07 · Final CNN Eğitimi](C07-Final-CNN-Egitimi.md) (Cemre)
- [C09 · Transfer Learning Eğitimleri](C09-Transfer-Learning-Egitimleri.md) (Cemre)

Karşılaştırma betiği 7–8 Aralık'ta sentetik çalıştırma klasörleriyle yazılıp test edilir; gerçek tablo Cemre'nin sonuçları geldiğinde üretilir.

Bu görevi bekleyenler:
- [S02 · Final Model Seçimi](S02-Final-Model-Secimi.md)
- [E11 · Release ve Model Kartı](E11-Release-ve-Model-Karti.md)
- [E12 · Rapor: Veri, Değerlendirme, Uygulama Bölümleri](E12-Rapor-Veri-Degerlendirme-Uygulama-Bolumleri.md)

## Kapsam

1. `python -m sugarcane.evaluation.compare --runs <klasörler>`:
   - Doğrulama tablosu (S02 için): val macro-F1, val loss.
   - Test tablosu: Accuracy, Balanced Accuracy, MCC, macro Precision, Recall, F1, macro ROC AUC; her biri %95 güven aralığıyla.
   - CNN için 3 seed'in ortalaması ± standart sapma ayrı satırda.
   - Transfer modelleri için iki aşama (dondurulmuş, ince ayarlı) ayrı satırlarda.
2. Maliyet tablosu: parametre sayısı, `.keras` dosya boyutu, eğitim süresi (`run.json`), CPU çıkarım süresi (batch 1, 10 ısınma sonrası 100 tekrarın medyanı, aynı makinede).
3. McNemar testi: temsilci CNN modeli ile her transfer modelinin en iyi aşaması arasında. Uyumsuz çift sayısı 25'in altındaysa kesin binom testi, değilse süreklilik düzeltmeli ki-kare. Dört karşılaştırma için Holm düzeltmesi.
4. Grafikler: metrik bazında güven aralıklı çubuk grafik; doğruluk ile çıkarım süresi dağılım grafiği.
5. Çıktılar: `docs/wiki/img/E08-*.png`, Markdown ve CSV tablolar.
6. Birim testleri: McNemar fonksiyonu bilinen bir 2×2 tabloda doğru p değeri veriyor; Holm düzeltmesi doğru; tablo üretimi eksik çalıştırma klasöründe anlaşılır hata veriyor.

## Kabul kriterleri

- Beş modelin tüm metrikleri tek tabloda, güven aralıklarıyla.
- McNemar sonuçları ve düzeltilmiş p değerleri tabloda.
- Maliyet tablosu ölçüm koşullarıyla birlikte yazılmış.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| McNemar testi | Doğruluklar arası oran testi, güven aralığı çakışması | Dietterich (1998), aynı test kümesinde iki sınıflandırıcıyı karşılaştırırken McNemar'ı önerir; oran testi ve aralık çakışması yöntemlerinin yanlış pozitif oranı yüksektir. |
| Holm düzeltmesi | Düzeltme yok, Bonferroni | Dört karşılaştırma yapıldığı için düzeltme gerekir; Holm, Bonferroni'den daha az tutucudur ve aynı hata kontrolünü sağlar. |
| Maliyet tablosu | Yalnızca doğruluk | Uygulamaya konacak model seçiminde hız ve boyut da belirleyicidir. |
| CNN için 3 seed | Tek eğitim | Sonucun tek bir şanslı başlangıca bağlı olmadığını gösterir. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### 14.12.2026 · Karşılaştırma kodu
- Yapılan: `sugarcane.evaluation.compare` ve `python -m sugarcane.cli compare --runs CNN=<klasör> ResNet50V2=<klasör> ... --reference CNN` yazıldı. Çıktılar:
  - `comparison.csv`: her model için Train/Val Accuracy, Val macro-F1, test Accuracy, Balanced Accuracy, MCC, macro Precision/Recall/F1, macro ROC AUC ve %95 güven aralıkları; parametre sayısı, eğitilen parametre sayısı, `.keras` dosya boyutu, eğitim süresi, CPU çıkarım süresi.
  - `mcnemar.csv`: özel CNN ile her transfer modeli arasında McNemar testi (uyumsuz çift sayısı 25'in altındaysa kesin binom testi, değilse süreklilik düzeltmeli ki-kare) ve Holm düzeltmeli p değerleri.
  - `comparison.png`: metrik bazında çubuk grafik.
- Neden: Test kümesi 462 görüntü; iki modelin accuracy farkı birkaç görüntüden oluşabilir. McNemar testi iki modelin aynı görüntüler üzerindeki hatalarını eşleştirerek farkın tesadüf olup olmadığını sınar. Dört karşılaştırma yapıldığı için Holm düzeltmesi uygulanır. CPU çıkarım süresi (batch 1, 10 ısınma sonrası 100 tekrarın medyanı) uygulama için model seçiminde (S02) doğruluk kadar önemlidir.
- Sonuç / çıktı: Eğitilmiş model olmadan, sentetik tahminli üç çalıştırma klasörüyle 3 test yazıldı: tablo satırları, McNemar tablosu ve Holm düzeltmesi, eksik değerlendirmede anlaşılır hata. Testler geçti.
- PR: bu görevin PR'ı

### Bekleyen adım
- Gerçek karşılaştırma [C07](C07-Final-CNN-Egitimi.md) ve [C09](C09-Transfer-Learning-Egitimleri.md) çalıştırma klasörleri geldiğinde yapılır. Görev o zaman kapanır.


## Sonuçlar

### 14.12.2026 · Karşılaştırma
Teslim defterinde (`notebooks/teslim.ipynb`, 7.3) `comparison_table` ve `mcnemar_table` ile üretildi. Referans: final CNN (seed 42). Transfer modellerinden doğrulama macro-F1'i en yüksek aşama alındı.

| Model | Test Acc. | F1 | MCC | ROC AUC | Parametre |
|---|---|---|---|---|---|
| CNN | 0,920 | 0,918 | 0,900 | 0,993 | 1.242.981 |
| EfficientNetV2B0 (finetune) | 0,900 | 0,897 | 0,876 | 0,990 | 5.925.717 |
| MobileNetV3Large (frozen) | 0,861 | 0,857 | 0,827 | 0,975 | 3.001.157 |
| DenseNet121 (frozen) | 0,855 | 0,852 | 0,819 | 0,980 | 7.042.629 |
| ResNet50V2 (frozen) | 0,820 | 0,820 | 0,775 | 0,963 | 23.575.045 |

McNemar (Holm): CNN–EfficientNetV2B0 p = 0,298 (anlamlı değil); MobileNetV3Large 0,004; DenseNet121 0,004; ResNet50V2 < 0,001.

CPU çıkarım süresi ölçümü yerel makinede 16 dakikada tamamlanmadığı için durduruldu ve teslim defterinde kapatıldı (`measure_latency=False`). Nedeni araştırılacak.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Karşılaştırma tablosu ve çubuk grafik.
- McNemar sonuçları ve yorumu.
- Maliyet tablosu.

## Kaynaklar

- [Dietterich (1998), Approximate Statistical Tests for Comparing Supervised Classification Learning Algorithms](https://web.engr.oregonstate.edu/~tgd/publications/dietterich-approximate-statistical-tests-nc1998.pdf)
- [Raschka, Model Evaluation, Model Selection, and Algorithm Selection](https://arxiv.org/abs/1811.12808)
