#!/usr/bin/env python3
"""Yedekten geri al: ürünün SEO alanlarını ve açıklamasını yedekteki hâline döndürür.

Kullanım: rollback.py <id>            (o ürünün EN SON yedeği)
          rollback.py <yedek.json>    (belirli yedek)
Yalnız otomasyonun yazdığı alanlar geri yazılır; fiyat/stok vb. yedekten bile yazılmaz.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import api, STATE

FIELDS = ("name", "fullName", "pageTitle", "metaDescription", "metaKeywords", "targetKeyword", "canonicalUrl")


def restore(backup_file):
    b = json.loads(Path(backup_file).read_text(encoding="utf-8"))
    old, od = b["product"], b.get("detail")
    pid = old["id"]
    cur = api("GET", f"products/{pid}")
    body = {k: v for k, v in cur.items() if k != "detail"}
    for k in FIELDS:
        if k in old:
            body[k] = old[k]
    body["slug"] = cur["slug"]
    api("PUT", f"products/{pid}", body)
    d = api("GET", f"products/{pid}").get("detail")
    if d and d.get("id"):
        api("PUT", f"product_details/{d['id']}", {"id": d["id"], "sku": cur["sku"],
                                                 "details": (od or {}).get("details") or "",
                                                 "extraDetails": (od or {}).get("extraDetails") or "",
                                                 "product": {"id": pid}})
    return pid


def latest(pid):
    files = sorted((STATE / "backups" / str(pid)).glob("*.json"))
    if not files:
        sys.exit(f"{pid}: yedek yok")
    return files[-1]


if __name__ == "__main__":
    for a in sys.argv[1:]:
        f = Path(a) if a.endswith(".json") else latest(a)
        print("geri alındı:", restore(f), "<-", f.name)
