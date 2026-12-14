# Devir notu (2026-12-14)

## Durum
- Skill'ler kuruldu (scripts/install.sh, 72 skill). Ortam: `ideasoft-seo-skills` (kurulum betiği bu betiği çalıştırır).
- Mağaza API adresi: https://mutlubalikcilik.myideasoft.com (`/admin-api/...`, OAuth2 Bearer). Site: https://mutlubalikcilik.net (sitemap.xml 200).
- OAuth (sunucu yanıtlarıyla doğrulandı, resmi belgeye erişilemedi):
  - Onay: `GET /panel/auth?client_id&response_type=code&state&redirect_uri`
  - Token: `POST /oauth/v2/token` (form gövdesi; grant_type=authorization_code | refresh_token; client_id, client_secret gövdede)
- Redirect URI: https://mutlubalikcilik.net
- Kullanıcı ortam değişkenlerini girecek: IDEASOFT_CLIENT_ID, IDEASOFT_CLIENT_SECRET, IDEASOFT_SHOP, IDEASOFT_REDIRECT_URI.

## Sıradaki adımlar
1. `python3 scripts/ideasoft_auth.py url` -> kullanıcıya bağlantı; dönüşteki `code=` değerini al, `... code <KOD>`.
2. Örnek ürün çek (`GET /admin-api/products?limit=1`), SEO alan adlarını doğrula, SKILL.md'yi doldur.
3. Search Console servis hesabı kurulumu (GSC_CREDENTIALS_PATH).
4. Site analizi (seo-audit, seo-sitemap, seo-ecommerce) -> öncelik listesi.
5. 5 ürünle deneme, kullanıcı onayı, sonra zamanlanmış görevlerle sürekli döngü.

## Model politikası
Analiz: Opus. Toplu ürün metni: Sonnet alt ajanları. Doğrulama: düz Python.
