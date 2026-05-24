# -*- coding: utf-8 -*-
"""
CrowScan — OSINT Terminal Intelligence
Kullanıcı adı ve email'i platformlarda tara.
Sadece kamuya açık bilgi kullanılır.
"""
import os, sys, json, time, re, hashlib
from datetime import datetime, timezone
from urllib import request as ureq, parse, error as uerror

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SCANS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scans")

LOGO = r"""
   _,--,_
  / (o)  \   ██████╗██████╗  ██████╗ ██╗    ██╗███████╗ ██████╗ █████╗ ███╗
 (   >    )> ██╔════╝██╔══██╗██╔═══██╗██║    ██║██╔════╝██╔════╝██╔══██╗████╗
  \ '---./   ██║     ██████╔╝██║   ██║██║ █╗ ██║███████╗██║     ███████║██╔██╗
   `-----'   ██║     ██╔══██╗██║   ██║██║███╗██║╚════██║██║     ██╔══██║██║╚██╗
    /   \    ╚██████╗██║  ██║╚██████╔╝╚███╔███╔╝███████║╚██████╗██║  ██║██║ ╚██╗
   v     v    ╚═════╝╚═╝  ╚═╝ ╚═════╝  ╚══╝╚══╝╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝
"""

W = 62

GRN = "\033[92m"; YEL = "\033[93m"; BLU = "\033[94m"
CYN = "\033[96m"; GRY = "\033[90m"; WHT = "\033[97m"
RED = "\033[91m"; BLD = "\033[1m";  RST = "\033[0m"

def cls():   os.system("cls" if os.name == "nt" else "clear")
def div():   print(GRY + "─" * W + RST)
def header(sub=""):
    cls()
    print(GRN + LOGO + RST)
    print(f"{GRY}  [ OSINT Terminal Intelligence — Public data only ]{RST}")
    div()
    if sub:
        print(f"  {BLD}{sub}{RST}")
        div()
    print()

def ask(prompt, default=""):
    val = input(f"  {YEL}➤{RST}  {prompt}: ").strip().lstrip("﻿")
    return val if val else default

def fetch(url, headers=None, timeout=10):
    h = {"User-Agent": "CrowScan/1.0", "Accept": "application/json"}
    if headers: h.update(headers)
    try:
        req = ureq.Request(url, headers=h)
        with ureq.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read()), r.status
    except uerror.HTTPError as e:
        return None, e.code
    except Exception:
        return None, 0

def is_email(s):
    return bool(re.match(r"[^@]+@[^@]+\.[^@]+", s))

# ── Platform Tarayıcıları ─────────────────────────────────────

def scan_github(username, token=None):
    h = {}
    if token: h["Authorization"] = f"token {token}"
    data, code = fetch(f"https://api.github.com/users/{username}", headers=h)
    if code == 404: return {"found": False}
    if not data:    return {"found": None}
    return {
        "found":     True,
        "url":       data.get("html_url"),
        "name":      data.get("name") or username,
        "bio":       data.get("bio") or "",
        "location":  data.get("location") or "",
        "company":   data.get("company") or "",
        "blog":      data.get("blog") or "",
        "repos":     data.get("public_repos", 0),
        "followers": data.get("followers", 0),
        "following": data.get("following", 0),
        "email":     data.get("email") or "",
        "joined":    (data.get("created_at") or "")[:10],
        "stars":     None,
    }

def scan_github_stars(username, token=None):
    h = {}
    if token: h["Authorization"] = f"token {token}"
    data, _ = fetch(
        f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated",
        headers=h
    )
    if not data: return 0
    return sum(r.get("stargazers_count", 0) for r in data)

def scan_github_email(email, token=None):
    h = {"Accept": "application/vnd.github.v3+json"}
    if token: h["Authorization"] = f"token {token}"
    data, code = fetch(
        f"https://api.github.com/search/users?q={parse.quote(email)}+in:email",
        headers=h
    )
    if not data or code != 200: return {"found": None}
    items = data.get("items", [])
    if not items: return {"found": False}
    u = items[0]
    return {"found": True, "login": u.get("login"), "url": u.get("html_url")}

def scan_reddit(username):
    data, code = fetch(f"https://www.reddit.com/user/{username}/about.json")
    if code == 404: return {"found": False}
    if not data:    return {"found": None}
    d = data.get("data", {})
    if not d.get("name"): return {"found": False}
    created = d.get("created_utc", 0)
    joined = datetime.fromtimestamp(created, tz=timezone.utc).strftime("%Y-%m-%d") if created else ""
    return {
        "found":         True,
        "url":           f"https://reddit.com/u/{username}",
        "karma_post":    d.get("link_karma", 0),
        "karma_comment": d.get("comment_karma", 0),
        "joined":        joined,
        "verified":      d.get("verified", False),
        "premium":       d.get("is_gold", False),
    }

