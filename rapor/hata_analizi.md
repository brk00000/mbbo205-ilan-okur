# Hata analizi (G8)

Son sistemin (C) test kümesinde yaptığı bütün hatalar. 35 örnekteki 315 alanın 32'si yanlış; bu hatalar 20 örnekte toplanıyor.

- Kaynak: [metrikler.md](metrikler.md), "C: 32 hata" tablosu; ham cevaplar `degerlendirme/sonuclar/C.json`
- Sorumlu: Berk Kurt (R1) · Tarih: 29 Aralık 2026
- Hata türünü (uydurma, atlama, yanlış değer) `make degerlendir` otomatik atar. Sınıflar ve nedenler elle yazıldı; "olası" denen nedenler ayrıca denenmedi.

## Özet

| # | Hata sınıfı | Genel tür | Alan hatası | Örnekler |
|---|---|---|---|---|
| 1 | Kiralık konut olmayan ilanı konut ilanı sanma | Halüsinasyon | 10 | t16, t29 |
| 2 | Mahalleyi ilçeye ekleme | Yanlış değer | 4 | t01, t02, t04, t09 |
| 3 | "Aidat yok", "aidatsız", "kiraya dahil" ifadesini boş bırakma | Eksik alan | 4 | t08, t18, t25, t32 |
| 4 | Metinde yazan ili boş bırakma | Eksik alan | 3 | t19, t21, t24 |
| 5 | Isıtma türünü okuyamama | Eksik alan (2), yanlış değer (1) | 3 | t06, t25, t02 |
| 6 | Metinde olmayan bilgiyi yazma | Halüsinasyon | 2 | t22, t23 |
| 7 | Yazıyla verilen sayıyı yanlış çevirme | Yanlış değer | 2 | t15, t23 |
| 8 | İlçe adındaki eki ya da eksik Türkçe karakteri düzeltmeme | Yanlış değer | 2 | t31, t34 |
| 9 | "Beyaz eşyalı" ifadesini eşyalı sanma | Yanlış değer | 1 | t08 |
| 10 | Bodrum katı zemin kat sanma | Yanlış değer | 1 | t03 |
| | **Toplam** | halüsinasyon 12 · eksik alan 9 · yanlış değer 11 | **32** | 20 örnek |

Görülmeyen türler: **biçim hatası** 0/35 (cevaplar JSON şemasıyla sınırlı ve Pydantic ile doğrulanıyor; yalnız 1 istek ikinci denemeye kaldı) ve **gereksiz ret** 0/32 (hiçbir kiralık ilan boş döndürülmedi).

## Her sınıftan bir örnek

