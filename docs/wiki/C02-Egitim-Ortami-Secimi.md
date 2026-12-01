# C02 · Eğitim Ortamı Seçimi

| Alan | Değer |
|---|---|
| Sorumlu | Cemre |
| Gözden geçiren | Emine |
| Milestone | M1 · Altyapı ve veri |
| Planlanan tarih | 2–3 Aralık 2026 |
| Branch | `docs/<issue-no>-training-environment` |
| Issue | [#14](https://github.com/eminekibar/sugarcane-disease-classifier/issues/14) |

## Amaç

GPU gerektiren eğitimlerin (HPO, final CNN, 4 transfer modeli) Google Colab'da mı Kaggle Notebooks'ta mı yapılacağına, aynı ölçüm iki ortamda yapılarak karar vermek.

## Yönergedeki karşılığı

Doğrudan bir madde yok. Bahaneler listesindeki "Bilgisayarım dün gece bozuldu!" ve "Yurtta internet çekmiyor" maddelerine karşı eğitimin kişisel bilgisayara bağlı olmamasını sağlar.

## Bağımlılıklar

Başlamak için bitmesi gerekenler: yok. Ölçüm sentetik veriyle yapılır.

Bu görevi bekleyenler:
- [C05 · Baseline CNN ve Yeniden Boyutlandırma Yöntemi](C05-Baseline-CNN-ve-Yeniden-Boyutlandirma.md)
- [C09 · Transfer Learning Eğitimleri](C09-Transfer-Learning-Egitimleri.md)

## Kapsam

1. Ölçütleri ve ağırlıklarını ölçüm başlamadan bu sayfaya yaz (aşağıdaki tablo taslaktır).
2. Ölçüm notebook'u (`notebooks/00_env_benchmark.ipynb`), iki ortamda da aynı:
   - GPU modeli, GPU belleği, RAM, disk, Python ve TensorFlow sürümü.
   - 224×224 rastgele tensörlerle EfficientNetV2B0 eğitimi, batch 32, 3 epoch: epoch başına süre.
   - Aynı ölçüm mixed precision (`mixed_float16`) açıkken.
   - 167 MB zip'in ortama aktarılması ve açılması süresi (Colab: Drive; Kaggle: private dataset).
3. Ortam özelliklerini kontrol et ve yaz:
   - Haftalık GPU kotası ve kalan süre (hesap ayarlarından).
   - Oturum süresi sınırı ve boşta kalma sınırı.
   - Tarayıcı kapalıyken çalışmaya devam edebilme (Kaggle'da "Save Version" ile arka planda çalıştırma).
   - Çıktıların oturum kapandığında korunması.
4. İki ortamı puanla, birincil ve yedek ortamı seç.
5. Paralel çalıştırma planı: HPO ([C06](C06-Hiperparametre-Optimizasyonu.md)) ve transfer learning eğitimleri ([C09](C09-Transfer-Learning-Egitimleri.md)) iki farklı ortamda aynı anda çalıştırılabilir mi; değerlendir ve yaz.
6. Seçilen ortam için çalıştırıcı notebook şablonu: repoyu klonla, `requirements.txt` kur, veriyi bağla, komutu çalıştır, çıktıları kalıcı alana kopyala.

| Ölçüt | Ağırlık |
|---|---|
| Epoch süresi | 3 |
| Tarayıcı kapalıyken çalışma | 3 |
| Haftalık kota ve öngörülebilirlik | 2 |
| Çıktıların kalıcılığı | 2 |
| Veri aktarımı kolaylığı | 1 |

## Kabul kriterleri

- İki ortamın ölçüm tablosu, puanları ve seçim gerekçesi bu sayfada.
- Çalıştırıcı notebook şablonu repoda ve seçilen ortamda sentetik bir eğitimle denenmiş.
- Mixed precision kullanılıp kullanılmayacağı kararı ölçüme dayalı olarak yazılmış.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| İki ortam da ölçülür | Birini varsaymak | Ücretsiz GPU türü ve kotası dönem dönem değişiyor; yayın kaynakları da birbiriyle çelişiyor. Karar güncel ölçüme dayanmalı. |
| Ölçütler önceden yazılır | Sonradan değerlendirmek | Sonradan yazılan ölçütler beğenilen seçeneğe göre şekillenir. |
| Arka planda çalışma ağırlığı yüksek | Yalnızca hız | HPO saatler sürer; tarayıcıya bağlı bir oturum kopmaya açıktır. |
| Mixed precision ölçülerek karar verilir | Doğrudan açmak | Hızlandırma yalnızca tensor core'lu GPU'larda belirgindir; bazı GPU'larda fayda sağlamaz. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### GG.AA.YYYY · Adım başlığı
- Yapılan:
- Neden:
- Sonuç / çıktı:
- PR:

## Sonuçlar

Görev kapanırken doldurulur: ölçüm tablosu, seçilen birincil ve yedek ortam.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Donanım ve yazılım ortamı tablosu (GPU, TensorFlow sürümü, mixed precision).

## Kaynaklar

- [Kaggle Notebooks belgeleri](https://www.kaggle.com/docs/notebooks)
- [Google Colab SSS](https://research.google.com/colaboratory/faq.html)
