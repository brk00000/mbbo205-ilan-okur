# Veri kaynağı ve lisansı

## Hangi veri var?

| Dosya | İçerik |
|---|---|
| `degerlendirme/test_kumesi.jsonl` | Beklenen JSON cevabı yazılmış sentetik kiralık konut ilanları (İR-1 taslağı: 20 örnek; hedef en az 30) |
| `degerlendirme/ETIKETLEME.md` | Beklenen cevapların hangi kurallara göre yazıldığı |
| `veri/ornek_istek.json` | `make demo` komutunun gönderdiği örnek istek |
| `web/site/app.js` (`ORNEKLER`) | Arayüzdeki üç örnek metin |

## Nasıl üretildi?

- Bütün ilanlar **sentetiktir**: gerçek bir ilandan kopyalanmadı. Gerçek bir kişiye ait ad, telefon numarası, e-posta veya açık adres içermez. İl, ilçe ve mahalle adları gerçek yer adlarıdır; fiyatlar temsilîdir.
- İlk 20 ilan ve beklenen cevapları, grup temsilcisi Berk Kurt'un yönlendirmesiyle **Claude (Anthropic)** yardımıyla yazıldı. Ayrıntı: `YZ_KULLANIMI.md`.
- LLM ile üretilen her örneği bir ekip üyesi tek tek okuyup beklenen cevabını `degerlendirme/ETIKETLEME.md`'deki kurallara göre kontrol eder (G6). Kontrol durumu README'deki "Test kümesi" bölümünde yazar.
- Örnekler bilerek zorlaştırıldı: brüt ve net m²'nin birlikte verildiği, depozitonun kiradan büyük olduğu, fiyatın yazıyla yazıldığı, ilçe adı taşıyan mahallelerin geçtiği ilanlar; satılık ilan ve konu dışı metin gibi.

## Lisans

Bu depodaki veriler (`veri/` ve `degerlendirme/` klasörleri) **CC BY 4.0** lisansıyla paylaşılır: kaynak gösterilerek serbestçe kullanılabilir ve değiştirilebilir.
Lisans metni: https://creativecommons.org/licenses/by/4.0/deed.tr

## KVKK

Veride kişisel veri yoktur. Uygulama, kullanıcının arayüze yapıştırdığı metni saklamaz ve günlüğe yazmaz.
