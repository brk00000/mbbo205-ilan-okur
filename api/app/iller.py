"""Türkiye'nin 81 ili ve "bu il ilan metninde yazıyor mu?" kontrolü."""
import re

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
# İlanlarda kısa yazılabilen iller ("Antep'te kiralık daire")
KISA_ADLAR = {"Afyonkarahisar": "Afyon", "Gaziantep": "Antep", "Kahramanmaraş": "Maraş", "Şanlıurfa": "Urfa"}

_TR_ASCII = str.maketrans("çğıöşüâîûÇĞİIÖŞÜÂÎÛ", "cgiosuaiuCGIIOSUAIU")
# İl adından sonra gelebilen ekler (Türkçe karaktersiz): İzmir'de, sivasta, Bursa'nın, Ankara'daki...
_EKLER = r"(?:['’]?(?:n?[dt][ae]n?|[dt][ae]ki|n?[iu]n|[ny]?[aeiu]))?"


def katla(metin: str) -> str:
    """Karşılaştırma için Türkçe karakterleri ASCII'ye çevirir, küçük harfe indirir ("Şişli" -> "sisli")."""
    return metin.translate(_TR_ASCII).lower()


def il_metinde_yaziyor(il: str, metin: str) -> bool:
    """İl adı metinde ayrı bir kelime olarak (ekli de olabilir) geçiyor mu?

    "sivasta kiralik" -> Sivas var. "Karşıyaka'da" -> Kars yok (kelimenin yalnız başı benziyor).
    """
    adlar = [il] + ([KISA_ADLAR[il]] if il in KISA_ADLAR else [])
    return any(re.search(rf"\b{katla(ad)}{_EKLER}\b", katla(metin)) for ad in adlar)
