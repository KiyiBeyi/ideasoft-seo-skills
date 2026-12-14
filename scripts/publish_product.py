#!/usr/bin/env python3
"""Ürün yayınla: content/<id>.json -> meta açıklama + stilli açıklama. Yedek backups/<id>-*.json.
Kullanım: publish_product.py <id> [<id> ...]
Ürün PUT gövdesinden 'detail' çıkarılır (yoksa İdeaSoft açıklamayı siler). Açıklama product_details ile yazılır."""
import json, os, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from render_description import render

SHOP = os.environ["IDEASOFT_SHOP"].rstrip("/")

def token():
    return subprocess.check_output([sys.executable, str(ROOT / "scripts/ideasoft_auth.py"), "token"], text=True).strip()

def api(method, path, body=None):
    data = json.dumps(body, ensure_ascii=False).encode() if body is not None else None
    req = urllib.request.Request(SHOP + "/admin-api/" + path, data=data, method=method,
                                 headers={"Authorization": "Bearer " + token(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]

def publish(pid):
    c = json.load(open(ROOT / f"content/{pid}.json", encoding="utf-8"))
    st, p = api("GET", f"products/{pid}")
    assert st == 200, (pid, st, p)
    (ROOT / "backups").mkdir(exist_ok=True)
    json.dump(p, open(ROOT / f"backups/{pid}-before-{int(time.time())}.json", "w"), ensure_ascii=False)
    old_detail = p.get("detail")
    body = {k: v for k, v in p.items() if k != "detail"}
    if c.get("meta"):
        body["metaDescription"] = c["meta"]
    if c.get("pageTitle"):
        body["pageTitle"] = c["pageTitle"]
    if c.get("name"):
        body["name"] = c["name"]
        body["fullName"] = c["name"]
    body["slug"] = p["slug"]  # adres (URL) asla değişmez
    st, r = api("PUT", f"products/{pid}", body)
    assert st == 200, (pid, "product PUT", st, r)
    html = render(c)
    st, after = api("GET", f"products/{pid}")
    d = after.get("detail")
    if d and d.get("id"):
        st, r = api("PUT", f"product_details/{d['id']}", {"id": d["id"], "sku": p["sku"], "details": html,
                                                          "extraDetails": d.get("extraDetails") or "", "product": {"id": pid}})
    else:
        st, r = api("POST", "product_details", {"sku": p["sku"], "details": html,
                                                "extraDetails": (old_detail or {}).get("extraDetails") or "", "product": {"id": pid}})
    assert st in (200, 201), (pid, "detail", st, r)
    st, fin = api("GET", f"products/{pid}")
    ok = (fin["detail"] and fin["detail"]["details"] == html and fin["metaDescription"] == body["metaDescription"]
          and fin["slug"] == p["slug"] and fin["name"] == body["name"])
    print(pid, "OK" if ok else "KONTROL ET", "| detay korundu" if d else "| detay yeniden oluşturuldu", "| slug:", fin["slug"])
    return ok

if __name__ == "__main__":
    for a in sys.argv[1:]:
        publish(int(a))
