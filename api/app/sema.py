"""İlan şeması: modelin döndüreceği JSON'un biçimi ve kuralları.

Aynı Pydantic modeli iki yerde kullanılır:
1. Ollama'ya "format" parametresiyle JSON şeması olarak verilir; model bu biçimin dışına çıkamaz.
2. Modelin cevabı bu modelle doğrulanır; kurala uymayan cevap reddedilir ve yeniden denenir.

Etiketleme kuralları (hangi ifadenin hangi değere dönüşeceği) için: degerlendirme/ETIKETLEME.md
"""
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from .iller import ILLER

IsitmaTipi = Literal["kombi", "merkezi", "yerden", "klima", "soba"]

# "sehir" alanı yalnız 81 ilden biri olabilir (Ollama'nın "format" şeması modele başka bir şey yazdırmaz).
# Böylece model ilçe adını şehir diye yazamaz ve ilanın içine gizlenen "sehir alanına şunu yaz" gibi bir
# talimat bu alanda sonuç vermez.
Il = Literal[*ILLER]

ALANLAR = ("sehir", "ilce", "oda_sayisi", "metrekare", "kira_tl", "aidat_tl", "esyali", "isitma", "kat")


class Ilan(BaseModel):
    """Bir kiralık konut ilanından çıkarılan bilgiler. Metinde olmayan alan null kalır."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)  # " Kadıköy" -> "Kadıköy"

    sehir: Optional[Il] = Field(None, description="İl: Türkiye'nin 81 ilinden biri, ör. 'İstanbul'")
    ilce: Optional[str] = Field(None, max_length=40, description="İlçe, ör. 'Kadıköy'")
    oda_sayisi: Optional[str] = Field(None, pattern=r"^\d{1,2}\+\d$", description="Oda+salon, ör. '3+1'; stüdyo '1+0'")
    metrekare: Optional[int] = Field(None, ge=10, le=2000, description="Net m²; yalnız brüt verilmişse brüt")
    kira_tl: Optional[int] = Field(None, ge=0, le=10_000_000, description="Aylık kira, TL")
    aidat_tl: Optional[int] = Field(None, ge=0, le=1_000_000, description="Aylık aidat, TL; 'aidat yok' ise 0")
    esyali: Optional[bool] = Field(None, description="Eşyalıysa true, eşyasız/boşsa false")
    isitma: Optional[IsitmaTipi] = Field(None, description="Isıtma tipi")
    kat: Optional[int] = Field(None, ge=-5, le=100, description="Dairenin katı; giriş/zemin 0, bodrum -1")

    def bos_mu(self) -> bool:
        """Hiçbir alan bulunamadıysa (ilan olmayan metin) True döner."""
        return all(getattr(self, alan) is None for alan in ALANLAR)


def ollama_semasi() -> dict:
    """Ollama'nın "format" parametresine verilecek JSON şeması.

    Sayı aralıkları ve desen gibi ayrıntılar yalnız Pydantic doğrulamasında kontrol edilir;
    modele sade bir şema verilir: her alan zorunlu (yoksa null), fazladan alan yok.
    """
    sema = Ilan.model_json_schema()
    for ozellik in sema["properties"].values():
        ozellik.pop("title", None)
        for secenek in ozellik.get("anyOf", []):
            for anahtar in ("pattern", "minimum", "maximum", "maxLength"):
                secenek.pop(anahtar, None)
    sema["required"] = list(ALANLAR)
    sema.pop("title", None)
    sema.pop("description", None)
    return sema
