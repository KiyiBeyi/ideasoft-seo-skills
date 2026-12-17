#!/usr/bin/env python3
"""Search Console verisi (yalnız okuma, hizmet hesabı). Ek kütüphane gerektirmez.

Anahtar: durum deposunda gsc-service-account.json (ya da GSC_CREDENTIALS_PATH). Değeri asla yazdırılmaz.
Kullanım:
  gsc.py check                 -> bağlantı + erişilebilen mülkler
  gsc.py pull [--days 90]      -> sorgu×sayfa verisini çeker, durum deposuna gsc/queries.json yazar
  gsc.py product <slug|id>     -> o ürün sayfasının arama sorguları (gösterime göre)
"""
import argparse, base64, json, os, sys, time, urllib.parse, urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import STATE, save_json, load_json, state_pull, state_push  # noqa: E402

SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"
API = "https://searchconsole.googleapis.com/webmasters/v3"


def _key():
    p = os.environ.get("GSC_CREDENTIALS_PATH") or str(STATE / "gsc-service-account.json")
    if not Path(p).exists():
        sys.exit(f"Search Console anahtarı yok: {p}")
    return json.loads(Path(p).read_text())


def _b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


_tok = {}


def token():
    if _tok.get("exp", 0) > time.time() + 60:
        return _tok["v"]
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding
    k = _key()
    now = int(time.time())
    head = _b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    claim = _b64(json.dumps({"iss": k["client_email"], "scope": SCOPE, "aud": k["token_uri"],
                             "iat": now, "exp": now + 3600}).encode())
    pk = serialization.load_pem_private_key(k["private_key"].encode(), password=None)
    sig = _b64(pk.sign(f"{head}.{claim}".encode(), padding.PKCS1v15(), hashes.SHA256()))
    body = urllib.parse.urlencode({"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                                   "assertion": f"{head}.{claim}.{sig}"}).encode()
    with urllib.request.urlopen(urllib.request.Request(k["token_uri"], data=body), timeout=60) as r:
        d = json.loads(r.read())
    _tok.update(v=d["access_token"], exp=now + int(d.get("expires_in", 3600)))
    return _tok["v"]


def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + token(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"Search Console {method} {path} -> {e.code}: {e.read().decode(errors='replace')[:300]}")


def sites():
    return [s for s in call("GET", "/sites").get("siteEntry", []) if "mutlubalik" in s["siteUrl"]]


def site_url():
    s = sites()
    if not s:
        sys.exit("Hizmet hesabı Mutlu Balıkçılık mülküne eklenmemiş (Search Console > Ayarlar > Kullanıcılar).")
    s.sort(key=lambda x: (not x["siteUrl"].startswith("sc-domain:"), x["siteUrl"]))
    return s[0]["siteUrl"]


def pull(days):
    su = site_url()
    end = date.today() - timedelta(days=2)
    start = end - timedelta(days=days)
    rows, start_row = [], 0
    while True:
        r = call("POST", f"/sites/{urllib.parse.quote(su, safe='')}/searchAnalytics/query",
                 {"startDate": str(start), "endDate": str(end), "dimensions": ["page", "query"],
                  "rowLimit": 25000, "startRow": start_row, "dataState": "final"})
        part = r.get("rows", [])
        rows += part
        if len(part) < 25000:
            break
        start_row += 25000
    by_page = {}
    for x in rows:
        page, q = x["keys"]
        path = urllib.parse.unquote(urllib.parse.urlparse(page).path)
        by_page.setdefault(path, []).append({"q": q, "clicks": x["clicks"], "impr": x["impressions"],
                                             "ctr": round(x["ctr"], 4), "pos": round(x["position"], 1)})
    for v in by_page.values():
        v.sort(key=lambda r: -r["impr"])
    save_json("gsc/queries.json", {"site": su, "start": str(start), "end": str(end), "pages": by_page})
    print(f"{su}: {start}..{end}, {len(rows)} sorgu×sayfa satırı, {len(by_page)} sayfa.")


def product(ref):
    data = load_json("gsc/queries.json", {})
    slug = ref
    if ref.isdigit():
        from common import api
        slug = api("GET", f"products/{ref}")["slug"]
    return data.get("pages", {}).get(f"/urun/{slug}", [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "pull", "product"])
    ap.add_argument("ref", nargs="?")
    ap.add_argument("--days", type=int, default=90)
    a = ap.parse_args()
    state_pull()
    if a.cmd == "check":
        print("Erişilen mülkler:", [s["siteUrl"] + " (" + s["permissionLevel"] + ")" for s in sites()] or "YOK")
    elif a.cmd == "pull":
        pull(a.days)
        state_push("Search Console verisi güncellendi")
    else:
        for r in product(a.ref)[:40]:
            print(f'{r["impr"]:>6} gösterim {r["clicks"]:>4} tık  sıra {r["pos"]:>5}  {r["q"]}')


if __name__ == "__main__":
    main()
