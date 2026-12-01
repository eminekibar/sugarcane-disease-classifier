# C10 · Grad-CAM ve Hata Analizi

| Alan | Değer |
|---|---|
| Sorumlu | Cemre |
| Gözden geçiren | Emine |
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

- Grad-CAM ızgaraları ve yorumları.
- En sık karışan sınıf çiftleri ve olası nedenleri.

## Kaynaklar

- [Keras: Grad-CAM class activation visualization](https://keras.io/examples/vision/grad_cam/)
