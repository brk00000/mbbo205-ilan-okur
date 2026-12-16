"""Temel karşılaştırma (baseline): kural ve düzenli ifade (regex) tabanlı çıkarıcı.

LLM kullanmaz; etiketleme kurallarındaki (degerlendirme/ETIKETLEME.md) kalıpları metinde arar.
Değerlendirmede "temel" yapılandırması olarak çalışır (make degerlendir): LLM'li sistemin basit
kurallara göre ne kazandırdığı bu sayede görülür.

- il: 81 ilin listesinden; Türkçe karaktersiz ve ekli yazımlar da tanınır ("sivasta" -> "Sivas")
- ilçe: ilçe listesi yok; "İlçe: X", ilden hemen sonra gelen kelime ya da "X / İl" kalıbı
- oda, metrekare (net öncelikli), kira, aidat, eşya, ısıtma, kat: anahtar kelime ve sayı kalıpları
- kiralık konut ilanı değilse (satılık, dükkân veya iş yeri, "kira" geçmeyen metin): bütün alanlar null

Bilerek basit tutuldu. Bilinen sınırları: il yazmayan ilanda ilçeyi bulamaz, Türkçe karaktersiz
yazılmış ilçe adını düzeltemez ("kadikoy" -> "Kadikoy"), kalıpların dışındaki yazımları kaçırır.
"""
import re
import unicodedata

from app.sema import ALANLAR

ILLER = (
    "Adana", "Adıyaman", "Afyonkarahisar", "Ağrı", "Aksaray", "Amasya", "Ankara", "Antalya",
    "Ardahan", "Artvin", "Aydın", "Balıkesir", "Bartın", "Batman", "Bayburt", "Bilecik", "Bingöl",
    "Bitlis", "Bolu", "Burdur", "Bursa", "Çanakkale", "Çankırı", "Çorum", "Denizli", "Diyarbakır",
    "Düzce", "Edirne", "Elazığ", "Erzincan", "Erzurum", "Eskişehir", "Gaziantep", "Giresun",
    "Gümüşhane", "Hakkari", "Hatay", "Iğdır", "Isparta", "İstanbul", "İzmir", "Kahramanmaraş",
    "Karabük", "Karaman", "Kars", "Kastamonu", "Kayseri", "Kilis", "Kırıkkale", "Kırklareli",
    "Kırşehir", "Kocaeli", "Konya", "Kütahya", "Malatya", "Manisa", "Mardin", "Mersin", "Muğla",
    "Muş", "Nevşehir", "Niğde", "Ordu", "Osmaniye", "Rize", "Sakarya", "Samsun", "Siirt", "Sinop",
    "Sivas", "Şanlıurfa", "Şırnak", "Tekirdağ", "Tokat", "Trabzon", "Tunceli", "Uşak", "Van",
    "Yalova", "Yozgat", "Zonguldak",
)

_TR_ASCII = str.maketrans("çğıöşüâîûÇĞİIÖŞÜÂÎÛ", "cgiosuaiuCGIIOSUAIU")


def katla(metin: str) -> str:
    """Karşılaştırma için Türkçe karakterleri ASCII'ye çevirir, küçük harfe indirir ("Şişli" -> "sisli")."""
    return metin.translate(_TR_ASCII).lower()


_HARF = r"[^\W\d_]"
_KELIME = re.compile(_HARF + "+")
_IL_KATLI = {katla(il): il for il in ILLER}
# İl adından sonra gelebilen ekler: "Ankara'da", "sivasta", "İzmir'in", "Bursa'ya"...
_IL_EKLERI = {"", "da", "de", "ta", "te", "nda", "nde", "dan", "den", "tan", "ten", "ndan", "nden",
              "daki", "deki", "taki", "teki", "in", "nin", "un", "nun", "a", "e", "ya", "ye"}
# İlden sonra gelse de ilçe adı olmayan kelimeler
_ILCE_DEGIL = {"merkez", "merkezde", "merkezinde", "merkezi", "kiralik", "kiraliktir", "satilik",
               "sahibinden", "acil", "site", "sitede", "daire", "ev", "il", "ili", "ilinde", "ilce",
               "ilcesi", "ilcesinde", "mah", "mahalle", "mahallesi", "cad", "caddesi", "sokak", "de", "da"}

_SAYI = {"bir": 1, "iki": 2, "uc": 3, "dort": 4, "bes": 5, "alti": 6, "yedi": 7, "sekiz": 8,
         "dokuz": 9, "on": 10, "yirmi": 20, "otuz": 30, "kirk": 40, "elli": 50, "altmis": 60,
         "yetmis": 70, "seksen": 80, "doksan": 90, "yuz": 100, "bin": 1000}
