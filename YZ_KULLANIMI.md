# Yapay zekâ araçlarının kullanımı

Proje belgesi (Bölüm 10) kod ve metin yazarken yapay zekâ araçlarının kullanılmasına izin veriyor; hangi aracın hangi dosyada ne amaçla kullanıldığı burada yazılır. Teslim edilen her satırdan grubun tamamı sorumludur.

**Uygulamanın kendisi hiçbir bulut LLM hizmetine istek göndermez** (G3). Model, Docker içindeki Ollama'da, bilgisayarın kendisinde çalışır.

## Kullanılan araç

- **Claude Code** (Anthropic), Claude masaüstü uygulamasında; model: Claude Opus 5.5.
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

Bundan sonraki her PR'da yapay zekâ kullanıldıysa PR açıklamasına ve bu tabloya eklenir.
