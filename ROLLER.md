# Roller ve iş bölümü

Grubumuz 3 kişidir. Proje belgesine (Bölüm 6) göre R4'ün (Arayüz, MLOps ve etik) işleri üç üye arasında paylaştırıldı; kapsam azaltılmadı. Rol, o işin sorumluluğunu taşımak demektir; işin tamamını tek başına yapmak demek değildir. Her üye sistemin bütün parçalarını açıklayabilecek düzeyde bilir.

| Üye | Birincil rol | R4'ten aldığı pay | Gereksinimler |
|---|---|---|---|
| **Berk Kurt** (grup temsilcisi) | **R1 Veri ve değerlendirme:** veri ve lisansı, test kümesi, regex temel çıkarıcı, değerlendirme betiği, metrik tablosu, hata analizi | Model kartı, KVKK kontrol listesi | G6, G7, G8, G12 |
| **İsmail Eren Abalı** | **R3 Dağıtım (Docker):** Dockerfile'lar, compose, sağlık kontrolleri, hacimler, ağ ve port güvenliği, telefondan erişim, kaynak ölçümü | Testler ve CI, README | G1, G2, G4, G5, G9, G11, G12 |
| **Berkay Kaya** | **R2 LLM ve istem:** model seçimi, sistem istemi, JSON şeması, ret ve hata davranışı, yapılandırma karşılaştırması | Duyarlı web arayüzü, güvenlik vakaları | G3, G5, G7, G10 |

## Planlanan PR'lar (her üye en az 3 PR ve 2 inceleme)

| Üye | PR'lar |
|---|---|
| Berk Kurt | 1) Test kümesi taslağı, etiketleme kuralları, `veri/KAYNAK.md` · 2) Test kümesini 30+ ilana tamamlama ve regex temel çıkarıcı · 3) `degerlendir.py`, `make degerlendir`, `rapor/metrikler.md` · 4) `rapor/hata_analizi.md` · 5) `rapor/model_karti.md` ve `rapor/kvkk.md` |
| İsmail Eren Abalı | 1) `SORUN_GIDERME.md`: kurulum ve çalıştırma sorunları ve çözümleri · 2) Temiz klon testi ve bulunan sorunların düzeltilmesi · 3) Telefondan erişim: README bölümü, güvenlik duvarı ayarı, IP'nin göründüğü kanıt · 4) Bellek sınırıyla 8 GB'lık makine denemesi ve isteğe bağlı GPU yapılandırması · 5) `make olcum` ile son ölçümler, CI'ın genişletilmesi |
| Berkay Kaya | 1) `degerlendirme/guvenlik_vakalari.md`: 6 güvenlik vakası, beklenen ve gerçek davranış · 2) Vakalarda görülen sorunlar için sistem isteminde düzeltme ve vakaların yeniden çalıştırılması · 3) İkinci yapılandırma: az örnekli istem veya başka bir model · 4) Arayüzün 360–430 piksel genişlikte denenmesi ve iyileştirilmesi |

## Çalışma düzeni

- `main` dalına doğrudan commit atılmaz (GitHub dal koruması açık). Her iş ayrı bir dalda yapılır ve en az bir başka üyenin onayıyla PR üzerinden birleştirilir.
- Herkes kendi GitHub hesabından commit atar ve PR açar. Commit'lerde GitHub'ın `noreply` e-posta adresi kullanılır.
- PR açıklaması şablona göre doldurulur: ne değişti, neden, nasıl denendi, yapay zekâ kullanıldıysa ne için.
- Yapay zekâ araçlarının kullanımı `YZ_KULLANIMI.md`'ye yazılır.

## Not (İR-1 dönemi)

Compose iskeleti, Dockerfile'lar ve API'nin ilk sürümü, İR-1'e yetişmesi için grup temsilcisi Berk Kurt tarafından Claude yardımıyla kuruldu (bkz. `YZ_KULLANIMI.md`). Bundan sonraki Docker ve dağıtım işlerinin sorumlusu R3'tür (İsmail Eren), LLM ve istem işlerinin sorumlusu R2'dir (Berkay).