_BIRLER = "bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz"
_SIRA = {"birinci": 1, "ikinci": 2, "ucuncu": 3, "dorduncu": 4, "besinci": 5, "altinci": 6,
         "yedinci": 7, "sekizinci": 8, "dokuzuncu": 9, "onuncu": 10}

_TUTAR_RAKAM = re.compile(r"\s*[:₺]?\s*(\d{1,3}(?:\.\d{3})+|\d+(?:[.,]\d+)?)(\s*bin\b|\s*k\b)?(\s+\d{3}\b)?")
_TUTAR_YAZI = re.compile(r"\s*:?\s*((?:(?:" + "|".join(_SAYI) + r")\b\s*)+)")
_KIRA_ANAHTAR = re.compile(r"\b(?:aylik\s+kira(?:si)?|kira(?:si)?|aylik|fiyat(?:i)?)\b(?:\s+(?:bedeli|ucreti|tutari))?")
_M2 = r"(?:m²|m2|mt2|metrekare|metre\s*kare)"


def _yazi_sayi(kelimeler: list[str]) -> int:
    """["on", "iki", "bin", "bes", "yuz"] -> 12500"""
    toplam = simdiki = 0
    for kelime in kelimeler:
        deger = _SAYI[kelime]
        if deger == 1000:
            toplam += (simdiki or 1) * 1000
            simdiki = 0
        elif deger == 100:
            simdiki = (simdiki or 1) * 100
        else:
            simdiki += deger
    return toplam + simdiki


def _tutar(k: str, bas: int) -> int | None:
    """k metninde bas konumundan başlayan para tutarını TL olarak okur: "18.500", "22,5 bin", "25k", "on beş bin"."""
    m = _TUTAR_RAKAM.match(k, bas)
    if m:
        sayi, carpan, ek = m.groups()
        if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", sayi):  # binlik ayraçlı: 18.500
            deger = float(sayi.replace(".", ""))
        else:
            deger = float(sayi.replace(",", "."))
        if carpan:
            deger = deger * 1000 + (int(ek) if ek else 0)
        elif deger != int(deger):  # çarpansız ondalık ("12,5") tutar sayılmaz
            return None
        return round(deger)
    m = _TUTAR_YAZI.match(k, bas)
    return _yazi_sayi(m.group(1).split()) if m else None


def _sayi(ifade: str) -> int:
    return int(ifade) if ifade.isdigit() else _SAYI[ifade]


def kiralik_konut_mu(k: str) -> bool:
    if not re.search(r"\bkira", k):
        return False
    if re.search(r"\bsatilik\b", k) and not re.search(r"\bkiralik", k):
        return False
    konut = re.search(r"\b(?:daire|ev|evi|konut|studyo|villa|rezidans|dubleks|apart)\b|\d\s*\+\s*\d|\boda\b", k)
    isyeri = re.search(r"\b(?:dukkan|dukkani|isyeri|is\s+yeri|ofis|buro|depo|magaza|arsa|tarla|plaza)\b", k)
    return not (isyeri and not konut)


def _il_bul(k: str):
    """(il, eşleşme, ekli_mi) döndürür. Ekli: "Ankara'da", "sivasta" (ilden sonra ilçe gelmez)."""
    for m in _KELIME.finditer(k):
        kelime = m.group()
        for kok, il in _IL_KATLI.items():
            if kelime.startswith(kok) and kelime[len(kok):] in _IL_EKLERI:
                ekli = len(kelime) > len(kok) or k[m.end():m.end() + 1] in "'’"
                return il, m, ekli
    return None, None, False


def _ad(kelime: str) -> str:
    """Türkçe büyük harfle başlatır: "çankaya" -> "Çankaya", "izmit" -> "İzmit"."""
    bas = {"i": "İ", "ı": "I"}.get(kelime[0], kelime[0].upper())
    return bas + kelime[1:].replace("I", "ı").replace("İ", "i").lower()


def _konum(metin: str, k: str) -> tuple[str | None, str | None]:
    il, il_m, ekli = _il_bul(k)
    ilce = None
    etiket = re.search(r"\bilce\s*:\s*(" + _HARF + "+)", k)
    if etiket:
        ilce = metin[etiket.start(1):etiket.end(1)]
    elif il_m is not None:
        if not ekli:  # "İzmir Bornova ...": ilden sonraki kelime
            sonra = re.compile(r"\s*[/|,-]?\s*(" + _HARF + "+)").match(k, il_m.end())
            if sonra:
                aday = metin[sonra.start(1):sonra.end(1)]
                sonraki = _KELIME.search(k, sonra.end(1))
                mahalle_adi = sonraki is not None and sonraki.group().startswith("mah")
                kucuk_harfli_metin = not any(c.isupper() for c in metin)
                if (sonra.group(1) not in _ILCE_DEGIL and not mahalle_adi
                        and (aday[0].isupper() or kucuk_harfli_metin)):
                    ilce = aday
        if ilce is None:  # "Kartal / İstanbul"
            once = re.search("(" + _HARF + r"+)\s*/\s*$", k[:il_m.start()])
            if once:
                ilce = metin[once.start(1):once.end(1)]
    return il, (_ad(ilce) if ilce else None)


