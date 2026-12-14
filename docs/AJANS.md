# Mutlu Ajans ofisi (canlı durum ekranı)

Sayfa: https://claude.ai/artifact/NEqbL1saCm83aqypqFMe2C  (artifact slug: abfe86d3-a813-41ad-87c1-c71748287239)
Kaynak: ajans/index.html

## Durum yazma (her ajan işe başlarken ve bitirirken)
claude-artifacts `db_write` ile, slug yukarıdaki:
- yol: `agents/<id>`, op: `merge`
- alanlar: `status` (working | waiting | idle), `task` (kısa, Türkçe), `detail` (isteğe bağlı), `updatedAt` (ms epoch)
- Var olan belgeye yazarken önce `db_get` ile version al, `ifVersion` ver.
- Token tasarrufu: yalnızca durum DEĞİŞTİĞİNDE yaz; ürün başına değil, iş bloğu başına.

Ajan kimlikleri: mudur, operasyon, teknik, sitemap, gsc, hiz, hikaye, icerik, meta, sema, yayin, kalite

## Görev kuyruğu
Kullanıcı bir masaya tıklayıp görev yazınca `tasks/<zaman>-<ajan>` belgesi oluşur:
`{agent, agentName, text, status:"queued", createdAt}`.
Zamanlanmış görev adında "ajans", "mutlubal" veya "seo" geçiyorsa sayfa onu `fire_trigger` ile metinle birlikte tetikler.
Her çalışmanın başında: `db_query` ile `tasks` içinde status=queued olanları oku, işle, `status:"done"` (veya "failed") ve `result` yaz.
