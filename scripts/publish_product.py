#!/usr/bin/env python3
"""Tek ürünü yayınla: content/<id>.json -> ad, pageTitle, meta açıklama + stilli açıklama.

Sıra: kalite kapıları -> yedek (durum deposu backups/<id>/) -> ürün PUT -> açıklama PUT/POST
      -> API'den geri okuyup doğrula -> canlı sayfa 200 mü -> değilse yedekten geri al.
Ürün PUT gövdesinden 'detail' çıkarılır (yoksa İdeaSoft açıklamayı siler). Adres (slug) asla değişmez.
Kullanım: publish_product.py <id> [<id> ...]   (tek tek; toplu iş için run_batch.py)
Dönüş: publish() -> ("ok"|"review"|"error", açıklama)
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from render_description import render
from quality_gates import check
from common import api, ApiError, backup, site_status, add_review, make_stop
from rollback import restore



def safe_restore(bf, pid):
    """Geri al; o da olmazsa ürün yarım kalmış olabilir: STOP oluştur, açıkça bildir."""
    try:
        restore(bf)
        return "yedekten geri alındı"
    except Exception as e:
        make_stop(f"ürün {pid} GERİ ALINAMADI ({e}); elle kontrol: rollback.py {bf}")
        return f"GERİ ALINAMADI ({e}) -> STOP oluşturuldu, elle: rollback.py {bf}"


def publish(pid, dry_run=False):
    pid = int(pid)
    c = json.loads((ROOT / f"content/{pid}.json").read_text(encoding="utf-8"))
    p = api("GET", f"products/{pid}")
    errs = check(pid, c, product=p)
    if p.get("parent"):  # varyant: SEO/açıklama ana üründen yansır, asla yazılmaz
        errs = ["varyant ürün (parent dolu): yalnız ana ürün işlenir"] + errs
    if errs:
        add_review(pid, p.get("name"), errs)
        return "review", "; ".join(errs)
    if dry_run:
        return "ok", "kuru deneme: kapılar geçti, yazılmadı"
    old_detail = p.get("detail")
    bf = backup(pid, p, old_detail)

    body = {k: v for k, v in p.items() if k != "detail"}
    body["metaDescription"] = c["meta"]
    body["pageTitle"] = c["pageTitle"]
    if c.get("keywords"):
        body["metaKeywords"] = c["keywords"]
    if c.get("targetKeyword"):
        body["targetKeyword"] = c["targetKeyword"]
    if c.get("name"):
        body["name"] = body["fullName"] = c["name"]
    body["slug"] = p["slug"]  # adres (URL) asla değişmez
    html = render(c)
    try:
        api("PUT", f"products/{pid}", body)
        d = api("GET", f"products/{pid}").get("detail")
        if d and d.get("id"):
            api("PUT", f"product_details/{d['id']}", {"id": d["id"], "sku": p["sku"], "details": html,
                                                     "extraDetails": d.get("extraDetails") or "", "product": {"id": pid}})
        else:
            api("POST", "product_details", {"sku": p["sku"], "details": html,
                                             "extraDetails": (old_detail or {}).get("extraDetails") or "",
                                             "product": {"id": pid}})
        fin = api("GET", f"products/{pid}")
    except ApiError as e:
        return "error", f"API: {e} ({safe_restore(bf, pid)})"

    problems = []
    if not (fin.get("detail") and fin["detail"].get("details") == html):
        problems.append("açıklama geri okunamadı")
    for k in ("metaDescription", "pageTitle", "name"):
        if fin.get(k) != body.get(k):
            problems.append(f"{k} tutmadı")
    if fin.get("slug") != p["slug"]:
        problems.append("slug değişti!")
    if fin.get("price1") != p.get("price1") or fin.get("stockAmount") != p.get("stockAmount") \
            or fin.get("status") != p.get("status"):
        problems.append("fiyat/stok/durum değişti!")
    st, page = site_status(p["slug"])
    if st != 200:
        problems.append(f"canlı sayfa {st}")
    if problems:
        return "error", "; ".join(problems) + f" ({safe_restore(bf, pid)})"
    live = "canlıda meta görünüyor" if c["meta"][:40] in page else "canlı önbellek henüz eski olabilir"
    return "ok", live


if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(a, *publish(a))
