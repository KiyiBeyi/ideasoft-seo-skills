---
name: ideasoft-product-seo
description: İdeaSoft mağazalarında ürün açıklamalarını ve ürün SEO alanlarını (sayfa başlığı, meta açıklama, anahtar kelimeler, URL, şema) Admin API üzerinden sıfırdan SEO uyumlu olarak yeniden yazar ve günceller. Zenginleştirilmiş ürün içeriği, hikâyeleştirilmiş ürün anlatımı ve ürün detay sayfası optimizasyonu yapar. Kullanım: "ideasoft", "ürün açıklaması", "ürün SEO", "toplu ürün güncelle".
---

# İdeaSoft Ürün SEO

## API (14 Aralık 2026'da gerçek mağazada doğrulandı)
- Ürün: `GET/PUT /admin-api/products/{id}`. SEO alanları: `pageTitle`, `metaDescription`, `metaKeywords`, `canonicalUrl`, `targetKeyword`, `slug`.
- **DİKKAT:** Ürün PUT gövdesinde `detail` nesnesi gönderilirse açıklama kaydı SİLİNİR. `detail` anahtarı gövdeden ÇIKARILINCA açıklama korunur (doğrulandı). Hepsini `scripts/publish_product.py` yapar.
- Açıklama: `product_details`. Var olanı güncelle: `PUT /admin-api/product_details/{detail.id}`. Yoksa: `POST /admin-api/product_details` gövde `{sku, details, extraDetails, product:{id}}` (sku zorunlu).
- **Tema notu:** Sitedeki `<title>` `pageTitle` değil `name|marka` biçiminde basılıyor (pageTitle tema tarafından kullanılmıyor). meta description ve açıklama canlıya yansıyor.
- Yayından sonra canlı sayfayı (`https://www.mutlubalikcilik.net/urun/<slug>`) çekip açıklama ve meta description'ı doğrula.

## İş akışı
0. **Talimat:** `docs/OTOMASYON-CALISMA.md` adımlarını izle (STOP, kuyruk, kapılar, yayın, rapor).
1. **Durum oku:** `ideasoft-seo-state/progress.json`. İşlenmiş ürünü asla tekrar işleme.
1b. **Araştır:** `docs/URUN-ACIKLAMA-STILI.md` kurallarıyla (yalnız ücretsiz araçlar) internetten kesin veriyi topla, `research/<id>.json`'a yaz.
2. **Önceliklendir:** Search Console verisiyle sırala (yüksek gösterim / düşük TO, 5-20. sıra).
3. **Yedekle:** `scripts/publish_product.py` her yazmadan önce `ideasoft-seo-state/backups/<id>/<zaman>.json` yazar.
4. **Üret** (ürün başına tek çağrı, alt ajan, model: sonnet):
   - Zenginleştirilmiş içerik: özellikler, kullanım, teknik tablo, SSS
   - Hikâyeleştirilmiş anlatım: balıkçılık sahnesi, kullanıcı deneyimi
   - SEO alanları: başlık (≤60), meta açıklama (≤155), anahtar kelimeler, Product şeması
5. **Doğrula:** `scripts/quality_gates.py` (uzunluk, izinli HTML, ≥150 kelime, Türkçe, yasak iddialar, araştırma kaydı, tekillik).
6. **Yayınla:** `scripts/run_batch.py <id…>`: yayın, geri okuma, canlı sayfa kontrolü, hata sigortaları, `progress.json`, rapor.

## Model politikası
- Analiz / strateji / sorun listesi: ana oturum (Opus).
- Toplu ürün metni yazımı: Sonnet alt ajanları. Kalite yeterli, limit tüketimi düşük.
- Basit doğrulama / ayrıştırma: Haiku veya düz Python (token harcamaz).
