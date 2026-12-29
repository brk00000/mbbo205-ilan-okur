# Etiketleme kuralları

Test kümesindeki (`test_kumesi.jsonl`) her ilanın beklenen cevabı bu kurallara göre yazılır. Değerlendirmede her alan beklenen değerle **birebir** karşılaştırılır. Bir kural değişirse önce bu dosya, sonra etiketler ve sistem istemi (`api/app/istemler/sistem.txt`) güncellenir.

**Temel ilke:** Yalnız metinde yazan bilgi çıkarılır. Metinde yoksa değer `null` olur; tahmin edilmez.

| Alan | Tür | Kural ve örnekler |
|---|---|---|
| `sehir` | metin / null | Metinde açıkça yazan il; Türkçe karakterlerle, baş harfi büyük ("İstanbul"). Türkçe karaktersiz ya da ekli yazılmışsa düzeltilir ("sivasta" → "Sivas"). İlçeden il çıkarılmaz: yalnız "Esenyurt'ta" yazıyorsa `null`. |
| `ilce` | metin / null | Metinde açıkça yazan ilçe; ekleri atılır ("üsküdarda" → "Üsküdar"), Türkçe karakterle yazılır ("kadikoy" → "Kadıköy"). Mahalle ilçe değildir ("Bahçelievler", "Yenişehir Mahallesi" ilçe olarak yazılmaz); adında "mahalle" geçen ilçe ise ilçedir ("Yenimahalle"). "merkezde" ilçe adı değildir → `null`. |
| `oda_sayisi` | "N+M" / null | "3 oda 1 salon", "3 artı 1" → "3+1"; "iki oda bir salon" → "2+1"; "stüdyo" → "1+0"; "4+2 dubleks" → "4+2". |
| `metrekare` | tam sayı / null | Net ve brüt birlikte verilmişse **net**; yalnız biri verilmişse o. "50m2" → 50. Uzaklık ("durağa 300 metre") metrekare değildir. |
| `kira_tl` | tam sayı / null | Aylık kira, TL. "18.500 TL" → 18500; "28 bin" → 28000; "22,5 bin" → 22500; "17.5 bin" → 17500; "42 bin 500" → 42500; "25k" → 25000; "on beş bin lira" → 15000. Kiralık ilanda "fiyat" aylık kiradır. Depozito ve aidat kira değildir. Kira yazmıyorsa ("fiyat için arayınız") `null`. |
| `aidat_tl` | tam sayı / null | "aidat yok", "aidatsız", "aidat kiraya dahil" → 0; "site aidatı" da aidattır; metinde hiç geçmiyorsa `null`. |
| `esyali` | true / false / null | "eşyalı", "full eşyalı", "mobilyalı" → true. "eşyasız", "boş", "eşya yok", "eşyalı değil", "mobilyasız", "Eşyalı: Hayır" → false. Yalnız beyaz eşya (buzdolabı, çamaşır makinesi) varsa ve mobilya yoksa → false. Belirtilmemişse `null`. |
| `isitma` | kombi / merkezi / yerden / klima / soba / null | "doğalgaz kombi", "kombili" → kombi; "merkezi sistem", "merkezi doğalgaz", "merkezi ısıtma", "pay ölçer" → merkezi; "yerden ısıtma" → yerden; "klima", "klimayla ısınılıyor" → klima; "sobalı", "soba ile" → soba. Belirtilmemişse `null`. |
| `kat` | tam sayı / null | Dairenin bulunduğu kat; binanın toplam kat sayısı değil ("8 katlı binanın 5. katı" → 5). "giriş", "yüksek giriş", "zemin", "bahçe katı" → 0; "bodrum" → -1; yazıyla: "ikinci kat" → 2, "üçüncü katta" → 3. Müstakil ev ve villada "iki katlı" binanın kat sayısıdır → `null`. Belirtilmemişse `null`. |

**Kiralık konut ilanı olmayan metin** (satılık ilan, kiralık dükkân veya iş yeri, konu dışı soru vb.): bütün alanlar `null`. Arayüz bu durumda "Bu metinde kiralık ilan bilgisi bulunamadı" der.

## Dosya biçimi

`test_kumesi.jsonl` dosyasının her satırı bir örnektir:

```json
{"id": "t01", "grup": "duzgun", "metin": "İlan metni…", "beklenen": {"sehir": "İzmir", "ilce": "Bornova", "...": "..."}, "not": "Bu örnekteki zorluk"}
```

`grup`, metnin yazım biçimidir; `make degerlendir` alan doğruluğunu bu alt gruplara göre de raporlar:

| Grup | Anlamı |
|---|---|
| `duzgun` | Düzgün yazılmış ilan: büyük harf, Türkçe karakter ve noktalama yerinde |
| `gunluk` | Günlük dil: küçük harf, kısaltma; Türkçe karakter ya da noktalama eksik |
| `ilan_degil` | Kiralık konut ilanı olmayan metin; beklenen cevabın bütün alanları `null` |

## Elle kontrol (G6)

Örnekler ve beklenen cevaplar bir LLM (Claude) yardımıyla yazıldığı için hepsi bir ekip üyesi tarafından kontrol edildi.

- **Kontrol eden:** Berk Kurt (R1) · **Tarih:** 29 Aralık 2026 · **Kapsam:** 35 örneğin hepsi (t01–t35)
- **Sonuç:** 35 örneğin beklenen cevabı doğru bulundu; hiçbir etiket değişmedi.
- **Kontrolde ayrıca bakılan üç kural:** satılık ilanda ve kiralık dükkânda bütün alanlar boş; brüt ve net m² birlikte yazıyorsa net alınıyor; yalnız brüt yazıyorsa (t33) brüt alınıyor.
