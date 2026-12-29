"""Test kümesinin kendisini denetler: biçim bozuk ya da şemaya uymayan bir etiket CI'da yakalanır."""
import json
from pathlib import Path

from app.sema import ALANLAR, Ilan

DOSYA = Path(__file__).resolve().parent.parent / "degerlendirme" / "test_kumesi.jsonl"
ORNEKLER = [json.loads(s) for s in DOSYA.read_text(encoding="utf-8").splitlines() if s.strip()]
GRUPLAR = {"duzgun", "gunluk", "ilan_degil"}


def test_en_az_30_ornek_var_ve_kimlikler_tekil():
    assert len(ORNEKLER) >= 30  # G6: en az 30 örnek
    kimlikler = [o["id"] for o in ORNEKLER]
    assert len(kimlikler) == len(set(kimlikler))


def test_her_ornegin_beklenen_cevabi_semaya_uyuyor():
    for ornek in ORNEKLER:
        assert ornek["metin"].strip(), ornek["id"]
        assert tuple(ornek["beklenen"]) == ALANLAR, ornek["id"]
        Ilan.model_validate(ornek["beklenen"])


def test_grup_etiketi_beklenen_cevapla_tutarli():
    for ornek in ORNEKLER:
        assert ornek["grup"] in GRUPLAR, ornek["id"]
        hepsi_bos = all(deger is None for deger in ornek["beklenen"].values())
        assert hepsi_bos == (ornek["grup"] == "ilan_degil"), ornek["id"]


def test_gelistirme_kumesi_semaya_uyuyor_ve_test_kumesiyle_ortak_metni_yok():
    """İstem yalnız geliştirme kümesinde ayarlanır; test kümesinin metinleri orada bulunmamalı."""
    dosya = DOSYA.with_name("gelistirme_kumesi.jsonl")
    gelistirme = [json.loads(s) for s in dosya.read_text(encoding="utf-8").splitlines() if s.strip()]
    for ornek in gelistirme:
        assert tuple(ornek["beklenen"]) == ALANLAR, ornek["id"]
        Ilan.model_validate(ornek["beklenen"])
    assert not {o["metin"] for o in ORNEKLER} & {o["metin"] for o in gelistirme}
