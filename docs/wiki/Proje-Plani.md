# Proje Planı

YAZ20411 Derin Öğrenme dönem projesi. Ekip: Emine, Cemre. Teslim: 14 Aralık 2026 23:59.

Bu sayfa projenin genel planıdır: görev listesi, görevler arası bekleme ilişkileri, kritik yol ve proje genelindeki kararlar. Her görevin ayrıntısı kendi sayfasındadır. Görevlerin issue'ları repoda başlığı görev koduyla başlayan issue'lardır (örneğin `[E04]`).

## Repo adı

`sugarcane-disease-classifier`

- Veri setinin adıyla (Sugarcane Disease) birebir eşleşir.
- Ne yaptığını tek bakışta söyler.
- Küçük harf ve tire kullanır (GitHub'daki yaygın biçim).
- Python paketi `sugarcane` adını taşır.

## Alınan kararlar

| Konu | Karar |
|---|---|
| Veri seti | DATASET-4, Sugarcane Disease (Emine teyit etti) |
| Commit dili | İngilizce, Conventional Commits 1.0.0 |
| Eğitim ortamı | Colab ve Kaggle ölçülerek seçilecek: [C02](C02-Egitim-Ortami-Secimi.md), Cemre |
| Uygulama kütüphanesi ve yayın ortamı | Gradio/Streamlit ve Hugging Face/yerel denenerek seçilecek: [E09](E09-Uygulama-Catisi-ve-Yayin-Secimi.md), Emine |
| Dokümantasyon | Her görevin bir wiki sayfası var; kaynak repoda, PR ile güncellenir, CI ile yayınlanır |

## Bu projeyi diğer gruplardan ayıranlar

Her madde yönergenin bir kuralını daha sağlam karşılamak veya bir sonucu daha güvenilir göstermek için eklendi. Yönergenin yasakladığı veya dışında kalan bir şey yok.

| # | Yapılan | Yönergedeki dayanağı | Neden |
|---|---|---|---|
| 1 | Birebir kopya ayıklama ve pHash/dHash ile yakın kopya gruplama ([E04](E04-Kopya-ve-Yakin-Kopya-Tespiti.md)) | "aynı görüntünün ... bulunmasına izin verilmemelidir" | Veride 210 birebir kopya var. Rastgele bölmede bunlar train ile test arasında dağılır ve test başarısı olduğundan yüksek çıkar. |
| 2 | Grup bütünlüğünü koruyan stratified bölme ve sızıntı denetimi görseli ([E05](E05-Stratified-Group-Split.md)) | Stratified split ve sızıntı kuralı | Kuralın uygulandığını kanıtlar. |
| 3 | Augmentation diske yazılmaz, yalnızca eğitimde bellekte uygulanır; renk tonu değiştirilmez ([E06](E06-Veri-Hatti-ve-Augmentation.md)) | Augmentation yalnızca eğitimde | Türev görüntülerin başka alt kümeye karışması yapısal olarak imkânsız. Renk, sınıf bilgisi taşıyor. |
| 4 | Yeniden boyutlandırma yöntemi doğrulama kümesinde deneyle seçilir ([C05](C05-Baseline-CNN-ve-Yeniden-Boyutlandirma.md)) | "Kullanılan boyut ve tercih nedeni raporda açıklanmalıdır" | Görüntüler uzun dikdörtgen; tercih nedeni sayısal olarak gösterilir. |
| 5 | Yönergedeki 8 hiperparametrenin tamamı, Optuna TPE ve budama ile optimize edilir ([C06](C06-Hiperparametre-Optimizasyonu.md)) | En az 4 hiperparametre | Parametre önemi grafiğiyle hangi hiperparametrenin önemli olduğu gösterilir. |
| 6 | Test kümesinin HPO'da kullanılamaması kod düzeyinde testle garanti edilir ([C04](C04-Egitim-Betigi.md), [C06](C06-Hiperparametre-Optimizasyonu.md)) | Test HPO ve model seçiminde kullanılmaz | Kural yalnızca söylenmiyor, CI'da denetleniyor. |
| 7 | Train Accuracy augmentation ve dropout kapalıyken ayrıca hesaplanır ([E07](E07-Degerlendirme-Modulu.md)) | Train Accuracy | Keras'ın verdiği değer gerçek eğitim başarısını düşük gösterir. |
| 8 | Final CNN 3 seed ile eğitilir ([C07](C07-Final-CNN-Egitimi.md)) | Model performansı | Sonucun tek bir şanslı başlangıca bağlı olmadığını gösterir. |
| 9 | Transfer modellerinde ön işleme model içinde ve testle doğrulanmış; iki aşamalı sabit tarif ([C08](C08-Transfer-Learning-Modelleri.md), [C09](C09-Transfer-Learning-Egitimleri.md)) | 4 transfer modeli, optimizasyon gerekmez | Yanlış ön işleme sessiz ve sık görülen bir hata. Tarif sabit olduğu için optimizasyon yapılmış sayılmaz. |
| 10 | %95 bootstrap güven aralıkları ve Holm düzeltmeli McNemar testi ([E07](E07-Degerlendirme-Modulu.md), [E08](E08-Model-Karsilastirma-ve-Istatistiksel-Testler.md)) | Modellerin karşılaştırılması | Modeller arasındaki farkın rastlantısal olup olmadığı gösterilir. |
| 11 | Parametre sayısı, dosya boyutu, çıkarım süresi tablosu ([E08](E08-Model-Karsilastirma-ve-Istatistiksel-Testler.md)) | Uygulamaya dönüştürme | Uygulama modelinin seçimi yalnızca doğruluğa dayanmaz. |
| 12 | Uygulama modeli test kümesine bakılmadan, önceden yazılmış ölçütlerle seçilir ([S02](S02-Final-Model-Secimi.md)) | "en başarılı" model ve test kuralı | İki kural birlikte karşılanır. |
| 13 | Grad-CAM açıklaması ve hata analizi; uygulamada ısı haritası ve düşük güven uyarısı ([C10](C10-Grad-CAM-ve-Hata-Analizi.md), [E10](E10-Uygulama-Gelistirme.md)) | Kullanıcı uygulaması | Modelin lezyona mı arka plana mı baktığı görülür. |
| 14 | Release, model kartı, otomatik değişiklik listesi, temiz ortamda yeniden üretim ([E11](E11-Release-ve-Model-Karti.md)) | Yok (destekleyici) | Rapordaki sayıların hangi kod ve modelle üretildiği kanıtlanır. |
| 15 | Her kararın gerekçesiyle yazıldığı görev wiki'si | Bahaneler listesi: "Ben sadece bu kısmı yaptım" | İki üye de her kararın nedenini sunumda anlatabilir. |

Başka gruplar da yapay zekâ ile plan çıkaracak. Çalışmayı asıl farklı kılan şey, wiki günlüklerinin kendi ölçümlerinizle ve kendi cümlelerinizle doldurulmasıdır. Hoca sunumda nedenleri soracaktır.

## Görev listesi

Tarihler 2026 Aralık. "Bekler" sütununda diğer üyenin görevleri **kalın** yazılmıştır.

| Kod | Issue başlığı | Sorumlu | Milestone | Etiketler | Tarih | Bekler |
|---|---|---|---|---|---|---|
| S01 | Arayüz sözleşmesini belirle | Emine (Cemre onaylar) | M1 | `area:docs`, `type:decision` | 1 | E02 |
| S02 | Uygulamaya konacak final modeli seç | Cemre (Emine onaylar) | M3 | `area:eval`, `type:decision` | 10 | C07, C09, **E08** |
| S03 | Raporu denetle ve Teams'e yükle | Emine | M4 | `area:report`, `blocked:external` | 12–13 | **C11**, rapor taslağı |
| S04 | Sunumu hazırla ve çapraz prova yap | Emine, Cemre | M5 | `area:report`, `blocked:external` | Sunum tarihine göre | S03, sunum tarihi |
| E01 | Repo, board, ruleset ve wiki altyapısını kur | Emine | M1 | `area:infra` | 1 | — |
| E02 | Python proje iskeletini ve bağımlılıkları kur | Emine | M1 | `area:infra` | 1–2 | E01 |
| E03 | CI pipeline'ını kur | Emine | M1 | `area:ci` | 2–3 | E02 |
| E04 | Kopya ve yakın kopya görüntüleri tespit et | Emine | M1 | `area:data` | 2–3 | E02 |
| E05 | Stratified group split oluştur | Emine | M1 | `area:data` | 3–4 | E04 |
| E06 | tf.data veri hattını ve augmentation'ı yaz | Emine | M1 | `area:data` | 3–4 | E02, S01 |
| E07 | Değerlendirme modülünü yaz | Emine | M2 | `area:eval` | 4–6 | E02, S01 |
| E08 | Modelleri karşılaştır, istatistiksel testleri uygula | Emine | M3 | `area:eval` | 9–10 | E07, **C07**, **C09** |
| E09 | Uygulama kütüphanesini ve yayın ortamını deneyerek seç | Emine | M2 | `area:app`, `type:decision` | 5–6 | E02 |
| E10 | Sınıflandırma uygulamasını geliştir | Emine | M3 | `area:app` | 6–11 | E09, S01, **S02**, **C10** |
| E11 | Release, model kartı ve değişiklik listesini hazırla | Emine | M4 | `area:infra`, `area:docs` | 12–13 | E08, E10, **S02** |
| E12 | Raporun veri, değerlendirme ve uygulama bölümlerini yaz | Emine | M4 | `area:report`, `blocked:external` | 10–12 | E05, E07, E08, E10 |
| C01 | Keşifsel veri analizi yap, giriş boyutu öner | Cemre | M1 | `area:data` | 1–3 | — |
| C02 | Eğitim ortamını ölçerek seç (Colab / Kaggle) | Cemre | M1 | `area:infra`, `type:decision` | 2–3 | — |
| C03 | CNN mimarisini tasarla ve test et | Cemre | M2 | `area:model` | 2–4 | **E02** |
| C04 | Eğitim betiğini yaz | Emine | M2 | `area:model` | 3–5 | **E02**, **S01**, C03 |
| C05 | Baseline CNN'i eğit, yeniden boyutlandırma yöntemini seç | Cemre | M2 | `area:model`, `type:decision` | 5 | C01, C02, C04, **E05**, **E06** |
| C06 | CNN hiperparametrelerini Optuna ile optimize et | Cemre | M2 | `area:hpo` | 5–8 | C05 |
| C07 | Final CNN'i 3 seed ile eğit ve değerlendir | Cemre | M2 | `area:model` | 8–9 | C06, **E07** |
| C08 | Transfer learning model kurucularını yaz | Emine | M2 | `area:tl` | 4–6 | **E02** |
| C09 | Dört transfer modelini eğit ve değerlendir | Emine | M2 | `area:tl` | 6–9 | C02, C04, C08, **E05**, **E06**, **E07** |
| C10 | Grad-CAM fonksiyonunu yaz, hata analizini yap | Emine | M3 | `area:explain` | 7–11 | C07, C09 |
| C11 | Raporun model bölümlerini yaz, raporu birleştir | Cemre | M4 | `area:report`, `blocked:external` | 9–13 | C07, C09, C10, **E12**, rapor taslağı |

### 14.12.2026 görev değişikliği

C04, C08, C09 ve C10 Cemre'den Emine'ye geçti. Neden: Teslim günü itibarıyla model kartlarının hiçbiri başlamamıştı. Eğitim betiği (C04) transfer eğitimlerinin ve CNN eğitimlerinin ortak ön koşulu olduğundan, bekleme süresini kaldırmak için veri hattını yazan üyeye verildi. Grad-CAM (C10) uygulamanın (E10) ön koşulu olduğu için aynı üyeye geçti. Cemre'de CNN hattı (C03, C05, C06, C07) ve raporun model bölümleri (C11) kaldı. Kartlardaki Sorumlu ve Gözden geçiren alanları güncellendi.

## Birbirini bekleyen işler

Cemre'nin Emine'yi beklediği yerler:

| Cemre'nin görevi | Beklediği | En geç | Bekleme süresince Cemre ne yapar |
|---|---|---|---|
| C03, C04, C08 | E02 iskelet | 2 Aralık | C01 EDA, C02 ortam ölçümü |
| C04 | S01 sözleşme | 1 Aralık | Toplantı aynı gün |
| C05, C09 (gerçek veri) | E05 bölme, E06 veri hattı | 4 Aralık | Kodlar sentetik veriyle yazılır, C08 |
| C07, C09 (metrik ve grafikler) | E07 değerlendirme | 6 Aralık | Eğitimler tahmin dosyası üretir; metrikler sonradan hesaplanır |

Emine'nin Cemre'yi beklediği yerler:

| Emine'nin görevi | Beklediği | En geç | Bekleme süresince Emine ne yapar |
|---|---|---|---|
| E08 | C07, C09 sonuçları | 9 Aralık | Karşılaştırma betiği sentetik çalıştırmalarla yazılır ve test edilir |
| E10 (final) | S02 model seçimi, C10 `gradcam` | 9–10 Aralık | Uygulama sahte modelle ve basit bir ısı haritasıyla geliştirilir |
| E11 | S02 | 10 Aralık | README, model kartı iskeleti, release iş akışı |
| S03 | C11 birleştirilmiş PDF | 12 Aralık | E12 bölümleri, kontrol listesi |

## Kritik yol

```
E01 → E02 → E04 → E05 ─┐
            E06 ───────┼→ C05 → C06 (en uzun GPU işi) → C07 ─┐
C01, C02, C04 ─────────┘                                     ├→ E08 → S02 → E10 → E11
                       C08 → C09 (C06 ile paralel) ──────────┘
                                         C07 + C09 → C10 → C11 → S03 (12–13 Aralık)
```

En riskli halka C06'dır. C02 ölçümü yetersiz GPU süresi gösterirse deneme sayısı düşürülür; en az 30 deneme hedefi korunamıyorsa nedeni C06 sayfasına yazılır.

## Dış bağımlılıklar

| Ne | Etkilediği görev | Durum |
|---|---|---|
| Hocanın rapor taslağı | E12, C11, S03 | Gelmedi. İçerik Markdown'da yazılır, taslak gelince aktarılır. |
| Sunum tarihi | S04 | Gelmedi. |

## Wiki nasıl kullanılır

- [Ana sayfa](Home.md) giriş sayfasıdır, [Çalışma Kuralları](Calisma-Kurallari.md) tüm kuralları içerir.
- Her görev sayfasında şu bölümler bulunur:
  - Amaç ve yönergedeki karşılığı (hocanın cümlesiyle).
  - Bağımlılıklar: hem beklediği hem bekleyen görevler, bağlantılarıyla. Bağlantılar baştan yazıldığı için başka sayfayı değiştirmek gerekmez.
  - Kapsam, kabul kriterleri, planlanan kararlar ve gerekçeleri.
  - Görev sahibinin dolduracağı bölümler: uygulama günlüğü, sonuçlar, sorunlar, iyileştirme fırsatları, rapora aktarılacaklar.
- Görev sahibi yalnızca kendi sayfasını, kendi PR'ında günceller.
