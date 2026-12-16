"""Regex temel çıkarıcının ve metrik hesabının testleri (model gerekmez)."""
import pytest

from app.sema import ALANLAR, Ilan
from degerlendirme import degerlendir, regex_temel

BOS = dict.fromkeys(ALANLAR)


def test_il_listesinde_81_il_var():
    assert len(regex_temel.ILLER) == len(set(regex_temel.ILLER)) == 81


@pytest.mark.parametrize(("metin", "alan", "beklenen"), [
    # degerlendirme/ETIKETLEME.md'deki örnekler
    ("Kira 18.500 TL", "kira_tl", 18500),
    ("Kira 28 bin", "kira_tl", 28000),
    ("Kira 22,5 bin TL", "kira_tl", 22500),
    ("Aylık 25k", "kira_tl", 25000),
    ("Kira on beş bin lira", "kira_tl", 15000),
    ("Depozito 60.000 TL, aylık kira 30.000 TL", "kira_tl", 30000),
    ("aidat yok", "aidat_tl", 0),
    ("aidat kiraya dahil", "aidat_tl", 0),
    ("3 artı 1", "oda_sayisi", "3+1"),
    ("3 oda 1 salon", "oda_sayisi", "3+1"),
    ("stüdyo", "oda_sayisi", "1+0"),
    ("Brüt 140, net 125 metrekare", "metrekare", 125),
    ("8 katlı binanın 5. katında", "kat", 5),
    ("bodrum kat", "kat", -1),
    ("yüksek giriş", "kat", 0),
    ("İkinci kat", "kat", 2),
    ("Beyaz eşyalı, mobilya yok", "esyali", False),
    ("Full eşyalı", "esyali", True),
    ("Merkezi doğalgaz, pay ölçer", "isitma", "merkezi"),
    ("Doğalgaz kombili", "isitma", "kombi"),
])
def test_etiketleme_kurallarindaki_ornekler(metin, alan, beklenen):
    sonuc = regex_temel.cikar("Kiralık daire. " + metin)
    assert degerlendir.esit(sonuc[alan], beklenen), (metin, sonuc[alan])


def test_il_ve_ilce():
    sonuc = regex_temel.cikar("Antalya Muratpaşa'da kiralık 2+1 daire")
    assert (sonuc["sehir"], sonuc["ilce"]) == ("Antalya", "Muratpaşa")


def test_turkce_karaktersiz_ve_ekli_il():
    sonuc = regex_temel.cikar("sivasta kiralik 3+1 daire kira 9500 tl")
    assert (sonuc["sehir"], sonuc["ilce"], sonuc["kira_tl"]) == ("Sivas", None, 9500)


@pytest.mark.parametrize("metin", [
    "Sahibinden satılık 3+1 daire, İstanbul Ataşehir. Fiyat 9.500.000 TL.",
    "Kolay bir mercimek çorbası tarifi arıyorum.",
    "Kiralık dükkan, cadde üzerinde 80 m², aylık kira 55.000 TL.",
])
def test_kiralik_konut_ilani_degilse_butun_alanlar_bos(metin):
    assert regex_temel.cikar(metin) == BOS


def test_test_kumesindeki_her_cevap_semaya_uyuyor():
    for ornek in degerlendir.test_kumesini_oku():
        Ilan.model_validate(regex_temel.cikar(ornek["metin"]))


def test_esit_turleri_de_karsilastirir():
    assert degerlendir.esit(None, None)
    assert not degerlendir.esit(0, False)
    assert not degerlendir.esit(0, None)
    assert degerlendir.esit("3+1", "3+1")


def test_metrikler_hata_turlerini_ayirir():
    ornekler = [
        {"id": "a", "grup": "duzgun", "metin": "a", "beklenen": {**BOS, "sehir": "İzmir", "kira_tl": 15000}},
        {"id": "b", "grup": "ilan_degil", "metin": "b", "beklenen": BOS},
        {"id": "c", "grup": "duzgun", "metin": "c", "beklenen": {**BOS, "sehir": "Ankara"}},
        {"id": "d", "grup": "duzgun", "metin": "d", "beklenen": {**BOS, "kat": 2}},
    ]
    sonuclar = [
        # a: kira yanlış, kat uydurulmuş -> 7/9 doğru
        {"id": "a", "metin_ozeti": degerlendir.ozet("a"), "gecerli": True,
         "tahmin": {**BOS, "sehir": "İzmir", "kira_tl": 1500, "kat": 3}},
        # b: ilan olmayan metni ilan sanmış -> şehir uydurma
        {"id": "b", "metin_ozeti": degerlendir.ozet("b"), "gecerli": True, "tahmin": {**BOS, "sehir": "Bursa"}},
        # c: şemaya uymayan cevap -> 0/9
        {"id": "c", "metin_ozeti": degerlendir.ozet("c"), "gecerli": False, "tahmin": None, "hata": "geçersiz"},
        # d: metni sonradan değişmiş örnek -> hesaba katılmaz
        {"id": "d", "metin_ozeti": "eski", "gecerli": True, "tahmin": {**BOS, "kat": 2}},
    ]
    m = degerlendir.metrikleri_hesapla(ornekler, sonuclar)
    assert (m["n"], m["eksik"], m["gecerli"]) == (3, ["d"], 2)
    assert m["dogru_alan"] == 7 + 8 + 0
    assert (m["tur"]["yanlış değer"], m["tur"]["uydurma"], m["tur"]["biçim hatası"]) == (1, 2, 1)
    assert (m["ilan_sanma"], m["gereksiz_ret"], m["tam_dogru"]) == (1, 0, 0)
    assert m["grup"]["duzgun"] == {"n": 2, "dogru_alan": 7}


def test_rapor_tablolari_uretilir():
    ornekler = degerlendir.test_kumesini_oku()
    _, sonuclar = degerlendir.temel_calistir(ornekler)
    rapor = degerlendir.rapor_olustur(ornekler, {"temel": {"bilgi": {}, "sonuclar": sonuclar}})
    assert "## Ana tablo" in rapor and "## Alan bazında doğruluk" in rapor
    assert f"9 alan × {len(ornekler)} örnek" in rapor
