# Tam otomasyon kuralları (kullanıcı kararı: 2026-12-14, TAM OTOMATİK)

Kullanıcı, kontrollerden geçen her değişikliğin onay beklemeden yayınlanmasına karar verdi.
Bu dosya her zamanlanmış çalışmanın İLK okuduğu dosyadır. Kurallar onay yerine geçer: kurala uymayan hiçbir şey yayınlanmaz.

## 1. Durdurma anahtarı
- `ideasoft-seo-state` deposunda `STOP` dosyası varsa çalışma hiçbir şey yapmadan biter.
- Kullanıcı herhangi bir oturuma "dur" yazarsa `STOP` oluşturulur.

## 2. Neye dokunulur, neye dokunulmaz
Otomatik yazılabilir: ürün açıklaması (detail.details), pageTitle, metaDescription, metaKeywords, targetKeyword, canonicalUrl (yalnız kendi URL'si), görsel alt metni.
ASLA otomatik değiştirilmez: slug/URL, fiyat, stok, varyant, kategori ağacı, sipariş/üye/ödeme verisi, ürünün yayında/pasif durumu.
Varyantlar (API'de `parent` dolu alt ürünler) ASLA işlenmez: açıklama ve SEO ayarları ana üründen varyantlara yansır. Yalnız ana ürünler (`parent` boş) kuyruğa girer ve yazılır.
Ürün adı: yalnız yazım/biçim düzeltmesi (anlamı değiştirmeden); şüphede dokunma, `inceleme.md`'ye yaz.

## 3. Kalite kapıları (düz Python, token harcamaz; biri bile geçmezse yayın YOK)
- pageTitle ≤ 60, metaDescription 120–155 karakter; boş alan yok.
- Açıklama: yalnız izinli HTML etiketleri; en az 150 kelime; Türkçe.
- Açıklamada **H1 etiketi ASLA kullanılmaz**: ürün sayfasında tema ürün adını zaten H1 basar. Açıklamadaki başlıklar hiyerarşiyle H2, H3, H4, H5 olarak yazılır (bölüm başlığı H2, alt başlık H3…).
- Uydurma bilgi yok: ölçü, malzeme, ağırlık, marka iddiası yalnızca ürünün kendi verisinde/mağaza kaynağında varsa yazılır. Veri yoksa o cümle yazılmaz.
- Fiyat, indirim, stok, kargo süresi, "en iyi/1 numara" gibi doğrulanamaz iddia yok.
- Mağaza içinde başka ürünle aynı meta açıklama/başlık yok.
- Geçemeyen ürün `inceleme.md` listesine düşer, sıradakine geçilir.

## 4. Yedek ve geri alma
- Her PUT'tan önce ürünün tam JSON'u `ideasoft-seo-state/backups/<id>/<zaman>.json`.
- Geri alma: yedekteki alanları aynı API ile geri yaz (scripts/ altında betik).

## 5. Güvenlik sigortaları
- Art arda 3 API hatası veya bir çalışmada hataların %10'u aşması → `STOP` oluştur, kullanıcıya bildir.
- Yayından sonra ürün sayfasını (site) çek: 200 değilse o ürünü yedekten geri al ve dur.

## 6. Token ve limit
- Model: analiz Opus; toplu metin Sonnet alt ajanları; kontroller Python.
- Kullanım limiti uyarısı/5 saatlik pencere dolunca: ilerlemeyi kaydet, çık; sonraki zamanlanmış çalışma kaldığı yerden sürer.
- Haftalık limite uyum: günlük ürün tavanı = haftalık kapasite / 7 (ilk hafta ölçülerek ayarlanır, `state/limits.json`).
- İlerleme her ürün sonrası `ideasoft-seo-state/progress.json`'a yazılır; işlenmiş ürün asla tekrar işlenmez.
- Yalnızca ücretsiz araçlar. Ücretli servis için kullanıcıya önce sorulur.

## 7. Öncelik sırası
1. Boş SEO alanları (2.492 boş başlık vb.)
2. Search Console: yüksek gösterim / düşük tıklama, 5–20. sıradaki sayfalar
3. Son 1 yılın aktif ürünleri, en yeniden eskiye (1.059)
4. Kalan ürünler ve kategori sayfaları
Search Console analizi haftada bir yenilenir ve sırayı günceller.

## 8. Raporlama
- Ofis ekranı DURDURULDU (kullanıcı isteği): ekrana yazılmaz.
- Günlük tek özet: kaç ürün güncellendi, kaçı incelemeye düştü, hatalar. (`ideasoft-seo-state/raporlar/<tarih>.md` + bildirim)
