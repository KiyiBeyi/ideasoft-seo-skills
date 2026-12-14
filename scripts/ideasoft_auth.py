#!/usr/bin/env python3
"""İdeaSoft OAuth2 yardımcı aracı (yalnızca standart kütüphane).

Ortam değişkenleri: IDEASOFT_CLIENT_ID, IDEASOFT_CLIENT_SECRET,
IDEASOFT_SHOP (örn. https://mutlubalikcilik.myideasoft.com),
IDEASOFT_REDIRECT_URI (örn. https://mutlubalikcilik.net)

Kullanım:
  ideasoft_auth.py url            -> onay bağlantısını yazdırır
  ideasoft_auth.py code <KOD>     -> kodu anahtara çevirir, state/tokens.json'a kaydeder
  ideasoft_auth.py token          -> geçerli erişim anahtarını verir (gerekirse yeniler)
Anahtar değerleri asla ekrana yazılmaz, yalnızca 'token' komutu stdout'a basar.
"""
import json, os, sys, time, secrets, urllib.parse, urllib.request
from pathlib import Path

STATE = Path(__file__).resolve().parent.parent / "state" / "tokens.json"

def env(k):
    v = os.environ.get(k)
    if not v:
        sys.exit(f"Eksik ortam değişkeni: {k}")
    return v

def shop():
    return env("IDEASOFT_SHOP").rstrip("/")

def post_token(data):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(shop() + "/oauth/v2/token", data=body, method="POST",
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            tok = json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Token hatası {e.code}: {e.read().decode()[:300]}")
    tok["obtained_at"] = int(time.time())
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(tok))
    os.chmod(STATE, 0o600)
    return tok

def cmd_url():
    q = urllib.parse.urlencode({"client_id": env("IDEASOFT_CLIENT_ID"), "response_type": "code",
                                "state": secrets.token_hex(8), "redirect_uri": env("IDEASOFT_REDIRECT_URI")})
    print(f"{shop()}/panel/auth?{q}")

def cmd_code(code):
    tok = post_token({"grant_type": "authorization_code", "client_id": env("IDEASOFT_CLIENT_ID"),
                      "client_secret": env("IDEASOFT_CLIENT_SECRET"), "code": code,
                      "redirect_uri": env("IDEASOFT_REDIRECT_URI")})
    print(f"Tamam. Anahtar kaydedildi; geçerlilik: {tok.get('expires_in')} sn, "
          f"yenileme anahtarı: {'var' if tok.get('refresh_token') else 'YOK'}")

def cmd_token():
    if not STATE.exists():
        sys.exit("Önce onay gerekli: ideasoft_auth.py url")
    tok = json.loads(STATE.read_text())
    if time.time() > tok["obtained_at"] + int(tok.get("expires_in", 0)) - 120:
        tok = post_token({"grant_type": "refresh_token", "client_id": env("IDEASOFT_CLIENT_ID"),
                          "client_secret": env("IDEASOFT_CLIENT_SECRET"),
                          "refresh_token": tok["refresh_token"]})
    print(tok["access_token"])

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["url"]: cmd_url()
    elif a[:1] == ["code"] and len(a) == 2: cmd_code(a[1])
    elif a[:1] == ["token"]: cmd_token()
    else: sys.exit(__doc__)
