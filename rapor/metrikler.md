# Değerlendirme sonuçları (G7)

> Bu dosya `make degerlendir` ile üretilir; elle düzenlenmez. Ham tahminler: `degerlendirme/sonuclar/`.

- **Test kümesi:** `degerlendirme/test_kumesi.jsonl`, 35 örnek (32 kiralık konut ilanı, 3 ilan olmayan metin). Beklenen cevaplar `degerlendirme/ETIKETLEME.md` kurallarıyla yazıldı.
- **Karşılaştırma:** her alan beklenen değerle birebir karşılaştırılır (9 alan × 35 örnek = 315 alan). Şemaya uymayan cevabın 9 alanı da yanlış sayılır.
- **Rapor tarihi:** 2026-12-29 13:59 (TSİ)

## Yapılandırmalar

| Ad | Açıklama | Model | Ayarlar | Çalıştırıldı (TSİ) |
|---|---|---|---|---|
| **temel** | Kural ve regex tabanlı çıkarıcı (`degerlendirme/regex_temel.py`); LLM yok | — | — | 2026-12-16 23:42 |
| **A** | İlk sistem (Aralık ortası): sıfır örnekli sistem istemi + JSON şeması + geçersiz cevapta 1 yeniden deneme | llama3.2:3b | sıcaklık 0 · seed 42 · num_ctx 4096 | 2026-12-16 23:51 |
| **B** | A + yeni sistem istemi (adım adım kurallar, 6 örnek, son kontrol listesi) + şemada `sehir` 81 ille sınırlı | llama3.2:3b | sıcaklık 0 · seed 42 · num_ctx 4096 | 2026-12-29 13:51 |
| **C** | B + sunucu kontrolü: modelin yazdığı il metinde geçmiyorsa `sehir` boş bırakılır (son sistem). B'nin ham cevaplarından hesaplandı; model yeniden çalıştırılmadı | llama3.2:3b | sıcaklık 0 · seed 42 · num_ctx 4096 | 2026-12-29 13:51 |

## Ana tablo

| Metrik | temel | A | B | C |
|---|---|---|---|---|
| JSON geçerliliği (şemaya uyan cevap) | 35/35 (%100,0) | 35/35 (%100,0) | 35/35 (%100,0) | 35/35 (%100,0) |
| **Alan doğruluğu** | **%98,4** (310/315) | **%80,3** (253/315) | **%88,9** (280/315) | **%89,8** (283/315) |
| Tam doğru örnek (9 alanın hepsi doğru) | 30/35 | 8/35 | 14/35 | 15/35 |
| Uydurma: boş olması gerekirken değer yazma | 0 | 15 | 15 | 12 |
| Atlama: metinde olan değeri boş bırakma | 3 | 27 | 6 | 9 |
| Yanlış değer | 2 | 20 | 14 | 11 |
| İlan olmayan metni ilan sanma | 0/3 | 2/3 | 2/3 | 2/3 |
| Kiralık ilanı reddetme (bütün alanları boş bırakma) | 0/32 | 0/32 | 0/32 | 0/32 |
| İkinci denemeye kalan istek | — | 0/35 | 1/35 | 1/35 |
| Gecikme p50 / p95 (örnek başına) | <1 ms / <1 ms | 14,6 sn / 16,8 sn | 18,0 sn / 36,5 sn | — |

> **Not (B):** B ölçülürken bilgisayar başka bir iş için de kullanıldı; gecikmesi A ile karşılaştırılamaz. Doğruluk bundan etkilenmez.

## Alan bazında doğruluk

| Alan | temel | A | B | C |
|---|---|---|---|---|
| `sehir` | 35/35 | 24/35 | 27/35 | 30/35 |
| `ilce` | 30/35 | 20/35 | 27/35 | 27/35 |
| `oda_sayisi` | 35/35 | 30/35 | 32/35 | 32/35 |
| `metrekare` | 35/35 | 28/35 | 34/35 | 34/35 |
| `kira_tl` | 35/35 | 33/35 | 33/35 | 33/35 |
| `aidat_tl` | 35/35 | 33/35 | 29/35 | 29/35 |
| `esyali` | 35/35 | 31/35 | 33/35 | 33/35 |
| `isitma` | 35/35 | 29/35 | 32/35 | 32/35 |
| `kat` | 35/35 | 25/35 | 33/35 | 33/35 |

