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

### 01.12.2026 · Repo ayarları
- Yapılan: Repo private olarak açıldı. Yalnızca squash merge açık bırakıldı; squash commit başlığı PR başlığı, gövdesi boş. Merge sonrası branch otomatik siliniyor. Issues, Projects ve Wiki açık.
- Neden: `main`'de her issue tek commit olsun ve commit mesajı Conventional Commits biçimindeki PR başlığı olsun. Squash gövdesi boş bırakıldı; PR şablonundaki kontrol listesi commit geçmişine girmesin.
- Sonuç / çıktı: Merge commit ve rebase merge kapalı.
- PR: Yok (repo ayarı)

### 01.12.2026 · Etiketler ve milestone'lar
- Yapılan: GitHub'ın varsayılan etiketleri silindi. 11 `area:*`, 4 `type:*` ve `blocked:external` etiketi oluşturuldu. M1–M5 milestone'ları bitiş tarihleriyle açıldı (Türkiye saatiyle 23:59).
- Neden: Varsayılan etiketler (`enhancement`, `question` vb.) bizim sınıflandırmamızla çakışıyordu. Board'da alan ve türe göre filtreleme bu etiketlerle yapılıyor.
- Sonuç / çıktı: 16 etiket, 5 milestone.
- PR: Yok (repo ayarı)

### 01.12.2026 · İlk commit'ler
- Yapılan: `.gitignore`, README, issue şablonları (görev, iyileştirme önerisi; boş issue kapalı), PR şablonu ve `docs/wiki/` altındaki 31 sayfa `main`'e doğrudan push edildi.
- Neden: Ruleset kurulmadan önceki tek doğrudan push. Repo boşken PR açılamıyor.
- Sonuç / çıktı: `569f892 chore(repo): add gitignore, readme and github templates`, `b36113e docs(wiki): add project plan, working rules and task pages`
- PR: Yok (ilk commit)

