# C11 · Rapor: Model Bölümleri ve Birleştirme

| Alan | Değer |
|---|---|
| Sorumlu | Cemre |
| Gözden geçiren | Emine |
| Milestone | M4 · Rapor ve teslim |
| Planlanan tarih | Bölümler 9–12 Aralık, birleştirme ve PDF 12–13 Aralık 2026 |
| Branch | `docs/<issue-no>-report-model-sections` |
| Issue | [#23](https://github.com/eminekibar/sugarcane-disease-classifier/issues/23) |

## Amaç

Raporun model bölümlerini yazmak, Emine'nin bölümleriyle hocanın rapor taslağında birleştirmek ve PDF'i üretmek.

## Yönergedeki karşılığı

> "Dönem projenizin rapor taslağı ayrıca size iletilecektir. Hazırlayacağınız rapor dosyasını PDF formatında yüklemeniz gerekmektedir."

> "Kullanılan boyut ve tercih nedeni raporda açıklanmalıdır."

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [C07 · Final CNN Eğitimi](C07-Final-CNN-Egitimi.md)
- [C09 · Transfer Learning Eğitimleri](C09-Transfer-Learning-Egitimleri.md)
- [C10 · Grad-CAM ve Hata Analizi](C10-Grad-CAM-ve-Hata-Analizi.md)
- [E12 · Rapor: Veri, Değerlendirme, Uygulama Bölümleri](E12-Rapor-Veri-Degerlendirme-Uygulama-Bolumleri.md) (Emine; birleştirme adımı için)
- Hocanın rapor taslağı (dış bağımlılık)

Bu görevi bekleyenler:
- [S03 · Rapor Teslimi](S03-Rapor-Teslimi.md) (Emine)

## Kapsam

Bölümler `docs/report/` altında Markdown olarak yazılır. Kaynakları ilgili görev sayfalarındaki "Rapora aktarılacaklar" listeleridir.

1. Giriş boyutu ve yeniden boyutlandırma yöntemi ([C01](C01-Kesifsel-Veri-Analizi.md), [C05](C05-Baseline-CNN-ve-Yeniden-Boyutlandirma.md)).
2. Eğitim ortamı ([C02](C02-Egitim-Ortami-Secimi.md)).
3. CNN mimarisi ([C03](C03-CNN-Mimarisi.md)).
4. Eğitim ayarları ([C04](C04-Egitim-Betigi.md)).
5. Hiperparametre optimizasyonu ([C06](C06-Hiperparametre-Optimizasyonu.md)).
6. Final CNN sonuçları ([C07](C07-Final-CNN-Egitimi.md)).
7. Transfer learning modelleri ve sonuçları ([C08](C08-Transfer-Learning-Modelleri.md), [C09](C09-Transfer-Learning-Egitimleri.md)).
8. Grad-CAM ve hata analizi ([C10](C10-Grad-CAM-ve-Hata-Analizi.md)).
9. Sonuç ve tartışma (Emine ile birlikte).

Birleştirme:
1. Taslak gelince bölüm başlıkları taslağa eşlenir; eşleme tablosu günlüğe yazılır.
2. Tüm bölümler taslağa aktarılır; şekil ve tablo numaraları baştan sona tek sırayla verilir.
3. Kaynakça tek biçimde düzenlenir.
4. Tüm sayılar wiki'deki sonuçlarla karşılaştırılır.
5. PDF üretilir ve [S03](S03-Rapor-Teslimi.md) kontrol listesi için Emine'ye verilir.

Taslak 10 Aralık'a kadar gelmezse: akademik rapor düzeninde (Özet, Giriş, Veri, Yöntem, Sonuçlar, Tartışma, Sonuç, Kaynaklar) PDF hazırlanır, taslak gelince aktarılır. Bu durum hocaya sorulmak üzere Emine ile birlikte not edilir.

## Kabul kriterleri

- 9 bölüm `docs/report/` altında, Emine tarafından okunup onaylanmış.
- Birleştirilmiş PDF 12 Aralık'ta taslak, 13 Aralık'ta final olarak hazır.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Bölümler Markdown'da, PR ile | Doğrudan Word'de | İki kişi aynı anda yazabilir, değişiklikler incelenir, sürüm geçmişi kalır. |
| Birleştirme tek kişide | İkimizin birden düzenlemesi | Biçim tutarlılığı tek elden sağlanır. |
| Sayıların wiki ile karşılaştırılması | Elle kopyalama | Rapordaki sayının sonuç dosyasındakiyle farklı olması sunumda en kolay yakalanan hatadır. |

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

Bu görev raporun kendisidir.