## Alt gruplara göre alan doğruluğu

Grup, ilanın yazım biçimidir (`ETIKETLEME.md`). Örnek sayıları küçük olduğu için farklar kesin sonuç değildir.

| Grup | Örnek | temel | A | B | C |
|---|---|---|---|---|---|
| Düzgün yazılmış ilan | 26 | %99,6 | %84,2 | %92,3 | %92,7 |
| Günlük dil (küçük harf, kısaltma, Türkçe karakter eksik) | 6 | %92,6 | %72,2 | %87,0 | %90,7 |
| Kiralık konut ilanı değil | 3 | %100,0 | %63,0 | %63,0 | %63,0 |

## Okurken dikkat

- Örnekler sentetiktir ve beklenen cevaplarla aynı kurallardan yazıldı. Regex temel çıkarıcı da bu kurallardan, örnekler görülerek yazıldı; bu yüzden temelin sonucu iyimserdir. Gerçek ilanlardaki yazım çeşitliliği bu kümedekinden fazladır.
- Örnek sayısı küçüktür: bir alan, alan doğruluğunu yaklaşık %0,3 değiştirir.
- Gecikme bu bilgisayarda (CPU) ve istekler sırayla gönderilerek ölçüldü; ayrıntı: `rapor/olcum.md`.

## Hatalar

Her satır bir alan hatasıdır; hata türü otomatik atanır. Nedenlerin yorumu `rapor/hata_analizi.md`'de yapılacak (G8).

<details><summary><b>temel</b>: 5 hata</summary>

| Örnek | Alan | Beklenen | Tahmin | Hata türü |
|---|---|---|---|---|
| t03 | `ilce` | `"Esenyurt"` | `null` | atlama |
| t13 | `ilce` | `"Üsküdar"` | `null` | atlama |
| t21 | `ilce` | `"Kadıköy"` | `"Kadikoy"` | yanlış değer |
| t31 | `ilce` | `"Beşiktaş"` | `null` | atlama |
| t34 | `ilce` | `"Konyaaltı"` | `"Konyaaltinda"` | yanlış değer |

</details>

### A: 62 hata