def scan_hackernews(username):
    data, code = fetch(
        f"https://hacker-news.firebaseio.com/v0/user/{username}.json"
    )
    if code == 0 or data is None: return {"found": None}
    if not isinstance(data, dict) or not data.get("id"): return {"found": False}
    created = data.get("created", 0)
    joined = datetime.fromtimestamp(created, tz=timezone.utc).strftime("%Y-%m-%d") if created else ""
    submitted = data.get("submitted") or []
    return {
        "found":     True,
        "url":       f"https://news.ycombinator.com/user?id={username}",
        "karma":     data.get("karma", 0),
        "joined":    joined,
        "posts":     len(submitted),
        "about":     re.sub(r"<[^>]+>", "", data.get("about") or "")[:80],
    }

def scan_gitlab(username):
    data, code = fetch(f"https://gitlab.com/api/v4/users?username={username}")
    if not data or code != 200: return {"found": None}
    users = data if isinstance(data, list) else []
    if not users: return {"found": False}
    u = users[0]
    return {
        "found":    True,
        "url":      u.get("web_url"),
        "name":     u.get("name") or username,
        "bio":      (u.get("bio") or "")[:80],
        "location": u.get("location") or "",
        "joined":   (u.get("created_at") or "")[:10],
    }

def scan_npm(username):
    data, code = fetch(
        f"https://registry.npmjs.org/-/v1/search?text=author:{username}&size=10"
    )
    if not data or code != 200: return {"found": None}
    objects = data.get("objects", [])
    if not objects: return {"found": False}
    packages = [o["package"]["name"] for o in objects[:5]]
    total = data.get("total", len(objects))
    return {
        "found":    True,
        "url":      f"https://www.npmjs.com/~{username}",
        "packages": packages,
        "total":    total,
    }

def scan_devto(username):
    data, code = fetch(f"https://dev.to/api/users/by_username?url={username}")
    if code == 404 or not data: return {"found": False}
    if not data.get("username"): return {"found": False}
    return {
        "found":    True,
        "url":      f"https://dev.to/{username}",
        "name":     data.get("name") or username,
        "summary":  (data.get("summary") or "")[:80],
        "location": data.get("location") or "",
        "joined":   (data.get("joined_at") or "")[:10],
        "articles": data.get("articles_count", 0),
    }

def scan_pypi(username):
    _, code = fetch(f"https://pypi.org/user/{username}/")
    if code == 200:
        return {"found": True, "url": f"https://pypi.org/user/{username}/"}
    return {"found": False}

def scan_gravatar(email):
    h = hashlib.md5(email.strip().lower().encode()).hexdigest()
    _, code = fetch(f"https://www.gravatar.com/avatar/{h}?d=404")
    if code == 200:
        return {
            "found": True,
            "url":   f"https://www.gravatar.com/{h}",
            "avatar": f"https://www.gravatar.com/avatar/{h}",
        }
    return {"found": False}

# ── Sonuç Gösterimi ───────────────────────────────────────────

def result_line(name, domain, result):
    if result is None or result.get("found") is None:
        status = f"{GRY}?  erişilemedi{RST}"
    elif result["found"]:
        status = f"{GRN}✓  BULUNDU{RST}"
    else:
        status = f"{RED}✗  bulunamadı{RST}"
    pad = 14 - len(name)
    return f"  {BLD}{name}{RST}{' '*pad}{GRY}{domain}{RST}  →  {status}"

def show_detail(name, result):
    if not result or not result.get("found"):
        return
    print(f"\n  {BLD}{GRN}── {name} ─────────────────────────────────{RST}")
    url = result.get("url", "")
    if url: print(f"  {BLU}{url}{RST}")

    skip = {"found", "url", "avatar"}
    labels = {
        "name": "İsim", "bio": "Bio", "location": "Konum",
        "company": "Şirket", "blog": "Blog", "repos": "Repo",
        "followers": "Takipçi", "following": "Takip", "email": "Email",
        "joined": "Katılım", "stars": "Toplam ★",
        "karma": "Karma", "karma_post": "Post Karma",
        "karma_comment": "Yorum Karma", "posts": "Gönderi",
        "about": "Hakkında", "articles": "Makale",
        "summary": "Özet", "packages": "Paketler",
        "total": "Toplam paket", "verified": "Doğrulanmış",
        "premium": "Premium", "login": "Kullanıcı adı",
    }
    for k, v in result.items():
        if k in skip or not v: continue
        label = labels.get(k, k).ljust(13)
        if isinstance(v, list):
            print(f"  {GRY}{label}{RST} {', '.join(str(x) for x in v)}")
        elif isinstance(v, bool):
            print(f"  {GRY}{label}{RST} {'Evet' if v else 'Hayır'}")
        else:
            val = str(v)
            if len(val) > 55: val = val[:55] + "…"
            print(f"  {GRY}{label}{RST} {WHT}{val}{RST}")

