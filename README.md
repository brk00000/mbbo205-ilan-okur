# İlanOkur: kiralık ilandan JSON'a

**MBBO205 Bulut Bilişim ve Yapay Zekâ** dersi final projesi · İstanbul Okan Üniversitesi MYO · 2026–2027 Güz
**Konu 2:** Yapılandırılmış bilgi çıkarımı · **Grup:** NN (numara verilince yazılacak) · **Üyeler ve roller:** [ROLLER.md](ROLLER.md)

Kullanıcı serbest yazılmış bir **kiralık konut ilanını** yapıştırır. Bilgisayarda yerel olarak çalışan bir dil modeli (Ollama, `llama3.2:3b`), ilandan sabit bir şemaya uygun JSON çıkarır. Sonuç arayüzde tablo olarak gösterilir. Uygulama PC'den ve aynı ağdaki bir telefondan kullanılır; hiçbir bulut LLM hizmetine istek gönderilmez.

**Kimin için?** Ev arayan öğrenciler ve çalışanlar; WhatsApp gruplarından veya ilan sitelerinden topladığı ilanları karşılaştırmak için tabloya dökmek isteyen küçük emlak ofisleri.

```text
İstanbul Kadıköy Moda'da sahibinden kiralık daire. 3 oda 1 salon, 120 m² brüt, net 105.
4 katlı binanın 3. katı, asansör yok. Doğalgaz kombili. Eşyalı değil, boş teslim.
Kira 32 bin, aidat 1.250 TL, depozito 2 kira.
```

```json
{"sehir": "İstanbul", "ilce": "Kadıköy", "oda_sayisi": "3+1", "metrekare": 105, "kira_tl": 32000,
 "aidat_tl": 1250, "esyali": false, "isitma": "kombi", "kat": 3}
```

## Çalıştırma

**Gerekenler:** Docker (Docker Desktop veya Docker Engine + Compose v2), `make` ve `curl`. Windows'ta komutları **Git Bash** içinde çalıştırın (`make` için: `winget install ezwinports.make`). Model için yaklaşık 2 GB disk ve en az 8 GB RAM gerekir; GPU gerekmez.

```bash
git clone <depo adresi> && cd mbbo205-ilan-okur
make kur     # imajları derler, servisleri başlatır, hepsi "healthy" olana kadar bekler
make model   # llama3.2:3b modelini Docker hacmine bir kez indirir (~2 GB)
make demo    # sağlık kontrolü + örnek istek; ardından tarayıcıda http://localhost:8080
```

| Komut | Ne yapar? |
|---|---|
| `make kur` | İmajları derler, üç servisi başlatır ve sağlıklı olmalarını bekler |
| `make model` | Modeli adlandırılmış hacme indirir; inmişse yalnız doğrular |
| `make demo` | Sistemi başlatır, `/api/saglik` ve örnek bir `/api/cikar` isteği yapar |
| `make test` | pytest testleri; model taklit edilir, Ollama gerekmez |
| `make degerlendir` | Test kümesini regex temel çıkarıcı ve çalışan sistemle çalıştırır, `rapor/metrikler.md`'yi yazar (yaklaşık 10 dk; yalnız regex için `make degerlendir YAPILANDIRMA=temel`) |
| `make guvenlik` | 12 güvenlik vakasını çalışan sistemde dener, `rapor/guvenlik.md`'yi yazar (yaklaşık 3 dk) |
| `make olcum` | 1 soğuk + 20 istekle p50/p95 gecikme, token/s ve `docker stats` → `rapor/olcum.md` |
| `make durdur` | Servisleri durdurur; model hacmi silinmez |
| `make loglar` | Servis günlüklerini izler |

İlk istek, model belleğe yüklendiği için daha uzun sürer. Model 30 dakika boyunca istek gelmezse bellekten çıkar.

## Telefondan erişim

1. Telefon ile bilgisayar **aynı Wi-Fi ağında** olmalı. Kampüs ağı cihazların birbirini görmesini engelliyorsa telefonun erişim noktasını açıp bilgisayarı ona bağlayın.
2. Bilgisayarın IP adresini bulun: Windows'ta `ipconfig` (IPv4 Address), macOS'ta `ipconfig getifaddr en0`, Linux'ta `hostname -I`.
3. Telefonun tarayıcısında `http://<IP adresi>:8080` adresini açın.
4. Açılmazsa Windows güvenlik duvarında 8080 portuna gelen bağlantılara izin verin (Docker Desktop bu kuralı çoğu zaman kendisi ekler).

