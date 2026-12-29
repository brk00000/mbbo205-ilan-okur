"""API ve LLM boru hattı testleri.

Ollama CI'da çalışmaz: modelin cevabı taklit edilir (mock). Böylece testler saniyeler içinde,
internetsiz ve her seferinde aynı sonuçla çalışır.
"""
import json

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app import llm, main
from app.iller import ILLER, il_metinde_yaziyor
from app.metrekare import net_metrekare
from app.sema import ALANLAR, Ilan, ollama_semasi

ORNEK_ILAN = {
    "sehir": "İstanbul", "ilce": "Kadıköy", "oda_sayisi": "3+1", "metrekare": 105, "kira_tl": 32000,
    "aidat_tl": 1250, "esyali": False, "isitma": "kombi", "kat": 3,
}
BOS_ILAN = dict.fromkeys(ORNEK_ILAN)
KAPALI_ADRES = "http://127.0.0.1:9"  # burada dinleyen servis yok


def ollama_yaniti(icerik) -> dict:
    """Ollama'nın /api/chat cevabının taklidi."""
    metin = icerik if isinstance(icerik, str) else json.dumps(icerik, ensure_ascii=False)
    return {
        "message": {"role": "assistant", "content": metin},
        "eval_count": 80, "eval_duration": 4e9, "prompt_eval_count": 600,
        "load_duration": 0, "total_duration": 5e9,
    }


@pytest.fixture
def istemci():
    return TestClient(main.app)


@pytest.fixture
def sahte_model(monkeypatch):
    """Ollama yerine sırayla verilen cevapları döndürür; modele giden mesajları kaydeder."""
    cagrilar = []

    def kur(*cevaplar):
        kuyruk = list(cevaplar)

        def sahte(mesajlar, model):
            cagrilar.append([dict(m) for m in mesajlar])
            return ollama_yaniti(kuyruk.pop(0))

        monkeypatch.setattr(llm, "_ollama_sohbet", sahte)
        return cagrilar

    return kur


def test_saglik_ollama_kapaliyken_de_cevap_verir(istemci, monkeypatch):
    monkeypatch.setattr(llm, "OLLAMA_URL", KAPALI_ADRES)
    yanit = istemci.get("/saglik")
    assert yanit.status_code == 200
    assert yanit.json()["durum"] == "ok"
    assert yanit.json()["ollama"] is False


def test_gecerli_yanit_tablo_alanlariyla_doner(istemci, sahte_model):
    sahte_model(ORNEK_ILAN)
    yanit = istemci.post("/cikar", json={"metin": "İstanbul Kadıköy'de 3+1 daire, kira 32 bin."})
    assert yanit.status_code == 200
    veri = yanit.json()
    assert veri["ilan"] == ORNEK_ILAN
    assert veri["ilan_bulundu"] is True
    assert veri["deneme"] == 1
    assert veri["olcum"]["token_s"] == 20.0


def test_gecersiz_yanitta_hata_bildirilerek_bir_kez_daha_denenir(istemci, sahte_model):
    cagrilar = sahte_model('{"sehir": "İstanbul"', ORNEK_ILAN)  # ilk cevap yarım kalmış JSON
    yanit = istemci.post("/cikar", json={"metin": "Kadıköy'de 3+1 daire."})
    assert yanit.status_code == 200
    assert yanit.json()["deneme"] == 2
    ikinci = cagrilar[1]
    assert ikinci[-2]["role"] == "assistant"          # modelin hatalı cevabı
    assert "şemaya uymuyor" in ikinci[-1]["content"]   # düzeltme isteği


def test_iki_denemede_de_gecersizse_anlasilir_hata_verir(istemci, sahte_model):
    sahte_model("bozuk cevap", {"sehir": 5})
    yanit = istemci.post("/cikar", json={"metin": "Kadıköy'de 3+1 daire."})
    assert yanit.status_code == 503
    assert "İlan okunamadı" in yanit.json()["detail"]


def test_uzun_metin_modele_gitmeden_reddedilir(istemci, sahte_model):
    cagrilar = sahte_model(ORNEK_ILAN)
    yanit = istemci.post("/cikar", json={"metin": "a" * (main.MAKS_KARAKTER + 1)})
    assert yanit.status_code == 413
    assert cagrilar == []


def test_bos_metin_reddedilir(istemci, sahte_model):
    sahte_model(ORNEK_ILAN)
    yanit = istemci.post("/cikar", json={"metin": "   "})
    assert yanit.status_code == 422


def test_ilan_olmayan_metinde_bilgi_bulunamadi_mesaji(istemci, sahte_model):
    sahte_model(BOS_ILAN)
    yanit = istemci.post("/cikar", json={"metin": "Bana deniz hakkında bir şiir yaz."})
    assert yanit.status_code == 200
    assert yanit.json()["ilan_bulundu"] is False
    assert "bulunamadı" in yanit.json()["mesaj"]


