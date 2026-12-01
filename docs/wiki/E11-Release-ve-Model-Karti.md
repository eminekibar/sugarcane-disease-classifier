# E11 · Release ve Model Kartı

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M4 · Rapor ve teslim |
| Planlanan tarih | 12–13 Aralık 2026 |
| Branch | `docs/<issue-no>-release-and-model-card` |
| Issue | [#11](https://github.com/eminekibar/sugarcane-disease-classifier/issues/11) |

## Amaç

Projenin teslim edilen halini sabitlemek: sürüm etiketi, model dosyası, sonuçlar, otomatik değişiklik listesi ve modelin ne için kullanılıp kullanılamayacağını anlatan model kartı.

## Yönergedeki karşılığı

Doğrudan bir madde yok. Hocanın raporda gördüğü sonuçların hangi kod ve hangi model dosyasıyla üretildiğini kanıtlar.

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E08 · Model Karşılaştırma ve İstatistiksel Testler](E08-Model-Karsilastirma-ve-Istatistiksel-Testler.md)
- [E10 · Uygulama Geliştirme](E10-Uygulama-Gelistirme.md)
- [S02 · Final Model Seçimi](S02-Final-Model-Secimi.md)

Bu görevi bekleyenler: yok.

## Kapsam

1. README:
   - Proje özeti, sonuç tablosu, uygulama bağlantısı.
   - Kurulum.
   - Uçtan uca komut sırası: `prepare` → `split` → `train` → `hpo` → `evaluate` → `compare` → `app`.
   - Wiki bağlantısı.
2. `MODEL_CARD.md`:
   - Model ayrıntıları (mimari, giriş boyutu, eğitim tarihi, commit SHA).
   - Amaçlanan kullanım ve kapsam dışı kullanım.
   - Eğitim verisi ve bölme.
   - Test sonuçları ve güven aralıkları, sınıf bazında.
   - Sınırlılıklar: tek veri seti, çekim koşulları, 5 sınıf dışındaki hastalıklar, doğrulama kümesinin küçüklüğü.
3. Değişiklik listesi: `git-cliff` ile Conventional Commits geçmişinden `CHANGELOG.md` üretilir.
4. `.github/workflows/release.yml` (`v*` etiketi): CI'ı çalıştırır, değişiklik listesini üretir, Release oluşturur. Ekler: `model.keras`, `model.keras.sha256`, sonuç grafikleri arşivi, rapor PDF'i (S03 sonrası).
5. Yeniden üretim denemesi: temiz bir Colab oturumunda repo klonlanır, Release'teki model ile `evaluate` çalıştırılır, test metrikleri rapordaki değerlerle karşılaştırılır.
6. `v1.0.0` etiketi.

## Kabul kriterleri

- `v1.0.0` Release'i ekleriyle yayında.
- Yeniden üretim denemesinde metrikler rapordakiyle aynı (günlükte karşılaştırma tablosu).
- Model kartı repoda.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Model Release'te | Repoda, Git LFS'te | Model dosyası 1 MB sınırını aşıyor; Release ekleri repo geçmişini büyütmez ve indirme bağlantısı sabittir. |
| Değişiklik listesi otomatik | Elle yazmak | Conventional Commits disiplininin doğrudan çıktısıdır; elle yazımdaki eksiklik riski yoktur. |
| Model kartı | Yalnızca README | Modelin sınırlılıklarını açıkça yazmak yanlış kullanımı önler; raporun "sonuç ve sınırlılıklar" bölümüne kaynak olur. |
| Temiz ortamda yeniden üretim | Yerelde tekrar çalıştırmak | Yerel ortamda gizli kalan bağımlılık veya dosya eksiklikleri ancak temiz ortamda görülür. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### GG.AA.YYYY · Adım başlığı
- Yapılan:
- Neden:
- Sonuç / çıktı:
- PR:

## Sonuçlar

Görev kapanırken doldurulur: Release bağlantısı, yeniden üretim karşılaştırması.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Repo ve Release bağlantısı (rapor kapağı veya ek).
- Model kartındaki sınırlılıklar (sonuç bölümü).
