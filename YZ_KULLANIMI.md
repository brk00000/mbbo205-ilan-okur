# Yapay zekâ araçlarının kullanımı

Proje belgesi (Bölüm 10) kod ve metin yazarken yapay zekâ araçlarının kullanılmasına izin veriyor; hangi aracın hangi dosyada ne amaçla kullanıldığı burada yazılır. Teslim edilen her satırdan grubun tamamı sorumludur.

**Uygulamanın kendisi hiçbir bulut LLM hizmetine istek göndermez** (G3). Model, Docker içindeki Ollama'da, bilgisayarın kendisinde çalışır.

## Kullanılan araç

- **Claude Code** (Anthropic), Claude masaüstü uygulamasında; model: Claude Opus 5.5 (Aralık ortası) ve Claude Opus 5.6 (29 Aralık).
- Kullanan: Berk Kurt, kendi bilgisayarında. Claude dosyaları yazdı, komutları çalıştırdı ve sonuçları denetledi; kararlar ve yönlendirme Berk'e aitti.

## Dosya dosya kullanım (İR-1 dönemi, 15 Aralık 2026)

| Dosya | Claude ne yaptı? | Nasıl denetlendi? |
|---|---|---|
| `docker-compose.yml`, `api/Dockerfile`, `web/Dockerfile`, `web/nginx.conf`, `Makefile` | İlk sürümü yazdı (ders deposundaki hafta09, hafta14 ve hafta15 örnekleri temel alındı) | `make kur`, `make demo`, `make test`, `make olcum` çalıştırıldı; üç servis `healthy` |
| `api/app/sema.py`, `api/app/llm.py`, `api/app/main.py`, `api/app/istemler/sistem.txt` | Şemayı, LLM boru hattını (JSON şeması, doğrulama, yeniden deneme), uç noktaları ve sistem istemini yazdı | 13 pytest testi ve gerçek modelle istekler |
| `web/site/` | Arayüzün ilk sürümünü yazdı | Tarayıcıda örnek ilanlarla denendi |
| `tests/`, `.github/workflows/ci.yml` | Testleri ve CI iş akışını yazdı | `make test`: 15 test geçti |
| `degerlendirme/olcum.py` | Ölçüm betiğini yazdı | `make olcum` çıktısı: `rapor/olcum.md` |
| `degerlendirme/test_kumesi.jsonl` | 20 sentetik ilanı ve beklenen cevaplarını yazdı | Şemaya uygunluğu testle denetleniyor; içeriğin tek tek insan kontrolü README'de belirtilir (G6) |
| `degerlendirme/ETIKETLEME.md`, `veri/KAYNAK.md`, `README.md`, `ROLLER.md`, bu dosya | Taslakları yazdı | Grupça okunup gerektiğinde düzeltilecek |
| `rapor/mimari.svg`, `rapor/mimari.png` | Mimari şemayı çizdi | Görüntü açılıp compose dosyasıyla karşılaştırıldı |
| `rapor/ekran/` | Arayüzün ekran görüntüsünü Chrome ile otomatik aldı; `docker compose ps` ve `/saglik` komutlarının çıktısını görüntüye dönüştürdü (ham çıktı aynı klasörde `.txt` olarak duruyor) | Görüntüler açılıp kontrol edildi |
| `SORUN_GIDERME.md` (R3) | Metni yazdı; komutları ve hata mesajlarını `Makefile`, `docker-compose.yml` ve API kodundan aldı | Hata mesajları koddaki metinlerle karşılaştırıldı; "Docker Desktop açık değil" hatası bu bilgisayarda görüldü |
| `degerlendirme/guvenlik_vakalari.md` (R2) | 6 vakayı yazdı, çalışan sisteme gönderdi ve gerçek yanıtları tabloya olduğu gibi yazdı | Ham yanıtlar dosyanın sonunda; vakalar çalışan sistemde yeniden denenebilir |
| İR-1 raporu (`IR1_GrupNN.pdf`, depoda değil) | Taslağı yazdı | Berk okuyup yükleyecek |

`SORUN_GIDERME.md` ve `degerlendirme/guvenlik_vakalari.md` dosyalarını ilgili üyeler kendi PR'larıyla ekler; yapay zekâ kullanımı o PR'ların açıklamasında da yazılır.

## Dosya dosya kullanım (İR-2 dönemi)

