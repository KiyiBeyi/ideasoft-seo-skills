#!/usr/bin/env python3
"""Otomasyonun ortak parçaları: API, özel durum deposu (STOP, ilerleme, yedek, rapor).

Durum deposu: ../ideasoft-seo-state (ya da IDEASOFT_STATE_DIR). Yoksa yerel state/ (git dışı).
Anahtar değerleri asla yazdırılmaz.
"""
import json, os, subprocess, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_sd = os.environ.get("IDEASOFT_STATE_DIR") or str(ROOT.parent / "ideasoft-seo-state")
STATE_REPO = Path(_sd) if (Path(_sd) / ".git").exists() else None
STATE = STATE_REPO or (ROOT / "state")
SITE = "https://www.mutlubalikcilik.net"
TR = timezone(timedelta(hours=3))


def shop():
    s = os.environ.get("IDEASOFT_SHOP", "https://mutlubalikcilik.myideasoft.com").strip().rstrip("/")
    return s if s.startswith("http") else "https://" + s


def now_tr():
    return datetime.now(TR)


# ---------- API ----------
_tok = {"v": None, "t": 0}


def token():
    if not _tok["v"] or time.time() - _tok["t"] > 1800:
        _tok["v"] = subprocess.check_output([sys.executable, str(ROOT / "scripts/ideasoft_auth.py"), "token"],
                                            text=True).strip()
        _tok["t"] = time.time()
    return _tok["v"]


class ApiError(Exception):
    pass


def api(method, path, body=None, tries=4):
    """JSON döner; 2xx dışı yanıtta ApiError. 429/5xx ve ağ hatalarında bekleyip yeniden dener."""
    data = json.dumps(body, ensure_ascii=False).encode() if body is not None else None
    last = None
    for i in range(tries):
        req = urllib.request.Request(shop() + "/admin-api/" + path, data=data, method=method,
                                     headers={"Authorization": "Bearer " + token(),
                                              "Content-Type": "application/json", "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = r.read()
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            last = f"{method} {path} -> {e.code}: {e.read().decode(errors='replace')[:300]}"
            if e.code == 401 and i == 0:
                _tok["v"] = None  # anahtarı tazele
                continue
            if e.code not in (429, 500, 502, 503, 504):
                raise ApiError(last)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = f"{method} {path} -> ağ hatası: {e}"
        time.sleep(2 * (i + 1) ** 2)
    raise ApiError(last)


def site_status(slug):
    req = urllib.request.Request(f"{SITE}/urun/{slug}", headers={"User-Agent": "Mozilla/5.0 (seo-otomasyon)"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # ağ
        return 0, str(e)


# ---------- Durum deposu ----------
def git(*a):
    return subprocess.run(["git", "-C", str(STATE_REPO), *a], capture_output=True, text=True)


def state_pull():
    if STATE_REPO:
        git("pull", "-q", "--rebase", "--autostash")


def state_push(msg):
    if not STATE_REPO:
        return True
    git("add", "-A")
    if git("diff", "--cached", "--quiet").returncode != 0:
        git("commit", "-q", "-m", msg)
    for i in range(4):
        if git("push", "-q", "origin", "HEAD:main").returncode == 0:
            return True
        git("pull", "-q", "--rebase")
        time.sleep(2 * (i + 1))
    print("UYARI: durum deposu gönderilemedi (yerelde duruyor).", file=sys.stderr)
    return False


def stopped():
    return (STATE / "STOP").exists()


def make_stop(reason):
    STATE.mkdir(parents=True, exist_ok=True)
    (STATE / "STOP").write_text(f"{now_tr():%Y-%m-%d %H:%M} {reason}\n", encoding="utf-8")


def load_json(p, default):
    p = STATE / p
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def save_json(p, obj):
    p = STATE / p
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def progress():
    return load_json("progress.json", {"done": {}, "review": {}})


def backup(pid, product, detail=None):
    d = STATE / "backups" / str(pid)
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{now_tr():%Y%m%d-%H%M%S}.json"
    f.write_text(json.dumps({"product": product, "detail": detail}, ensure_ascii=False), encoding="utf-8")
    return f


def add_review(pid, name, reasons):
    p = progress()
    p["review"][str(pid)] = {"at": f"{now_tr():%Y-%m-%d %H:%M}", "name": name, "reasons": reasons}
    save_json("progress.json", p)
    f = STATE / "inceleme.md"
    if not f.exists():
        f.write_text("# İncelemeye düşen ürünler\n\nOtomatik yayınlanmadı; kural dışı ya da şüpheli.\n\n", encoding="utf-8")
    with f.open("a", encoding="utf-8") as fh:
        fh.write(f"- {now_tr():%Y-%m-%d %H:%M} **{pid}** {name}: " + "; ".join(reasons) + "\n")


def report_line(text):
    f = STATE / "raporlar" / f"{now_tr():%Y-%m-%d}.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists():
        f.write_text(f"# Günlük özet {now_tr():%Y-%m-%d}\n\n", encoding="utf-8")
    with f.open("a", encoding="utf-8") as fh:
        fh.write(text + "\n")