def _oda(k: str) -> str | None:
    m = re.search(r"(?<![\d.,])(\d{1,2})\s*\+\s*(\d)(?!\d)", k)
    if m:
        return f"{int(m.group(1))}+{m.group(2)}"
    m = re.search(rf"\b(\d{{1,2}}|{_BIRLER})\s+(?:arti|oda)\s+(\d|{_BIRLER})\b", k)
    if m:
        return f"{_sayi(m.group(1))}+{_sayi(m.group(2))}"
    return "1+0" if re.search(r"\bstudyo\b", k) else None


def _metrekare(k: str) -> int | None:
    m = re.search(rf"\bnet\s*:?\s*(\d{{2,4}})\s*{_M2}?", k) or re.search(rf"(?<![\d.,])(\d{{2,4}})\s*{_M2}", k)
    return int(m.group(1)) if m else None


def _kira(k: str) -> int | None:
    for m in _KIRA_ANAHTAR.finditer(k):
        tutar = _tutar(k, m.end())
        if tutar is not None and tutar >= 1000:  # aylık kira 1000 TL'den az olamaz
            return tutar
    return None


def _aidat(k: str) -> int | None:
    if re.search(r"\baidat\w*\s+(?:yok|yoktur)\b|\baidatsiz\b|\baidat\w*\s+(?:kiraya\s+)?dahil", k):
        return 0
    for m in re.finditer(r"\baidat\w*", k):
        tutar = _tutar(k, m.end())
        if tutar is not None:
            return tutar
    m = re.search(r"(?<![\d.,])(\d{1,3}(?:\.\d{3})+|\d+)\s*(?:tl|₺|lira)?\s+aidat", k)  # "250 TL aidat"
    return int(m.group(1).replace(".", "")) if m else None


def _esyali(k: str) -> bool | None:
    if re.search(r"\besyasiz|\besya\s+yok|\besyali\s+degil|\bmobilyasiz|\bmobilya\s+yok|\besyali\s*:\s*hayir", k):
        return False
    if re.search(r"(?<!beyaz )\besyali\b|\bmobilyali\b", k):
        return True
    return None


_ISITMA = (
    ("yerden", r"\byerden\s+isit"),
    ("merkezi", r"\bmerkezi\s+(?:sistem|isitma|isinma|dogalgaz|kalorifer)|\bpay\s*olcer|\b(?:isitma|isinma)\s*:?\s*merkezi"),
    ("kombi", r"\bkombi"),
    ("soba", r"\bsoba"),
    ("klima", r"\bklima"),
)


def _isitma(k: str) -> str | None:
    return next((tur for tur, kalip in _ISITMA if re.search(kalip, k)), None)


def _kat(k: str) -> int | None:
    if re.search(r"\bbodrum\s+kat", k):
        return -1
    if re.search(r"\b(?:yuksek\s+giris|giris\s+kat|zemin\s+kat|bahce\s+kat)", k):
        return 0
    m = (re.search(r"(?<![\d.,+])(\d{1,2})\s*\.\s*kat", k)  # "5. katında"
         or re.search(r"\bkat\s*:?\s*(-?\d{1,2})\b", k))  # "Kat: 4", "kat 1"
    if m:
        return int(m.group(1))
    m = re.search(r"\b(" + "|".join(_SIRA) + r")\s+kat", k)  # "ikinci kat"
    return _SIRA[m.group(1)] if m else None


def cikar(metin: str) -> dict:
    """İlan metninden 9 alanı kurallarla çıkarır; bulunamayan alan None olur."""
    metin = unicodedata.normalize("NFC", metin)
    k = katla(metin)
    if len(k) != len(metin):  # konumlar kaymasın diye (çok nadir karakterlerde)
        metin = k
    if not kiralik_konut_mu(k):
        return dict.fromkeys(ALANLAR)
    sehir, ilce = _konum(metin, k)
    return {
        "sehir": sehir,
        "ilce": ilce,
        "oda_sayisi": _oda(k),
        "metrekare": _metrekare(k),
        "kira_tl": _kira(k),
        "aidat_tl": _aidat(k),
        "esyali": _esyali(k),
        "isitma": _isitma(k),
        "kat": _kat(k),
    }
