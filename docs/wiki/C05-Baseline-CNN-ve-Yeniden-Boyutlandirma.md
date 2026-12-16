# C05 · Baseline CNN ve Yeniden Boyutlandırma Yöntemi

| Alan | Değer |
|---|---|
| Sorumlu | Emine (14.12.2026 tarihinde Cemre'den devralındı) |
| Gözden geçiren | Cemre |
| Milestone | M2 · Modelleme |
| Planlanan tarih | 5 Aralık 2026 |
| Branch | `docs/<issue-no>-baseline-and-resize-method` |
| Issue | [#17](https://github.com/eminekibar/sugarcane-disease-classifier/issues/17) |

## Amaç

Gerçek veriyle ilk CNN eğitimini yapmak, uçtan uca akışın çalıştığını doğrulamak ve üç yeniden boyutlandırma yönteminden hangisinin kullanılacağına doğrulama sonuçlarıyla karar vermek.

## Yönergedeki karşılığı

> "Kullanılan boyut ve tercih nedeni raporda açıklanmalıdır."

> "Test veri seti, hiperparametre optimizasyonu veya model seçiminde kullanılmamalıdır."

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [C01 · Keşifsel Veri Analizi](C01-Kesifsel-Veri-Analizi.md) (giriş boyutu)
- [C02 · Eğitim Ortamı Seçimi](C02-Egitim-Ortami-Secimi.md)
- [C04 · Eğitim Betiği](C04-Egitim-Betigi.md)
- [E05 · Stratified Group Split](E05-Stratified-Group-Split.md) (Emine)
- [E06 · Veri Hattı ve Augmentation](E06-Veri-Hatti-ve-Augmentation.md) (Emine)

Bu görevi bekleyenler:
- [C06 · Hiperparametre Optimizasyonu](C06-Hiperparametre-Optimizasyonu.md)

## Kapsam

1. Varsayılan parametrelerle (`base_filters=32`, `kernel_size=3`, `dense_units=128`, `dropout=0.3`, Adam, `lr=1e-3`, batch 32) üç eğitim: `resize_method` = `stretch`, `pad`, `center_crop`. Seed üçünde de aynı.
2. Karşılaştırma yalnızca doğrulama kümesinde: val macro-F1, val loss, en iyi epoch.
3. Fark 1 puandan küçükse yöntemler arasında en basit olan (`stretch`) seçilir; büyükse en yüksek val macro-F1.
4. Epoch süresini kaydet; [C06](C06-Hiperparametre-Optimizasyonu.md) deneme sayısı bu süreye göre hesaplanır.
5. Öğrenme eğrilerini incele: aşırı öğrenme veya eksik öğrenme belirtisi varsa günlüğe yaz.
6. Seçilen yöntemi `configs/data.yaml` içine yaz.

## Kabul kriterleri

- Üç çalıştırmanın doğrulama tablosu ve öğrenme eğrileri wiki'de.
- Seçilen yöntem ve gerekçesi yazılmış; `configs/data.yaml` güncel.
- Bu görevde test tahminlerine bakılmamış (çalıştırmalar `evaluate_test=False` ile yapılmış).

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Yöntem deneyle seçilir | Varsayımla seçmek | Görüntülerin büyük kısmı 493×1040 gibi uzun dikdörtgen. `stretch` lezyon şeklini bozar, `pad` etkin çözünürlüğü düşürür, `center_crop` kenardaki lezyonları kesebilir. Hangisinin daha iyi olduğu veriye bağlıdır. |
| Karar doğrulama kümesiyle | Test kümesiyle | Yönerge kuralı. |
| Eşitlikte en basit yöntem | Her zaman en yüksek skor | 1 puanın altındaki fark yaklaşık 2 görüntüye karşılık gelir ve rastlantısal olabilir. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### 14.12.2026 · Baseline eğitimi (yalnızca stretch)
- Yapılan: `configs/cnn_baseline.yaml` ile varsayılan CNN yerel CPU'da en fazla 15 epoch, `--no-test` ile eğitildi.
- Neden (planlanandan sapma): Görev teslim günü devralındı; CPU'da bir epoch yaklaşık 205 saniye sürdüğü için üç yöntemin karşılaştırması (yaklaşık 2,5 saat) yapılamadı. Colab GPU'su transfer eğitimleri ve HPO için kullanıldı. Tüm modellerde `stretch` kullanıldı.
- Sonuç / çıktı: İlk denemede BatchNorm hareketli ortalama sorunu bulundu ([C03](C03-CNN-Mimarisi.md) "Karşılaşılan sorunlar"). Düzeltilmiş modelle sonuçlar aşağıda.
- PR: rapor PR'ı

## Sonuçlar

| Ölçüt | Değer |
|---|---|
| En iyi epoch / çalışan epoch | 13 / 15 |
| Val accuracy | 0,870 |
| Val macro-F1 | 0,857 |
| Val MCC | 0,842 |
| En düşük val loss | 0,355 |
| Epoch süresi (CPU) | yaklaşık 205 sn (toplam 3075 sn) |

En iyi epoch 15 epoch sınırına yakın; model daha uzun eğitilirse doğrulama sonucunun artması beklenir. Final eğitimde (C07) sınır 40 epoch'tur.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Yeniden boyutlandırma yöntemleri karşılaştırma tablosu ve seçim gerekçesi (giriş boyutu bölümü).
