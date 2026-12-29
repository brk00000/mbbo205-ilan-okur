# Roller ve iş bölümü

Grubumuz 4 kişidir. Üç kişiyle başladığımız için proje belgesine (Bölüm 6) göre R4'ün (Arayüz, MLOps ve etik) işlerini üç üye arasında paylaştırmıştık. Hoca 16 Aralık'ta gruba Buğra Özcan'ı ekledi ve R4 rolü ona devredildi. Güvenlik vakaları, proje belgesinde R2'nin PR'ları arasında da geçtiği için Berkay'da kaldı. Rol, o işin sorumluluğunu taşımak demektir; işin tamamını tek başına yapmak demek değildir. Her üye sistemin bütün parçalarını açıklayabilecek düzeyde bilir.

| Üye | Rol | Gereksinimler |
|---|---|---|
| **Berk Kurt** (grup temsilcisi) | **R1 Veri ve değerlendirme:** veri ve lisansı, test kümesi, regex temel çıkarıcı, değerlendirme betiği, metrik tablosu, hata analizi | G6, G7, G8 |
| **İsmail Eren Abalı** | **R3 Dağıtım (Docker):** Dockerfile'lar, compose, sağlık kontrolleri, hacimler, ağ ve port güvenliği, telefondan erişim, kaynak ölçümü | G1, G2, G4, G5, G9 |
| **Berkay Kaya** | **R2 LLM ve istem:** model seçimi, sistem istemi, JSON şeması, ret ve hata davranışı, yapılandırma karşılaştırması, güvenlik vakaları | G3, G7, G10 |
| **Buğra Özcan** | **R4 Arayüz, MLOps ve etik:** duyarlı web arayüzü, testler ve CI, model kartı, KVKK kontrol listesi, README | G5, G10, G11, G12 |

## Planlanan PR'lar (her üye en az 3 PR ve 2 inceleme)

| Üye | PR'lar |
|---|---|
| Berk Kurt | 1) Test kümesi taslağı, etiketleme kuralları, `veri/KAYNAK.md` · 2) Test kümesini 35 ilana tamamlama, regex temel çıkarıcı, `degerlendir.py`, `make degerlendir`, `rapor/metrikler.md` · 3) Yeni istemin ölçümü (B ve C), şehir alanını 81 ille sınırlama, `make guvenlik`, `rapor/istem_denemeleri.md`, `rapor/hata_analizi.md` |
| İsmail Eren Abalı | 1) `SORUN_GIDERME.md`: kurulum ve çalıştırma sorunları ve çözümleri · 2) `rapor/temiz_klon.md`: temiz klon testi · 3) `rapor/bellek_8gb.md`: bellek sınırıyla 8 GB RAM denemesi |
| Berkay Kaya | 1) `degerlendirme/guvenlik_vakalari.md`: 6 güvenlik vakası, beklenen ve gerçek davranış · 2) `degerlendirme/guvenlik_vakalari.jsonl`: aynı vakalar ve 6 zor vaka, betikle denenebilir biçimde · 3) `api/app/istemler/sistem.txt`: yeni sistem istemi |
| Buğra Özcan | 1) `web/nginx.conf`: web günlüğünden IP adresinin kaldırılması · 2) `rapor/kvkk.md`: KVKK kontrol listesi · 3) `rapor/model_karti.md`: model kartı |

## Çalışma düzeni

- `main` dalına doğrudan commit atılmaz (GitHub dal koruması açık). Her iş ayrı bir dalda yapılır ve en az bir başka üyenin onayıyla PR üzerinden birleştirilir.
- Herkes kendi GitHub hesabından commit atar ve PR açar. Commit'lerde GitHub'ın `noreply` e-posta adresi kullanılır.
- PR açıklaması şablona göre doldurulur: ne değişti, neden, nasıl denendi, yapay zekâ kullanıldıysa ne için.
- Yapay zekâ araçlarının kullanımı `YZ_KULLANIMI.md`'ye yazılır.

## Not (İR-1 dönemi)

Compose iskeleti, Dockerfile'lar, API, arayüz ve testlerin ilk sürümü, İR-1'e yetişmesi için grup temsilcisi Berk Kurt tarafından Claude yardımıyla kuruldu (bkz. `YZ_KULLANIMI.md`). Bundan sonraki işlerin sorumluları yukarıdaki tablodaki gibidir: Docker ve dağıtım R3 (İsmail Eren), LLM ve istem R2 (Berkay), arayüz, testler, CI ve belgeler R4 (Buğra).
