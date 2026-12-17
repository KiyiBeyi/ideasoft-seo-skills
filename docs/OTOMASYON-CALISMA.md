# Otomasyon çalışma talimatı (her zamanlanmış çalışma bunu izler)

Önce `docs/OTOMASYON-KURALLARI.md`'yi oku. Kurallar onay yerine geçer.

## Ortam
- Claude ortamı: **Mutlu Balıkçılık SEO** (izinli adresler: mağaza API'si, site, Google API'leri; kurulum betiği skill'leri kurar).
- Oturumda iki depo da olmalı: `kiyibeyi/ideasoft-seo-skills` ve `kiyibeyi/ideasoft-seo-state` (yan yana).
- Ortam değişkenleri: `IDEASOFT_SHOP`, `IDEASOFT_REDIRECT_URI` (ortamda kayıtlı), `IDEASOFT_CLIENT_ID`, `IDEASOFT_CLIENT_SECRET` (kullanıcı ortam ayarlarından girer).

## Bir çalışmanın adımları
1. **Durdurma:** `ideasoft-seo-state/STOP` varsa hiçbir şey yapma, çık.
2. **Bağlantı:** `python3 scripts/ideasoft_auth.py token >/dev/null` başarısızsa dur ve raporla (anahtar değeri asla yazdırma).
3. **Kuyruk:** `python3 scripts/build_queue.py` (haftada bir ya da kuyruk boşalınca). Sıra `ideasoft-seo-state/queue.json`.
4. **İçerik üret** (kuyruktan sırayla, günlük tavan `ideasoft-seo-state/limits.json` → `daily_cap`):
   - Her ürün için `GET products/<id>` verisi + internet araştırması (`docs/URUN-ACIKLAMA-STILI.md`, yalnız ücretsiz araçlar).
   - Araştırma `research/<id>.json`: `sources` (eşleşen kaynak adresleri) ya da veri yalnız mağazadaysa `"store_only": true`, `notes`.
   - İçerik `content/<id>.json` (alanlar: name?, pageTitle, meta, keywords?, title, lead, chips, tips, features,
     usage_title, usage, targets, specs, faq, closing). Toplu yazım Sonnet alt ajanlarıyla, ürün başına bir ajan.
   - Doğrulanamayan veri yazılmaz; şüpheli ürün `content` dosyası yazılmadan `inceleme.md`'ye not edilir.
5. **Kapı + yayın:** `python3 scripts/run_batch.py <id…>`
   - Kalite kapıları (`scripts/quality_gates.py`) geçmeyen ürün yayınlanmaz, `inceleme.md`'ye düşer.
   - Her üründe: yedek (`ideasoft-seo-state/backups/<id>/`), yazma, API'den geri okuma, fiyat/stok/slug değişmedi kontrolü,
     canlı sayfa 200 kontrolü; biri tutmazsa otomatik geri alma.
   - Art arda 3 hata ya da hata oranı %10'u aşarsa `STOP` oluşur, çalışma durur.
6. **Kaydet:** içerik ve araştırma dosyalarını `ideasoft-seo-skills` deposuna commit + push et.
   Durum deposu (`progress.json`, yedekler, rapor) betiklerce otomatik gönderilir.
7. **Rapor:** `ideasoft-seo-state/raporlar/<tarih>.md` (betik yazar). Sonuç tek paragrafla kullanıcıya bildirilir.

## Elle komutlar
- Kuru deneme (hiçbir şey yazmaz): `python3 scripts/run_batch.py --ready --dry-run`
- Kapıları yalnız içerik üzerinde denetle: `python3 scripts/quality_gates.py [<id>…]`
- Geri al: `python3 scripts/rollback.py <id>` (en son yedek) ya da `rollback.py <yedek.json>`
- Durdur: `ideasoft-seo-state/STOP` dosyası oluştur. Devam: dosyayı sil.
