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

## Bölüm sırası (veri olan bölümler yazılır)
1. **Giriş paragrafı**: ilk cümle ürün adı + ne işe yaradığı (hedef anahtar kelime burada, kalın).
2. **Merada** (`<h2>Merada ...</h2>`): 2-3 cümlelik kısa sahne; ürünün gerçekte nasıl kullanıldığı.
3. **Neden bu ürün?** 3-5 madde: her madde = gerçek bir özellik + balıkçıya faydası.
4. **Usta'nın notu** (vurgulu kutu): tek, pratik ipucu.
5. **Hangi av / hangi balık?** Teknik ve hedef türler ("meraya göre" çekincesiyle).
6. **Teknik bilgiler** tablosu: yalnızca kesin veriler.
7. **Sıkça sorulanlar**: 2-4 kısa soru-cevap (gerçek müşteri sorusu tarzı).
8. Kapanış cümlesi: Mutlu Balıkçılık'a özgü, satış baskısı olmadan.

Örnek sayfadan farklı tutulanlar: numaralı özellik kartları, "Önemli Bilgilendirme" kapanışı, seri adı etiketleri,
bakım/saklama madde listesi şablonu kullanılmaz; bunların yerine "Merada", "Usta'nın notu" ve SSS bizim imzamız.

## SEO alanları
- Sayfa başlığı ≤ 60 karakter: `Marka Model Ölçü/Ağırlık + Ürün Türü`.
- Meta açıklama ≤ 155 karakter: fayda + 2 kesin özellik + yumuşak çağrı.
- Anahtar kelimeler: 4-6 ifade, ürün adı varyantları + tür.
- Uzunluk: veri bolsa 500-900 kelime; veri azsa kısa ve dürüst (150-300 kelime), dolgu yok.