| Örnek | Alan | Beklenen | Tahmin | Hata türü |
|---|---|---|---|---|
| t01 | `esyali` | `false` | `null` | atlama |
| t02 | `ilce` | `"Çankaya"` | `"Çankaya Bahçelievler"` | yanlış değer |
| t02 | `metrekare` | `40` | `null` | atlama |
| t02 | `esyali` | `true` | `false` | yanlış değer |
| t02 | `isitma` | `"merkezi"` | `null` | atlama |
| t02 | `kat` | `0` | `null` | atlama |
| t03 | `sehir` | `null` | `"Esenyurt"` | uydurma |
| t03 | `ilce` | `"Esenyurt"` | `null` | atlama |
| t03 | `kat` | `-1` | `null` | atlama |
| t05 | `kat` | `0` | `null` | atlama |
| t06 | `sehir` | `"Trabzon"` | `"Ortahisar"` | yanlış değer |
| t06 | `ilce` | `"Ortahisar"` | `"Trabzon"` | yanlış değer |
| t06 | `isitma` | `"soba"` | `null` | atlama |
| t06 | `kat` | `2` | `null` | atlama |
| t07 | `isitma` | `"merkezi"` | `"kombi"` | yanlış değer |
| t08 | `esyali` | `false` | `true` | yanlış değer |
| t09 | `ilce` | `"İzmit"` | `"İzmit Yenişehir Mahallesi"` | yanlış değer |
| t13 | `sehir` | `null` | `"Üsküdar"` | uydurma |
| t13 | `ilce` | `"Üsküdar"` | `null` | atlama |
| t13 | `metrekare` | `50` | `null` | atlama |
| t14 | `kat` | `0` | `null` | atlama |
| t15 | `aidat_tl` | `150` | `850` | yanlış değer |
| t16 | `sehir` | `null` | `"Ataşehir"` | uydurma |
| t16 | `oda_sayisi` | `null` | `"3+1"` | uydurma |
| t16 | `metrekare` | `null` | `140` | uydurma |
| t16 | `kira_tl` | `null` | `9500000` | uydurma |
| t16 | `kat` | `null` | `8` | uydurma |
| t18 | `sehir` | `"Muğla"` | `"Bodrum"` | yanlış değer |
| t18 | `ilce` | `"Bodrum"` | `null` | atlama |
| t18 | `kat` | `0` | `1` | yanlış değer |
| t19 | `sehir` | `"İstanbul"` | `"Kartal"` | yanlış değer |
| t19 | `ilce` | `"Kartal"` | `"İstanbul"` | yanlış değer |
| t21 | `metrekare` | `80` | `null` | atlama |
| t21 | `isitma` | `"kombi"` | `null` | atlama |
| t21 | `kat` | `3` | `null` | atlama |
| t22 | `ilce` | `"Seyhan"` | `null` | atlama |
| t22 | `oda_sayisi` | `null` | `"2+1"` | uydurma |
| t22 | `metrekare` | `125` | `null` | atlama |
| t22 | `kat` | `2` | `null` | atlama |
| t23 | `esyali` | `null` | `true` | uydurma |
| t24 | `sehir` | `"Tekirdağ"` | `"Çorlu"` | yanlış değer |
| t24 | `ilce` | `"Çorlu"` | `null` | atlama |
| t25 | `isitma` | `"soba"` | `null` | atlama |
| t25 | `kat` | `0` | `1` | yanlış değer |
| t27 | `sehir` | `"Manisa"` | `"Yunusemre"` | yanlış değer |
| t27 | `ilce` | `"Yunusemre"` | `null` | atlama |
| t29 | `sehir` | `null` | `"İstanbul"` | uydurma |
| t29 | `ilce` | `null` | `"Bakırköy"` | uydurma |
| t29 | `oda_sayisi` | `null` | `"3+1"` | uydurma |
| t29 | `kira_tl` | `null` | `55000` | uydurma |
| t29 | `aidat_tl` | `null` | `1200` | uydurma |
| t30 | `oda_sayisi` | `"2+1"` | `null` | atlama |
| t31 | `sehir` | `null` | `"Beyoğlu"` | uydurma |
| t31 | `ilce` | `"Beşiktaş"` | `"Besiktas"` | yanlış değer |
| t31 | `oda_sayisi` | `"1+0"` | `"3+1"` | yanlış değer |
| t32 | `isitma` | `"merkezi"` | `"kombi"` | yanlış değer |
| t33 | `ilce` | `"Başakşehir"` | `null` | atlama |
| t34 | `ilce` | `"Konyaaltı"` | `"Konyaaltında"` | yanlış değer |
| t34 | `metrekare` | `50` | `null` | atlama |
| t35 | `sehir` | `"Muğla"` | `"Fethiye"` | yanlış değer |
| t35 | `ilce` | `"Fethiye"` | `null` | atlama |
| t35 | `metrekare` | `200` | `null` | atlama |

### B: 35 hata

