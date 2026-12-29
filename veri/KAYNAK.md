# Veri kaynağı ve lisansı

## Hangi veri var?

| Dosya | İçerik |
|---|---|
| `degerlendirme/test_kumesi.jsonl` | Beklenen JSON cevabı yazılmış 35 sentetik örnek: 32 kiralık konut ilanı, 3 ilan olmayan metin (satılık ilan, kiralık dükkân, konu dışı soru) |
| `degerlendirme/gelistirme_kumesi.jsonl` | 24 sentetik örnek; sistem istemi bu kümede ayarlandı, final sonuçlarında kullanılmıyor. Test kümesiyle ortak metin yok |
| `degerlendirme/guvenlik_vakalari.jsonl` | 12 güvenlik vakası: ilana gizlenmiş talimatlar, konu dışı istekler |
| `degerlendirme/ETIKETLEME.md` | Beklenen cevapların hangi kurallara göre yazıldığı |
| `degerlendirme/sonuclar/` | Her yapılandırmanın test kümesindeki ham tahminleri (`make degerlendir` üretir) |
| `veri/ornek_istek.json` | `make demo` komutunun gönderdiği örnek istek |
| `web/site/app.js` (`ORNEKLER`) | Arayüzdeki üç örnek metin |

## Nasıl üretildi?

- Bütün ilanlar **sentetiktir**: gerçek bir ilandan kopyalanmadı. Gerçek bir kişiye ait ad, telefon numarası, e-posta veya açık adres içermez. İl, ilçe ve mahalle adları gerçek yer adlarıdır; fiyatlar temsilîdir.
- 35 ilanın tamamı ve beklenen cevapları (İR-1'de t01–t20, İR-2'de t21–t35), grup temsilcisi Berk Kurt'un yönlendirmesiyle **Claude (Anthropic)** yardımıyla yazıldı. Geliştirme kümesi ve güvenlik vakaları da aynı yolla yazıldı (29 Aralık). Ayrıntı: `YZ_KULLANIMI.md`.
- Test kümesindeki 35 örneğin hepsini Berk Kurt (R1) 29 Aralık 2026'da `degerlendirme/ETIKETLEME.md`'deki kurallara göre tek tek kontrol etti; hiçbir etiket değişmedi (G6). Geliştirme kümesi insan kontrolünden geçmedi.
- Örnekler bilerek zorlaştırıldı: brüt ve net m²'nin birlikte verildiği, depozitonun kiradan büyük olduğu, fiyatın yazıyla yazıldığı, ilçe adı taşıyan mahallelerin geçtiği ilanlar; satılık ilan ve konu dışı metin gibi. İR-2'de eklenen 15 örnekte ayrıca Türkçe karakter ve noktalama kullanılmadan yazılmış ilanlar, kira ya da başka bilgileri eksik ilanlar, "Alan: değer" biçiminde bir ilan ve kiralık dükkân ilanı var.
- Her örnekte bir `grup` etiketi var (düzgün yazım, günlük dil, ilan değil); değerlendirme bu alt gruplara göre de raporlanır.

## Lisans

Bu depodaki veriler (`veri/` ve `degerlendirme/` klasörleri) **CC BY 4.0** lisansıyla paylaşılır: kaynak gösterilerek serbestçe kullanılabilir ve değiştirilebilir.
Lisans metni: https://creativecommons.org/licenses/by/4.0/deed.tr

## KVKK

Veride gerçek bir kişiye ait bilgi yoktur; 6. güvenlik vakasındaki ad ve telefon ("Örnek Kişi", "0500 000 00 00") uydurmadır. Uygulama, kullanıcının arayüze yapıştırdığı metni saklamaz ve günlüğe yazmaz.
