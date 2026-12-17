#!/usr/bin/env python3
"""Ürün için gerçek arama sorgularını toplar (ücretsiz): Google önerileri (+ varsa Search Console).

Yazar: research/<id>.json içine "keyword_research": {"suggest": [...], "gsc": [...]}
Kullanım: keywords.py <id> [<id> ...]
Seçim (targetKeyword + 4-6 anahtar ifade) içerik yazılırken bu listeden yapılır; uydurma ifade eklenmez.
"""
import json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import api  # noqa: E402

TYPES = ["kamış", "kamışı", "makine", "makinesi", "misina", "iğne", "iğnesi", "gözlük", "gözlüğü", "yem", "kaşık", "maske"]


def suggest(q):
    url = "https://suggestqueries.google.com/complete/search?" + urllib.parse.urlencode(
        {"client": "firefox", "hl": "tr", "gl": "tr", "q": q})
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as r:
            return json.loads(r.read().decode("utf-8", "replace"))[1]
    except Exception:
        return []


def seeds(p):
    name = re.sub(r"\(.*?\)", " ", p["name"])
    brand = ((p.get("brand") or {}).get("name") or name.split()[0]).strip()
    words = [w for w in re.split(r"\s+", name) if w]
    model = " ".join(words[1:3])
    typ = " ".join(w for w in words if w.lower() in TYPES)
    out = [f"{brand} {model}", f"{brand} {' '.join(words[1:2])}", " ".join(words[:4]), name.lower()]
    if typ:
        out += [f"{typ}", f"{brand} {typ}"]
    return [s.strip().lower() for s in dict.fromkeys(out) if s.strip()]


def collect(pid):
    p = api("GET", f"products/{pid}")
    found = []
    for s in seeds(p):
        for q in [s] + [f"{s} {c}" for c in "abcdefghiklmnoprstuvyz"][:0]:
            found += suggest(q)
            time.sleep(0.3)
    found = list(dict.fromkeys(f.strip().lower() for f in found))
    gsc = []
    try:
        import gsc as g
        gsc = [r for r in g.product(str(pid))][:40]
    except SystemExit:
        pass
    except Exception:
        pass
    rf = ROOT / "research" / f"{pid}.json"
    r = json.loads(rf.read_text(encoding="utf-8")) if rf.exists() else {"id": pid}
    r["keyword_research"] = {"seeds": seeds(p), "suggest": found, "gsc": gsc}
    rf.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    return found, gsc


if __name__ == "__main__":
    for i in sys.argv[1:]:
        f, g = collect(i)
        print(f"{i}: {len(f)} öneri, {len(g)} Search Console sorgusu | " + "; ".join(f[:8]))
