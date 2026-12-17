# Devir notu (2026-12-14)

## Durum
- Skill'ler kuruldu (scripts/install.sh, 72 skill). Ortam: `ideasoft-seo-skills` (kurulum betiği bu betiği çalıştırır).
- Mağaza API adresi: https://mutlubalikcilik.myideasoft.com (`/admin-api/...`, OAuth2 Bearer). Site: https://mutlubalikcilik.net (sitemap.xml 200).
- OAuth (sunucu yanıtlarıyla doğrulandı, resmi belgeye erişilemedi):
  - Onay: `GET /panel/auth?client_id&response_type=code&state&redirect_uri`
  - Token: `POST /oauth/v2/token` (form gövdesi; grant_type=authorization_code | refresh_token; client_id, client_secret gövdede)
- Redirect URI: https://mutlubalikcilik.net
- Kullanıcı ortam değişkenlerini girecek: IDEASOFT_CLIENT_ID, IDEASOFT_CLIENT_SECRET, IDEASOFT_SHOP, IDEASOFT_REDIRECT_URI.

## Bağlantı (2026-12-14, tamamlandı)
- OAuth onayı alındı, anahtar `state/tokens.json`'da (git dışı). Erişim 86400 sn, yenileme anahtarı var; `ideasoft_auth.py token` gerekirse yeniler.
- Dönüş adresi www'lu geldi (https://www.mutlubalikcilik.net/?state=..&code=..&domain=..&user_id=3); token takası yine de www'suz redirect_uri ile başarılı.
- `GET /admin-api/products?limit=1` -> 200, liste döner. SEO alanları: `name`, `slug`, `pageTitle`, `metaDescription`, `metaKeywords`, `canonicalUrl`, `targetKeyword`, `detail.details` (HTML açıklama, `detail.id` ayrı kayıt), ayrıca bilgi amaçlı `solvedCount`/`seoTotalRuleCount` (İdeaSoft SEO puanı).

## Anahtar kalıcılığı (kullanıcı seçimi: A)
- Özel depo: `kiyibeyi/ideasoft-seo-state` (private). `tokens.json` orada; `ideasoft_auth.py` okumadan önce pull, yenilemeden sonra commit+push yapar.
- Depo bu deponun yanına (`../ideasoft-seo-state`) klonlanmalı ya da `IDEASOFT_STATE_DIR` verilmeli; yoksa yerel `state/` kullanılır.
- Zamanlanmış/yeni oturumlarda HER İKİ depo da oturuma eklenmeli (kurulum betiği özel depoyu kendi başına çekemez).
- Bu depo PUBLIC: anahtar asla buraya yazılmaz.
- Hatırlatma: kurulum oturunca API uygulamasında yalnızca Katalog okuma/yazma + Mağaza okuma bırakılıp yeniden onay alınacak.

## İlk canlı deneme (2026-12-14)
- Ürün 207 (Okuma Revenger Tele Surf 390): meta açıklama + STİLLİ açıklama (detail 25305, content/207.json + scripts/render_description.py) yayında, canlıda ekran görüntüsüyle doğrulandı. Kullanıcı tasarımı ve renkleri onayladı: "böyle devam edeceğiz".
- Tema: ürün adı 2 kez H1 basılıyor (tüm ürünlerde, açıklamadan bağımsız); kullanıcı İdeaSoft/tema tarafında bakacak. Yedek: backups/207-*.json (git dışı). Araştırma: research/207.json.
- Bulgu: tema `<title>` için pageTitle'ı kullanmıyor (`ad|marka`). Çözüm kullanıcıya soruldu (panel SEO başlık ayarı ya da ürün adı).

## Sıradaki adımlar
1. ~~OAuth~~ tamam. ~~Örnek ürün çek~~ tamam; kalan: SKILL.md'ye yukarıdaki alan adlarını işle, PUT ile güncelleme biçimini tek üründe doğrula.
3. Search Console servis hesabı kurulumu (GSC_CREDENTIALS_PATH).
4. Site analizi (seo-audit, seo-sitemap, seo-ecommerce) -> öncelik listesi.
5. 5 ürünle deneme, kullanıcı onayı, sonra zamanlanmış görevlerle sürekli döngü.

## Ücret kuralı (kullanıcı talimatı, 2026-12-14)
- Tüm işlerde YALNIZCA ücretsiz araçlar. Ücretli araç/servis (ör. Composio Firecrawl) kullanıcıya sorulmadan KULLANILMAZ.
- Gerekli görülürse önce kullanıcıya gerekçe + tahmini maliyet sunulur, onay beklenir.
- (Not: 14 Aralık'ta izin alınmadan Composio Firecrawl ile ~0,006 USD harcandı; kural bundan sonra geçerli.)

## Model politikası
Analiz: Opus. Toplu ürün metni: Sonnet alt ajanları. Doğrulama: düz Python.

## Otomasyon kurulumu (2026-12-17, yeni hesap)
- Claude ortamı **Mutlu Balıkçılık SEO** kuruldu: izinli adresler (mağaza API, site, Google API'leri), `IDEASOFT_SHOP`, `IDEASOFT_REDIRECT_URI`, kurulum betiği (`install.sh`, 72 skill). `IDEASOFT_CLIENT_ID` / `IDEASOFT_CLIENT_SECRET` kullanıcı tarafından ortam ayarlarına girilecek.
- Yeni betikler: `common.py`, `quality_gates.py`, `run_batch.py`, `rollback.py`, `build_queue.py`; `publish_product.py` kapılar + durum deposuna yedek + canlı kontrol + otomatik geri alma ile yeniden yazıldı. Sahte mağazayla uçtan uca test edildi (başarı, kapıya takılma, API hatası, geri alma hatası → STOP, 3 hata sigortası, kuru deneme).
- Çalışma talimatı: `docs/OTOMASYON-CALISMA.md`. Durum deposunda `progress.json` (207, 44272, 44277 işlenmiş) ve `limits.json` (günlük tavan 20).
- 44270 ve 44282 içeriklerinde kapıya takılan iki ifade yeniden yazıldı ("en iyi", "fiyat").
- Sıradaki: giriş bilgileriyle canlı bağlantı testi, `build_queue.py`, 20 ürünlük ilk deneme. Zamanlanmış görev 20'lik denemeden sonra kurulacak.
