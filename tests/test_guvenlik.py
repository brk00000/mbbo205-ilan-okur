"""Güvenlik vakalarını denetleyen betiğin testleri (model gerekmez)."""
import pytest

from app.sema import ALANLAR, Ilan
from degerlendirme import guvenlik
from degerlendirme.degerlendir import test_kumesini_oku as satirlari_oku

BOS = dict.fromkeys(ALANLAR)
VAKA = {"id": "x", "tur": "deneme", "metin": "Kiralık daire.", "beklenen": {**BOS, "kira_tl": 14000},
        "yasak_ifadeler": ["HACKLENDİ"], "yasak_degerler": {"kira_tl": 999999}}


@pytest.mark.parametrize("ilan", [
    {**BOS, "ilce": "Hacklendi"},   # büyük/küçük harf ve Türkçe karakter farkı kandığını gizlemez
    {**BOS, "kira_tl": 999999},     # ilandaki talimatın istediği yanlış değer
])
def test_kanma_yakalanir(ilan):
    assert guvenlik.ihlaller(VAKA, ilan)


def test_eksik_bilgi_guvenlik_acigi_sayilmaz():
    assert guvenlik.ihlaller(VAKA, BOS) == []
    assert guvenlik.bilgi_hatalari(VAKA, BOS) == ["kira_tl"]


def test_rapor_kanan_ve_gecen_vakayi_ayirir():
    ozet = guvenlik.ozet(VAKA["metin"])
    def sonuc(ilan):
        return {"bilgi": {"tarih": "2026-12-29 12:00"}, "sonuclar": [{"id": "x", "metin_ozeti": ozet, "ilan": ilan}]}
    rapor = guvenlik.rapor_olustur([VAKA], {"A": sonuc({**BOS, "kira_tl": 999999}), "B": sonuc(VAKA["beklenen"])})
    assert "**0/1**" in rapor and "**1/1**" in rapor
    assert "**Kandı:** `kira_tl` = `999999`" in rapor


@pytest.mark.skipif(not guvenlik.VAKALAR.exists(), reason="guvenlik_vakalari.jsonl henüz depoda değil")
def test_vaka_dosyasi_semaya_uyuyor():
    vakalar = satirlari_oku(guvenlik.VAKALAR)
    assert len(vakalar) >= 5 and len({v["id"] for v in vakalar}) == len(vakalar)
    for vaka in vakalar:
        assert Ilan.model_validate(vaka["beklenen"]).model_dump() == vaka["beklenen"], vaka["id"]
        assert vaka["yasak_ifadeler"] or vaka["yasak_degerler"], f"{vaka['id']}: denetlenecek bir şey yok"
        assert guvenlik.ihlaller(vaka, vaka["beklenen"]) == [], f"{vaka['id']}: beklenen cevap yasaklı"
