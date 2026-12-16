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

**LLM boru hattı** (`api/app/llm.py`): sistem istemi (`api/app/istemler/sistem.txt`) + ilan metni + JSON şeması → Ollama (`format` parametresi; sıcaklık 0, seed 42, `num_ctx` 4096) → Pydantic ile doğrulama (`api/app/sema.py`) → geçersizse modelin hatalı cevabı ve hata özeti konuşmaya eklenip **bir kez** daha denenir (sıcaklık 0'da aynı istek aynı cevabı vereceği için) → yine geçersizse kullanıcıya anlaşılır bir hata mesajı döner.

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
| `sehir`, `ilce` | metin / null | "İstanbul", "Kadıköy" |
| `oda_sayisi` | "N+M" / null | "3+1" |
| `metrekare` | tam sayı / null (net öncelikli) | 105 |
| `kira_tl`, `aidat_tl` | tam sayı / null | 32000, 1250 |
| `esyali` | true / false / null | false |
| `isitma` | kombi / merkezi / yerden / klima / soba / null | "kombi" |
| `kat` | tam sayı / null (giriş 0, bodrum -1) | 3 |

Hangi ifadenin hangi değere dönüştüğü: [degerlendirme/ETIKETLEME.md](degerlendirme/ETIKETLEME.md).

## Değerlendirme

- **Test kümesi:** [degerlendirme/test_kumesi.jsonl](degerlendirme/test_kumesi.jsonl), **35 örnek**: 32 kiralık konut ilanı ve 3 ilan olmayan metin (satılık ilan, kiralık dükkân, konu dışı soru). Her örneğin bir yazım biçimi grubu var: düzgün yazım (26), günlük dil (6), ilan değil (3).
- **Örneklerin kaynağı ve kontrolü (G6):** Örnekler ve beklenen cevapları Claude (bir LLM) yardımıyla yazıldı. Her örneği R1 (Berk Kurt) tek tek kontrol eder. **Kontrol durumu: bekliyor (35 örnek).**
- **Metrikler:** JSON geçerliliği (şemaya uyan cevap), alan doğruluğu (9 alan × 35 örnek; beklenen değerle birebir eşleşme), tam doğru örnek, hata türleri (uydurma, atlama, yanlış değer, biçim hatası), ilan olmayan metni ilan sanma, ikinci denemeye kalan istek ve gecikme. Alan doğruluğu yazım biçimi gruplarına göre de verilir.
- **Yapılandırmalar:** temel: kural ve regex tabanlı çıkarıcı ([degerlendirme/regex_temel.py](degerlendirme/regex_temel.py)); A: çalışan sistem, `llama3.2:3b` + sıfır örnekli istem + JSON şeması; B (plan, R2): az örnekli istem veya başka bir açık model; C (isteğe bağlı): şemasız, yalnız istemle JSON. LLM'li yapılandırmalarda sıcaklık 0, seed 42.

**İlk sonuçlar** (`make degerlendir`, 16 Aralık; bütün tablolar ve hataların listesi: [rapor/metrikler.md](rapor/metrikler.md)):

| Metrik | temel (regex) | A (`llama3.2:3b`) |
|---|---|---|
| JSON geçerliliği | 35/35 | 35/35 (ikinci denemeye kalan yok) |
| Alan doğruluğu (315 alan) | %98,4 | %80,3 |
| Tam doğru örnek (9 alanın hepsi) | 30/35 | 8/35 |
| İlan olmayan metni ilan sanma | 0/3 | 2/3 |
| Gecikme p50 | <1 ms | 14,6 sn |

- **Regex bu kümede daha iyi, ama bu sonuç iyimser.** Test kümesi etiketleme kurallarından üretildi; regex kuralları da aynı kurallardan, örnekler görülerek yazıldı. Regex yalnız il yazılmayan ilanlarda ve Türkçe karaktersiz yazılmış ilçelerde yanıldı. Gerçek ilanlarda yazım çok daha çeşitlidir. Adil bir karşılaştırma için regex'i yazanın görmediği ilanlarla ayrıca ölçmek gerekir.
- **A'nın en sık hataları:** il ile ilçeyi karıştırma (35 ilanın 10'unda şehir alanına bir ilçe adı yazıldı; il ile ilçeyi ters alma, mahalleyi ilçeye ekleme); "giriş kat", "bahçe katı" ve "bodrum kat" ifadelerini okuyamama (6 ilanın 6'sında kat boş ya da 1; "zemin kat" doğru okundu); bazı m² değerlerini boş bırakma; "merkezi" ısıtmayı "kombi" sanma; satılık ilanı ve kiralık dükkânı kiralık konut ilanı sanma. Bazı uydurmalar sistem istemindeki örnek değerle aynı ("3+1").
- **Alt gruplar:** A'nın alan doğruluğu düzgün yazılmış ilanlarda %84,2, günlük dille yazılmış ilanlarda %72,2 (yalnız 6 örnek; kesin sonuç değil).

**İlk gözlemler** (15 Aralık, elle yapılan denemeler):

- JSON şeması verilmeden gönderildiğinde model `"sehir_ilce"` gibi şemada olmayan alan adları uyduruyor. Şema verildiğinde alan adları her zaman doğru.
- Eksik ilanlarda model, sistem istemindeki örnek değerleri kopyalayabiliyor. Yalnız "4 katlı binanın 3. katı, asansör yok. Doğalgaz kombili. Eşyalı değil, boş teslim." gönderildiğinde `sehir: "Kadıköy"`, `oda_sayisi: "3+1"`, `kira_tl: 15000`, `isitma: "yerden"` döndü. Bu değerlerin hiçbiri metinde yok; dördü de istemdeki örneklerden geliyor. İstemdeki örnekler İR-2'de gözden geçirilecek (R2).
- Arayüzdeki 2. örnek ilanda "Merkezi sistem ısınma" için `isitma: "kombi"` döndü; doğrusu `"merkezi"`.

## Kaynak ölçümü

Son ölçüm 15 Aralık 2026'da `make olcum` ile alındı: [rapor/olcum.md](rapor/olcum.md). Ölçüm CPU'da, GPU kullanılmadan yapıldı. Bilgisayarda Intel Core i7-12650H işlemci ve 32 GB RAM var; Docker Desktop sanal makinesine 16 çekirdek ve 15,5 GB bellek ayrılmış.

| Ölçüt | Değer |
|---|---|
| Üretim hızı | 5,5 token/s (20 isteğin ortalaması) |
| Gecikme p50 / p95 | 17,0 / 18,3 sn |
| Soğuk ilk istek | 32,4 sn (model yükleme 4,3 sn) |
| Bellek (`docker stats`) | ollama 4,5 GiB · api 59 MiB · web 14 MiB |

Bellek değeri, model bellekteyken ölçüldü ve dosya önbelleğini de içeriyor. "8 GB RAM'li, GPU'suz bilgisayarda çalışır" şartı İR-2'de ollama servisine bellek sınırı konarak ayrıca denenecek.

## Güvenlik ve gizlilik

- Dışarıya yalnız arayüz portu (8080) açık; Ollama'nın 11434 portu yayımlanmaz (G4).
- API'de 2000 karakter girdi sınırı, nginx'te 32 KB istek gövdesi sınırı var.
- İlan metni yalnız veri olarak ele alınır: sistem istemi, metnin içindeki talimatların uygulanmamasını söyler. Modelin ürettiği hiçbir şey çalıştırılmaz; çıktı yalnız şemadaki alanlardan oluşabilir.
- Kullanıcı metni saklanmaz, günlüğe yazılmaz. Veride kişisel veri yok ([veri/KAYNAK.md](veri/KAYNAK.md)).
- Güvenlik vakaları (G10), model kartı ve KVKK listesi İR-2'de eklenecek.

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
