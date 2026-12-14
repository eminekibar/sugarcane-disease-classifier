# E03 · CI Pipeline

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M1 · Altyapı ve veri |
| Planlanan tarih | 2–3 Aralık 2026 (sonrasında gerektikçe güncellenir) |
| Branch | `ci/<issue-no>-ci-pipeline` |
| Issue | [#3](https://github.com/eminekibar/sugarcane-disease-classifier/issues/3) |

## Amaç

Her PR'da kod kalitesini, birim ve entegrasyon testlerini, commit mesajı biçimini ve wiki bağlantılarını otomatik denetlemek; `main`'e yalnızca bu denetimlerden geçen kodun girmesini sağlamak.

## Yönergedeki karşılığı

Doğrudan bir madde yok. Veri bölme kurallarının (stratified, sızıntı yok, augmentation yalnızca eğitimde, test HPO'da kullanılmıyor) her değişiklikte testlerle yeniden doğrulanmasını sağlar.

## Bağımlılıklar

Başlamak için bitmesi gerekenler:
- [E02 · Proje İskeleti ve Bağımlılıklar](E02-Proje-Iskeleti-ve-Bagimliliklar.md)

Bu görevi bekleyenler: Doğrudan bekleyen görev yok. Bu görev bittikten sonra açılan tüm PR'lar CI denetiminden geçer.

## Kapsam

1. `.github/workflows/ci.yml` (`pull_request` ve `main`'e `push`):
   - `lint`: `ruff check`, `ruff format --check`.
   - `unit-tests`: `pytest -m "not integration and not gpu"`, coverage raporu; özet `$GITHUB_STEP_SUMMARY`'ye yazılır.
   - `integration-tests`: `pytest -m integration`. Sahte mini veri setiyle uçtan uca akış: bölme, veri hattı, küçük CNN ile 1 epoch eğitim, değerlendirme, uygulamanın tahmin fonksiyonu.
   - `wiki-links`: `docs/wiki/` içindeki tüm göreli bağlantıların var olan bir dosyaya gittiğini kontrol eden betik (`scripts/check_wiki_links.py`) ve bu betiğin birim testi.
   - Ortak ayarlar: `concurrency` ile aynı branch'teki eski çalışmalar iptal; `permissions: contents: read`; her job'a `timeout-minutes`; `uv` önbelleği.
2. `.github/workflows/commitlint.yml` (`pull_request`):
   - `commitlint`: PR'daki tüm commit'ler `wagoid/commitlint-github-action` ile `@commitlint/config-conventional` kuralına göre denetlenir.
   - `pr-title`: PR başlığı Conventional Commits biçiminde mi (`amannn/action-semantic-pull-request`). Squash merge'de `main`'e giren mesaj PR başlığı olduğu için bu denetim zorunludur.
3. `.github/workflows/wiki.yml` (`main`'e push, `docs/wiki/**` yolu): `Andrew-Chen-Wang/github-wiki-action` ile `docs/wiki/` klasörünü GitHub Wiki'ye yayınlar. Bağlantılardaki `.md` uzantısının wiki'de doğru çalıştığı doğrulanır; çalışmıyorsa action'ın ön işleme seçeneği açılır.
4. `.github/dependabot.yml`: GitHub Actions sürümleri haftalık güncellenir.
5. Üçüncü taraf action'lar tam commit SHA'sı ile sabitlenir; sürüm adı yorum satırında yazılır.
6. `tests/conftest.py`: 5 sınıf klasörlü, sınıf başına 12 adet 64×64 renkli sentetik JPEG üreten fixture. CI'da gerçek veri kullanılmaz.
7. Test katmanları:
   - Birim: saf fonksiyonlar (gruplama, bölme, metrikler, model kurucular, yapılandırma).
   - Entegrasyon: modüllerin birlikte çalışması, sentetik veriyle.
   - GPU (`gpu` marker): yalnızca Colab/Kaggle'da elle çalıştırılır, sonuçlar ilgili wiki sayfasına yazılır.
8. Ruleset'e zorunlu check olarak ekle: `lint`, `unit-tests`, `integration-tests`, `wiki-links`, `commitlint`, `pr-title`.
9. README'ye CI durum rozeti.

## Kabul kriterleri

- Başarısız bir test, biçimi bozuk bir commit mesajı veya kırık bir wiki bağlantısı içeren deneme PR'ı birleştirilemiyor (üç ayrı deneme ile doğrulandı).
- `main`'e giren wiki değişikliği GitHub Wiki'de görünüyor.
- Toplam CI süresi 10 dakikanın altında.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| GitHub Actions | Harici CI servisi | Repo ve board ile aynı yerde; ruleset'e doğrudan bağlanır. |
| Job'lar ayrı | Tek job | Paralel çalışır; hangi denetimin başarısız olduğu PR'da ayrı görünür. |
| CI'da sentetik veri | Gerçek veri | Gerçek veri 167 MB ve repoda değil. Entegrasyon testi akışın doğruluğunu ölçer, model başarısını değil. |
| GPU eğitimi CI'da yok | Self-hosted GPU runner | Ücretsiz GPU runner yok. Eğitim sonuçları wiki'de ve çalıştırma klasöründe kayıt altında. |
| Action'lar SHA ile sabit | Sürüm etiketiyle (`@v4`) | Etiket sonradan değiştirilebilir. SHA sabitleme GitHub'ın güvenlik önerisidir; Dependabot güncellemeleri PR olarak getirir. |
| Commit ve PR başlığı ayrı denetlenir | Yalnızca biri | Branch içi commit'ler geçmişte okunabilir kalır, `main`'e giren mesaj da garanti altında olur. |
| Wiki bağlantı denetimi | Elle kontrol | Sayfalar arası bağlantılar baştan yazıldığı için dosya adı değişikliği bağlantıları sessizce kırabilir; CI bunu yakalar. |

## Uygulama günlüğü

Görev sahibi her çalışma adımını aşağıdaki biçimde ekler. Kararın nedeni yazılmadan adım tamamlanmış sayılmaz.

### 14.12.2026 · CI iş akışı (`ci.yml`)
- Yapılan: Dört job yazıldı: `lint` (`ruff check`, `ruff format --check`), `unit-tests` (`pytest -m "not integration"`, coverage özeti job özetine yazılır), `integration-tests` (`pytest -m integration`), `wiki-links`. Bağımlılıklar `uv sync --locked` ile `uv.lock` dosyasından kurulur, `uv` önbelleği açık. `concurrency` ile aynı branch'teki eski çalışma iptal edilir; `permissions: contents: read`; her job'da `timeout-minutes`.
- Neden: `--locked` kilit dosyası ile `pyproject.toml` uyuşmazsa CI'ı durdurur; yerelde ve CI'da aynı sürümler kullanılır. Birim ve entegrasyon testleri ayrı job'larda olduğu için hangi katmanın kırıldığı PR sayfasında doğrudan görünür.
- Sonuç / çıktı: İlk çalıştırmada altı kontrolün tamamı geçti; en uzun job (`unit-tests`) 1 dk 25 sn. Toplam süre 10 dakika hedefinin altında.
- PR: bu görevin PR'ı

### 14.12.2026 · Entegrasyon testi
- Yapılan: `tests/test_data_flow.py`: sentetik ham klasör (sınıf başına 10 görüntü, bir birebir kopya, bir küçültülmüş kopya) → kopya tespiti → grup bazlı bölme → önbellek → `build_dataset` → S01 biçiminde tahmin dosyaları → `evaluate_run`.
- Neden: Modüller ayrı ayrı test edildi; bu test aralarındaki dosya ve sütun sözleşmesinin bozulmadığını uçtan uca doğrular. Birebir kopyanın çıkarıldığı ve küçültülmüş kopyanın aynı gruba düştüğü de bu testte görülür. Model eğitimi içeren entegrasyon testi C04 ile eklenecek. CI'da gerçek veri kullanılmaz.
- Sonuç / çıktı: Test CI'da 39 saniyede geçti.
- PR: bu görevin PR'ı

### 14.12.2026 · Commit mesajı ve PR başlığı denetimi (`commitlint.yml`)
- Yapılan: `wagoid/commitlint-github-action` (`@commitlint/config-conventional`, `.commitlintrc.json`) ve `amannn/action-semantic-pull-request` eklendi.
- Neden: Squash merge'de `main`'e giren commit mesajı PR başlığıdır; bu yüzden PR başlığı ayrıca denetlenir.
- Sonuç / çıktı: İki kontrol de geçti.
- PR: bu görevin PR'ı

### 14.12.2026 · Wiki yayını, bağlantı denetimi, Dependabot
- Yapılan: `wiki.yml`: `main`'e `docs/wiki/**` değişikliği girdiğinde `Andrew-Chen-Wang/github-wiki-action` v5 ile wiki'ye yayın (`preprocess` varsayılan olarak açık; `.md` uzantılı bağlantılar wiki bağlantısına çevrilir). `scripts/check_wiki_links.py` ve testi: tüm göreli bağlantı ve görsellerin var olan bir dosyaya gitmesi denetlenir. `dependabot.yml`: action sürümleri haftalık güncellenir. Üçüncü taraf action'lar tam commit SHA'sı ile sabitlendi, sürüm adı yorum satırında.
- Neden: Wiki daha önce elle çalıştırılan bir betikle yayınlanıyordu; artık PR birleşince otomatik güncellenir. SHA ile sabitleme, bir action'ın etiketi sonradan değiştirilirse farklı kodun çalışmasını engeller.
- Sonuç / çıktı: 31 sayfa, 0 kırık bağlantı. README'ye CI rozeti eklendi.
- PR: bu görevin PR'ı


## Sonuçlar

Görev kapanırken doldurulur: job süreleri, coverage oranı, ilk yeşil çalışmanın bağlantısı.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- CI akış şeması ve test katmanları tablosu (E12, "Yazılım süreci").
- Hangi testin hangi yönerge maddesini denetlediği tablosu.

## Kaynaklar

- [commitlint-github-action](https://github.com/wagoid/commitlint-github-action)
- [github-wiki-action](https://github.com/Andrew-Chen-Wang/github-wiki-action)
- [Made With ML: Testing](https://madewithml.com/courses/mlops/testing/)
- [Microsoft: Testing Data Science and MLOps Code](https://playbook.microsoft.com/code-with-engineering/machine-learning/ml-testing/)
