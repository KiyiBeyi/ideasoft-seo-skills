#!/usr/bin/env python3
"""Search Console verisi (yalnız okuma). Ek kütüphane gerektirmez. Anahtar değerleri asla yazdırılmaz.

Kimlik (durum deposunda, biri yeterli):
  A) gsc-oauth-client.json (Masaüstü OAuth istemcisi) + gsc-oauth-token.json (auth-code ile oluşur)
  B) gsc-service-account.json (hizmet hesabı; GSC'ye kullanıcı olarak eklenmeli)
Kullanım:
  gsc.py auth-url              -> kullanıcının "İzin ver" diyeceği bağlantı
  gsc.py auth-code <kod|adres> -> dönen kodu yenileme anahtarına çevirir, durum deposuna kaydeder
  gsc.py check                 -> bağlantı + erişilebilen mülkler
  gsc.py pull [--days 90]      -> sorgu×sayfa verisini çeker, durum deposuna gsc/queries.json yazar
  gsc.py product <slug|id>     -> o ürün sayfasının arama sorguları (gösterime göre)
"""
import argparse, base64, json, os, sys, time, urllib.error, urllib.parse, urllib.request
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


REDIRECT = "http://localhost"


def _client():
    p = STATE / "gsc-oauth-client.json"
    if not p.exists():
        sys.exit(f"OAuth istemci dosyası yok: {p}")
    d = json.loads(p.read_text())
    return d.get("installed") or d.get("web") or d


def _token_post(form):
    c = _client()
    form = {**form, "client_id": c["client_id"], "client_secret": c["client_secret"]}
    req = urllib.request.Request(c.get("token_uri", "https://oauth2.googleapis.com/token"),
                                 data=urllib.parse.urlencode(form).encode())
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        err = json.loads(e.read() or b"{}").get("error", e.code)
        sys.exit(f"Google token hatası: {err}" + (" (izin düşmüş: auth-url ile yeniden onay gerekir)"
                                                    if err == "invalid_grant" else ""))


def auth_url():
    c = _client()
    return "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": c["client_id"], "redirect_uri": REDIRECT, "response_type": "code", "scope": SCOPE,
        "access_type": "offline", "prompt": "consent"})


def auth_code(code_or_url):
    q = urllib.parse.parse_qs(urllib.parse.urlparse(code_or_url).query)
    code = (q.get("code") or [code_or_url.strip()])[0]
    d = _token_post({"grant_type": "authorization_code", "code": code, "redirect_uri": REDIRECT})
    if not d.get("refresh_token"):
        sys.exit("Yenileme anahtarı dönmedi; auth-url ile yeniden onay verin.")
    save_json("gsc-oauth-token.json", {"refresh_token": d["refresh_token"], "scope": d.get("scope")})
    print("Search Console izni kaydedildi.")


def token():
    if _tok.get("exp", 0) > time.time() + 60:
        return _tok["v"]
    tf = STATE / "gsc-oauth-token.json"
    if tf.exists() and (STATE / "gsc-oauth-client.json").exists():
        d = _token_post({"grant_type": "refresh_token", "refresh_token": json.loads(tf.read_text())["refresh_token"]})
        _tok.update(v=d["access_token"], exp=time.time() + int(d.get("expires_in", 3600)))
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
    ap.add_argument("cmd", choices=["check", "pull", "product", "auth-url", "auth-code"])
    ap.add_argument("ref", nargs="?")
    ap.add_argument("--days", type=int, default=90)
    a = ap.parse_args()
    state_pull()
    if a.cmd == "auth-url":
        print(auth_url())
    elif a.cmd == "auth-code":
        auth_code(a.ref or "")
        state_push("Search Console izni kaydedildi")
    elif a.cmd == "check":
        print("Erişilen mülkler:", [s["siteUrl"] + " (" + s["permissionLevel"] + ")" for s in sites()] or "YOK")
    elif a.cmd == "pull":
        pull(a.days)
        state_push("Search Console verisi güncellendi")
    else:
        for r in product(a.ref)[:40]:
            print(f'{r["impr"]:>6} gösterim {r["clicks"]:>4} tık  sıra {r["pos"]:>5}  {r["q"]}')


if __name__ == "__main__":
    main()
