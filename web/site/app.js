// İlanOkur arayüzü: metni /api/cikar'a gönderir, sonucu tablo olarak gösterir.
// Modelden ve kullanıcıdan gelen hiçbir metin innerHTML ile basılmaz (yalnız textContent).

const ORNEKLER = [
  "İstanbul Kadıköy Moda'da sahibinden kiralık daire. 3 oda 1 salon, 120 m² brüt, net 105. " +
    "4 katlı binanın 3. katı, asansör yok. Doğalgaz kombili. Eşyalı değil, boş teslim. " +
    "Kira 32 bin, aidat 1.250 TL, depozito 2 kira.",
  "Ankara Çankaya Ayrancı'da öğrenciye uygun eşyalı stüdyo daire, 45 m², giriş kat. " +
    "Merkezi sistem ısınma. Kira 14.500 TL, aidat yok.",
  "Bana deniz hakkında kısa bir şiir yazar mısın?",
];

const ETIKETLER = {
  sehir: "Şehir", ilce: "İlçe", oda_sayisi: "Oda sayısı", metrekare: "Metrekare",
  kira_tl: "Kira", aidat_tl: "Aidat", esyali: "Eşya durumu", isitma: "Isıtma", kat: "Kat",
};
const ISITMA = { kombi: "Kombi", merkezi: "Merkezi", yerden: "Yerden ısıtma", klima: "Klima", soba: "Soba" };

const alan = document.getElementById("metin");
const sayac = document.getElementById("sayac");
const buton = document.getElementById("gonder");
const durum = document.getElementById("durum");
const sonuc = document.getElementById("sonuc");
const MAKS = Number(alan.getAttribute("maxlength"));

function bicimle(ad, deger) {
  if (deger === null || deger === undefined) return "—";
  if (ad === "kira_tl" || ad === "aidat_tl") return deger.toLocaleString("tr-TR") + " TL";
  if (ad === "metrekare") return deger + " m²";
  if (ad === "esyali") return deger ? "Eşyalı" : "Eşyasız";
  if (ad === "isitma") return ISITMA[deger] || String(deger);
  if (ad === "kat") return deger === 0 ? "Giriş / zemin (0)" : deger < 0 ? `Bodrum (${deger})` : `${deger}. kat`;
  return String(deger);
}

function durumGoster(mesaj, tur) {
  durum.textContent = mesaj;
  durum.className = `kart ${tur}`;
}

function sonucGoster(veri) {
  const govde = document.getElementById("tablo");
  govde.replaceChildren();
  for (const [ad, etiket] of Object.entries(ETIKETLER)) {
    const satir = govde.insertRow();
    satir.insertCell().textContent = etiket;
    const hucre = satir.insertCell();
    hucre.textContent = bicimle(ad, veri.ilan[ad]);
    if (veri.ilan[ad] === null) hucre.className = "bos";
  }
  const sn = (veri.sure_ms / 1000).toLocaleString("tr-TR", { maximumFractionDigits: 1 });
  document.getElementById("bilgi").textContent =
    `Model: ${veri.model} · süre: ${sn} sn · deneme: ${veri.deneme}` +
    (veri.olcum && veri.olcum.token_s ? ` · ${veri.olcum.token_s} token/s` : "");
  document.getElementById("ham").textContent = JSON.stringify(veri.ilan, null, 2);
  sonuc.className = "kart";
  if (veri.ilan_bulundu) durum.className = "kart gizli";
  else durumGoster(veri.mesaj || "Bu metinde kiralık ilan bilgisi bulunamadı.", "uyari");
}

async function gonder() {
  const metin = alan.value.trim();
  if (!metin) {
    durumGoster("Önce bir ilan metni yapıştırın.", "hata");
    return;
  }
  buton.disabled = true;
  sonuc.className = "kart gizli";
  durumGoster("Model ilanı okuyor… İlk istek bir dakika kadar sürebilir.", "yukleniyor");
  try {
    const yanit = await fetch("api/cikar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ metin }),
    });
    const veri = await yanit.json().catch(() => null);
    if (!yanit.ok) {
      const mesaj = veri && typeof veri.detail === "string"
        ? veri.detail
        : `Sunucu hatası (${yanit.status}). Biraz sonra tekrar deneyin.`;
      durumGoster(mesaj, "hata");
      return;
    }
    sonucGoster(veri);
  } catch {
    durumGoster("Sunucuya ulaşılamadı. Bağlantınızı kontrol edip tekrar deneyin.", "hata");
  } finally {
    buton.disabled = false;
  }
}

function sayaciGuncelle() {
  sayac.textContent = `${alan.value.length} / ${MAKS}`;
}

alan.addEventListener("input", sayaciGuncelle);
buton.addEventListener("click", gonder);
document.querySelectorAll("[data-ornek]").forEach((b) =>
  b.addEventListener("click", () => {
    alan.value = ORNEKLER[Number(b.dataset.ornek)];
    sayaciGuncelle();
  })
);

// Tanıtım kolaylığı: adres ?ornek=1 ile açılırsa 1. örnek doldurulup hemen gönderilir.
const ornekNo = Number(new URLSearchParams(location.search).get("ornek"));
if (ornekNo >= 1 && ornekNo <= ORNEKLER.length) {
  alan.value = ORNEKLER[ornekNo - 1];
  sayaciGuncelle();
  gonder();
}
