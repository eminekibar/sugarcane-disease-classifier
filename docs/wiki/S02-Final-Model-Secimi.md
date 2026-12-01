# S02 · Final Model Seçimi

| Alan | Değer |
|---|---|
| Sorumlu | Cemre |
| Onaylayan | Emine |
| Milestone | M3 · Değerlendirme ve uygulama |
| Planlanan tarih | 10 Aralık 2026 |
| Branch | `docs/<issue-no>-final-model-selection` |
| Issue | [#25](https://github.com/eminekibar/sugarcane-disease-classifier/issues/25) |

## Amaç

Uygulamaya konacak modeli, test sonuçlarına bakmadan önce belirlenmiş ölçütlerle seçmek.

## Yönergedeki karşılığı

> "en başarılı modellerden en az biri gerçek bir kullanıcı uygulamasına dönüştürülecektir."

> "Test veri seti, hiperparametre optimizasyonu veya model seçiminde kullanılmamalıdır."

Bu iki madde birlikte okunduğunda "en başarılı" model doğrulama sonuçlarına göre seçilmelidir.

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [C07 · Final CNN Eğitimi](C07-Final-CNN-Egitimi.md)
- [C09 · Transfer Learning Eğitimleri](C09-Transfer-Learning-Egitimleri.md)
- [E08 · Model Karşılaştırma ve İstatistiksel Testler](E08-Model-Karsilastirma-ve-Istatistiksel-Testler.md) (Emine; yalnızca doğrulama tablosu ve gecikme ölçümleri kullanılır)

Bu görevi bekleyenler:
- [E10 · Uygulama Geliştirme](E10-Uygulama-Gelistirme.md) (Emine; final model bağlantısı)
- [E11 · Release ve Model Kartı](E11-Release-ve-Model-Karti.md) (Emine)

## Kapsam

1. Seçim ölçütleri bu görev başlamadan, 4 Aralık'ta bu sayfaya yazılır ve iki üye tarafından onaylanır (aşağıdaki tablo taslaktır).
2. Tüm adayların doğrulama macro-F1, doğrulama kaybı, parametre sayısı, dosya boyutu ve CPU çıkarım süresi tek tabloda toplanır.
3. Ölçütler sırayla uygulanır, seçilen model ve gerekçe yazılır.
4. Seçilen modelin çalıştırma klasörü yolu ve dosya özeti (SHA256) kaydedilir.

## Seçim ölçütleri (taslak)

1. En yüksek doğrulama macro-F1.
2. İlk sıradaki ile fark 1 puandan az olan adaylar arasında CPU çıkarım süresi en düşük olan.
3. Hâlâ eşitlik varsa dosya boyutu küçük olan.

Neden: Doğrulama kümesi yaklaşık 230 görüntüdür; 1 puanın altındaki farklar 2–3 görüntüye karşılık gelir ve rastlantısal olabilir. Bu durumda kullanıcı deneyimini belirleyen hız ve boyut öne alınır.

## Kabul kriterleri

- Ölçütler, aday sonuçları görülmeden önce onaylanmış ve tarihli.
- Seçilen model, gerekçe ve SHA256 bu sayfada.
- Test sonuçları seçimden sonra yalnızca raporlanmış, seçimi değiştirmemiş.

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

- Seçim ölçütleri ve neden test kümesinin kullanılmadığı.
- Aday karşılaştırma tablosu (doğrulama).
