"""Değerlendirme (G7): test kümesini yapılandırmalarla çalıştırır, metrikleri rapor/metrikler.md'ye yazar.

Çalıştırma (araclar konteynerinde):
  make degerlendir                      temel + C (C, 35 ilanda yaklaşık 10 dakika sürer)
  make degerlendir YAPILANDIRMA=temel   yalnız regex temel çıkarıcı (birkaç saniye; model gerekmez)
  make degerlendir YAPILANDIRMA=D       istem ya da model değiştirildikten sonra, yeni bir adla

Yapılandırmalar:
  temel  Kural ve regex tabanlı çıkarıcı (degerlendirme/regex_temel.py); LLM yok.
  A, B…  Çalışan sistemin API'si (POST /cikar). Son sistem C'dir; A ve B önceki hâlleridir. Sistemi
         değiştiren kişi, eski sonuç silinmesin diye yeni bir ad kullanır ve ACIKLAMALAR'a ekler.

Her yapılandırmanın ham tahminleri degerlendirme/sonuclar/<ad>.json dosyasına yazılır.
rapor/metrikler.md bu klasördeki bütün sonuçlardan yeniden üretilir; böylece yeni bir yapılandırma
eskilerin üzerine yazılmadan aynı tabloya eklenir. Test kümesindeki bir ilanın metni sonradan
değişirse o ilanın eski tahmini kullanılmaz ve raporda uyarı çıkar.

Karşılaştırma: her alan beklenen değerle birebir karşılaştırılır. Şemaya uymayan (geçersiz)
cevabın 9 alanı da yanlış sayılır.
"""
import hashlib
import json
import os
import statistics
import sys
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
from pydantic import ValidationError

from app.llm import SECENEKLER
from app.sema import ALANLAR, Ilan
from degerlendirme import regex_temel

API_URL = os.environ.get("API_URL", "http://api:8000")
KOK = Path(__file__).resolve().parent.parent
TEST_KUMESI = KOK / "degerlendirme" / "test_kumesi.jsonl"
SONUCLAR = KOK / "degerlendirme" / "sonuclar"
CIKTI = KOK / "rapor" / "metrikler.md"
TSI = timezone(timedelta(hours=3))  # Türkiye saati (konteynerin saat dilimi UTC)

ACIKLAMALAR = {
    "temel": "Kural ve regex tabanlı çıkarıcı (`degerlendirme/regex_temel.py`); LLM yok",
    "A": "İlk sistem (Aralık ortası): sıfır örnekli sistem istemi + JSON şeması + geçersiz cevapta 1 yeniden deneme",
    "B": "A + yeni sistem istemi (adım adım kurallar, 6 örnek, son kontrol listesi) + şemada `sehir` 81 ille sınırlı",
    "C": "B + iki sunucu kontrolü: metinde geçmeyen il silinir; hem brüt hem net m² yazıyorsa net alınır (son sistem)",
}
GRUPLAR = {
    "duzgun": "Düzgün yazılmış ilan",
    "gunluk": "Günlük dil (küçük harf, kısaltma, Türkçe karakter eksik)",
    "ilan_degil": "Kiralık konut ilanı değil",
}
ALAN_HATALARI = (
    ("uydurma", "Uydurma: boş olması gerekirken değer yazma"),
    ("atlama", "Atlama: metinde olan değeri boş bırakma"),
    ("yanlış değer", "Yanlış değer"),
)


# ---------------------------------------------------------------- yardımcılar

def test_kumesini_oku(yol: Path = TEST_KUMESI) -> list[dict]:
    return [json.loads(s) for s in yol.read_text(encoding="utf-8").splitlines() if s.strip()]


def ozet(metin: str) -> str:
    """İlan metninin kısa parmak izi: metin değişirse eski tahmin kullanılmasın diye."""
    return hashlib.sha1(metin.encode("utf-8")).hexdigest()[:12]


def esit(a, b) -> bool:
    """Birebir karşılaştırma: türler de aynı olmalı (0 ile false, 1 ile true eşit sayılmaz)."""
    if a is None or b is None:
        return a is b
    return type(a) is type(b) and a == b