# ── Kayıt ─────────────────────────────────────────────────────

def save_scan(target, results_map):
    os.makedirs(SCANS_DIR, exist_ok=True)
    ts    = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    slug  = re.sub(r"[^a-z0-9._-]", "-", target.lower()).strip("-")
    fname = f"{ts}_{slug}.txt"
    fpath = os.path.join(SCANS_DIR, fname)

    lines = [
        "╔══════════════════════════════════════════════════════╗",
        "║         CROWSCAN — Tarama Sonuçları                 ║",
        "╚══════════════════════════════════════════════════════╝",
        "",
        f"  Hedef  : {target}",
        f"  Tarih  : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "─" * 56, "",
    ]
    for platform, result in results_map.items():
        if not result or not result.get("found"):
            lines.append(f"  {platform:<14} → Bulunamadı")
        else:
            lines.append(f"  {platform:<14} → BULUNDU")
            for k, v in result.items():
                if k in {"found"} or not v: continue
                if isinstance(v, list): v = ", ".join(str(x) for x in v)
                lines.append(f"    {k:<13}: {str(v)[:60]}")
        lines.append("")
    lines += ["─" * 56, "  CrowScan v1.0 — github.com/MertByztl/crowscan", ""]

    with open(fpath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return fname

# ── Ana Akış ─────────────────────────────────────────────────

def run():
    header("Platform OSINT Tarayıcı")

    print(f"  {GRY}Kullanıcı adı veya email gir.{RST}")
    print(f"  {GRY}Sadece kamuya açık veriler taranır.{RST}\n")
    target = ask("Kullanıcı adı / Email")
    if not target:
        print(f"\n  {GRY}Hedef boş bırakılamaz.{RST}\n")
        return

    email_mode = is_email(target)

    print()
    print(f"  {GRY}GitHub token (opsiyonel, daha az rate limit — Enter ile geç):{RST}\n")
    token = ask("GitHub token", "") or None

    # Platform listesi
    if email_mode:
        platforms = [
            ("GitHub (email)", "github.com",   lambda: scan_github_email(target, token)),
            ("Gravatar",       "gravatar.com",  lambda: scan_gravatar(target)),
        ]
    else:
        platforms = [
            ("GitHub",     "github.com",             lambda: scan_github(target, token)),
            ("Reddit",     "reddit.com",              lambda: scan_reddit(target)),
            ("HackerNews", "news.ycombinator.com",    lambda: scan_hackernews(target)),
            ("GitLab",     "gitlab.com",              lambda: scan_gitlab(target)),
            ("npm",        "npmjs.com",               lambda: scan_npm(target)),
            ("Dev.to",     "dev.to",                  lambda: scan_devto(target)),
            ("PyPI",       "pypi.org",                lambda: scan_pypi(target)),
        ]

    header(f'Taranıyor: {YEL}"{target}"{RST}  {GRY}({"email" if email_mode else "kullanıcı adı"}){RST}')
    div()

    results_map = {}
    lines_printed = 0

    for name, domain, scanner in platforms:
        pad = 14 - len(name)
        sys.stdout.write(f"  {BLD}{name}{RST}{' '*pad}{GRY}{domain}{RST}  →  {YEL}tarıyor...{RST}\n")
        sys.stdout.flush()
        lines_printed += 1

        result = scanner()

        # GitHub için yıldız toplamı da çek
        if name == "GitHub" and result.get("found"):
            result["stars"] = scan_github_stars(target, token)

        results_map[name] = result

        # Satırı geri al ve sonucu yaz
        sys.stdout.write(f"\033[{1}A\033[2K")
        print(result_line(name, domain, result))

    div()

    # Detaylı sonuçlar
    found_any = any(r.get("found") for r in results_map.values() if r)
    if found_any:
        print()
        for name, result in results_map.items():
            show_detail(name, result)
        print()
    else:
        print(f"\n  {YEL}Hiçbir platformda bulunamadı.{RST}\n")

    div()
    print()
    save = ask("Sonuçları kaydet? (E/H)", "H")
    if save.upper() == "E":
        fname = save_scan(target, results_map)
        print(f"\n  {GRN}✓{RST}  {GRY}scans/{fname}{RST}")
    else:
        print(f"\n  {GRY}Kaydedilmedi.{RST}")

    print()
    input(f"  {GRY}Enter ile çık...{RST} ")

if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print(f"\n\n  {GRY}Çıkıldı.{RST}\n")