| Dosya | Claude ne yaptı? | Nasıl denetlendi? |
|---|---|---|
| `degerlendirme/test_kumesi.jsonl` (t21–t35 ve `grup` alanı, R1) | 15 yeni sentetik ilanı ve beklenen cevaplarını yazdı; 35 örneğin hepsine yazım biçimi grubunu ekledi (16 Aralık) | Şemaya ve grup etiketine uygunluk testle denetleniyor; içeriğin insan kontrolü README'de belirtilir (G6) |
| `degerlendirme/ETIKETLEME.md` (R1) | Yeni örneklerin gerektirdiği açıklamaları ("aidatsız" → 0, villada "iki katlı" → null gibi) ve `grup` alanını ekledi | Kurallar test kümesiyle karşılaştırıldı; grupça okunacak |
| `degerlendirme/regex_temel.py`, `degerlendirme/degerlendir.py`, `Makefile` (`degerlendir` hedefi), `tests/` (R1) | Regex temel çıkarıcıyı, değerlendirme betiğini ve 31 yeni testi yazdı | `make test`: 46 test geçti; `make degerlendir` çalıştırıldı |
| `rapor/metrikler.md`, `degerlendirme/sonuclar/` (R1) | Elle yazılmadı: `make degerlendir` çıktısıdır | Tahminler çalışan sistemden alındı; tablo betikle üretildi |
| `README.md`, `veri/KAYNAK.md`, `ROLLER.md`, bu dosya | Değerlendirme bölümlerini güncelledi | Grupça okunacak |

Not: Regex temel çıkarıcıyı, test kümesini yazan Claude örnekleri görerek yazdı. Bu yüzden temelin bu kümedeki sonucu iyimserdir (bkz. `rapor/metrikler.md`, "Okurken dikkat").

## Dosya dosya kullanım (final dönemi, 29 Aralık 2026)

| Dosya | Claude ne yaptı? | Nasıl denetlendi? |
|---|---|---|
| `api/app/istemler/sistem.txt` (R2) | Sistem istemini yeniden yazdı; 13 çeşidi geliştirme kümesinde karşılaştırdı | `rapor/istem_denemeleri.md`; seçilen istem test kümesinde bir kez ölçüldü |
| `degerlendirme/gelistirme_kumesi.jsonl` | 24 sentetik geliştirme ilanını ve beklenen cevaplarını yazdı | Şemaya uygunluğu ve test kümesiyle ortak metin olmadığı testle denetleniyor |
| `api/app/iller.py`, `api/app/metrekare.py`, `api/app/sema.py`, `api/app/llm.py` | Şehri 81 ille sınırladı; metinde geçmeyen ili silen ve net m²'yi seçen iki kontrolü yazdı | `make test`; test kümesi ölçümü (B ve C) |
| `degerlendirme/guvenlik_vakalari.jsonl` (R2), `degerlendirme/guvenlik.py` | 6 vakayı JSONL biçimine çevirdi, 6 zor vaka ve `make guvenlik` betiğini yazdı | Vakalar çalışan sistemde denendi: `rapor/guvenlik.md` |
| `rapor/hata_analizi.md` (R1) | Son sistemin 32 hatasını sınıflandırdı, neden ve önerileri yazdı | Sınıflar ham cevaplarla betikle karşılaştırıldı: 32 hatanın her biri tam bir sınıfta |
| `degerlendirme/test_kumesi.jsonl` | Kontrol sayfasını hazırladı; örnekleri değiştirmedi | Berk 35 örneğin beklenen cevabını tek tek kontrol etti (29 Aralık) |
| `web/nginx.conf` (R4) | Günlükten IP adresini ve tarayıcı bilgisini çıkardı | nginx yeni ayarla başlatılıp günlüğe bakıldı |
| `rapor/kvkk.md`, `rapor/model_karti.md` (R4) | Metinleri yazdı | Depo geçmişi, günlükler ve ölçüm sonuçlarıyla karşılaştırıldı |
| `rapor/temiz_klon.md`, `rapor/bellek_8gb.md` (R3) | Denemeleri Berk'in bilgisayarında yaptı (16 Aralık), metinleri yazdı | Çıktılar deneme kaydından alındı |
| Sunum slaytları ve videosu (depoda değil) | Slaytları ve videoda okunacak metinleri hazırladı; ekran kaydıyla sesleri birleştiren betiği yazdı | Slaytlardaki sayılar `rapor/` dosyalarıyla karşılaştırıldı |

Berk'in hesabından 29 Aralık'tan sonra yapılan PR incelemeleri ve birleştirmeler, Berk'in isteğiyle Claude yardımıyla yapıldı.

R2, R3 ve R4'ün dosyalarını ilgili üyeler kendi PR'larıyla ekler; yapay zekâ kullanımı o PR'ların açıklamasında da yazılır.

Bundan sonraki her PR'da yapay zekâ kullanıldıysa PR açıklamasına ve bu tabloya eklenir.