def bos_mu(ilan: dict) -> bool:
    return all(ilan[alan] is None for alan in ALANLAR)


def alan_hatasi(beklenen, tahmin) -> str | None:
    if esit(beklenen, tahmin):
        return None
    if beklenen is None:
        return "uydurma"
    if tahmin is None:
        return "atlama"
    return "yanlış değer"


def yuzde(pay: float, payda: float) -> str:
    return f"%{100 * pay / payda:.1f}".replace(".", ",") if payda else "—"


def saniye(ms: float) -> str:
    return "<1 ms" if ms < 1 else f"{ms / 1000:.1f} sn".replace(".", ",")


def goster(deger) -> str:
    return "`" + json.dumps(deger, ensure_ascii=False) + "`"


# ---------------------------------------------------------------- metrikler

def metrikleri_hesapla(ornekler: list[dict], sonuclar: list[dict]) -> dict:
    """Bir yapılandırmanın tahminlerini beklenen cevaplarla karşılaştırır."""
    tahminler = {s["id"]: s for s in sonuclar}
    m = {"n": 0, "eksik": [], "gecerli": 0, "dogru_alan": 0, "tam_dogru": 0, "ilan_n": 0, "ilan_degil_n": 0,
         "ilan_sanma": 0, "gereksiz_ret": 0, "ikinci_deneme": 0, "sureler": [],
         "alan": dict.fromkeys(ALANLAR, 0), "tur": Counter(), "grup": {}, "hatalar": []}
    for ornek in ornekler:
        s = tahminler.get(ornek["id"])
        if s is None or s.get("metin_ozeti") != ozet(ornek["metin"]):
            m["eksik"].append(ornek["id"])
            continue
        m["n"] += 1
        beklenen = ornek["beklenen"]
        ilan_degil = bos_mu(beklenen)
        m["ilan_degil_n" if ilan_degil else "ilan_n"] += 1
        grup = m["grup"].setdefault(ornek.get("grup", "—"), {"n": 0, "dogru_alan": 0})
        grup["n"] += 1
        if s.get("sure_ms") is not None:
            m["sureler"].append(s["sure_ms"])
        if (s.get("deneme") or 1) > 1:
            m["ikinci_deneme"] += 1
        if not s["gecerli"]:
            m["tur"]["biçim hatası"] += 1
            m["hatalar"].append({"id": ornek["id"], "alan": "(hepsi)", "beklenen": None, "tahmin": None,
                                 "tur": "biçim hatası", "aciklama": s.get("hata")})
            continue
        m["gecerli"] += 1
        tahmin = s["tahmin"]
        if ilan_degil and not bos_mu(tahmin):
            m["ilan_sanma"] += 1
        if not ilan_degil and bos_mu(tahmin):
            m["gereksiz_ret"] += 1
        dogru = 0
        for alan in ALANLAR:
            tur = alan_hatasi(beklenen[alan], tahmin[alan])
            if tur is None:
                dogru += 1
                m["alan"][alan] += 1
            else:
                m["tur"][tur] += 1
                m["hatalar"].append({"id": ornek["id"], "alan": alan, "beklenen": beklenen[alan],
                                     "tahmin": tahmin[alan], "tur": tur})
        m["dogru_alan"] += dogru
        grup["dogru_alan"] += dogru
        m["tam_dogru"] += dogru == len(ALANLAR)
    return m


# ---------------------------------------------------------------- çalıştırma

def temel_calistir(ornekler: list[dict]) -> tuple[dict, list[dict]]:
    sonuclar = []
    for ornek in ornekler:
        baslangic = time.perf_counter()
        tahmin = regex_temel.cikar(ornek["metin"])
        sure_ms = (time.perf_counter() - baslangic) * 1000
        kayit = {"id": ornek["id"], "metin_ozeti": ozet(ornek["metin"]), "sure_ms": round(sure_ms, 3)}
        try:
            kayit |= {"gecerli": True, "tahmin": Ilan.model_validate(tahmin).model_dump(), "hata": None}
        except ValidationError as hata:
            kayit |= {"gecerli": False, "tahmin": None, "hata": f"şemaya uymuyor ({hata.error_count()} hata)"}
        sonuclar.append(kayit)
    return {"model": "—", "ayarlar": "—"}, sonuclar