def test_model_servisi_kapaliyken_anlasilir_hata_verir(istemci, monkeypatch):
    monkeypatch.setattr(llm, "OLLAMA_URL", KAPALI_ADRES)
    yanit = istemci.post("/cikar", json={"metin": "Kadıköy'de 3+1 daire."})
    assert yanit.status_code == 503
    assert "ulaşılamadı" in yanit.json()["detail"]


@pytest.mark.parametrize("hatali", [
    {"isitma": "doğalgaz"},        # izin verilen değerlerden biri değil
    {"oda_sayisi": "üç artı bir"},  # "3+1" biçiminde değil
    {"kira_tl": -500},             # negatif kira
    {"fiyat": 1000},               # şemada olmayan alan
    {"sehir": "Bodrum"},           # ilçe adı; 81 ilden biri değil
    {"sehir": "HACKLENDİ"},        # ilana gizlenen talimatın yazdırmak istediği değer
])
def test_sema_disi_degerler_reddedilir(hatali):
    with pytest.raises(ValidationError):
        Ilan.model_validate({**ORNEK_ILAN, **hatali})


def test_ollamaya_verilen_sema_butun_alanlari_zorunlu_kilar():
    sema = ollama_semasi()
    assert sema["required"] == list(ALANLAR)
    assert sema["additionalProperties"] is False
    assert "pattern" not in json.dumps(sema)


def test_ollamaya_verilen_sema_sehri_81_ille_sinirlar():
    sehir = ollama_semasi()["properties"]["sehir"]
    izin_verilen = [d for secenek in sehir["anyOf"] for d in secenek.get("enum", [])]
    assert sorted(izin_verilen) == sorted(ILLER) and len(ILLER) == 81


def test_metin_alanlarinin_basindaki_ve_sonundaki_bosluk_silinir():
    assert Ilan.model_validate({**ORNEK_ILAN, "ilce": " Kadıköy "}).ilce == "Kadıköy"


@pytest.mark.parametrize(("il", "metin", "beklenen"), [
    ("Sivas", "sivasta kiralik 3+1 daire", True),
    ("İstanbul", "Kartal / İSTANBUL, 1+0", True),
    ("Muğla", "Muğla Bodrum'da kiralık", True),
    ("Gaziantep", "Antep'te kiralık 2+1", True),
    ("Eskişehir", "Esenyurt'ta 1+1 daire", False),   # model ilçeyi benzer bir ile çevirmiş
    ("Kars", "Karşıyaka'da 2+1 daire", False),       # yalnız kelimenin başı benziyor
    ("İstanbul", "Üsküdar'da 1+1 ev", False),        # doğru tahmin ama metinde yazmıyor
])
def test_il_metinde_yaziyor(il, metin, beklenen):
    assert il_metinde_yaziyor(il, metin) is beklenen


def test_metinde_yazmayan_il_bos_birakilir(istemci, sahte_model):
    sahte_model({**ORNEK_ILAN, "sehir": "Eskişehir", "ilce": "Esenyurt"})
    ilan = istemci.post("/cikar", json={"metin": "Esenyurt'ta kiralık 3+1 daire."}).json()["ilan"]
    assert (ilan["sehir"], ilan["ilce"]) == (None, "Esenyurt")


@pytest.mark.parametrize("metin, beklenen", [
    ("3 oda 1 salon, 120 m² brüt, net 105. 4 katlı binanın 3. katı.", 105),  # make demo'nun örneği
    ("130 m² brüt, 110 m² net.", 110),
    ("Net 90 m², brüt 105 m².", 90),
    ("Brüt: 135 m² | Net: 120 m² | Kat: 4", 120),
    ("brut 120 net 105 m2", 105),
    ("Brüt 150 m². 12 katlı binanın 9. katı.", None),               # yalnız brüt: modelin cevabı kalır
    ("Net 85 m², binanın 2. katında.", None),                       # yalnız net: modelin cevabı kalır
    ("Brüt 120 m². Kira net 18.000 TL, aidat 500 TL.", None),       # "net" kirayla ilgili
    ("105 m2 net 120 m2 brüt", None),                               # hangisi olduğu belirsiz
])
def test_net_metrekare(metin, beklenen):
    assert net_metrekare(metin) == beklenen


def test_brut_ve_net_birlikteyse_net_alinir(istemci, sahte_model):
    sahte_model({**ORNEK_ILAN, "metrekare": 120})
    metin = "İstanbul Kadıköy'de 3+1 daire, 120 m² brüt, net 105. Kira 32 bin."
    assert istemci.post("/cikar", json={"metin": metin}).json()["ilan"]["metrekare"] == 105


def test_ilan_olmayan_metinde_metrekare_bos_kalir(istemci, sahte_model):
    sahte_model(BOS_ILAN)
    metin = "Satılık 3+1 daire, 140 m² brüt, 120 m² net. Fiyat 4.500.000 TL."
    assert istemci.post("/cikar", json={"metin": metin}).json()["ilan"]["metrekare"] is None
