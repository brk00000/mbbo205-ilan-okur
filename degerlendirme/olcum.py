"""Kaynak ölçümü (G9): gecikme (p50, p95), token/s ve soğuk ilk istek.

Çalıştırma: make olcum   (araclar konteynerinde; API'ye iç ağdan istek atar)
Çıktı: rapor/olcum.md    (docker stats bölümünü Makefile ekler)

1. Model Ollama'nın belleğinden boşaltılır; ilk istek "soğuk" ölçülür (model yükleme dahil).
2. Ardından test kümesindeki ilanlarla ISTEK_SAYISI (varsayılan 20) istek sırayla gönderilir.
Gecikme, kullanıcının yaşadığı uçtan uca süredir (API'ye istek -> JSON cevap).
"""
import json
import os
import statistics
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx

API_URL = os.environ.get("API_URL", "http://api:8000")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://ollama:11434")
MODEL = os.environ.get("MODEL_ADI", "llama3.2:3b")
ISTEK_SAYISI = int(os.environ.get("ISTEK_SAYISI", "20"))
KOK = Path(__file__).resolve().parent.parent
TEST_KUMESI = KOK / "degerlendirme" / "test_kumesi.jsonl"
CIKTI = KOK / "rapor" / "olcum.md"
TSI = timezone(timedelta(hours=3))  # Türkiye saati (konteynerin saat dilimi UTC)


def ilan_metinleri() -> list[str]:
    satirlar = TEST_KUMESI.read_text(encoding="utf-8").splitlines()
    return [json.loads(s)["metin"] for s in satirlar if s.strip()]


def istek_gonder(metin: str) -> tuple[float, dict]:
    baslangic = time.perf_counter()
    yanit = httpx.post(f"{API_URL}/cikar", json={"metin": metin}, timeout=600)
    sure_ms = (time.perf_counter() - baslangic) * 1000
    yanit.raise_for_status()
    return sure_ms, yanit.json()


def yuzdelik(degerler: list[float], p: int) -> float:
    return statistics.quantiles(degerler, n=100, method="inclusive")[p - 1]


def makine_bilgisi() -> str:
    """Konteynerin gördüğü işlemci ve bellek (Docker Desktop'ta sanal makinenin değerleri)."""
    islemci, bellek_gb = "bilinmiyor", None
    try:
        for satir in Path("/proc/cpuinfo").read_text().splitlines():
            if satir.startswith("model name"):
                islemci = satir.split(":", 1)[1].strip()
                break
        for satir in Path("/proc/meminfo").read_text().splitlines():
            if satir.startswith("MemTotal"):
                bellek_gb = int(satir.split()[1]) / 1024 / 1024
                break
    except OSError:
        pass
    bellek = f"{bellek_gb:.1f} GB" if bellek_gb else "bilinmiyor"
    return f"{islemci}, {os.cpu_count()} mantıksal çekirdek, {bellek} bellek (konteynerin gördüğü)"


def main() -> None:
    metinler = ilan_metinleri()

    # 1) Soğuk istek: modeli bellekten boşalt, ilk isteği ayrı ölç.
    httpx.post(f"{OLLAMA_URL}/api/generate", json={"model": MODEL, "keep_alive": 0}, timeout=120)
    time.sleep(3)
    soguk_ms, soguk = istek_gonder(metinler[0])

    # 2) Sıcak istekler
    sureler, hizlar, denemeler = [], [], []
    for i in range(ISTEK_SAYISI):
        sure_ms, veri = istek_gonder(metinler[i % len(metinler)])
        sureler.append(sure_ms)
        denemeler.append(veri["deneme"])
        if veri["olcum"].get("token_s"):
            hizlar.append(veri["olcum"]["token_s"])
        print(f"{i + 1:2d}/{ISTEK_SAYISI}  {sure_ms / 1000:6.1f} sn  {veri['olcum'].get('token_s')} token/s", flush=True)

    satirlar = [
        "# Kaynak ölçümü",
        "",
        f"- Tarih: {datetime.now(TSI):%Y-%m-%d %H:%M} (TSİ)",
        f"- Model: `{MODEL}` · sıcaklık 0 · seed 42 · num_ctx 4096 · JSON şemalı çıktı",
        f"- Makine: {makine_bilgisi()}",
        f"- İstek sayısı: 1 soğuk + {ISTEK_SAYISI} sıcak (test kümesindeki ilanlar sırayla)",
        "- Gecikme: API'ye istek gönderilmesinden JSON cevabın gelmesine kadar geçen süre",
        "",
        "| Ölçüt | Değer |",
        "|---|---|",
        f"| Soğuk ilk istek | {soguk_ms / 1000:.1f} sn (model yükleme {soguk['olcum']['yukleme_ms'] / 1000:.1f} sn) |",
        f"| p50 gecikme | {yuzdelik(sureler, 50) / 1000:.1f} sn |",
        f"| p95 gecikme | {yuzdelik(sureler, 95) / 1000:.1f} sn |",
        f"| En kısa / en uzun | {min(sureler) / 1000:.1f} / {max(sureler) / 1000:.1f} sn |",
        f"| Üretim hızı (ortalama) | {statistics.mean(hizlar):.1f} token/s |",
        f"| İkinci denemeye kalan istek | {sum(d > 1 for d in denemeler)} / {ISTEK_SAYISI} |",
        "",
        "## docker stats (ölçümden hemen sonra)",
        "",
        "```",
    ]
    # Bellek tablosunu "make olcum" bilgisayarda docker stats ile ekler ve kod bloğunu kapatır.
    CIKTI.parent.mkdir(exist_ok=True)
    CIKTI.write_text("\n".join(satirlar) + "\n", encoding="utf-8")
    print("\n".join(satirlar))


if __name__ == "__main__":
    main()
