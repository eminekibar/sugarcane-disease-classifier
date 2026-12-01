# Şeker Kamışı Yaprak Hastalığı Sınıflandırma

YAZ20411 Derin Öğrenme dönem projesi. Ekip: Emine, Cemre.

Bu wiki projede alınan her kararın nedenini ve her görevde yapılanları adım adım kayıt altına alır. Her görevin tek bir sayfası vardır. Sayfalar arasındaki bağlantılar baştan yazılmıştır; bir görev sayfası güncellenirken başka bir sayfanın değiştirilmesi gerekmez.

## Proje özeti

- Veri seti: Sugarcane Disease (DATASET-4), 5 sınıf: Healthy, Mosaic, RedRot, Rust, Yellow. 2521 görüntü, 210 tanesi birebir kopya.
- Bölme: %70 eğitim, %10 doğrulama, %20 test. Sınıf dağılımı korunur, kopya ve yakın kopya görüntüler aynı alt kümede tutulur.
- Modeller: kendi tasarımımız CNN (Optuna ile 8 hiperparametre optimize edilir) ve 4 transfer learning modeli.
- Değerlendirme: Accuracy, Balanced Accuracy, MCC, Precision, Recall, F1, Confusion Matrix, Classification Report, ROC eğrisi, ROC AUC. Ek olarak %95 güven aralıkları ve McNemar testi.
- Uygulama: seçilen model ile görüntü yükleyip hastalık tahmini ve Grad-CAM açıklaması gösteren arayüz.
- Teslim: rapor PDF, 14 Aralık 2026 23:59. Sunum 14–28 Aralık arası.

## Sayfalar

- [Proje Planı](Proje-Plani.md): görev listesi, bekleme ilişkileri, kritik yol, diğer gruplardan ayıran noktalar.
- [Çalışma Kuralları](Calisma-Kurallari.md): branch, commit, PR, wiki güncelleme kuralları ve "bitti" tanımı.

### Ortak görevler
- [S01 · Arayüz Sözleşmesi](S01-Arayuz-Sozlesmesi.md)
- [S02 · Final Model Seçimi](S02-Final-Model-Secimi.md)
- [S03 · Rapor Teslimi](S03-Rapor-Teslimi.md)
- [S04 · Sunum Hazırlığı](S04-Sunum-Hazirligi.md)

### Emine
- [E01 · Repo ve Proje Yönetimi Kurulumu](E01-Repo-ve-Proje-Yonetimi-Kurulumu.md)
- [E02 · Proje İskeleti ve Bağımlılıklar](E02-Proje-Iskeleti-ve-Bagimliliklar.md)
- [E03 · CI Pipeline](E03-CI-Pipeline.md)
- [E04 · Kopya ve Yakın Kopya Tespiti](E04-Kopya-ve-Yakin-Kopya-Tespiti.md)
- [E05 · Stratified Group Split](E05-Stratified-Group-Split.md)
- [E06 · Veri Hattı ve Augmentation](E06-Veri-Hatti-ve-Augmentation.md)
- [E07 · Değerlendirme Modülü](E07-Degerlendirme-Modulu.md)
- [E08 · Model Karşılaştırma ve İstatistiksel Testler](E08-Model-Karsilastirma-ve-Istatistiksel-Testler.md)
- [E09 · Uygulama Çatısı ve Yayın Ortamı Seçimi](E09-Uygulama-Catisi-ve-Yayin-Secimi.md)
- [E10 · Uygulama Geliştirme](E10-Uygulama-Gelistirme.md)
- [E11 · Release ve Model Kartı](E11-Release-ve-Model-Karti.md)
- [E12 · Rapor: Veri, Değerlendirme, Uygulama Bölümleri](E12-Rapor-Veri-Degerlendirme-Uygulama-Bolumleri.md)

### Cemre
- [C01 · Keşifsel Veri Analizi](C01-Kesifsel-Veri-Analizi.md)
- [C02 · Eğitim Ortamı Seçimi](C02-Egitim-Ortami-Secimi.md)
- [C03 · CNN Mimarisi](C03-CNN-Mimarisi.md)
- [C04 · Eğitim Betiği](C04-Egitim-Betigi.md)
- [C05 · Baseline CNN ve Yeniden Boyutlandırma Yöntemi](C05-Baseline-CNN-ve-Yeniden-Boyutlandirma.md)
- [C06 · Hiperparametre Optimizasyonu](C06-Hiperparametre-Optimizasyonu.md)
- [C07 · Final CNN Eğitimi](C07-Final-CNN-Egitimi.md)
- [C08 · Transfer Learning Modelleri](C08-Transfer-Learning-Modelleri.md)
- [C09 · Transfer Learning Eğitimleri](C09-Transfer-Learning-Egitimleri.md)
- [C10 · Grad-CAM ve Hata Analizi](C10-Grad-CAM-ve-Hata-Analizi.md)
- [C11 · Rapor: Model Bölümleri ve Birleştirme](C11-Rapor-Model-Bolumleri-ve-Birlestirme.md)

## Takvim

| Milestone | Tarih | İçerik |
|---|---|---|
| M1 · Altyapı ve veri | 1–4 Aralık | Repo, CI, kopya tespiti, bölme, veri hattı, EDA, ortam seçimi |
| M2 · Modelleme | 4–9 Aralık | CNN, HPO, transfer learning |
| M3 · Değerlendirme ve uygulama | 9–11 Aralık | Karşılaştırma, model seçimi, uygulama, Grad-CAM |
| M4 · Rapor ve teslim | 11–14 Aralık | Rapor, release, taslak ve final yükleme |
| M5 · Sunum | 14–28 Aralık | Tarih hocadan bekleniyor |
