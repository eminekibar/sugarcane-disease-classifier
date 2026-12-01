# E01 · Repo ve Proje Yönetimi Kurulumu

| Alan | Değer |
|---|---|
| Sorumlu | Emine |
| Gözden geçiren | Cemre |
| Milestone | M1 · Altyapı ve veri |
| Planlanan tarih | 1 Aralık 2026 |
| Branch | `chore/<issue-no>-repository-setup` |
| Issue | [#1](https://github.com/eminekibar/sugarcane-disease-classifier/issues/1) |

## Amaç

Kodun, görevlerin ve dokümantasyonun tek yerde, kurallarla korunarak yönetileceği GitHub altyapısını kurmak.

## Yönergedeki karşılığı

Doğrudan bir madde yok. Bahaneler listesindeki "Bilgisayarım dün gece bozuldu!", "projemi silmiş!" maddelerine karşı tüm çalışmanın uzak repoda ve korumalı olmasını sağlar.

## Bağımlılıklar

Başlamak için bitmesi gerekenler: yok.

Bu görevi bekleyenler:
- [E02 · Proje İskeleti ve Bağımlılıklar](E02-Proje-Iskeleti-ve-Bagimliliklar.md)

## Kapsam

1. Hesap planını kontrol et. Private repoda ruleset ve wiki kullanımı GitHub Pro gerektirebilir. GitHub Student Developer Pack ile Pro'nun etkin olduğunu Settings → Billing and plans üzerinden doğrula. Etkin değilse repo görünürlüğü kararını günlüğe yaz.
2. Repoyu oluştur: `sugarcane-disease-classifier`, private, README ile.
3. `.gitignore`: Python şablonu ve `data/raw/`, `data/processed/`, `artifacts/`, `*.keras`, `*.h5`, `*.db`, `.env`, `.ipynb_checkpoints/`. `data/splits/` repoda kalır.
4. Repo ayarları:
   - Yalnızca squash merge açık; varsayılan squash mesajı "Pull request title".
   - Merge sonrası branch otomatik silinsin.
   - Issues, Projects ve Wiki açık.
5. `main` için ruleset (`main-protection`):
   - Silme ve force push engelli.
   - Lineer geçmiş zorunlu.
   - PR zorunlu, 1 onay, yeni commit gelince eski onay düşer, tüm yorumlar çözülmeli.
   - Bypass listesi boş; kurallar repo sahibine de uygulanır.
   - Zorunlu status check'ler E03'te eklenir.
6. Etiketler:
   - `area:infra`, `area:ci`, `area:data`, `area:model`, `area:hpo`, `area:tl`, `area:eval`, `area:explain`, `area:app`, `area:report`, `area:docs`
   - `type:task`, `type:decision`, `type:improvement`, `type:bug`
   - `blocked:external` (hocadan beklenen bilgi)
7. Milestone'lar ve bitiş tarihleri: M1 (4 Ara), M2 (9 Ara), M3 (11 Ara), M4 (14 Ara), M5 (28 Ara).
8. GitHub Project (board):
   - Status alanı: `Backlog`, `Ready`, `In Progress`, `In Review`, `Done`.
   - Ek alanlar: `Priority` (P0/P1/P2), `Start date`, `Target date`.
   - Görünümler: Board (Status'a göre), Roadmap (tarihlere göre), "Benim işlerim" (assignee filtresi).
   - Yerleşik iş akışları: repodaki issue'lar otomatik eklensin; kapanan issue ve birleşen PR `Done`'a gitsin.
9. `.github/ISSUE_TEMPLATE/task.yml` (alanlar: Amaç, Wiki sayfası, Kabul kriterleri, Bağımlılıklar), `config.yml` ile boş issue kapalı. `.github/PULL_REQUEST_TEMPLATE.md` ([Çalışma Kuralları](Calisma-Kurallari.md) altındaki "Bitti tanımı" listesini içerir).
10. Wiki: GitHub Wiki'de ilk sayfayı elle oluştur (wiki deposu ilk sayfa kaydedilmeden oluşmaz). Plan klasöründeki wiki dosyalarını `docs/wiki/` altına koy. Otomatik yayın E03'te kurulur.
11. Plan tablosundaki 27 issue'yu oluştur: başlık, etiket, milestone, assignee, wiki sayfası bağlantısı. Bağımlılıkları GitHub'ın "blocked by" ilişkisiyle gir.
12. Cemre'yi `Write` rolüyle davet et.

## Kabul kriterleri

- `main`'e doğrudan push reddediliyor; onaysız PR birleştirilemiyor (Cemre'nin deneme PR'ı ile doğrulandı).
- Board'da 27 issue var; her birinde sorumlu, milestone, etiket ve bağımlılıklar girili.
- `docs/wiki/` repoda; GitHub Wiki etkin.

## Planlanan kararlar ve gerekçeleri

| Karar | Alternatif | Neden |
|---|---|---|
| Private repo | Public repo | Teslimden önce başka grupların kodu görmesini engeller. Gerekirse hoca collaborator olarak eklenir veya not verildikten sonra public yapılır. |
| Ruleset | Klasik branch protection | GitHub'ın güncel mekanizması; kural ihlali deneme modunda (evaluate) önceden görülebiliyor, birden fazla kural seti üst üste uygulanabiliyor. |
| Yalnızca squash merge | Merge commit, rebase | `main`'de her issue tek commit olur; PR başlığı Conventional Commits biçiminde olduğundan `main` geçmişi doğrudan changelog'a dönüşür. |
| 1 onay zorunlu, bypass yok | Onaysız birleştirme | İki kişilik ekipte her değişikliği diğer kişinin görmesini garanti eder; sunumda "bu kısmı arkadaşım yaptı" durumunu önler. |
| Wiki kaynağı repoda (`docs/wiki/`) | Doğrudan GitHub Wiki'de düzenleme | GitHub Wiki'de PR incelemesi yok. Repoda tutulunca wiki değişiklikleri kodla aynı PR'da incelenir, sürümlenir ve CI ile kontrol edilir. |
| Bağımlılıklar "blocked by" ilişkisiyle | Issue metninde yazmak | Board'da engellenen işler otomatik görünür; elle güncelleme gerekmez. |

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

- Board ve ruleset ekran görüntüleri (E12, "Yazılım süreci" eki).

## Kaynaklar

- [GitHub Projects best practices](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/best-practices-for-projects)
- [Available rules for rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)
- [About wikis](https://docs.github.com/en/communities/documenting-your-project-with-wikis/about-wikis)
