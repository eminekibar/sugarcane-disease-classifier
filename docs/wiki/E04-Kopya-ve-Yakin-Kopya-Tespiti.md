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

### 14.12.2026 · Birebir kopyaların ayıklanması
- Yapılan: `sugarcane.data.dedup` modülü yazıldı. Her görüntünün MD5 özeti hesaplandı; aynı özete sahip dosyalardan dosya yoluna göre sıralamada ilki tutuldu, diğerleri `data/splits/removed_duplicates.csv` dosyasına yazıldı. EXIF yön etiketi kontrol edildi.
- Neden: Aynı görüntünün test kümesinde iki kez bulunması metriği şişirir, eğitimde iki kez bulunması o örneğe fazladan ağırlık verir.
- Sonuç / çıktı: 2521 görüntüden 210 birebir kopya çıkarıldı, 2311 tekil görüntü kaldı (Mosaic 86, Rust 67, Healthy 46, Yellow 11, RedRot 0). Sayılar 1 Aralık ön incelemesiyle birebir aynı. Hiçbir görüntüde döndürme gerektiren EXIF etiketi yok. Farklı sınıflar arasında birebir kopya yok.
- PR: bu görevin PR'ı

### 14.12.2026 · Yakın kopya eşiğinin seçimi
- Yapılan: Kalan 2311 görüntü için 64 bit pHash ve dHash hesaplandı, tüm çiftlerin (yaklaşık 2,67 milyon) Hamming uzaklığı NumPy bit işlemleriyle çıkarıldı. Her görüntünün en yakın komşusuna uzaklığının histogramı ve 0–14 uzaklıkları için örnek çift görseli üretildi (`python -m sugarcane.cli dedup`).
- Neden: Hazır eşik yerine eşik bu veri setinde görsel kanıtla seçildi; şeker kamışı yaprakları birbirine çok benzediği için sabit bir eşiğin farklı fotoğrafları birleştirme riski var.
- Sonuç / çıktı:
  - pHash uzaklığı 0–8 olan 32 çiftin tamamı aynı fotoğrafın yeniden kaydedilmiş, kırpılmış veya boyutlandırılmış hâli; hepsi aynı sınıfta. Bu çiftlerin dHash uzaklığı en fazla 14.
  - pHash uzaklığı 10 olan çiftler farklı fotoğraflar; yalnızca %20'si aynı sınıfta. 12 uzaklığında oran %32.
  - Seçilen eşik: pHash ≤ 8 ve dHash ≤ 14 (ikisi birlikte). İlk denenen 4/8 eşiği, aynı kaynaktan geldiği görsel olarak açık olan 6 ve 8 uzaklığındaki çiftleri kaçırıyordu.

![En yakın komşu uzaklığı](img/E04-nn-distance.png)

![Uzaklığa göre örnek çiftler](img/E04-pairs-by-distance.jpg)
- PR: bu görevin PR'ı

### 14.12.2026 · Gruplama
- Yapılan: Eşiği geçen çiftler union-find ile birleştirildi, her bileşene `group_id` verildi. Çıktı `data/splits/groups_v1.csv` (`path`, `label`, `md5`, `exif_rotated`, `phash`, `dhash`, `group_id`), özet `data/splits/dedup_summary.json`.
- Neden: Bölme (E05) grup bazında yapılır; aynı gruptaki görüntüler aynı alt kümeye düşer.
- Sonuç / çıktı: 2285 grup; 23 grupta birden fazla görüntü (toplam 49 görüntü); en büyük grup 5 görüntü. Zincirleme ile anormal büyük grup oluşmadı. Sınıflar arası grup yok, etiket hatası şüphesi yok.
- PR: bu görevin PR'ı


## Sonuçlar

| Ölçüt | Değer |
|---|---|
| Toplam görüntü | 2521 |
| Çıkarılan birebir kopya | 210 |
| Kalan görüntü | 2311 |
| Eşik | pHash ≤ 8 ve dHash ≤ 14 |
| Grup sayısı | 2285 |
| Birden fazla görüntülü grup | 23 (49 görüntü) |
| En büyük grup | 5 |
| Sınıflar arası grup | 0 |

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
