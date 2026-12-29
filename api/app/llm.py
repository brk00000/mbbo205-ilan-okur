"""Ollama ile ilan metninden JSON çıkarımı (LLM boru hattı).

Akış: sistem istemi + ilan metni -> Ollama /api/chat (format = JSON şeması, sıcaklık 0, seed 42)
      -> Pydantic doğrulaması -> geçersizse hatayı modele bildirip bir kez daha deneme
      -> yine geçersizse CikarimHatasi (API bunu kullanıcıya anlaşılır bir mesajla iletir).

Son kontroller (doğrulanan cevap metinle karşılaştırılır):
- Modelin yazdığı il metinde geçmiyorsa sehir boş bırakılır (iller.py). Şema yalnız 81 ile izin verdiği
  için model, il yazmayan bir ilanda "Esenyurt" yerine benzer bir il ("Eskişehir") yazabiliyor.
- Metinde hem brüt hem net alan yazıyorsa metrekare net değer olur (metrekare.py).

Sıcaklık 0 ve sabit seed'de aynı isteği tekrar göndermek aynı cevabı üretir. Bu yüzden ikinci
denemede modelin önceki cevabı ve doğrulama hatası konuşmaya eklenir; girdi değiştiği için
cevap da değişebilir.

Kaynak: JSON isteme, doğrulama ve yeniden deneme yaklaşımı ders deposundaki
hafta12_llm/ollama_istemci.py ve hafta12_llm/03_json_cikti.py örnek alınarak yazıldı
(https://github.com/codekyha/MBBO205, MIT lisansı).
"""
import os
import time
from pathlib import Path

import httpx
from pydantic import ValidationError

from .iller import il_metinde_yaziyor
from .metrekare import net_metrekare
from .sema import Ilan, ollama_semasi

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL_ADI = os.environ.get("MODEL_ADI", "llama3.2:3b")
SECENEKLER = {"temperature": 0, "seed": 42, "num_ctx": 4096}
ZAMAN_ASIMI_SN = 180
SISTEM_ISTEMI = (Path(__file__).parent / "istemler" / "sistem.txt").read_text(encoding="utf-8")


class CikarimHatasi(Exception):
    """Model servisine ulaşılamadı ya da model iki denemede de şemaya uygun yanıt vermedi."""


def _kullanici_mesaji(metin: str) -> str:
    return f"İLAN METNİ:\n<<<\n{metin}\n>>>"


def _ollama_sohbet(mesajlar: list[dict], model: str) -> dict:
    """Ollama'ya tek bir sohbet isteği gönderir; ham JSON yanıtını döndürür."""
    govde = {
        "model": model,
        "messages": mesajlar,
        "format": ollama_semasi(),
        "stream": False,
        "options": SECENEKLER,
    }
    try:
        yanit = httpx.post(f"{OLLAMA_URL}/api/chat", json=govde, timeout=ZAMAN_ASIMI_SN)
    except httpx.HTTPError as hata:
        raise CikarimHatasi("Model servisine ulaşılamadı. Biraz sonra tekrar deneyin.") from hata
    if yanit.status_code == 404:
        raise CikarimHatasi(f"'{model}' modeli henüz indirilmemiş. Önce 'make model' çalıştırın.")
    if yanit.status_code != 200:
        raise CikarimHatasi("Model servisi hata verdi. Biraz sonra tekrar deneyin.")
    return yanit.json()


def _olcum(yanit: dict) -> dict:
    """Ollama'nın döndürdüğü sürelerden (nanosaniye) token/s ve süre bilgisi üretir."""
    uretilen = yanit.get("eval_count", 0)
    uretim_sn = yanit.get("eval_duration", 0) / 1e9
    return {
        "uretilen_token": uretilen,
        "istem_token": yanit.get("prompt_eval_count", 0),
        "token_s": round(uretilen / uretim_sn, 1) if uretim_sn > 0 else None,
        "yukleme_ms": round(yanit.get("load_duration", 0) / 1e6),
        "toplam_ms": round(yanit.get("total_duration", 0) / 1e6),
    }


def cikar(metin: str, model: str = MODEL_ADI, deneme_sayisi: int = 2) -> dict:
    """İlan metninden şemaya uygun bilgileri çıkarır.

    Dönüş: {"ilan": Ilan, "deneme": int, "sure_ms": int, "olcum": dict}
    Hata: CikarimHatasi (mesajı kullanıcıya gösterilebilir).
    """
    mesajlar = [
        {"role": "system", "content": SISTEM_ISTEMI},
        {"role": "user", "content": _kullanici_mesaji(metin)},
    ]
    baslangic = time.perf_counter()
    for deneme in range(1, deneme_sayisi + 1):
        yanit = _ollama_sohbet(mesajlar, model)
        icerik = yanit.get("message", {}).get("content", "")
        try:
            ilan = Ilan.model_validate_json(icerik)
        except ValidationError as hata:
            # Modelin hatalı cevabını ve hatanın özetini konuşmaya ekle, sonra tekrar dene.
            ozet = "; ".join(f"{'.'.join(map(str, h['loc'])) or 'genel'}: {h['msg']}" for h in hata.errors()[:5])
            mesajlar += [
                {"role": "assistant", "content": icerik},
                {"role": "user", "content": f"Cevabın şemaya uymuyor ({ozet}). Aynı ilan için düzeltilmiş JSON'u döndür."},
            ]
            continue
        if ilan.sehir and not il_metinde_yaziyor(ilan.sehir, metin):
            ilan.sehir = None
        if ilan.metrekare is not None:
            ilan.metrekare = net_metrekare(metin) or ilan.metrekare
        return {
            "ilan": ilan,
            "deneme": deneme,
            "sure_ms": round((time.perf_counter() - baslangic) * 1000),
            "olcum": _olcum(yanit),
        }
    raise CikarimHatasi("İlan okunamadı: model iki denemede de geçerli bir yanıt üretemedi. Metni kontrol edip tekrar deneyin.")


def ollama_durumu(model: str = MODEL_ADI) -> dict:
    """Sağlık kontrolü için: Ollama'ya ulaşılıyor mu, model indirilmiş mi?"""
    try:
        yanit = httpx.get(f"{OLLAMA_URL}/api/tags", timeout=3)
        modeller = [m.get("name") for m in yanit.json().get("models", [])]
    except (httpx.HTTPError, ValueError):
        return {"ollama": False, "model_hazir": False}
    return {"ollama": True, "model_hazir": model in modeller}
