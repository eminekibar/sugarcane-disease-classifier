# C10 · Grad-CAM ve Hata Analizi

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M3 · Değerlendirme ve uygulama |
| Planlanan tarih | `gradcam` fonksiyonu 7–9 Aralık, analiz 9–11 Aralık 2026 |
| Branch | `feat/<issue-no>-gradcam-error-analysis` |
| Issue | [#22](https://github.com/eminekibar/sugarcane-disease-classifier/issues/22) |

## Amaç

Modellerin karar verirken görüntünün hangi bölgelerine baktığını Grad-CAM ile göstermek ve yanlış sınıflandırılan örnekleri inceleyerek modellerin nerede zorlandığını açıklamak.

## Yönergedeki karşılığı

Doğrudan bir madde yok. Yönergedeki confusion matrix ve classification report sonuçlarının nedenini açıklar; uygulamada kullanıcıya gösterilir.

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [C07 · Final CNN Eğitimi](C07-Final-CNN-Egitimi.md)
- [C09 · Transfer Learning Eğitimleri](C09-Transfer-Learning-Egitimleri.md)

`gradcam` fonksiyonu eğitilmemiş modellerle yazılıp test edilir; bu kısım C07 ve C09'u beklemez. Analiz kısmı bekler.

Bu görevi bekleyenler:
- [E10 · Uygulama Geliştirme](E10-Uygulama-Gelistirme.md) (Emine; `gradcam` fonksiyonu 9 Aralık'a kadar teslim edilir)
- [C11 · Rapor: Model Bölümleri ve Birleştirme](C11-Rapor-Model-Bolumleri-ve-Birlestirme.md)

## Kapsam

1. `sugarcane.explain.gradcam(model, image, class_idx=None, layer_name=None) -> np.ndarray`:
   - `layer_name` verilmezse son konvolüsyon katmanı otomatik bulunur.
   - Transfer modellerinde gövde iç içe model olduğu için gövdenin son konvolüsyon çıktısına erişim ayrıca ele alınır.
   - Çıktı: giriş boyutunda, `[0, 1]` aralığında ısı haritası.
   - `overlay(image, heatmap, alpha=0.4)`: görüntü üzerine bindirilmiş RGB.
2. Birim testleri: ısı haritası şekli ve aralığı; CNN ve dört transfer modeli (`weights=None`) için hatasız çalışma; `class_idx` verildiğinde o sınıf için hesaplama.
3. Hata analizi (temsilci CNN ve en iyi transfer modeli için, test kümesinde):
   - En sık karışan sınıf çiftleri (confusion matrix'ten).
   - Yanlış sınıflandırılan tüm örneklerin listesi, gerçek ve tahmin edilen sınıf, güven değeri.
   - Her sınıftan doğru ve yanlış sınıflandırılmış örneklerin Grad-CAM ızgarası.
   - Gözlemler: modelin lezyona mı, yaprağın kenarına mı, arka plana mı odaklandığı.
4. Bu analizden sonra hiçbir model veya ayar değiştirilmez. Analiz yalnızca raporlama amaçlıdır; bu durum sayfaya ve rapora yazılır.

## Kabul kriterleri

- `gradcam` fonksiyonu 9 Aralık'ta `main`'de ve testleri geçiyor.
- Hata analizi tabloları ve Grad-CAM ızgaraları wiki'de.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Grad-CAM | Saliency map, LIME | Konvolüsyon tabanlı modeller için standart, sınıfa özgü ve hesaplaması ucuz; Keras'ın resmi örneği var. |
| Fonksiyon önce, analiz sonra | Hepsini sonda yapmak | Emine'nin uygulama işi bu fonksiyona bağlı; eğitim sonuçlarını beklemeden teslim edilebilir. |
| Analiz sonrası model değiştirilmez | Hatalara göre yeniden eğitmek | Test kümesine bakarak model değiştirmek, yönergenin "test model seçiminde kullanılmamalıdır" kuralını çiğner. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### 14.12.2026 · Grad-CAM fonksiyonu
- Yapılan: `sugarcane.explain.gradcam.gradcam(model, image, class_idx=None, layer_name=None)` ve `overlay(image, heatmap, alpha=0.4)` yazıldı. Fonksiyon ısı haritasını, açıklanan sınıfı ve olasılıkları döndürür.
- Neden: Projedeki tüm modeller `gap` adlı bir `GlobalAveragePooling2D` katmanıyla bitiyor. Son konvolüsyon öznitelik haritası bu katmanın girişi olduğu için, transfer modellerinde gövde iç içe bir model olsa da ayrıca katman adı aramaya gerek kalmıyor. Bu, kapsamdaki "iç içe gövdeye erişim" sorununu tek bir adlandırma kuralıyla çözüyor; `layer_name` ile başka bir katman da seçilebiliyor.
- Sonuç / çıktı: Isı haritası giriş boyutunda ve [0, 1] aralığında.
- PR: bu görevin PR'ı

### 14.12.2026 · Hata analizi betiği
- Yapılan: `python -m sugarcane.explain.analysis --run <klasör>`: test kümesinde yanlış sınıflandırılan görüntülerin listesi (`errors.csv`: gerçek sınıf, tahmin, güven, gerçek sınıfın olasılığı), en sık karışan sınıf çiftleri (`confused_pairs.csv`) ve her sınıf için bir doğru, bir yanlış örneğin Grad-CAM ızgarası (`figures/gradcam_grid.jpg`).
- Neden: Bu analiz yalnızca raporlama amaçlıdır. Sonuçlarına bakılarak hiçbir model veya ayar değiştirilmez; aksi halde test kümesi model seçiminde kullanılmış olur.
- Sonuç / çıktı: Gerçek analiz [C09](C09-Transfer-Learning-Egitimleri.md) ve [C07](C07-Final-CNN-Egitimi.md) çalıştırmaları bitince yapılacak.
- PR: bu görevin PR'ı

### 14.12.2026 · Testler
- Yapılan: 9 test: küçük CNN ve dört transfer modeli (`weights=None`) için ısı haritası şekli ve aralığı; `class_idx` verildiğinde o sınıfın açıklanması; yalnızca sol üst çeyreğe tepki veren bir modelde ısı haritasının o bölgede yoğunlaşması; `overlay` çıktısı; hata tabloları ve ızgara üretimi.
- Neden: Isı haritasının doğru bölgeyi gösterdiği, sonucu bilinen yapay bir modelle doğrulanır; yalnızca "hata vermiyor" testi yeterli değildir.
- Sonuç / çıktı: 9 test geçti.
- PR: bu görevin PR'ı


## Sonuçlar

### 14.12.2026 · EfficientNetV2B0 (finetune)
`python -m sugarcane.explain.analysis --run artifacts/runs/EfficientNetV2B0/finetune --image-dir data/processed` → `errors.csv`, `confused_pairs.csv`, `figures/gradcam_grid.jpg`.

- 462 test görüntüsünde 46 hata. En sık karışan çiftler: Mosaic → Healthy (9), Rust → RedRot (5), Mosaic → Yellow, RedRot → Rust, Yellow → Mosaic, Yellow → RedRot, Yellow → Healthy (4'er).
- Doğru sınıflandırılan Rust, Yellow ve RedRot örneklerinde ısı haritası lezyon bölgelerinde yoğun. Healthy örneğinde etkinliğin bir kısmı arka planda.
- Yanlış örneklerin güveni düşük (%47–%63). RedRot → Rust hatasında model kırmızı lezyon çizgisine bakıyor; iki sınıfın renk benzerliği karışıklığın nedeni.
- Not: Izgaradaki Healthy "yanlış" örneği tek görüntü yolunda (`prepare_single_image`) %56 ile Healthy olarak tahmin edildi. Toplu değerlendirmedeki tahminle farkın nedeni, kararsız örneklerde JPEG çözme ve yeniden boyutlandırma yollarının küçük sayısal farklarıdır (E06'da PIL ile TF çözücü arasında en fazla 2,86 gri düzey fark ölçülmüştü).

CNN için aynı analiz final CNN eğitildikten sonra teslim defterinde (`notebooks/teslim.ipynb`) üretilir.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Grad-CAM ızgaraları ve yorumları.
- En sık karışan sınıf çiftleri ve olası nedenleri.

## Kaynaklar

- [Keras: Grad-CAM class activation visualization](https://keras.io/examples/vision/grad_cam/)
