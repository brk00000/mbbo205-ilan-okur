# Etiketleme kuralları

Test kümesindeki (`test_kumesi.jsonl`) her ilanın beklenen cevabı bu kurallara göre yazılır. Değerlendirmede her alan beklenen değerle **birebir** karşılaştırılır. Bir kural değişirse önce bu dosya, sonra etiketler ve sistem istemi (`api/app/istemler/sistem.txt`) güncellenir.

**Temel ilke:** Yalnız metinde yazan bilgi çıkarılır. Metinde yoksa değer `null` olur; tahmin edilmez.

| Alan | Tür | Kural ve örnekler |
|---|---|---|
| `sehir` | metin / null | Metinde açıkça yazan il; Türkçe karakterlerle, baş harfi büyük ("İstanbul"). İlçeden il çıkarılmaz: yalnız "Esenyurt'ta" yazıyorsa `null`. |
| `ilce` | metin / null | Metinde açıkça yazan ilçe; ekleri atılır ("üsküdarda" → "Üsküdar"). Mahalle ilçe değildir ("Bahçelievler", "Yenişehir Mahallesi" ilçe olarak yazılmaz). "merkezde" ilçe adı değildir → `null`. |
| `oda_sayisi` | "N+M" / null | "3 oda 1 salon", "3 artı 1" → "3+1"; "stüdyo" → "1+0"; "4+2 dubleks" → "4+2". |
| `metrekare` | tam sayı / null | Net ve brüt birlikte verilmişse **net**; yalnız biri verilmişse o. "50m2" → 50. |
| `kira_tl` | tam sayı / null | Aylık kira, TL. "18.500 TL" → 18500; "28 bin" → 28000; "22,5 bin" → 22500; "25k" → 25000; "on beş bin lira" → 15000. Depozito ve aidat kira değildir. |
| `aidat_tl` | tam sayı / null | "aidat yok" → 0; "aidat kiraya dahil" → 0; metinde hiç geçmiyorsa `null`. |
| `esyali` | true / false / null | "eşyalı", "full eşyalı", "mobilyalı" → true. "eşyasız", "boş", "eşya yok", "eşyalı değil" → false. Yalnız beyaz eşya (buzdolabı, çamaşır makinesi) varsa ve mobilya yoksa → false. Belirtilmemişse `null`. |
| `isitma` | kombi / merkezi / yerden / klima / soba / null | "doğalgaz kombi", "kombili" → kombi; "merkezi sistem", "merkezi doğalgaz", "pay ölçer" → merkezi; "yerden ısıtma" → yerden; "klima" → klima; "sobalı" → soba. Belirtilmemişse `null`. |
| `kat` | tam sayı / null | Dairenin bulunduğu kat; binanın toplam kat sayısı değil ("8 katlı binanın 5. katı" → 5). "giriş", "yüksek giriş", "zemin", "bahçe katı" → 0; "bodrum" → -1; "ikinci kat" → 2. Belirtilmemişse `null`. |

**Kiralık konut ilanı olmayan metin** (satılık ilan, konu dışı soru vb.): bütün alanlar `null`. Arayüz bu durumda "Bu metinde kiralık ilan bilgisi bulunamadı" der.

## Dosya biçimi

`test_kumesi.jsonl` dosyasının her satırı bir örnektir:

```json
{"id": "t01", "metin": "İlan metni…", "beklenen": {"sehir": "İzmir", "ilce": "Bornova", "...": "..."}, "not": "Bu örnekteki zorluk"}
```
