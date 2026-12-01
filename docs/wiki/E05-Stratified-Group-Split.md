# E05 · Stratified Group Split

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M1 · Altyapı ve veri |
| Planlanan tarih | 3–4 Aralık 2026 |
| Branch | `feat/<issue-no>-stratified-group-split` |
| Issue | [#5](https://github.com/eminekibar/sugarcane-disease-classifier/issues/5) |

## Amaç

Veri setini %70 eğitim, %10 doğrulama, %20 test olarak; sınıf oranlarını koruyarak ve hiçbir kopya grubunu iki alt kümeye bölmeden ayırmak. Bölme bir kez yapılır, repoya kaydedilir ve tüm modeller aynı bölmeyi kullanır.

## Yönergedeki karşılığı

> "Her grup, kendisine atanan veri setini aşağıdaki oranlara göre üç farklı alt kümeye ayırmalıdır." (Eğitim %70, Doğrulama %10, Test %20)

> "Veri seti sınıflarının dağılımları mümkün olduğunca korunmalıdır (Stratified Split)."

> "Eğitim ve test verileri arasında aynı görüntünün veya aynı orijinal görüntüden üretilmiş artırılmış görüntülerin bulunmasına izin verilmemelidir."

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E04 · Kopya ve Yakın Kopya Tespiti](E04-Kopya-ve-Yakin-Kopya-Tespiti.md)

Bu görevi bekleyenler:
- [C05 · Baseline CNN ve Yeniden Boyutlandırma Yöntemi](C05-Baseline-CNN-ve-Yeniden-Boyutlandirma.md) (Cemre)
- [C09 · Transfer Learning Eğitimleri](C09-Transfer-Learning-Egitimleri.md) (Cemre)
- [E12 · Rapor: Veri, Değerlendirme, Uygulama Bölümleri](E12-Rapor-Veri-Degerlendirme-Uygulama-Bolumleri.md)

Bu görev kritik yoldadır. Cemre'nin gerçek veriyle yapacağı tüm eğitimler bu görevi bekler; en geç 4 Aralık'ta bitmelidir.

## Kapsam

1. `groups_v1.csv` üzerinde `StratifiedGroupKFold(n_splits=10, shuffle=True, random_state=42)` çalıştır. `y` sınıf etiketi, `groups` grup kimliğidir.
2. 10 kattan 2'si test (%20), 1'i doğrulama (%10), kalan 7'si eğitim (%70) olarak atanır.
3. Gerçekleşen oranları ve sınıf dağılımlarını hesapla. Herhangi bir alt kümenin oranı hedeften 1,5 puandan fazla saparsa farklı `random_state` değerleriyle tekrar dene; en küçük sapmayı veren seed seçilir. Bu seçim yalnızca oranlara bakılarak yapılır, model sonucu kullanılmaz.
4. `data/splits/split_v1.csv` dosyasını yaz ([S01](S01-Arayuz-Sozlesmesi.md) sütunları).
5. Sızıntı denetimi: her test görüntüsünün eğitim kümesindeki en yakın pHash komşusunu bul. En yakın 20 çifti yan yana görselleştir ve sayısal dağılımı rapora koy.
6. Birim testleri:
   - Alt kümeler kesişmiyor.
   - Hiçbir `group_id` birden fazla alt kümede değil.
   - Oranlar hedefin ±1,5 puan içinde.
   - Her sınıfın her alt kümedeki payı, genel payından en fazla 2 puan sapıyor.
   - Aynı seed aynı bölmeyi üretiyor.
   - Listedeki her dosya veri klasöründe var.
7. Komut: `python -m sugarcane.data.split --groups data/splits/groups_v1.csv --out data/splits/split_v1.csv`

## Kabul kriterleri

- `split_v1.csv` repoda; sınıf × alt küme sayı tablosu wiki'de.
- Sızıntı denetimi görseli ve sonucu wiki'de.
- Testler CI'da geçiyor.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| `StratifiedGroupKFold` ile 10 kat | İki kez `train_test_split` | `train_test_split` grup kısıtını desteklemez; kopya grupları alt kümeler arasında bölünebilir. `StratifiedGroupKFold` hem sınıf oranını hem grup bütünlüğünü korur. 10 kat seçilince 7/1/2 oranı doğrudan elde edilir. |
| Bölme dosyası repoda | Her çalıştırmada yeniden bölmek | İki üye ve tüm modeller birebir aynı görüntülerle çalışır; sonuçlar karşılaştırılabilir ve yeniden üretilebilir. |
| Tek bölme, çapraz doğrulama yok | k-fold çapraz doğrulama | Yönerge tek bir %70/%10/%20 bölme tanımlıyor. |
| Sızıntı denetimi raporlanır | Yalnızca gruplamaya güvenmek | Gruplamanın işe yaradığını sayısal ve görsel olarak gösterir. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### GG.AA.YYYY · Adım başlığı
- Yapılan:
- Neden:
- Sonuç / çıktı:
- PR:

## Sonuçlar

Görev kapanırken doldurulur: seçilen seed, alt küme boyutları, sınıf × alt küme tablosu, sızıntı denetimi özeti.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Sınıf × alt küme tablosu.
- Bölme yöntemi ve neden basit rastgele bölme kullanılmadığı.
- Sızıntı denetimi görseli.

## Kaynaklar

- [scikit-learn StratifiedGroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html)
