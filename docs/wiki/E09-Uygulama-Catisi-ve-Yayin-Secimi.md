# E09 · Uygulama Çatısı ve Yayın Ortamı Seçimi

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M2 · Modelleme |
| Planlanan tarih | 5–6 Aralık 2026 |
| Branch | `feat/<issue-no>-app-framework-trial` |
| Issue | [#9](https://github.com/eminekibar/sugarcane-disease-classifier/issues/9) |

## Amaç

Uygulamanın hangi kütüphaneyle yazılacağına ve nerede yayınlanacağına, iki seçeneği deneyerek ve önceden belirlenmiş ölçütlerle karar vermek.

## Yönergedeki karşılığı

> "en başarılı modellerden en az biri gerçek bir kullanıcı uygulamasına dönüştürülecektir."

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E02 · Proje İskeleti ve Bağımlılıklar](E02-Proje-Iskeleti-ve-Bagimliliklar.md)

Bu görevi bekleyenler:
- [E10 · Uygulama Geliştirme](E10-Uygulama-Gelistirme.md)

## Kapsam

### Karar 1: Arayüz kütüphanesi (Gradio veya Streamlit)

1. Ölçütleri ve ağırlıklarını deneme başlamadan bu sayfaya yaz (aşağıdaki tablo taslaktır).
2. Her iki kütüphaneyle aynı özelliklere sahip prototip yaz: görüntü yükleme, kamera ile çekim, sahte bir modelle 5 sınıfın olasılık çubukları, görüntünün üzerine ısı haritası bindirme.
3. Her ölçütü 1–5 arası puanla, puanın nedenini yaz, ağırlıklı toplamı hesapla.
4. Seçilmeyen prototip silinir; kodu PR geçmişinde kalır.

| Ölçüt | Ağırlık |
|---|---|
| Tahmin fonksiyonunun arayüzden bağımsız test edilebilmesi | 3 |
| Isı haritası (Grad-CAM) gösterimi kolaylığı | 2 |
| Hugging Face Spaces desteği | 2 |
| Mobil tarayıcıda kullanılabilirlik | 2 |
| Açılış süresi | 1 |
| Kod uzunluğu ve okunabilirliği | 1 |

### Karar 2: Yayın ortamı (Hugging Face Spaces veya yalnızca yerel)

1. Seçilen prototipi sahte modelle Hugging Face Spaces'e yükle. Hesap Emine tarafından açılır; erişim anahtarı GitHub'a `HF_TOKEN` secret'ı olarak Emine tarafından girilir.
2. Ölç ve yaz: derleme süresi, soğuk açılış süresi, model dosyasının nasıl yükleneceği (Space içinde Git LFS veya GitHub Release'ten indirme), ücretsiz donanımda tek tahmin süresi.
3. Hugging Face'te sorun çıkarsa yerel çalıştırma ve demo videosu ile devam edilir; nedeni günlüğe yazılır.

## Kabul kriterleri

- İki karar, puan tablosu ve gerekçeleriyle bu sayfada.
- Seçilen kütüphanenin iskeleti `src/sugarcane/app/` altında, testleri CI'da geçiyor.
- Hugging Face seçildiyse sahte modelli deneme Space'inin bağlantısı günlükte.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| İki seçenek de denenir | Tek seçeneği varsaymak | İki kütüphane de bu iş için uygun; fark ancak aynı özellikler yazılınca görülür. Deneme yarım gün sürer. |
| Ölçütler denemeden önce yazılır | Denemeden sonra değerlendirmek | Sonradan yazılan ölçütler beğenilen seçeneğe göre şekillenir. |
| Uygulamanın internetten erişilebilir olması tercih edilir | Yalnızca yerel | Hoca ve sunum dinleyicileri kurulum yapmadan deneyebilir. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### GG.AA.YYYY · Adım başlığı
- Yapılan:
- Neden:
- Sonuç / çıktı:
- PR:

## Sonuçlar

Görev kapanırken doldurulur: puan tablosu, seçilen kütüphane, seçilen yayın ortamı.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Kütüphane ve yayın ortamı seçimi, puan tablosu.

## Kaynaklar

- [Gradio Keras image classifier örneği](https://huggingface.co/spaces/gradio/keras-image-classifier/tree/main)