def api_calistir(ornekler: list[dict]) -> tuple[dict, list[dict]]:
    try:
        saglik = httpx.get(f"{API_URL}/saglik", timeout=10).json()
    except httpx.HTTPError as hata:
        sys.exit(f"API'ye ulaşılamadı ({API_URL}): {hata}\nÖnce 'make kur' ve 'make model' çalıştırın.")
    if not saglik.get("model_hazir"):
        sys.exit("Model hazır değil. Önce 'make model' çalıştırın.")
    sonuclar = []
    for sira, ornek in enumerate(ornekler, 1):
        baslangic = time.perf_counter()
        yanit = httpx.post(f"{API_URL}/cikar", json={"metin": ornek["metin"]}, timeout=600)
        sure_ms = (time.perf_counter() - baslangic) * 1000
        kayit = {"id": ornek["id"], "metin_ozeti": ozet(ornek["metin"]), "sure_ms": round(sure_ms)}
        if yanit.status_code == 200:
            veri = yanit.json()
            kayit |= {"gecerli": True, "tahmin": veri["ilan"], "deneme": veri["deneme"],
                      "token_s": veri["olcum"].get("token_s"), "hata": None}
        elif yanit.status_code == 503 and "geçerli bir yanıt" in yanit.json().get("detail", ""):
            # Model iki denemede de şemaya uyan JSON üretemedi: biçim hatası olarak sayılır.
            kayit |= {"gecerli": False, "tahmin": None, "deneme": 2, "token_s": None, "hata": yanit.json()["detail"]}
        else:
            sys.exit(f"{ornek['id']}: API {yanit.status_code} döndürdü, değerlendirme durduruldu: {yanit.text[:300]}")
        sonuclar.append(kayit)
        durum = "geçerli" if kayit["gecerli"] else "GEÇERSİZ"
        print(f"{sira:2d}/{len(ornekler)}  {ornek['id']}  {sure_ms / 1000:5.1f} sn  {durum}", flush=True)
    ayarlar = f"sıcaklık {SECENEKLER['temperature']} · seed {SECENEKLER['seed']} · num_ctx {SECENEKLER['num_ctx']}"
    return {"model": saglik.get("model", "?"), "ayarlar": ayarlar}, sonuclar


def kaydet(ad: str, bilgi: dict, sonuclar: list[dict]) -> Path:
    """Her tahmin bir satırda olacak biçimde JSON yazar (Git'te satır satır karşılaştırılabilsin)."""
    SONUCLAR.mkdir(exist_ok=True)
    satirlar = ",\n    ".join(json.dumps(s, ensure_ascii=False) for s in sonuclar)
    yol = SONUCLAR / f"{ad}.json"
    yol.write_text('{\n  "bilgi": ' + json.dumps(bilgi, ensure_ascii=False) + ',\n  "sonuclar": [\n    '
                   + satirlar + "\n  ]\n}\n", encoding="utf-8")
    return yol


def sonuclari_oku() -> dict[str, dict]:
    """Kaydedilmiş bütün yapılandırmalar: önce temel, sonra ada göre (A, B, C…)."""
    yollar = sorted(SONUCLAR.glob("*.json"), key=lambda y: (y.stem != "temel", y.stem))
    return {y.stem: json.loads(y.read_text(encoding="utf-8")) for y in yollar}


# ---------------------------------------------------------------- rapor

def _tablo(baslik: list[str], satirlar: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(baslik) + " |", "|" + "---|" * len(baslik),
            *("| " + " | ".join(s) + " |" for s in satirlar)]


def _hata_tablosu(m: dict) -> list[str]:
    satirlar = [[h["id"], f"`{h['alan']}`" if h["alan"] in ALANLAR else h["alan"],
                 goster(h["beklenen"]) if h["tur"] != "biçim hatası" else "—",
                 goster(h["tahmin"]) if h["tur"] != "biçim hatası" else (h.get("aciklama") or "—"),
                 h["tur"]] for h in m["hatalar"]]
    return _tablo(["Örnek", "Alan", "Beklenen", "Tahmin", "Hata türü"], satirlar) if satirlar else ["Hata yok."]


