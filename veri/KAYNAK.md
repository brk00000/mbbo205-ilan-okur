# Veri kaynağı ve lisansı

## Hangi veri var?

| Dosya | İçerik |
|---|---|
| `degerlendirme/test_kumesi.jsonl` | Beklenen JSON cevabı yazılmış 35 sentetik örnek: 32 kiralık konut ilanı, 3 ilan olmayan metin (satılık ilan, kiralık dükkân, konu dışı soru) |
| `degerlendirme/ETIKETLEME.md` | Beklenen cevapların hangi kurallara göre yazıldığı |
| `degerlendirme/sonuclar/` | Her yapılandırmanın test kümesindeki ham tahminleri (`make degerlendir` üretir) |
| `veri/ornek_istek.json` | `make demo` komutunun gönderdiği örnek istek |
| `web/site/app.js` (`ORNEKLER`) | Arayüzdeki üç örnek metin |

## Nasıl üretildi?

- Bütün ilanlar **sentetiktir**: gerçek bir ilandan kopyalanmadı. Gerçek bir kişiye ait ad, telefon numarası, e-posta veya açık adres içermez. İl, ilçe ve mahalle adları gerçek yer adlarıdır; fiyatlar temsilîdir.
- 35 ilanın tamamı ve beklenen cevapları (İR-1'de t01–t20, İR-2'de t21–t35), grup temsilcisi Berk Kurt'un yönlendirmesiyle **Claude (Anthropic)** yardımıyla yazıldı. Ayrıntı: `YZ_KULLANIMI.md`.
- LLM ile üretilen her örneği bir ekip üyesi tek tek okuyup beklenen cevabını `degerlendirme/ETIKETLEME.md`'deki kurallara göre kontrol eder (G6). Kontrol durumu README'deki "Değerlendirme" bölümünde yazar.
- Örnekler bilerek zorlaştırıldı: brüt ve net m²'nin birlikte verildiği, depozitonun kiradan büyük olduğu, fiyatın yazıyla yazıldığı, ilçe adı taşıyan mahallelerin geçtiği ilanlar; satılık ilan ve konu dışı metin gibi. İR-2'de eklenen 15 örnekte ayrıca Türkçe karakter ve noktalama kullanılmadan yazılmış ilanlar, kira ya da başka bilgileri eksik ilanlar, "Alan: değer" biçiminde bir ilan ve kiralık dükkân ilanı var.
- Her örnekte bir `grup` etiketi var (düzgün yazım, günlük dil, ilan değil); değerlendirme bu alt gruplara göre de raporlanır.

## Lisans

Bu depodaki veriler (`veri/` ve `degerlendirme/` klasörleri) **CC BY 4.0** lisansıyla paylaşılır: kaynak gösterilerek serbestçe kullanılabilir ve değiştirilebilir.
Lisans metni: https://creativecommons.org/licenses/by/4.0/deed.tr

## KVKK

Veride kişisel veri yoktur. Uygulama, kullanıcının arayüze yapıştırdığı metni saklamaz ve günlüğe yazmaz.
