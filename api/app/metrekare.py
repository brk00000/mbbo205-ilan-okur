"""Net m² kontrolü: ilanda hem brüt hem net alan yazıyorsa net değer kullanılır (degerlendirme/ETIKETLEME.md).

Model bu kurala çoğu ilanda uyuyor, ama "120 m² brüt, net 105" yazan örnek ilanda brüt değeri seçti.
Kural açık olduğu için son sözü sunucu söyler; metin belirsizse modelin cevabına dokunulmaz.
"""
import re

from .iller import katla

_SAYI = r"(\d{2,4})(?![.,]?\d)"
# "net 105", "Net: 120 m²". Para ifadeleri sayılmaz: "net 18.000 TL", "net 20 bin".
_NET_ONDE = re.compile(rf"\bnet\s*:?\s*{_SAYI}(?!\s*(?:tl|₺|lira|bin|k\b))")
# "105 m² net"
_NET_SONDA = re.compile(rf"(?<![\d.,]){_SAYI}\s*(?:m²|m2|metrekare)\s*net\b")


def net_metrekare(metin: str) -> int | None:
    """Metinde hem brüt hem net alan yazıyorsa net m²; yoksa ya da hangisi olduğu belirsizse None."""
    metin = katla(metin)
    if "brut" not in metin:
        return None
    adaylar = {int(sayi) for sayi in _NET_ONDE.findall(metin) + _NET_SONDA.findall(metin)}
    net = adaylar.pop() if len(adaylar) == 1 else None
    return net if net and 10 <= net <= 2000 else None