def rapor_olustur(ornekler: list[dict], yapilandirmalar: dict[str, dict]) -> str:
    adlar = list(yapilandirmalar)
    m = {ad: metrikleri_hesapla(ornekler, v["sonuclar"]) for ad, v in yapilandirmalar.items()}
    n = len(ornekler)
    ilan_degil = sum(bos_mu(o["beklenen"]) for o in ornekler)
    satirlar = [
        "# Değerlendirme sonuçları (G7)",
        "",
        "> Bu dosya `make degerlendir` ile üretilir; elle düzenlenmez. Ham tahminler: `degerlendirme/sonuclar/`.",
        "",
        f"- **Test kümesi:** `degerlendirme/test_kumesi.jsonl`, {n} örnek ({n - ilan_degil} kiralık konut ilanı, "
        f"{ilan_degil} ilan olmayan metin). Beklenen cevaplar `degerlendirme/ETIKETLEME.md` kurallarıyla yazıldı.",
        f"- **Karşılaştırma:** her alan beklenen değerle birebir karşılaştırılır (9 alan × {n} örnek = {9 * n} alan). "
        "Şemaya uymayan cevabın 9 alanı da yanlış sayılır.",
        f"- **Rapor tarihi:** {datetime.now(TSI):%Y-%m-%d %H:%M} (TSİ)",
        "",
        "## Yapılandırmalar",
        "",
        *_tablo(["Ad", "Açıklama", "Model", "Ayarlar", "Çalıştırıldı (TSİ)"],
                [[f"**{ad}**", v["bilgi"].get("aciklama", "—"), v["bilgi"].get("model", "—"),
                  v["bilgi"].get("ayarlar", "—"), v["bilgi"].get("tarih", "—")] for ad, v in yapilandirmalar.items()]),
        "",
        "## Ana tablo",
        "",
    ]
    ana = [
        ["JSON geçerliliği (şemaya uyan cevap)"] + [f"{m[a]['gecerli']}/{m[a]['n']} ({yuzde(m[a]['gecerli'], m[a]['n'])})" for a in adlar],
        ["**Alan doğruluğu**"] + [f"**{yuzde(m[a]['dogru_alan'], 9 * m[a]['n'])}** ({m[a]['dogru_alan']}/{9 * m[a]['n']})" for a in adlar],
        ["Tam doğru örnek (9 alanın hepsi doğru)"] + [f"{m[a]['tam_dogru']}/{m[a]['n']}" for a in adlar],
        *([etiket] + [str(m[a]["tur"][tur]) for a in adlar] for tur, etiket in ALAN_HATALARI),
        ["İlan olmayan metni ilan sanma"] + [f"{m[a]['ilan_sanma']}/{m[a]['ilan_degil_n']}" for a in adlar],
        ["Kiralık ilanı reddetme (bütün alanları boş bırakma)"] + [f"{m[a]['gereksiz_ret']}/{m[a]['ilan_n']}" for a in adlar],
        ["İkinci denemeye kalan istek"] + [f"{m[a]['ikinci_deneme']}/{m[a]['n']}" if a != "temel" else "—" for a in adlar],
        ["Gecikme p50 / p95 (örnek başına)"] + [
            (f"{saniye(statistics.median(m[a]['sureler']))} / "
             f"{saniye(statistics.quantiles(m[a]['sureler'], n=100, method='inclusive')[94])}")
            if len(m[a]["sureler"]) > 1 else "—" for a in adlar],
    ]
    satirlar += _tablo(["Metrik", *adlar], ana)
    for ad in adlar:
        if yapilandirmalar[ad]["bilgi"].get("not"):
            satirlar += ["", f"> **Not ({ad}):** {yapilandirmalar[ad]['bilgi']['not']}"]
        if m[ad]["eksik"]:
            satirlar += ["", f"> **Uyarı ({ad}):** {len(m[ad]['eksik'])} örneğin tahmini yok ya da örnek sonradan "
                             f"değişti ({', '.join(m[ad]['eksik'])}); tablo bu örnekler olmadan hesaplandı. "
                             f"`make degerlendir YAPILANDIRMA={ad}` ile yeniden çalıştırın."]
    satirlar += ["", "## Alan bazında doğruluk", ""]
    satirlar += _tablo(["Alan", *adlar], [[f"`{alan}`"] + [f"{m[a]['alan'][alan]}/{m[a]['n']}" for a in adlar]
                                          for alan in ALANLAR])
    satirlar += ["", "## Alt gruplara göre alan doğruluğu", "",
                 "Grup, ilanın yazım biçimidir (`ETIKETLEME.md`). Örnek sayıları küçük olduğu için farklar kesin sonuç değildir.", ""]
    grup_satirlari = []
    for grup, ad_tr in GRUPLAR.items():
        sayi = sum(o.get("grup") == grup for o in ornekler)
        degerler = []
        for a in adlar:
            g = m[a]["grup"].get(grup)
            degerler.append(yuzde(g["dogru_alan"], 9 * g["n"]) if g else "—")
        grup_satirlari.append([ad_tr, str(sayi), *degerler])
    satirlar += _tablo(["Grup", "Örnek", *adlar], grup_satirlari)
    satirlar += ["", "## Okurken dikkat", "",
                 "- Örnekler sentetiktir ve beklenen cevaplarla aynı kurallardan yazıldı. Regex temel çıkarıcı da bu "
                 "kurallardan, örnekler görülerek yazıldı; bu yüzden temelin sonucu iyimserdir. Gerçek ilanlardaki "
                 "yazım çeşitliliği bu kümedekinden fazladır.",
                 f"- Örnek sayısı küçüktür: bir alan, alan doğruluğunu yaklaşık {yuzde(1, 9 * n)} değiştirir.",
                 "- Gecikme bu bilgisayarda (CPU) ve istekler sırayla gönderilerek ölçüldü; ayrıntı: `rapor/olcum.md`.",
                 "", "## Hatalar", "",
                 "Her satır bir alan hatasıdır; hata türü otomatik atanır. Son sistemin hatalarının sınıfları ve nedenleri: `rapor/hata_analizi.md` (G8).", ""]
    for ad in adlar:
        hata_sayisi = len(m[ad]["hatalar"])
        if ad == "temel":
            satirlar += [f"<details><summary><b>temel</b>: {hata_sayisi} hata</summary>", "", *_hata_tablosu(m[ad]), "", "</details>", ""]
        else:
            satirlar += [f"### {ad}: {hata_sayisi} hata", "", *_hata_tablosu(m[ad]), ""]
    return "\n".join(satirlar).rstrip() + "\n"


