#!/usr/bin/env bash
# İdeaSoft SEO otomasyonu için gereken tüm skill'leri kurar.
# Upstream repolar UPSTREAM.lock içindeki commit'lere sabitlenir.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="${SRC_DIR:-$HOME/.cache/ideasoft-seo-src}"
S="$HOME/.claude/skills"; mkdir -p "$SRC" "$S"

while read -r name url sha; do
  [[ "$name" =~ ^# || -z "$name" ]] && continue
  if [ ! -d "$SRC/$name/.git" ]; then git clone -q "$url" "$SRC/$name"; fi
  git -C "$SRC/$name" fetch -q --depth 1 origin "$sha" 2>/dev/null || true
  git -C "$SRC/$name" checkout -q "$sha"
done < "$ROOT/UPSTREAM.lock"

# Tam kurulumlar (kendi kurulum betikleriyle)
(cd "$SRC/claude-seo" && CLAUDE_SEO_TAG="${CLAUDE_SEO_TAG:-v2.7.1}" bash install.sh)
(cd "$SRC/geo-seo-claude" && bash install.sh </dev/null)

# Seçilmiş skill'ler (token tasarrufu: yalnızca ürün SEO'suyla ilgili olanlar)
copy() { local from="$1" n; n="$(basename "$from")"
  if [ -e "$S/$n" ]; then echo "atlandı (zaten var): $n"; else cp -r "$from" "$S/$n"; echo "+ $n"; fi; }
for n in copywriting copy-editing product-marketing marketing-psychology customer-research \
         content-strategy site-architecture programmatic-seo ai-seo schema cro; do
  copy "$SRC/marketingskills/skills/$n"; done
for p in seo/on-page seo/internal-linking seo/seo-title-optimization seo/google-search-console \
         seo/content-coverage seo/blog-refresher content/unslop-seo; do
  copy "$SRC/seo-skills/$p"; done

# Bu reponun kendi skill'leri
for d in "$ROOT"/skills/*/; do rm -rf "$S/$(basename "$d")"; cp -r "$d" "$S/"; echo "+ $(basename "$d") (yerel)"; done

# Search Console MCP sunucusu
python3 -m venv "$SRC/mcp-gsc/.venv" && "$SRC/mcp-gsc/.venv/bin/pip" install -q -r "$SRC/mcp-gsc/requirements.txt"
echo "Tamam. GSC için GSC_CREDENTIALS_PATH ortam değişkenini servis hesabı JSON'una ayarlayın."
