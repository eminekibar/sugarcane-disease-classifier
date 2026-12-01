# E04 · Kopya ve Yakın Kopya Tespiti

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M1 · Altyapı ve veri |
| Planlanan tarih | 2–3 Aralık 2026 |
| Branch | `feat/<issue-no>-duplicate-detection` |
| Issue | [#4](https://github.com/eminekibar/sugarcane-disease-classifier/issues/4) |

## Amaç

Veri setindeki birebir kopya ve yakın kopya görüntüleri bulmak, birebir kopyaları ayıklamak, yakın kopyaları gruplamak. Bölme (E05) bu gruplara göre yapılır.

## Yönergedeki karşılığı

> "Eğitim ve test verileri arasında aynı görüntünün veya aynı orijinal görüntüden üretilmiş artırılmış görüntülerin bulunmasına izin verilmemelidir."

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E02 · Proje İskeleti ve Bağımlılıklar](E02-Proje-Iskeleti-ve-Bagimliliklar.md)

Bu görevi bekleyenler:
- [E05 · Stratified Group Split](E05-Stratified-Group-Split.md)

## Ön inceleme (1 Aralık)

MD5 özetleriyle yapılan ilk inceleme:

| Sınıf | Görüntü | Fazladan kopya |
|---|---|---|
| Healthy | 522 | 46 |
| Mosaic | 462 | 86 |
| RedRot | 518 | 0 |
| Rust | 514 | 67 |
| Yellow | 505 | 11 |
| Toplam | 2521 | 210 (184 grupta) |

Farklı sınıflar arasında birebir kopya yok. Tekil görüntü sayısı 2311. Bu sayılar görevde kodla yeniden üretilir ve doğrulanır.

## Kapsam

1. Tüm görüntülerin MD5 özetini hesapla, birebir kopya gruplarını çıkar.
2. Birebir kopyalardan grup başına bir görüntü tut (dosya adına göre sıralamada ilki). Çıkarılanları `data/splits/removed_duplicates.csv` dosyasına yaz.
3. EXIF yön etiketini kontrol et. Etiketi olan görüntü sayısını yaz. Hash hesabından önce görüntüyü `ImageOps.exif_transpose` ile düzelt.
4. Kalan görüntüler için 64 bit pHash ve dHash hesapla.
5. Tüm çiftler için Hamming uzaklığını hesapla (yaklaşık 2,7 milyon çift; NumPy bit işlemleriyle).
6. Eşik seçimi:
   - Her görüntünün en yakın komşusuna uzaklığının histogramını çiz.
   - Uzaklık 0–14 aralığında her değerden en az 5 çifti yan yana gösteren karşılaştırma görselleri üret.
   - Aynı kaynaktan geldiği görsel olarak açık olan çiftlerin bittiği uzaklığı eşik olarak seç. İki hash için de eşik ayrı belirlenir; bir çift, iki hash'in ikisi de eşiğin altındaysa yakın kopya sayılır.
7. Gruplama: yakın kopya çiftlerini union-find ile birleştir, her bileşene `group_id` ver. En büyük grubun boyutunu kontrol et; zincirleme ile anormal büyük grup oluştuysa eşiği düşür.
8. Farklı sınıflar arasındaki yakın kopyaları ayrıca listele. Varsa görsel olarak incele, etiket hatası olup olmadığını günlüğe yaz; görüntü sessizce silinmez, karar iki üye tarafından verilir.
9. Çıktı: `data/splits/groups_v1.csv` (`path`, `label`, `md5`, `phash`, `dhash`, `group_id`).
10. Birim testleri: hash'in deterministik olması, union-find gruplama, birebir kopya ayıklama, EXIF düzeltmesi.

## Kabul kriterleri

- Birebir kopya sayıları kodla yeniden üretildi ve ön incelemeyle karşılaştırıldı.
- Eşik, histogram ve örnek çift görselleriyle gerekçelendirildi.
- `groups_v1.csv` ve `removed_duplicates.csv` repoda.
- Testler CI'da geçiyor.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Birebir kopyalar çıkarılır | Kopyaları tutup aynı gruba koymak | Aynı görüntünün test kümesinde iki kez sayılması metriği şişirir, eğitimde iki kez görülmesi o örneğe fazla ağırlık verir. |
| Yakın kopyalar tutulur, gruplanır | Yakın kopyaları da silmek | Yakın kopyalar farklı çekimler olabilir ve bilgi taşır. Yönergenin istediği, aynı kaynaktan gelenlerin farklı alt kümelere düşmemesidir. |
| pHash ve dHash birlikte | Tek hash | Tek hash yanlış eşleşme üretebilir; iki hash'in birlikte eşleşmesi şartı yanlış pozitifleri azaltır. |
| Eşik veriye göre seçilir | Hazır eşik (örneğin 5) | Literatürde sabit eşiğin benzer görünen ama farklı görüntüleri birleştirdiği gösterilmiştir. Yaprak görüntüleri birbirine benzediği için eşik bu veri setinde doğrulanmalıdır. |
| EXIF düzeltmesi | Ham piksel | Aynı fotoğrafın döndürülmüş kaydı farklı hash üretir. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### GG.AA.YYYY · Adım başlığı
- Yapılan:
- Neden:
- Sonuç / çıktı:
- PR:

## Sonuçlar

Görev kapanırken doldurulur: seçilen eşikler, grup sayısı, en büyük grup boyutu, sınıflar arası yakın kopya sayısı.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Sınıf bazında kopya tablosu.
- Uzaklık histogramı ve eşik gerekçesi.
- Yakın kopya örnek çiftleri görseli.

## Kaynaklar

- [Data Leakage Detection and De-duplication in Large Scale Image Datasets](https://arxiv.org/abs/2304.02296)
- [Data Leakage in Visual Datasets](https://arxiv.org/html/2508.17416v1)
