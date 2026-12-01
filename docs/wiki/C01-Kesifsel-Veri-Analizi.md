# C01 · Keşifsel Veri Analizi

| Alan | Değer |
|---|---|
| Sorumlu | Cemre |
| Gözden geçiren | Emine |
| Milestone | M1 · Altyapı ve veri |
| Planlanan tarih | 1–3 Aralık 2026 |
| Branch | `docs/<issue-no>-exploratory-data-analysis` |
| Issue | [#13](https://github.com/eminekibar/sugarcane-disease-classifier/issues/13) |

## Amaç

Veri setinin sınıf dağılımını, görüntü özelliklerini ve olası sorunlarını incelemek; giriş boyutu ve yeniden boyutlandırma yöntemi için önerilerde bulunmak.

## Yönergedeki karşılığı

> "Öğrenciler model mimarisine göre görüntü giriş boyutlarını belirleyebilir. Örneğin 128×128, 224×224 veya 256×256 çözünürlükler kullanılabilir. Kullanılan boyut ve tercih nedeni raporda açıklanmalıdır."

## Bağımlılıklar

Başlamak için bitmesi gerekenler: yok. Analiz ham zip dosyası üzerinde başlar.

Kopya sonrası sayıların güncellenmesi için [E04 · Kopya ve Yakın Kopya Tespiti](E04-Kopya-ve-Yakin-Kopya-Tespiti.md) çıktısı kullanılır; bu, görevi başlatmayı engellemez.

Bu görevi bekleyenler:
- [C05 · Baseline CNN ve Yeniden Boyutlandırma Yöntemi](C05-Baseline-CNN-ve-Yeniden-Boyutlandirma.md)

## Kapsam

1. Sınıf dağılımı: ham ve kopyalar çıkarıldıktan sonra, tablo ve çubuk grafik.
2. Örnek görüntü ızgarası: her sınıftan rastgele 8 görüntü (seed sabit).
3. Çözünürlük: genişlik, yükseklik, en-boy oranı histogramları; dikey ve yatay görüntü oranı; EXIF yön etiketi dağılımı.
4. Renk: sınıf bazında ortalama RGB ve HSV renk tonu histogramları. Renk tonunun sınıfları ayırıp ayırmadığı yorumlanır ([E06](E06-Veri-Hatti-ve-Augmentation.md) augmentation kararının dayanağı).
5. Görsel inceleme: her sınıftan en az 50 görüntü gözden geçirilir. Arka plan, ışık, birden fazla yaprak, şüpheli etiketli görüntüler not edilir. Şüpheli görüntülerin dosya adları listelenir, karar Emine ile birlikte verilir.
6. Giriş boyutu önerisi:
   - Adaylar: 128, 224, 256.
   - Değerlendirme: lezyon ayrıntısının küçük boyutta kaybolup kaybolmadığı (aynı görüntülerin üç boyutta yan yana görseli), transfer modellerinin ön eğitim boyutu, GPU bellek ve süre.
7. Yeniden boyutlandırma yöntemi için adaylar ve her birinin örnek görseli: `stretch`, `pad`, `center_crop`. Hangisinin seçileceğine [C05](C05-Baseline-CNN-ve-Yeniden-Boyutlandirma.md) deneyle karar verir.
8. Notebook: `notebooks/01_eda.ipynb`. Grafikler `docs/wiki/img/C01-*.png` olarak kaydedilir.

## Kabul kriterleri

- Tüm grafikler wiki'de.
- Giriş boyutu önerisi gerekçesiyle yazılmış, Emine ile birlikte onaylanmış.
- Şüpheli görüntü listesi ve alınan karar günlükte.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Giriş boyutu ön önerisi 224×224 (EDA ile doğrulanacak) | 128, 256 | Transfer modellerinin çoğu 224×224'te ön eğitilmiştir. CNN ve transfer modellerinin aynı boyutta eğitilmesi karşılaştırmayı adil yapar. 128'de küçük lekeler kaybolabilir; 256 eğitim süresini yaklaşık %30 artırır. EDA'daki yan yana görsel bu varsayımı doğrular veya çürütür. |
| Renk analizi yapılır | Yalnızca sayım | Augmentation'da renk dönüşümü kullanılıp kullanılmayacağı bu analize dayanır. |
| Şüpheli görüntüler silinmeden önce iki kişi karar verir | Tek kişinin silmesi | Veri değişikliği tüm sonuçları etkiler. |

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

- Sınıf dağılımı tablosu ve örnek görüntü ızgarası (E12, veri bölümü).
- Çözünürlük histogramı.
- Giriş boyutu gerekçesi (C11).
