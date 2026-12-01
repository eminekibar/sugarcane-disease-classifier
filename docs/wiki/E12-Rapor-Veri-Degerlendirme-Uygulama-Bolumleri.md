# E12 · Rapor: Veri, Değerlendirme, Uygulama Bölümleri

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M4 · Rapor ve teslim |
| Planlanan tarih | 10–12 Aralık 2026 |
| Branch | `docs/<issue-no>-report-data-eval-app` |
| Issue | [#12](https://github.com/eminekibar/sugarcane-disease-classifier/issues/12) |

## Amaç

Raporun veri, değerlendirme yöntemi, model karşılaştırması, uygulama ve yazılım süreci bölümlerini yazmak.

## Yönergedeki karşılığı

> "Dönem projenizin rapor taslağı ayrıca size iletilecektir. Hazırlayacağınız rapor dosyasını PDF formatında yüklemeniz gerekmektedir."

> "Kullanılan boyut ve tercih nedeni raporda açıklanmalıdır." (Bu bölüm Cemre'nin [C11](C11-Rapor-Model-Bolumleri-ve-Birlestirme.md) görevindedir; veri bölümünde ona atıf yapılır.)

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E05 · Stratified Group Split](E05-Stratified-Group-Split.md)
- [E07 · Değerlendirme Modülü](E07-Degerlendirme-Modulu.md)
- [E08 · Model Karşılaştırma ve İstatistiksel Testler](E08-Model-Karsilastirma-ve-Istatistiksel-Testler.md)
- [E10 · Uygulama Geliştirme](E10-Uygulama-Gelistirme.md)
- Hocanın rapor taslağı (dış bağımlılık; içerik taslak gelmeden Markdown olarak yazılır, biçimlendirme taslak gelince yapılır)

Bu görevi bekleyenler:
- [C11 · Rapor: Model Bölümleri ve Birleştirme](C11-Rapor-Model-Bolumleri-ve-Birlestirme.md) (Cemre)

## Kapsam

Bölümler `docs/report/` altında Markdown olarak yazılır. Her bölümün kaynağı ilgili görevin wiki sayfasındaki "Rapora aktarılacaklar" listesidir.

1. Veri seti: sınıflar, örnek görüntüler, çözünürlük dağılımı ([C01](C01-Kesifsel-Veri-Analizi.md) grafikleri), kopya analizi ([E04](E04-Kopya-ve-Yakin-Kopya-Tespiti.md)).
2. Veri bölme ve sızıntı önleme ([E05](E05-Stratified-Group-Split.md)).
3. Ön işleme ve augmentation ([E06](E06-Veri-Hatti-ve-Augmentation.md)).
4. Değerlendirme yöntemi: metrik tanımları, macro ortalama, bootstrap, McNemar ([E07](E07-Degerlendirme-Modulu.md), [E08](E08-Model-Karsilastirma-ve-Istatistiksel-Testler.md)).
5. Model karşılaştırması: tablo, grafikler, istatistiksel test sonuçları ([E08](E08-Model-Karsilastirma-ve-Istatistiksel-Testler.md)). Tartışma kısmı Cemre ile birlikte yazılır.
6. Uygulama ([E09](E09-Uygulama-Catisi-ve-Yayin-Secimi.md), [E10](E10-Uygulama-Gelistirme.md)).
7. Ek: Yazılım süreci. Board, branch ve commit kuralları, CI akışı, test kapsamı, wiki ([E01](E01-Repo-ve-Proje-Yonetimi-Kurulumu.md), [E02](E02-Proje-Iskeleti-ve-Bagimliliklar.md), [E03](E03-CI-Pipeline.md)).

Yazım kuralları:
- Metin Türkçe, kendi cümlelerimizle. Kaynaktan alınan bilgiye atıf yapılır.
- Her tablo ve şekil numaralı ve başlıklı; metin içinde numarasıyla anılır.
- Sayılar wiki'deki sonuçlarla birebir aynı; elle yuvarlama yapılmaz, tüm tablolarda virgülden sonra 3 basamak.

## Kabul kriterleri

- 7 bölüm `docs/report/` altında, Cemre tarafından okunup onaylanmış.
- Her şekil ve tablonun kaynağı (dosya yolu) bölüm sonunda belirtilmiş.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Önce Markdown, sonra taslağa aktarım | Taslağı beklemek | Taslak henüz gelmedi; içerik yazımı bekletilirse son 2 güne sıkışır. |
| Yazılım süreci ek olarak | Ana metinde | Yönerge bu konuyu istemiyor; ana metni uzatmadan çalışmanın nasıl yönetildiğini gösterir. |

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
