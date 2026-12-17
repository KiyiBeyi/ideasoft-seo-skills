#!/usr/bin/env python3
"""Mağazadaki ürünleri çekip öncelik kuyruğu kurar (OTOMASYON-KURALLARI §7).

Yazar (durum deposu): queue.json  -> sıralı [{id,name,sku,slug,reason}]
                      magaza_seo.json -> {id: {meta, title}}  (tekillik kontrolü için)
Sıra: 1) boş pageTitle/metaDescription  2) en yeni (id büyükten küçüğe)
Yalnız yayında (status=1) ana ürünler; varyantlar (parent dolu) ve işlenmiş/incelemedeki ürünler atlanır.
Kullanım: build_queue.py [--max-pages N]
"""
import argparse, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import api, save_json, progress, state_pull, state_push


def fetch_all(max_pages):
    out, page = [], 1
    while page <= max_pages:
        r = api("GET", f"products?limit=100&page={page}&sort=-id")
        items = r if isinstance(r, list) else r.get("data") or r.get("items") or []
        if not items:
            break
        out += items
        if len(items) < 100:
            break
        page += 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-pages", type=int, default=2000)
    a = ap.parse_args()
    state_pull()
    prods = fetch_all(a.max_pages)
    prog = progress()
    seen = set(prog["done"]) | set(prog["review"])
    seo, q = {}, []
    for p in prods:
        pid = str(p["id"])
        seo[pid] = {"meta": p.get("metaDescription") or "", "title": p.get("pageTitle") or ""}
        if p.get("parent"):  # varyant (alt ürün): SEO ana üründe yapılır
            continue
        if pid in seen or p.get("status") not in (1, True, "1"):
            continue
        empty = not (p.get("pageTitle") or "").strip() or not (p.get("metaDescription") or "").strip()
        q.append({"id": p["id"], "name": p.get("name"), "sku": p.get("sku"), "slug": p.get("slug"),
                  "reason": "boş SEO alanı" if empty else "yeni ürün", "_k": (0 if empty else 1, -int(p["id"]))})
    q.sort(key=lambda x: x.pop("_k"))
    save_json("queue.json", q)
    save_json("magaza_seo.json", seo)
    state_push("kuyruk yenilendi")
    print(f"{len(prods)} ürün okundu, kuyrukta {len(q)} ürün "
          f"({sum(x['reason'] == 'boş SEO alanı' for x in q)} tanesi boş SEO alanlı).")


if __name__ == "__main__":
    main()
