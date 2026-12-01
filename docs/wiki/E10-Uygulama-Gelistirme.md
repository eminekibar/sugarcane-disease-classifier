# E10 · Uygulama Geliştirme

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M3 · Değerlendirme ve uygulama |
| Planlanan tarih | 6–11 Aralık 2026 (sahte modelle 6–9 Aralık, final modelle 10–11 Aralık) |
| Branch | `feat/<issue-no>-classifier-app` |
| Issue | [#10](https://github.com/eminekibar/sugarcane-disease-classifier/issues/10) |

## Amaç

Seçilen modeli, kullanıcının şeker kamışı yaprağı fotoğrafı yükleyip hastalık tahmini ve modelin görüntünün hangi bölgesine baktığını görebildiği bir uygulamaya dönüştürmek.

## Yönergedeki karşılığı

> "en başarılı modellerden en az biri gerçek bir kullanıcı uygulamasına dönüştürülecektir."

> "Validation ve Test görüntülerine rastgele dönüşüm uygulanmamalıdır. Yalnızca gerekli yeniden boyutlandırma ve normalizasyon işlemleri yapılmalıdır." (Uygulamadaki görüntüler de aynı kurala tabidir.)

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E09 · Uygulama Çatısı ve Yayın Ortamı Seçimi](E09-Uygulama-Catisi-ve-Yayin-Secimi.md)
- [S01 · Arayüz Sözleşmesi](S01-Arayuz-Sozlesmesi.md)

Finalleştirmek için bitmesi gerekenler:
- [S02 · Final Model Seçimi](S02-Final-Model-Secimi.md)
- [C10 · Grad-CAM ve Hata Analizi](C10-Grad-CAM-ve-Hata-Analizi.md) (Cemre; `gradcam` fonksiyonu 9 Aralık'a kadar teslim edilir)

Bu görevi bekleyenler:
- [E11 · Release ve Model Kartı](E11-Release-ve-Model-Karti.md)
- [E12 · Rapor: Veri, Değerlendirme, Uygulama Bölümleri](E12-Rapor-Veri-Degerlendirme-Uygulama-Bolumleri.md)

## Kapsam

1. `predict(image) -> dict`: arayüzden bağımsız saf fonksiyon.
   - EXIF yön düzeltmesi, RGB'ye çevirme (PNG, RGBA, gri tonlama girişleri desteklenir).
   - Doğrulama hattıyla aynı yeniden boyutlandırma fonksiyonu kullanılır; kod kopyalanmaz, `sugarcane.data` modülünden içe aktarılır.
   - Çıktı: 5 sınıfın olasılıkları, en olası sınıf, güven değeri.
2. Düşük güven uyarısı: en yüksek olasılık belirlenen eşiğin altındaysa "Model bu görüntüden emin değil" uyarısı gösterilir. Eşik doğrulama kümesinde seçilir: eşiğin üstündeki tahminlerin doğruluğu %95'in üzerinde kalacak en düşük değer.
3. Grad-CAM ısı haritası, görüntünün üzerine yarı saydam bindirilir ([C10](C10-Grad-CAM-ve-Hata-Analizi.md) fonksiyonu).
4. Arayüz metni Türkçe. Her sınıf için 2–3 cümlelik açıklama, kaynağıyla birlikte.
5. Örnek görüntüler: her sınıftan bir test görüntüsü, tıklanınca yüklenir.
6. Model yükleme: GitHub Release'teki `model.keras` indirilir, SHA256 özeti [S02](S02-Final-Model-Secimi.md) sayfasındaki değerle karşılaştırılır, eşleşmezse uygulama açılmaz.
7. Hata durumları: görüntü olmayan dosya, bozuk dosya, çok büyük dosya (20 MB üstü) için anlaşılır mesaj.
8. Uygulama altında sabit not: uygulamanın ders projesi olduğu, tarımsal karar için kullanılmaması gerektiği.
9. Testler:
   - Birim: `predict` 5 olasılık döndürüyor, toplamı 1; düşük güven mantığı; EXIF, PNG, RGBA ve gri tonlama girişleri; SHA256 uyuşmazlığında hata.
   - Entegrasyon: küçük sentetik modelle arayüz nesnesi oluşturuluyor, örnek bir tahmin uçtan uca çalışıyor.
10. E09'da Hugging Face seçildiyse: `v*` etiketiyle tetiklenen ve Space'i güncelleyen iş akışı.

## Kabul kriterleri

- Final modelle uygulama çalışıyor; test kümesinden alınan 5 örnekte uygulama tahmini, değerlendirme betiğinin tahminiyle birebir aynı.
- Testler CI'da geçiyor.
- Ekran görüntüleri ve (yayınlandıysa) uygulama bağlantısı wiki'de.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Ön işleme kodu ortak modülden | Uygulamada ayrı yazmak | Eğitimdeki ve uygulamadaki ön işleme farklı olursa model uygulamada eğitimdekinden kötü çalışır. Kabul kriterindeki birebir karşılaştırma bunu denetler. |
| Düşük güven uyarısı | Her zaman bir sınıf göstermek | Model 5 sınıf dışında bir görüntüye (başka bitki, boş zemin) de bir sınıf atar. Uyarı yanlış yönlendirmeyi azaltır. Eşik test kümesine bakılmadan, doğrulama kümesinde belirlenir. |
| Grad-CAM gösterimi | Yalnızca olasılık | Kullanıcı ve hoca modelin yaprağın lekeli bölgesine mi yoksa arka plana mı baktığını görür. |
| SHA256 doğrulaması | Doğrulamasız indirme | Yanlış veya eski modelin sessizce yüklenmesini engeller. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### GG.AA.YYYY · Adım başlığı
- Yapılan:
- Neden:
- Sonuç / çıktı:
- PR:

## Sonuçlar

Görev kapanırken doldurulur: seçilen güven eşiği, ekran görüntüleri, uygulama bağlantısı.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Uygulama mimarisi (görüntü → ön işleme → model → olasılıklar ve Grad-CAM).
- Ekran görüntüleri.
- Güven eşiğinin nasıl belirlendiği.