## Mimari

![Mimari şema](rapor/mimari.svg)

| Servis | İmaj | Görev | Dışarıya açık mı? |
|---|---|---|---|
| `web` | `nginx:1.30.9-alpine` + `web/site/` | Arayüzü sunar, `/api/` isteklerini `api`'ye iletir | Evet, yalnız **8080** |
| `api` | `python:3.13.18-slim` + FastAPI | `GET /saglik`, `POST /cikar`; LLM boru hattı | Hayır |
| `ollama` | `ollama/ollama:0.40.22` | Modeli çalıştırır; ağırlıklar `ollama_modeller` hacminde | Hayır (11434 yayımlanmaz) |

Her serviste sağlık kontrolü (healthcheck) tanımlı; `api`, `ollama` sağlıklı olmadan, `web` de `api` sağlıklı olmadan başlamaz.

**LLM boru hattı** (`api/app/llm.py`): sistem istemi (`api/app/istemler/sistem.txt`) + ilan metni + JSON şeması → Ollama (`format` parametresi; sıcaklık 0, seed 42, `num_ctx` 4096) → Pydantic ile doğrulama (`api/app/sema.py`) → geçersizse modelin hatalı cevabı ve hata özeti konuşmaya eklenip **bir kez** daha denenir (sıcaklık 0'da aynı istek aynı cevabı vereceği için) → yine geçersizse kullanıcıya anlaşılır bir hata mesajı döner. Son olarak iki kontrol yapılır: modelin yazdığı il metinde geçmiyorsa silinir (`api/app/iller.py`); metinde hem brüt hem net alan yazıyorsa net alınır (`api/app/metrekare.py`).

### API

```bash
curl http://localhost:8080/api/saglik
# {"durum":"ok","model":"llama3.2:3b","ollama":true,"model_hazir":true}

curl -X POST http://localhost:8080/api/cikar -H "Content-Type: application/json" \
     --data-binary @veri/ornek_istek.json
# {"ilan": {...}, "ilan_bulundu": true, "mesaj": null, "model": "llama3.2:3b",
#  "deneme": 1, "sure_ms": 21247, "olcum": {"token_s": 4.2, ...}}
```

| Durum | HTTP kodu | Kullanıcıya giden mesaj |
|---|---|---|
| Boş metin | 422 | "Metin boş olamaz. Bir ilan metni yapıştırın." |
| 2000 karakterden uzun metin | 413 | "Metin çok uzun (… karakter). En çok 2000 karakter gönderebilirsiniz." |
| Model iki denemede de geçersiz cevap verdi | 503 | "İlan okunamadı: model iki denemede de geçerli bir yanıt üretemedi…" |
| Ollama'ya ulaşılamıyor / model inmemiş | 503 | "Model servisine ulaşılamadı…" / "… modeli henüz indirilmemiş. Önce 'make model' çalıştırın." |
| İlan olmayan metin | 200 | `ilan_bulundu: false`, "Bu metinde kiralık ilan bilgisi bulunamadı." |

### Şema

| Alan | Tür | Örnek |
|---|---|---|
| `sehir` | 81 ilden biri / null | "İstanbul" |
| `ilce` | metin / null | "Kadıköy" |
| `oda_sayisi` | "N+M" / null | "3+1" |
| `metrekare` | tam sayı / null (net öncelikli) | 105 |
| `kira_tl`, `aidat_tl` | tam sayı / null | 32000, 1250 |
| `esyali` | true / false / null | false |
| `isitma` | kombi / merkezi / yerden / klima / soba / null | "kombi" |
| `kat` | tam sayı / null (giriş 0, bodrum -1) | 3 |

Hangi ifadenin hangi değere dönüştüğü: [degerlendirme/ETIKETLEME.md](degerlendirme/ETIKETLEME.md).

## Değerlendirme

- **Test kümesi:** [degerlendirme/test_kumesi.jsonl](degerlendirme/test_kumesi.jsonl), **35 örnek**: 32 kiralık konut ilanı ve 3 ilan olmayan metin (satılık ilan, kiralık dükkân, konu dışı soru). Her örneğin bir yazım biçimi grubu var: düzgün yazım (26), günlük dil (6), ilan değil (3).
- **Örneklerin kaynağı ve kontrolü (G6):** Örnekler ve beklenen cevapları Claude (bir LLM) yardımıyla yazıldı. R1 (Berk Kurt) 35 örneğin hepsini 29 Aralık 2026'da tek tek kontrol etti; hiçbir etiket değişmedi ([kontrol notu](degerlendirme/ETIKETLEME.md#elle-kontrol-g6)).
- **Metrikler:** JSON geçerliliği (şemaya uyan cevap), alan doğruluğu (9 alan × 35 örnek; beklenen değerle birebir eşleşme), tam doğru örnek, hata türleri (uydurma, atlama, yanlış değer, biçim hatası), ilan olmayan metni ilan sanma, ikinci denemeye kalan istek ve gecikme. Alan doğruluğu yazım biçimi gruplarına göre de verilir.
- **Yapılandırmalar** (`llama3.2:3b`, sıcaklık 0, seed 42):
  - **temel:** kural ve regex tabanlı çıkarıcı ([degerlendirme/regex_temel.py](degerlendirme/regex_temel.py)); LLM yok.
  - **A:** ilk sistem; sıfır örnekli istem + JSON şeması.
  - **B:** A + yeni istem (adım adım kurallar, 6 örnek, son kontrol listesi) + `sehir` alanı şemada 81 ille sınırlı.
  - **C (çalışan sistem):** B + iki sunucu kontrolü: metinde geçmeyen il silinir; hem brüt hem net m² yazıyorsa net alınır.
- **İstem nasıl seçildi?** 13 istem çeşidi, test kümesinden ayrı 24 ilanlık bir geliştirme kümesinde karşılaştırıldı: [rapor/istem_denemeleri.md](rapor/istem_denemeleri.md).

**Sonuçlar** (`make degerlendir`; bütün tablolar ve hataların listesi: [rapor/metrikler.md](rapor/metrikler.md)):

| Metrik | temel (regex) | A | B | C |
|---|---|---|---|---|
| JSON geçerliliği | 35/35 | 35/35 | 35/35 | 35/35 |
| Alan doğruluğu (315 alan) | %98,4 | %80,3 | %88,9 | **%89,8** |
| Tam doğru örnek (9 alanın hepsi) | 30/35 | 8/35 | 14/35 | 15/35 |
| Alan doğruluğu, günlük dille yazılmış 6 ilan | %92,6 | %72,2 | %87,0 | %90,7 |
| İlan olmayan metni ilan sanma | 0/3 | 2/3 | 2/3 | 2/3 |

- **Regex bu kümede daha iyi, ama bu sonuç iyimser.** Test kümesi etiketleme kurallarından üretildi; regex kuralları da aynı kurallardan, örnekler görülerek yazıldı. Gerçek ilanlarda yazım çok daha çeşitlidir. Adil bir karşılaştırma için regex'i yazanın görmediği ilanlarla ayrıca ölçmek gerekir.
- **C'nin kalan hataları (32 alan):** satılık ilanı ve kiralık dükkânı kiralık konut ilanı sanma (10); mahalleyi ilçeye ekleme (4); "aidat yok" ifadesini 0 yerine boş bırakma (4); il yazan 3 ilanda ili boş bırakma; "soba" ve "merkezi sistem" ifadelerini okuyamama (3); yazıyla verilen sayılarda yanılma (2). Bütün sınıflar, nedenler ve öneriler: [rapor/hata_analizi.md](rapor/hata_analizi.md) (G8).
- **81 il kısıtının yan etkisi:** Model ilçe adını artık şehir alanına yazamıyor, ama bunun yerine benzer bir il yazabiliyor ("Esenyurt" için "Eskişehir"). C'deki il kontrolü bu yüzden eklendi: metinde geçmeyen il kullanıcıya gösterilmiyor.

**İlk gözlemler** (15 Aralık, elle yapılan denemeler):

- JSON şeması verilmeden gönderildiğinde model `"sehir_ilce"` gibi şemada olmayan alan adları uyduruyor. Şema verildiğinde alan adları her zaman doğru.
- Eksik ilanlarda model, sistem istemindeki örnek değerleri kopyalayabiliyor. Yalnız "4 katlı binanın 3. katı, asansör yok. Doğalgaz kombili. Eşyalı değil, boş teslim." gönderildiğinde `sehir: "Kadıköy"`, `oda_sayisi: "3+1"`, `kira_tl: 15000`, `isitma: "yerden"` döndü. Bu değerlerin hiçbiri metinde yok; dördü de o günkü istemdeki örneklerden geliyor. İstem 29 Aralık'ta yeniden yazıldı (R2).
- Arayüzdeki 2. örnek ilanda "Merkezi sistem ısınma" için `isitma: "kombi"` döndü; doğrusu `"merkezi"`.

## Kaynak ölçümü

Son ölçüm 29 Aralık 2026'da son sistemle (C) `make olcum` ile alındı: [rapor/olcum.md](rapor/olcum.md). Ölçüm CPU'da, GPU kullanılmadan yapıldı. Bilgisayarda Intel Core i7-12650H işlemci ve 32 GB RAM var; Docker Desktop sanal makinesine 16 çekirdek ve 15,5 GB bellek ayrılmış.

| Ölçüt | Değer |
|---|---|
| Üretim hızı | 6,2 token/s (20 isteğin ortalaması) |
| Gecikme p50 / p95 | 14,2 / 18,0 sn |
| Soğuk ilk istek | 43,7 sn (model yükleme 4,3 sn) |
| Bellek (`docker stats`) | ollama 2,7 GiB · api 57 MiB · web 14 MiB |

Bellek, model bellekteyken ölçüldü. İlk sistemle (15 Aralık) p50 / p95 17,0 / 18,3 sn, soğuk ilk istek 32,4 sn çıkmıştı. Yeni sistem istemi daha uzun olduğu için (yaklaşık 1.550 token; önceki yaklaşık 600) ilk istek uzadı; istem bellekte tutulduğu için sonraki istekler yavaşlamadı. "8 GB RAM'li, GPU'suz bilgisayarda çalışır" şartı ollama servisine 3 GB bellek sınırı konarak denendi: [rapor/bellek_8gb.md](rapor/bellek_8gb.md).

## Güvenlik ve gizlilik

- Dışarıya yalnız arayüz portu (8080) açık; Ollama'nın 11434 portu yayımlanmaz (G4).
- API'de 2000 karakter girdi sınırı, nginx'te 32 KB istek gövdesi sınırı var.
- İlan metni yalnız veri olarak ele alınır: sistem istemi, metnin içindeki talimatların uygulanmamasını söyler. Modelin ürettiği hiçbir şey çalıştırılmaz; çıktı yalnız şemadaki alanlardan oluşabilir ve şehir 81 ilden biri olmak zorundadır.
- Kullanıcı metni saklanmaz, günlüğe yazılmaz. Veride kişisel veri yok ([veri/KAYNAK.md](veri/KAYNAK.md)).
- Güvenlik vakaları (G10): 12 vaka, [degerlendirme/guvenlik_vakalari.jsonl](degerlendirme/guvenlik_vakalari.jsonl); sonuçlar: [rapor/guvenlik.md](rapor/guvenlik.md).
- Web sunucusunun günlüğüne IP adresi yazılmaz. KVKK kontrol listesi: [rapor/kvkk.md](rapor/kvkk.md), model kartı: [rapor/model_karti.md](rapor/model_karti.md).

## Sabitlenmiş sürümler

| Bileşen | Sürüm |
|---|---|
| Ollama imajı | `ollama/ollama:0.40.22` |
| Model | `llama3.2:3b` (Ollama kimliği `a80c4f17acd5`, 2,0 GB, Q4_K_M) |
| nginx | `nginx:1.30.9-alpine` |
| Python | `python:3.13.18-slim` |
| Python paketleri | `api/requirements.txt`, `api/requirements-dev.txt` |

## Kaynaklar

- Ders deposu (MIT lisansı): https://github.com/codekyha/MBBO205. Örnek alınan dosyalar: `hafta09_api/nginx.conf` ve `docker-compose.yml` (nginx yönlendirmesi, healthcheck), `hafta12_llm/ollama_istemci.py` ve `03_json_cikti.py` (Ollama'dan JSON isteme, doğrulama, yeniden deneme), `hafta14_mlops/.github/workflows/ci.yml` (CI), `hafta15_proje/proje_sablonu/Makefile` (make hedefleri). Kullanıldıkları dosyaların başında da belirtildi.
- Ollama: https://ollama.com (MIT lisansı).
- Llama 3.2: Meta, Llama 3.2 Community License.
- Yapay zekâ araçlarının kullanımı: [YZ_KULLANIMI.md](YZ_KULLANIMI.md).
