"""Test kümesinin kendisini denetler: biçim bozuk ya da şemaya uymayan bir etiket CI'da yakalanır."""
import json
from pathlib import Path

from app.sema import ALANLAR, Ilan

DOSYA = Path(__file__).resolve().parent.parent / "degerlendirme" / "test_kumesi.jsonl"
ORNEKLER = [json.loads(s) for s in DOSYA.read_text(encoding="utf-8").splitlines() if s.strip()]


def test_en_az_15_ornek_var_ve_kimlikler_tekil():
    assert len(ORNEKLER) >= 15
    kimlikler = [o["id"] for o in ORNEKLER]
    assert len(kimlikler) == len(set(kimlikler))


def test_her_ornegin_beklenen_cevabi_semaya_uyuyor():
    for ornek in ORNEKLER:
        assert ornek["metin"].strip(), ornek["id"]
        assert tuple(ornek["beklenen"]) == ALANLAR, ornek["id"]
        Ilan.model_validate(ornek["beklenen"])
