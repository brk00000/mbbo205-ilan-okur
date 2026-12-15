"""İlanOkur API'si.

GET  /saglik  -> servis ayakta mı, Ollama'ya ulaşılıyor mu, model indirilmiş mi
POST /cikar   -> {"metin": "..."} alır, ilandan çıkarılan alanları JSON olarak döndürür

Gizlilik (KVKK): Kullanıcının gönderdiği metin hiçbir yere kaydedilmez ve günlüğe yazılmaz.
"""
import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from . import llm

MAKS_KARAKTER = int(os.environ.get("MAKS_KARAKTER", "2000"))

app = FastAPI(title="İlanOkur API", version="0.1.0")


class CikarIstegi(BaseModel):
    metin: str


@app.get("/saglik")
def saglik():
    return {"durum": "ok", "model": llm.MODEL_ADI, **llm.ollama_durumu()}


@app.post("/cikar")
def cikar(istek: CikarIstegi):
    metin = istek.metin.strip()
    if not metin:
        raise HTTPException(status_code=422, detail="Metin boş olamaz. Bir ilan metni yapıştırın.")
    if len(metin) > MAKS_KARAKTER:
        raise HTTPException(
            status_code=413,
            detail=f"Metin çok uzun ({len(metin)} karakter). En çok {MAKS_KARAKTER} karakter gönderebilirsiniz.",
        )
    try:
        sonuc = llm.cikar(metin)
    except llm.CikarimHatasi as hata:
        raise HTTPException(status_code=503, detail=str(hata)) from None

    ilan = sonuc["ilan"]
    bulundu = not ilan.bos_mu()
    return {
        "ilan": ilan.model_dump(),
        "ilan_bulundu": bulundu,
        "mesaj": None if bulundu else "Bu metinde kiralık ilan bilgisi bulunamadı.",
        "model": llm.MODEL_ADI,
        "deneme": sonuc["deneme"],
        "sure_ms": sonuc["sure_ms"],
        "olcum": sonuc["olcum"],
    }