# ---------------------------------------------------------------- ana akış

def main() -> None:
    ornekler = test_kumesini_oku()
    istenen = [ad.strip() for ad in os.environ.get("YAPILANDIRMA", "temel,C").split(",") if ad.strip()]
    for ad in istenen:
        print(f"== {ad}: {len(ornekler)} örnek", flush=True)
        baslangic = time.perf_counter()
        bilgi, sonuclar = temel_calistir(ornekler) if ad == "temel" else api_calistir(ornekler)
        bilgi = {"aciklama": os.environ.get("ACIKLAMA") or ACIKLAMALAR.get(ad, "(açıklama yok: ACIKLAMALAR'a ekleyin)"),
                 **bilgi, "tarih": f"{datetime.now(TSI):%Y-%m-%d %H:%M}",
                 "sure_sn": round(time.perf_counter() - baslangic, 1)}
        print(f"   kaydedildi: {kaydet(ad, bilgi, sonuclar).relative_to(KOK)} ({bilgi['sure_sn']} sn)", flush=True)
    rapor = rapor_olustur(ornekler, sonuclari_oku())
    CIKTI.parent.mkdir(exist_ok=True)
    CIKTI.write_text(rapor, encoding="utf-8")
    print(f"\n{CIKTI.relative_to(KOK)} yazıldı.\n")
    print(rapor.split("## Alan bazında")[0])


if __name__ == "__main__":
    main()