### 01.12.2026 · Issue'lar ve bağımlılıklar
- Yapılan: 27 görev issue olarak açıldı (#1–#27). Gövdeler wiki sayfasındaki Amaç ve Kabul kriterleri bölümlerinden üretildi; kabul kriterleri onay kutusu olarak yazıldı. 54 bağımlılık GitHub'ın "blocked by" ilişkisiyle girildi; gövdedeki bağımlılık listesi issue numaralarıyla bağlandı. Wiki sayfalarına issue bağlantıları yazıldı.
- Neden: Issue ile wiki sayfası aynı kaynaktan üretildiği için ikisi arasında tutarsızlık oluşmuyor. "Blocked by" ilişkisi board'da engellenen işi elle takip etmeden gösteriyor.
- Sonuç / çıktı: Emine'nin issue'ları `eminekibar` kullanıcısına atandı. Cemre'nin issue'ları, Cemre repoya eklenince atanacak.
- PR: Yok (GitHub API)

### 01.12.2026 · Project board
- Yapılan: "Sugarcane Disease Classifier" projesi açıldı ve repoya bağlandı. Status seçenekleri `Backlog`, `Ready`, `In Progress`, `In Review`, `Done` olarak değiştirildi. `Priority` (P0/P1/P2), `Sorumlu`, `Start date`, `Target date` alanları eklendi. 27 issue eklendi, alanları plan tablosuna göre dolduruldu. Bağımlılığı olmayan C01 ve C02 `Ready`, E01 `In Progress`, diğerleri `Backlog`.
- Neden: Kritik yoldaki görevler P0 olarak işaretlendi, böylece gecikme riski board'da ilk bakışta görülüyor. `Sorumlu` alanı, Cemre henüz repoda olmadığı için atama yapılamayan görevleri de gösteriyor. Tarih alanları Roadmap görünümü için.
- Sonuç / çıktı: Proje bağlantısı: https://github.com/users/eminekibar/projects/17
- PR: Yok (GitHub API)

### 01.12.2026 · `main` ruleset'i
- Yapılan: `main-protection` ruleset'i açıldı. İçeriği: silme ve force push engeli, lineer geçmiş, PR zorunluluğu, 1 onay, yeni push'ta eski onayın düşmesi, son push'u yapanın dışında birinin onayı, tüm yorumların çözülmesi, yalnızca squash merge. Bypass listesi boş.
- Neden: Kurallar repo sahibine de uygulanıyor. Her değişikliği diğer üye görmeden `main`'e hiçbir şey giremez.
- Sonuç / çıktı: `main`'e doğrudan push denemesi `GH013: Repository rule violations` hatasıyla reddedildi. Ruleset private repoda hatasız oluşturuldu; hesap planı ek işlem gerektirmedi.
- PR: Yok (repo ayarı). Bu günlük kaydı ruleset sonrası ilk PR'dır.

### 01.12.2026 · Wiki yayını
- Yapılan: Wiki'nin ilk sayfası arayüzden oluşturuldu. `docs/wiki/` içeriği wiki deposuna git ile gönderildi. Sayfa bağlantılarındaki `.md` uzantısı yayın sırasında kaldırıldı.
- Neden: Repoda bağlantılar `.md` uzantısıyla çalışıyor, GitHub Wiki'de uzantısız. Kaynak tek olsun diye dönüşüm yalnızca yayın adımında yapılıyor. Bu elle yayın E03'teki iş akışı kurulana kadar geçerli.
- Sonuç / çıktı: 31 sayfa wiki'de.
- PR: Yok (wiki deposu)

### 01.12.2026 · Cemre'nin eklenmesi
- Yapılan: `ecemreer` kullanıcısı `Write` rolüyle davet edildi ve daveti kabul etti. C01–C11 ve S02 Cemre'ye, S04 ikimize atandı.
- Neden: `Write` rolü PR açma, inceleme ve onaylama için yeterli. Ruleset ve repo ayarlarını değiştirme yetkisi vermiyor.
- Sonuç / çıktı: 27 issue'nun tamamı atanmış durumda.
- PR: Yok (repo ayarı)

### 01.12.2026 · Board görünümü
- Yapılan: Board görünümü arayüzden oluşturuldu.
- Neden: GitHub API görünüm oluşturmayı desteklemiyor.
- Sonuç / çıktı: Kontrol sırasında projede bir Board görünümü (`View 1`) vardı. Yerleşik iş akışlarından yalnızca "Auto-add sub-issues to project" açıktı; "Item closed" ve "Pull request merged" kapalıydı.
- PR: Yok (proje ayarı)

### 01.12.2026 · Board iş akışları ve görünümleri
- Yapılan: Status seçenekleri değiştirildiği için yerleşik iş akışlarının hedef değerleri geçersiz kalmıştı; her biri yeni değerlerle yeniden ayarlanıp açıldı:
  - Item added to project → Backlog
  - Pull request linked to issue → In Review
  - Pull request merged → Done
  - Item closed → Done
  - Item reopened → In Progress
  - Auto-add to project (`is:issue,pr is:open`) açık.
  - Auto-close issue kapalı bırakıldı.

  Görünümler `Board` ve `Roadmap` olarak adlandırıldı. Roadmap, Start date ve Target date alanlarını kullanıyor. Board kartlarında Priority, Sorumlu ve Target date görünüyor.
- Neden: Auto-close issue açık olsaydı, kart Done'a sürüklendiğinde issue PR'sız kapanırdı. Issue'lar yalnızca PR'daki `Closes #` ile kapanmalı.
- Sonuç / çıktı: GitHub API ile kontrol edildi: 7 iş akışı açık, Auto-close issue kapalı, iki görünüm mevcut. "Benim işlerim" görünümü isteğe bağlı bırakıldı; Board görünümünde assignee filtresiyle aynı sonuç alınabiliyor.
- PR: Yok (proje ayarı)

## Sonuçlar

Tamamlananlar: repo ayarları, etiketler, milestone'lar, şablonlar, wiki ve yayını, 27 issue ve bağımlılıkları, Cemre'nin eklenmesi ve atamalar, project board, iş akışları ve görünümleri, `main` ruleset'i.

Kalanlar:
- Zorunlu status check'ler, [E03](E03-CI-Pipeline.md) iş akışları ilk kez çalıştıktan sonra ruleset'e eklenecek.

## Karşılaşılan sorunlar

| Tarih | Sorun | Çözüm |
|---|---|---|
| 01.12.2026 | Wiki deposu, ilk sayfa arayüzden kaydedilmeden oluşmuyor; git ile push "Repository not found" hatası veriyor. | İlk sayfa arayüzden oluşturuldu, sayfalar git ile yayınlandı. |
| 01.12.2026 | Windows'ta git, metin dosyalarının satır sonlarını CRLF'ye çevireceği uyarısını veriyor. | Satır sonu kuralı `.gitattributes` ile E02'de sabitlenecek. |

## İyileştirme fırsatları

Kapsam dışında kalan iyileştirmeler için `type:improvement` etiketli issue açılır ve bağlantısı buraya yazılır.

## Rapora aktarılacaklar

- Board ve ruleset ekran görüntüleri (E12, "Yazılım süreci" eki).

## Kaynaklar

- [GitHub Projects best practices](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/best-practices-for-projects)
- [Available rules for rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)
- [About wikis](https://docs.github.com/en/communities/documenting-your-project-with-wikis/about-wikis)
