#!/usr/bin/env python3
"""Kalite kapıları (docs/OTOMASYON-KURALLARI.md §3). Düz Python, token harcamaz.

check(pid, content, product=None, others=None) -> hata listesi (boşsa yayınlanabilir).
Kullanım: quality_gates.py <id> [<id> ...]   (yalnız içerik dosyalarını denetler, API gerekmez)
"""
import difflib, html, json, re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from render_description import render

TITLE_MAX, META_MIN, META_MAX, MIN_WORDS = 60, 120, 155, 150
SIM_MAX = 0.40  # başka bir ürün açıklamasıyla 5 kelimelik dizi örtüşmesi üst sınırı (yakın kopya içerik)
ALLOWED = {"div", "h2", "h3", "h4", "h5", "p", "strong", "em", "b", "i", "span", "table", "thead", "tbody",
           "tr", "th", "td", "br", "ul", "ol", "li"}
# Doğrulanamaz / satış iddiaları (küçük harfe çevrilmiş metinde aranır)
BANNED = [
    (r"\ben iyi(si)?\b", "“en iyi” iddiası"), (r"\b(1|bir) numara", "“1 numara” iddiası"),
    (r"\bkırılmaz\b", "“kırılmaz” iddiası"), (r"\bkesin (av|sonuç|balık)", "kesinlik iddiası"),
    (r"\bgaranti", "garanti iddiası"), (r"\bindirim", "indirim"), (r"\bkampanya", "kampanya"),
    (r"\bfiyat", "fiyat"), (r"₺|\btl\b", "para birimi"), (r"\bucuz", "ucuz"),
    (r"\bstokta\b|\bstok durumu|\bsınırlı stok|\btükenmeden", "stok"),
    (r"\bkargo", "kargo"), (r"\baynı gün", "teslim süresi"), (r"\brakipsiz\b|\bpiyasanın en", "rakip iddiası"),
]
TR_WORDS = {"ve", "bir", "için", "ile", "bu", "da", "de", "olarak", "daha", "çok", "en", "gibi"}


class _Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.bad, self.text = set(), []

    def handle_starttag(self, tag, attrs):
        if tag not in ALLOWED:
            self.bad.add(tag)
        for k, v in attrs:
            if k.startswith("on") or (v and "javascript:" in v.lower()):
                self.bad.add(f"{tag}[{k}]")

    def handle_data(self, d):
        self.text.append(d)


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def shingles(text, n=5):
    w = re.findall(r"[\wçğıöşüâîû]+", (text or "").lower())
    return {tuple(w[k:k + n]) for k in range(len(w) - n + 1)}


def overlap(a, b):
    return len(a & b) / max(1, min(len(a), len(b)))


def plain(c):
    return html.unescape(re.sub(r"<[^>]+>", " ", render(c)))


def all_content(exclude=None):
    out = {}
    for f in (ROOT / "content").glob("*.json"):
        if f.stem != str(exclude):
            out[f.stem] = json.loads(f.read_text(encoding="utf-8"))
    return out


def check(pid, c, product=None, others=None):
    err = []
    title, meta = (c.get("pageTitle") or "").strip(), (c.get("meta") or "").strip()
    if not title:
        err.append("pageTitle boş")
    elif len(title) > TITLE_MAX:
        err.append(f"pageTitle {len(title)} karakter (≤{TITLE_MAX})")
    if not meta:
        err.append("meta açıklama boş")
    elif not META_MIN <= len(meta) <= META_MAX:
        err.append(f"meta {len(meta)} karakter ({META_MIN}–{META_MAX})")
    for k in ("title", "lead", "features", "specs", "closing"):
        if not c.get(k):
            err.append(f"içerik alanı boş: {k}")
    if err:
        return err
    try:
        h = render(c)
    except Exception as e:
        return [f"şablon hatası: {e}"]
    p = _Tags()
    p.feed(h)
    if "h1" in p.bad:
        err.append("açıklamada H1 var (tema ürün adını H1 basar; H2–H5 kullanın)")
        p.bad.discard("h1")
    if p.bad:
        err.append("izinsiz HTML: " + ", ".join(sorted(p.bad)))
    text = html.unescape(" ".join(p.text))
    words = re.findall(r"[\wçğıöşüÇĞİÖŞÜâîû'’-]+", text)
    if len(words) < MIN_WORDS:
        err.append(f"açıklama {len(words)} kelime (≥{MIN_WORDS})")
    low = [w.lower() for w in words]
    if sum(w in TR_WORDS for w in low) < max(5, len(low) // 60) or not re.search(r"[çğıöşü]", text.lower()):
        err.append("metin Türkçe görünmüyor")
    full = norm(" ".join([text, title, meta, c.get("name") or ""]))
    for rx, why in BANNED:
        if re.search(rx, full):
            err.append("yasak ifade: " + why)
    # Uydurma bilgiye karşı: araştırma kaydı zorunlu (kaynak ya da mağaza verisi notu)
    rf = ROOT / "research" / f"{pid}.json"
    if not rf.exists():
        err.append("araştırma kaydı yok (research/<id>.json)")
    else:
        r = json.loads(rf.read_text(encoding="utf-8"))
        if not (r.get("sources") or r.get("store_only")):
            err.append("araştırma kaydında kaynak yok")
    # Mağaza içinde tekillik
    others = dict(others if others is not None else all_content(exclude=pid))
    try:  # mağazadaki mevcut SEO alanları (build_queue.py yazar)
        from common import load_json
        for oid, o in load_json("magaza_seo.json", {}).items():
            others.setdefault(f"magaza:{oid}", {"meta": o.get("meta"), "pageTitle": o.get("title")})
    except Exception:
        pass
    for oid, o in others.items():
        if str(oid).split(":")[-1] == str(pid):
            continue
        if str(oid) == str(pid):
            continue
        if norm(o.get("meta")) == norm(meta):
            err.append(f"meta açıklama {oid} ile aynı")
        if norm(o.get("pageTitle")) == norm(title):
            err.append(f"pageTitle {oid} ile aynı")
    # Yakın kopya içerik: başka bir ürün açıklamasıyla örtüşme sınırı
    mine = shingles(text)
    for oid, o in others.items():
        if str(oid).startswith("magaza:") or str(oid) == str(pid) or not o.get("features"):
            continue
        try:
            r = overlap(mine, shingles(plain(o)))
        except Exception:
            continue
        if r > SIM_MAX:
            err.append(f"açıklama {oid} ile %{r*100:.0f} benzer (≤%{SIM_MAX*100:.0f}) → yakın kopya içerik")
    # Ürün adı: yalnız yazım/biçim düzeltmesi
    if product is not None and c.get("name"):
        old, new = norm(product.get("name")), norm(c["name"])
        if old and new != old and difflib.SequenceMatcher(None, old, new).ratio() < 0.55:
            err.append("ürün adı çok değişiyor (yalnız düzeltme serbest) → inceleme")
        if len(c["name"]) > 90:
            err.append("ürün adı çok uzun")
    return err


if __name__ == "__main__":
    ids = sys.argv[1:] or sorted(f.stem for f in (ROOT / "content").glob("*.json"))
    bad = 0
    for i in ids:
        c = json.loads((ROOT / "content" / f"{i}.json").read_text(encoding="utf-8"))
        e = check(i, c)
        bad += bool(e)
        print(i, "GEÇTİ" if not e else "KALDI: " + " | ".join(e))
    sys.exit(1 if bad else 0)