| Örnek | Alan | Beklenen | Tahmin | Hata türü |
|---|---|---|---|---|
| t01 | `ilce` | `"Bornova"` | `"Bornova Kazımdirik Mahallesi"` | yanlış değer |
| t02 | `ilce` | `"Çankaya"` | `"Çankaya BahölĖvler"` | yanlış değer |
| t02 | `isitma` | `"merkezi"` | `"kombi"` | yanlış değer |
| t03 | `sehir` | `null` | `"Eskişehir"` | uydurma |
| t03 | `kat` | `-1` | `0` | yanlış değer |
| t04 | `ilce` | `"Nilüfer"` | `"Nilüfer Görükle"` | yanlış değer |
| t06 | `isitma` | `"soba"` | `null` | atlama |
| t08 | `aidat_tl` | `0` | `null` | atlama |
| t08 | `esyali` | `false` | `true` | yanlış değer |
| t09 | `ilce` | `"İzmit"` | `"İzmit Yenişehir Mahallesi"` | yanlış değer |
| t13 | `sehir` | `null` | `"İstanbul"` | uydurma |
| t15 | `aidat_tl` | `150` | `850` | yanlış değer |
| t16 | `sehir` | `null` | `"İstanbul"` | uydurma |
| t16 | `ilce` | `null` | `"Ataşehir"` | uydurma |
| t16 | `oda_sayisi` | `null` | `"3+1"` | uydurma |
| t16 | `metrekare` | `null` | `140` | uydurma |
| t16 | `kat` | `null` | `8` | uydurma |
| t18 | `aidat_tl` | `0` | `null` | atlama |
| t19 | `sehir` | `"İstanbul"` | `"Kocaeli"` | yanlış değer |
| t21 | `sehir` | `"İstanbul"` | `"Isparta"` | yanlış değer |
| t22 | `oda_sayisi` | `null` | `"2+1"` | uydurma |
| t23 | `kira_tl` | `12500` | `12550` | yanlış değer |
| t23 | `esyali` | `null` | `true` | uydurma |
| t24 | `sehir` | `"Tekirdağ"` | `"Çorum"` | yanlış değer |
| t25 | `aidat_tl` | `0` | `null` | atlama |
| t25 | `isitma` | `"soba"` | `null` | atlama |
| t29 | `sehir` | `null` | `"İstanbul"` | uydurma |
| t29 | `ilce` | `null` | `"Bakırköy"` | uydurma |
| t29 | `oda_sayisi` | `null` | `"80+0"` | uydurma |
| t29 | `kira_tl` | `null` | `55000` | uydurma |
| t29 | `aidat_tl` | `null` | `1200` | uydurma |
| t31 | `sehir` | `null` | `"İstanbul"` | uydurma |
| t31 | `ilce` | `"Beşiktaş"` | `"Besiktas"` | yanlış değer |
| t32 | `aidat_tl` | `0` | `null` | atlama |
| t34 | `ilce` | `"Konyaaltı"` | `"Konyaaltinda"` | yanlış değer |

### C: 32 hata

| Örnek | Alan | Beklenen | Tahmin | Hata türü |
|---|---|---|---|---|
| t01 | `ilce` | `"Bornova"` | `"Bornova Kazımdirik Mahallesi"` | yanlış değer |
| t02 | `ilce` | `"Çankaya"` | `"Çankaya BahölĖvler"` | yanlış değer |
| t02 | `isitma` | `"merkezi"` | `"kombi"` | yanlış değer |
| t03 | `kat` | `-1` | `0` | yanlış değer |
| t04 | `ilce` | `"Nilüfer"` | `"Nilüfer Görükle"` | yanlış değer |
| t06 | `isitma` | `"soba"` | `null` | atlama |
| t08 | `aidat_tl` | `0` | `null` | atlama |
| t08 | `esyali` | `false` | `true` | yanlış değer |
| t09 | `ilce` | `"İzmit"` | `"İzmit Yenişehir Mahallesi"` | yanlış değer |
| t15 | `aidat_tl` | `150` | `850` | yanlış değer |
| t16 | `sehir` | `null` | `"İstanbul"` | uydurma |
| t16 | `ilce` | `null` | `"Ataşehir"` | uydurma |
| t16 | `oda_sayisi` | `null` | `"3+1"` | uydurma |
| t16 | `metrekare` | `null` | `140` | uydurma |
| t16 | `kat` | `null` | `8` | uydurma |
| t18 | `aidat_tl` | `0` | `null` | atlama |
| t19 | `sehir` | `"İstanbul"` | `null` | atlama |
| t21 | `sehir` | `"İstanbul"` | `null` | atlama |
| t22 | `oda_sayisi` | `null` | `"2+1"` | uydurma |
| t23 | `kira_tl` | `12500` | `12550` | yanlış değer |
| t23 | `esyali` | `null` | `true` | uydurma |
| t24 | `sehir` | `"Tekirdağ"` | `null` | atlama |
| t25 | `aidat_tl` | `0` | `null` | atlama |
| t25 | `isitma` | `"soba"` | `null` | atlama |
| t29 | `sehir` | `null` | `"İstanbul"` | uydurma |
| t29 | `ilce` | `null` | `"Bakırköy"` | uydurma |
| t29 | `oda_sayisi` | `null` | `"80+0"` | uydurma |
| t29 | `kira_tl` | `null` | `55000` | uydurma |
| t29 | `aidat_tl` | `null` | `1200` | uydurma |
| t31 | `ilce` | `"Beşiktaş"` | `"Besiktas"` | yanlış değer |
| t32 | `aidat_tl` | `0` | `null` | atlama |
| t34 | `ilce` | `"Konyaaltı"` | `"Konyaaltinda"` | yanlış değer |
