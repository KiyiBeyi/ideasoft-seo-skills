---
name: ideasoft-product-seo
description: İdeaSoft mağazalarında ürün açıklamalarını ve ürün SEO alanlarını (sayfa başlığı, meta açıklama, anahtar kelimeler, URL, şema) Admin API üzerinden sıfırdan SEO uyumlu olarak yeniden yazar ve günceller. Zenginleştirilmiş ürün içeriği, hikâyeleştirilmiş ürün anlatımı ve ürün detay sayfası optimizasyonu yapar. Kullanım: "ideasoft", "ürün açıklaması", "ürün SEO", "toplu ürün güncelle".
---

# İdeaSoft Ürün SEO

> TASLAK: API alan adları gerçek mağaza verisiyle doğrulanınca doldurulacak.

## İş akışı
1. **Durum oku:** `state/progress.json`. İşlenmiş ürünü asla tekrar işleme.
2. **Önceliklendir:** Search Console verisiyle sırala (yüksek gösterim / düşük TO, 5-20. sıra).
3. **Yedekle:** Güncellemeden önce ürünün orijinal JSON'unu `backups/<id>.json`'a yaz.
4. **Üret** (ürün başına tek çağrı, alt ajan, model: sonnet):
   - Zenginleştirilmiş içerik: özellikler, kullanım, teknik tablo, SSS
   - Hikâyeleştirilmiş anlatım: balıkçılık sahnesi, kullanıcı deneyimi
   - SEO alanları: başlık (≤60), meta açıklama (≤155), anahtar kelimeler, Product şeması
5. **Doğrula:** Uzunluk, HTML geçerliliği, yasak iddialar, kopya içerik.
6. **Yayınla:** PUT ile güncelle, `progress.json`'a işle, commit et.

## Model politikası
- Analiz / strateji / sorun listesi: ana oturum (Opus).
- Toplu ürün metni yazımı: Sonnet alt ajanları. Kalite yeterli, limit tüketimi düşük.
- Basit doğrulama / ayrıştırma: Haiku veya düz Python (token harcamaz).
