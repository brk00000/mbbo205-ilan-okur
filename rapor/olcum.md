# Kaynak ölçümü

- Tarih: 2026-12-29 14:49 (TSİ)
- Model: `llama3.2:3b` · sıcaklık 0 · seed 42 · num_ctx 4096 · JSON şemalı çıktı
- Makine: 12th Gen Intel(R) Core(TM) i7-12650H, 16 mantıksal çekirdek, 15.5 GB bellek (konteynerin gördüğü)
- İstek sayısı: 1 soğuk + 20 sıcak (test kümesindeki ilanlar sırayla)
- Gecikme: API'ye istek gönderilmesinden JSON cevabın gelmesine kadar geçen süre

| Ölçüt | Değer |
|---|---|
| Soğuk ilk istek | 43.7 sn (model yükleme 4.3 sn) |
| p50 gecikme | 14.2 sn |
| p95 gecikme | 18.0 sn |
| En kısa / en uzun | 9.9 / 18.5 sn |
| Üretim hızı (ortalama) | 6.2 token/s |
| İkinci denemeye kalan istek | 0 / 20 |

## docker stats (ölçümden hemen sonra)

```
NAME                 CPU %     MEM USAGE / LIMIT
ilan-okur-web-1      0.00%     13.74MiB / 15.49GiB
ilan-okur-api-1      19.11%    56.55MiB / 15.49GiB
ilan-okur-ollama-1   0.00%     2.738GiB / 15.49GiB
```