| # | Metinden | Beklenen | Sistemin cevabı | Neden | Öneri |
|---|---|---|---|---|---|
| 1 | t29: "Kiralık dükkan: İstanbul Bakırköy'de … 80 m² dükkan. Aylık kira 55.000 TL" | Bütün alanlar boş | `kira_tl` 55000, `oda_sayisi` "80+0" | Kural ve benzer bir örnek istemde var; model yine de uymuyor. "80+0" metindeki 80 m²'den geliyor (olası). | Modelden önce "satılık", "dükkân", "ofis" gibi sözcüklere bakan bir ön kontrol |
| 2 | t01: "İzmir Bornova Kazımdirik Mahallesi" | "Bornova" | "Bornova Kazımdirik Mahallesi" | İlçe ve mahalle yan yana yazılınca model ikisini birlikte kopyalıyor (olası). t02'de mahalle adı ayrıca bozuk yazıldı. | İl kontrolüne benzer bir ilçe listesi: yalnız ilçe adını tut |
| 3 | t18: "Aylık 40.000 TL. Aidat yok." | 0 | boş | İstemdeki "metinde yazmayan alan null" kuralı "yok" sözcüğüyle karışıyor olabilir. İlk sistem (A) bu dört ilanda da doğru cevap vermişti. | "Aidat yok", "aidatsız", "dahil" kalıplarını kuralla okumak |
| 4 | t24: "Tekirdağ Çorlu" | "Tekirdağ" | boş | Kesin: model "Çorum" yazdı; metinde geçmediği için sunucu sildi (t19'da "Kocaeli", t21'de "Isparta"). Yanlış il yerine boş alan görünüyor. | Metinde tek bir il adı geçiyorsa onu yazmak |
| 5 | t06: "Sobalı." | "soba" | boş | Kural ve örnek istemde var; model yine de okuyamıyor. A da bu üç ilanda okuyamamıştı. | Isıtma sözcüklerini kuralla okumak |
| 6 | t22: "kiralık geniş daire. 125 m², 2. kat" | boş | "2+1" | Model eksik bilgiyi en sık gördüğü değerle dolduruyor (olası). | Yazılan değerin metinde karşılığı var mı kontrolü |
| 7 | t15: "aidat yüz elli lira" | 150 | 850 | 3 milyar parametreli küçük model yazıyla verilen sayılarda zorlanıyor (olası). | Yazıyla verilen sayıları modelden önce rakama çevirmek |
| 8 | t34: "antalya konyaaltinda denize 5 dk" | "Konyaaltı" | "Konyaaltinda" | Metin küçük harfle ve Türkçe karaktersiz; model sözcüğü ekiyle kopyalıyor. | İlçe listesiyle, Türkçe karakter farkını yok sayarak eşleştirmek |
| 9 | t08: "Beyaz eşyalı (buzdolabı, çamaşır makinesi), mobilya yok" | false | true | "Beyaz eşyalı" ifadesinin içinde "eşyalı" geçiyor (olası). | İsteme "beyaz eşya mobilya değildir" kuralı |
| 10 | t03: "1+1 bodrum kat daire" | -1 | 0 | "Zemin", "giriş" (0) ile "bodrum" (-1) karışıyor (olası). | "Bodrum" sözcüğünü kuralla okumak |

## İlk sistemden (A) son sisteme (C) ne değişti?

39 alan düzeldi, 9 alan bozuldu; doğru alan sayısı 253'ten 283'e çıktı.

| Alan | Düzelen | Bozulan |
|---|---|---|
| `sehir` | 7 | 1 |
| `ilce` | 10 | 3 |
| `oda_sayisi` | 2 | 0 |
| `metrekare` | 6 | 0 |
| `kira_tl` | 1 | 1 |
| `aidat_tl` | 0 | 4 |
| `esyali` | 2 | 0 |
| `isitma` | 3 | 0 |
| `kat` | 8 | 0 |

Yeni istem kat, ilçe ve şehirde belirgin biçimde daha iyi; aidatta ise daha kötü. Sınıf 3 bu yüzden ortaya çıktı.

## Hangi hatalar daha riskli?

- **En riskli:** sınıf 1, 6 ve 7. Yanlış bilgi doğru gibi görünüyor: satılık ev kiralık ilan gibi listeleniyor ya da aidat 150 yerine 850 TL yazıyor.
- **Daha az riskli:** sınıf 3, 4 ve 5'teki boş alanlar. Arayüz bu alanda "—" gösteriyor; kullanıcı ilana bakması gerektiğini anlıyor.
- Bu yüzden sistem, sonucun ilanla karşılaştırılması gereken bir yardımcı olarak sunuluyor.

## Sonraki adım

1. **Kural ve modeli birlikte kullanmak.** Son sistem bunu iki yerde yapıyor: metinde geçmeyen ili siliyor, brüt ile net birlikte yazıyorsa neti alıyor. Kural tabanlı temel çıkarıcı bu 32 alanın 30'unda doğru cevap veriyor. "Aidat yok", "soba", "bodrum" ve yazıyla verilen sayılar gibi açık kalıpları kurallar, serbest yazılmış kısımları model okuyabilir. Kurallar bu ilanlar görülerek yazıldığı için gerçek kazanç daha küçük olabilir.
2. **İlan türüne önce bakmak.** Hataların yaklaşık üçte biri (10/32) yalnız iki ilandan geliyor.
3. **İlçe listesi eklemek.** Sınıf 2 ve 8'deki 6 hatayı hedefler.

Bu üç öneri uygulanmadı. Hatalar test kümesinde görüldü; bunları düzeltip yine aynı kümede ölçmek sonucu olduğundan iyi gösterir. Önce yeni ilanlar yazılmalı, değişiklikler onlarla ölçülmeli.
