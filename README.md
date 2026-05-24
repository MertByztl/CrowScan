# CrowScan

```
   _,--,_
  / (o)  \   ██████╗██████╗  ██████╗ ██╗    ██╗███████╗ ██████╗ █████╗ ███╗
 (   >    )> ██╔════╝██╔══██╗██╔═══██╗██║    ██║██╔════╝██╔════╝██╔══██╗████╗
  \ '---./   ██║     ██████╔╝██║   ██║██║ █╗ ██║███████╗██║     ███████║██╔██╗
   `-----'   ██║     ██╔══██╗██║   ██║██║███╗██║╚════██║██║     ██╔══██║██║╚██╗
    /   \    ╚██████╗██║  ██║╚██████╔╝╚███╔███╔╝███████║╚██████╗██║  ██║██║ ╚██╗
   v     v    ╚═════╝╚═╝  ╚═╝ ╚═════╝  ╚══╝╚══╝╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝

              OSINT Terminal Intelligence — Public data only.
```

**CrowScan**, bir kullanıcı adı veya email adresini birden fazla platformda eş zamanlı tarayan terminal OSINT aracıdır.  
Yalnızca kamuya açık veriler kullanılır. Bağımlılık gerektirmez, Python 3.8+ ile direkt çalışır.

---

## Özellikler

- **7 Platform Eş Zamanlı** — GitHub, Reddit, HackerNews, GitLab, npm, Dev.to, PyPI
- **Email Modu** — email adresi girilince Gravatar + GitHub email arama devreye girer
- **Gerçek Zamanlı İlerleme** — her platform tarınırken `tarıyor...` → sonuç anlık güncellenir
- **Detaylı Profil Çıktısı** — bio, konum, karma, yıldız, paket sayısı, katılım tarihi
- **Sonuç Kayıt** — her tarama `scans/` altına tarih damgalı ayrı dosya olarak kaydedilir
- **GitHub Token Desteği** — opsiyonel, rate limit'i azaltır
- **Saf stdlib** — hiçbir ek paket gerekmez

---

## Kurulum

```bash
git clone https://github.com/MertByztl/crowscan.git
cd crowscan
python crowscan.py
```

Python 3.8+ yeterli. `pip install` gerekmez.

---

## Kullanım

```bash
python crowscan.py
```

### Kullanıcı adı taraması

```
  ➤  Kullanıcı adı / Email: torvalds

  GitHub        github.com           →  ✓  BULUNDU
  Reddit        reddit.com           →  ✓  BULUNDU
  HackerNews    news.ycombinator.com →  ✓  BULUNDU
  GitLab        gitlab.com           →  ✗  bulunamadı
  npm           npmjs.com            →  ✓  BULUNDU
  Dev.to        dev.to               →  ✗  bulunamadı
  PyPI          pypi.org             →  ✗  bulunamadı

  ── GitHub ─────────────────────────────────
  https://github.com/torvalds
  İsim          Linus Torvalds
  Konum         Portland, OR
  Şirket        Linux Foundation
  Repo          11
  Takipçi       304,404
  Toplam ★      246,321
  Katılım       2011-09-03

  ── Reddit ─────────────────────────────────
  https://reddit.com/u/torvalds
  Post Karma    2,481
  Yorum Karma   557
  Doğrulanmış   Evet

  ── npm ────────────────────────────────────
  https://www.npmjs.com/~torvalds
  Paketler      @torvalds/range_list
  Toplam paket  1
```

### Email taraması

Email girildiğinde otomatik olarak **Gravatar** ve **GitHub email arama** devreye girer:

```
  ➤  Kullanıcı adı / Email: ornek@gmail.com

  GitHub (email) github.com    →  ✓  BULUNDU   (login: someuser)
  Gravatar       gravatar.com  →  ✓  BULUNDU
```

---

## Desteklenen Platformlar

| Platform | Mod | Veri |
|----------|-----|------|
| **GitHub** | kullanıcı adı | isim, bio, konum, repo sayısı, takipçi, toplam ★, katılım |
| **Reddit** | kullanıcı adı | post karma, yorum karma, katılım, doğrulama |
| **HackerNews** | kullanıcı adı | karma, gönderi sayısı, katılım |
| **GitLab** | kullanıcı adı | isim, bio, konum, katılım |
| **npm** | kullanıcı adı | paket listesi, toplam paket sayısı |
| **Dev.to** | kullanıcı adı | isim, özet, makale sayısı, konum |
| **PyPI** | kullanıcı adı | hesap varlığı |
| **GitHub** | email | eşleşen kullanıcı adı |
| **Gravatar** | email | avatar varlığı |

---

## Sonuç Dosyaları

Her tarama `scans/` klasörüne ayrı dosya olarak kaydedilir:

```
scans/
├── 2026-05-24_231620_torvalds.txt
├── 2026-05-24_232100_ornek-gmail-com.txt
└── ...
```

`scans/` klasörü `.gitignore`'da — kişisel tarama sonuçları repoya girmez.

---

## GitHub Token (Opsiyonel)

Token olmadan GitHub API dakikada ~10 istek kabul eder.  
Token ile bu limit ~5000/saate çıkar.

Token almak için: [github.com/settings/tokens/new](https://github.com/settings/tokens/new)  
Scope: `public_repo` (sadece okuma yeterli)

---

## Etik Kullanım

CrowScan yalnızca **kamuya açık** verilere erişir:
- Gizli profiller, private repolar, DM'ler taranmaz
- Hiçbir platforma giriş yapılmaz, şifre kullanılmaz
- Rate limit'e saygı gösterilir (timeout: 10s/platform)

Yalnızca **izin verilen** kişiler veya **kendin** için kullan.

---

## Lisans

MIT
