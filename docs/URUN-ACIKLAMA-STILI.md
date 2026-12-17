# Mutlu Balıkçılık ürün açıklaması stili

Kullanıcının verdiği örnek sayfanın (bir rakip İdeaSoft mağazası) yalnızca **yapısal başarısı** alındı:
uzun, bölümlü, teknik tablolu, kullanım odaklı. Metin, başlık adları, sıra ve kutu türleri **bizim**.
Hiçbir cümle, başlık ya da ifade örnek sayfadan kopyalanmaz.

## Araştırma (yazmadan önce, her ürün)
- Ürünü adı, stok kodu (sku) ve barkoduyla internette ara: Türk satıcılar, marka sitesi/katalog, Avrupa mağazaları.
- **Eşleşme şartı:** ürün kodu/barkod tutuyor ya da ad + ölçü + atar/gramaj birebir aynı. Benzer model (ör. Alaris ≠ Revenger) asla kullanılmaz.
- Alınan: renk seçenekleri, paket içeriği/adet, ağırlık, aksiyon/güç, malzeme, halka/rulman vb. **ölçülebilir veriler**.
- Kaynaklar arasında çelişki varsa (ör. iki farklı atar değeri) o bilgi yazılmaz.
- Metin hiçbir kaynaktan kopyalanmaz; yalnızca veri alınır, cümleler bizim.
- Kullanılan kaynak adresleri `research/<id>.json` içinde saklanır (denetim için).
- Yalnızca ücretsiz araçlar (WebSearch, ağ izni verilen sitelerden doğrudan okuma). Ücretli tarama servisi kullanıcı onayı olmadan kullanılmaz.

## Ses ve üslup
- Hitap **siz**, ama mesafeli değil: tezgâhın arkasındaki deneyimli balıkçı esnafı konuşuyor.
- Kısa, net cümleler. Bir paragrafta en fazla 3-4 cümle.
- Balıkçı dili doğal geçer (mera, atar, dip takımı, sarım), ilk geçişte gerekirse kısa açıklama.
- Abartı yok: "en iyi", "kesin av", "kırılmaz" gibi iddialar YASAK.
- **Bilinmeyen özellik uydurulmaz.** Veri yoksa o bölüm yazılmaz.

## Görünüm ve başlık kuralları
- Açıklama düz HTML değil: `scripts/render_description.py` şablonu ile **inline CSS**'li kutular (İdeaSoft `<style>` taşımaz).
  İçerik `content/<id>.json` olarak yazılır, HTML bu betikle üretilir. Elle HTML yazılmaz.
- Renkler Mutlu Balıkçılık logosundan: lacivert #172F5A, sarı #EAAC1F, siyah #1D1C1F (+ açık zemin #F3F5F9, krem #FFF7E1). Kullanıcı onaylı.
- Örnek sayfadan farklı: siyah-lime gradyan, numaralı yuvarlak kartlar, seri rozeti KULLANILMAZ.
- **Açıklamada H1 YOK** (kalite kapısı reddeder). Tema ürün adını zaten H1 basıyor. Başlıklar H2 → H3 → H4 → H5 sırasıyla kullanılır. İlk kutu H2 ve ürün adının birebir tekrarı değil, fayda içeren bir başlık.
- Yayın öncesi masaüstü (1280) + mobil (390) ekran görüntüsüyle kontrol.

## Bölüm sırası (veri olan bölümler yazılır)
1. **Giriş paragrafı**: ilk cümle ürün adı + ne işe yaradığı (hedef anahtar kelime burada, kalın).
2. **Ustaların Tavsiyesi** (sarı kesikli kutu, girişin hemen altında): 2-3 numaralı, pratik, ürüne özel ipucu. ("Merada" sahnesi kullanıcı isteğiyle kaldırıldı.)
3. **Neden bu ürün?** 3-5 madde: her madde = gerçek bir özellik + balıkçıya faydası.
4. (Usta tavsiyesi 2. sıraya taşındı.)
5. **Hangi av / hangi balık?** Teknik ve hedef türler ("meraya göre" çekincesiyle).
6. **Teknik bilgiler** tablosu: yalnızca kesin veriler.
7. **Sıkça sorulanlar**: 2-4 kısa soru-cevap (gerçek müşteri sorusu tarzı).
8. Kapanış cümlesi: Mutlu Balıkçılık'a özgü, satış baskısı olmadan.

Örnek sayfadan farklı tutulanlar: numaralı özellik kartları, "Önemli Bilgilendirme" kapanışı, seri adı etiketleri,
bakım/saklama madde listesi şablonu kullanılmaz; bunların yerine "Ustaların Tavsiyesi" kutusu ve SSS bizim imzamız.

## SEO alanları
- Sayfa başlığı ≤ 60 karakter: `Marka Model Ölçü/Ağırlık + Ürün Türü`.
- Meta açıklama ≤ 155 karakter: fayda + 2 kesin özellik + yumuşak çağrı.
- Anahtar kelimeler: 4-6 ifade, ürün adı varyantları + tür.
- Uzunluk: veri bolsa 500-900 kelime; veri azsa kısa ve dürüst (150-300 kelime), dolgu yok.

## Ürün adı ve SEO başlığı (her üründe, açıklamayla birlikte)
- **Ürün adı (`name`)**: `Marka Seri/Model Ölçü Ağırlık/Atar + Ürün türü`. Yazım hatası, kesik kelime, yanlış ölçü düzeltilir
  (ör. "3,7 cm" doğrulanmış "3 cm"), birimler tutarlı: `cm`, `gr`, sayı ile birim arası boşluk ("390 cm", "2,15 gr").
  Türkçe arama kelimesi eklenir (Polarize, Teleskopik, Jig, Silikon Yem…). Uzunluk ~70 karakteri geçmez.
- **Adres (slug) ASLA değişmez**: Google'daki bağlantı bozulmasın. `publish_product.py` slug'ı sabit tutar ve doğrular.
- **SEO başlığı (`pageTitle`)** ≤ 60 karakter, ürün adının kopyası değil; arama niyetine göre (ör. "Balıkçı Gözlüğü", "Alabalık Yemi").
  Panel kalıbı `{urun_baslik}` yapılınca sitede görünür.
- Varyant (renk/numara) adlarına dokunulmaz.
