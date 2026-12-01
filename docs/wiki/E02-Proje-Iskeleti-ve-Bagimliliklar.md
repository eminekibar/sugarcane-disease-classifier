# E02 · Proje İskeleti ve Bağımlılıklar

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M1 · Altyapı ve veri |
| Planlanan tarih | 1–2 Aralık 2026 |
| Branch | `build/<issue-no>-project-skeleton` |
| Issue | [#2](https://github.com/eminekibar/sugarcane-disease-classifier/issues/2) |

## Amaç

İki üyenin aynı klasör yapısı, aynı bağımlılık sürümleri ve aynı kod standardıyla çalışmasını sağlayan Python paket iskeletini kurmak.

## Yönergedeki karşılığı

Doğrudan bir madde yok. Sonuçların yeniden üretilebilir olmasının ön koşuludur.

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E01 · Repo ve Proje Yönetimi Kurulumu](E01-Repo-ve-Proje-Yonetimi-Kurulumu.md)

Bu görevi bekleyenler:
- [E03 · CI Pipeline](E03-CI-Pipeline.md)
- [E04 · Kopya ve Yakın Kopya Tespiti](E04-Kopya-ve-Yakin-Kopya-Tespiti.md)
- [E06 · Veri Hattı ve Augmentation](E06-Veri-Hatti-ve-Augmentation.md)
- [E07 · Değerlendirme Modülü](E07-Degerlendirme-Modulu.md)
- [E09 · Uygulama Çatısı ve Yayın Ortamı Seçimi](E09-Uygulama-Catisi-ve-Yayin-Secimi.md)
- [S01 · Arayüz Sözleşmesi](S01-Arayuz-Sozlesmesi.md)
- [C03 · CNN Mimarisi](C03-CNN-Mimarisi.md) (Cemre)
- [C04 · Eğitim Betiği](C04-Egitim-Betigi.md) (Cemre)
- [C08 · Transfer Learning Modelleri](C08-Transfer-Learning-Modelleri.md) (Cemre)

## Kapsam

1. Colab ve Kaggle'da Python ve TensorFlow sürümlerini kontrol et. CI'da ve yerelde aynı Python ve TensorFlow sürümü kullanılır.
2. Klasör yapısı:
   ```
   configs/            data.yaml, cnn.yaml, hpo.yaml, transfer.yaml
   data/splits/        bölme listeleri (repoda)
   docs/wiki/          wiki kaynağı
   notebooks/          Colab/Kaggle çalıştırıcıları, EDA
   scripts/            yardımcı komut satırı betikleri
   src/sugarcane/
       config.py  seed.py  runinfo.py
       data/  models/  training/  hpo/  evaluation/  explain/  app/
   tests/unit/  tests/integration/  tests/conftest.py
   ```
3. `pyproject.toml` (PEP 621), `src` düzeni, paket adı `sugarcane`.
4. Bağımlılık yönetimi: `uv` ile kilit dosyası (`uv.lock`). Colab/Kaggle için `uv export` ile `requirements.txt` üretilir ve pip ile kurulur.
   - Ana grup: tensorflow, numpy, pandas, scikit-learn, pillow, imagehash, matplotlib, optuna, statsmodels, pyyaml.
   - `app` grubu: E09'da seçilen arayüz kütüphanesi.
   - `dev` grubu: pytest, pytest-cov, ruff, pre-commit, nbstripout.
5. CI kurulum süresini ölç: `tensorflow` ve `tensorflow-cpu` paketleriyle iki kez dene, hızlı olanı CI için seç.
6. `config.py`: YAML yükleme, komut satırından `anahtar=değer` ile üzerine yazma. Yollar ortam değişkeniyle verilir: `SUGARCANE_DATA_DIR`, `SUGARCANE_ARTIFACTS_DIR`.
7. `seed.py`: `set_global_seed(seed)`; Python `random`, NumPy ve Keras (`keras.utils.set_random_seed`) seed'lerini ayarlar. `deterministic=True` seçeneği `tf.config.experimental.enable_op_determinism()` çağırır; hız etkisi günlüğe yazılır.
8. `runinfo.py`: git commit SHA, tarih, Python/TensorFlow sürümü, GPU adı bilgilerini `run.json` için toplar.
9. ruff ayarları: satır uzunluğu 100, kurallar `E, F, I, B, UP, SIM`.
10. pre-commit hook'ları: `ruff`, `ruff-format`, `nbstripout`, `check-added-large-files` (1000 KB), `end-of-file-fixer`, `trailing-whitespace`, commit mesajı için `conventional-pre-commit`.
11. pytest ayarları: `integration` ve `gpu` marker'ları; `gpu` testleri CI'da atlanır. Coverage `src/sugarcane` için.
12. `.gitattributes`: `* text=auto eol=lf`. Windows ve Linux (CI, Colab) arasında satır sonu farkından doğan gereksiz diff'leri engeller.
13. `CONTRIBUTING.md`: [Çalışma Kuralları](Calisma-Kurallari.md) sayfasına bağlantı ve kurulum adımları.
14. `config`, `seed` ve `runinfo` için birim testleri.

## Kabul kriterleri

- Temiz bir klonda `uv sync` ve `pytest` hatasız çalışıyor.
- Colab'da `pip install -r requirements.txt` ve `pip install -e .` ile paket içe aktarılabiliyor.
- `pre-commit install --hook-type commit-msg` sonrası kurala uymayan commit mesajı yerelde reddediliyor.
- 1 MB üzeri dosya commit edilemiyor.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Kod `src/` paketinde, notebook'lar yalnızca çalıştırıcı | Tüm kodu notebook'ta yazmak | Notebook kodu test edilemez ve CI'da çalıştırılamaz. Paket kodu birim testlerle doğrulanır, notebook'lar paketi çağırır. |
| `src` düzeni | Düz düzen | Testler kurulu paketi içe aktarır; yanlışlıkla çalışma klasöründen içe aktarma hataları gizlenmez. |
| `uv` ve kilit dosyası | Yalnızca `requirements.txt` | Kurulum hızlı, sürümler kilitli; Colab için yine `requirements.txt` üretilebiliyor. |
| `nbstripout` | Notebook çıktılarını commit etmek | Çıktılar git geçmişini şişirir ve diff'leri okunmaz yapar. Grafikler ayrı PNG olarak kaydedilir. |
| `check-added-large-files` | Yalnızca `.gitignore` | `.gitignore`'a eklenmemiş bir görüntü veya model dosyasının yanlışlıkla commit edilmesini engeller. |
| Commit mesajı yerelde de denetlenir | Yalnızca CI'da denetim | Hata push'tan önce görülür; geçmişi yeniden yazmak gerekmez. |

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

- Klasör yapısı ve modül sorumlulukları (E12, "Yazılım süreci").
- Kullanılan kütüphaneler ve sürümleri tablosu.
