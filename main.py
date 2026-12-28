"""Fotoğraftan ilan etiketi öneren ürün için bulut maliyet simülasyonu."""
import argparse
import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "outputs"
SENARYOLAR = [1000, 100000, 1000000]


def fiyatlari_oku():
    return json.loads((BASE / "fiyatlar.json").read_text(encoding="utf-8"))


def aylik_maliyet(gunluk_istek, birim_fiyat, ucretsiz_sinir, gun=30):
    """Tek kademeli hesap: ücretli istek sayısı × bir istek fiyatı."""
    if min(gunluk_istek, birim_fiyat, ucretsiz_sinir) < 0 or gun <= 0:
        raise ValueError("Negatif değer kullanılamaz; gün pozitif olmalı.")
    aylik_istek = gunluk_istek * gun
    ucretli_istek = max(0, aylik_istek - ucretsiz_sinir)
    return ucretli_istek * birim_fiyat


def kademeli_maliyet(gunluk_istek, fiyatlar):
    """Her fiyat kademesine yalnızca o kademedeki istekleri uygular."""
    aylik = gunluk_istek * fiyatlar["ay_gun"]
    alt = fiyatlar["ucretsiz_sinir"]
    toplam = 0.0
    for kademe in fiyatlar["kademeler"][1:]:
        ust = kademe["aylik_ust_sinir"]
        # Son kademe sınırsızdır; bir önceki üst sınır yeni alt sınırdır.
        birim = max(0, (aylik if ust is None else min(aylik, ust)) - alt)
        toplam += aylik_maliyet(birim, kademe["1000_istek_fiyati"] / 1000, 0, gun=1)
        if ust is not None:
            alt = ust
    return toplam


def hesapla(gunluk_istek, fiyatlar):
    """Tam paket kullanımı varsayımıyla istek, gelir ve kâr hesaplar."""
    if not isinstance(gunluk_istek, int) or gunluk_istek < 0:
        raise ValueError("Günlük istek negatif olmayan tam sayı olmalı.")
    model = fiyatlar["is_modeli"]
    aylik = gunluk_istek * fiyatlar["ay_gun"]
    api = kademeli_maliyet(gunluk_istek, fiyatlar)
    abone_esdegeri = aylik / model["tarama_hakki"]
    brut = abone_esdegeri * model["abonelik_usd"]
    net = brut * (1 - model["komisyon_orani"])
    sabit = model["sabit_gider_usd"]
    return {
        "gunluk_istek": gunluk_istek,
        "aylik_istek": aylik,
        "ucretli_istek": max(0, aylik - fiyatlar["ucretsiz_sinir"]),
        "abone_esdegeri": abone_esdegeri,
        "api_maliyeti_usd": api,
        "brut_gelir_usd": brut,
        "komisyon_sonrasi_gelir_usd": net,
        "sabit_gider_usd": sabit,
        "tahmini_kar_usd": net - api - sabit,
    }


def esikler(fiyatlar):
    """Varsayılan modelde kârın ilk kez pozitif olduğu tam günlük istek."""
    gun = fiyatlar["ay_gun"]
    ucretli = fiyatlar["ucretsiz_sinir"] // gun + 1
    model = fiyatlar["is_modeli"]
    net_birim = model["abonelik_usd"] * (1 - model["komisyon_orani"]) / model["tarama_hakki"]
    en_yuksek_fiyat = max(k["1000_istek_fiyati"] for k in fiyatlar["kademeler"]) / 1000
    # Arama sadece kâr sürekli artıyorsa güvenlidir.
    if net_birim <= en_yuksek_fiyat:
        return ucretli, None
    alt, ust = 0, 1
    while hesapla(ust, fiyatlar)["tahmini_kar_usd"] <= 0:
        ust *= 2
    while alt < ust:
        orta = (alt + ust) // 2
        if hesapla(orta, fiyatlar)["tahmini_kar_usd"] > 0:
            ust = orta
        else:
            alt = orta + 1
    return ucretli, alt


def yazdir(satir):
    print(f"\n{satir['gunluk_istek']:,} istek/gün | {satir['aylik_istek']:,} istek/ay")
    print(f"Ücretli istek: {satir['ucretli_istek']:,}")
    print(f"API maliyeti: ${satir['api_maliyeti_usd']:,.2f}")
    print(f"Abone eşdeğeri: {satir['abone_esdegeri']:,.2f}")
    print(f"Komisyon sonrası gelir: ${satir['komisyon_sonrasi_gelir_usd']:,.2f}")
    print(f"Tahmini aylık kâr: ${satir['tahmini_kar_usd']:,.2f}")


def ciktilari_uret(fiyatlar):
    """Varsayılan üç senaryoyu aynı hesaplama fonksiyonu ile dosyaya yazar."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    OUTPUT.mkdir(exist_ok=True)
    satirlar = [hesapla(n, fiyatlar) for n in SENARYOLAR]
    with (OUTPUT / "senaryo_sonuclari.csv").open("w", newline="", encoding="utf-8-sig") as dosya:
        writer = csv.DictWriter(dosya, fieldnames=satirlar[0].keys())
        writer.writeheader()
        for s in satirlar:
            writer.writerow({k: round(v, 2) if isinstance(v, float) else v for k, v in s.items()})

    ucretli, kar = esikler(fiyatlar)
    ozet = {"ucretli_aylik_ilk_istek": fiyatlar["ucretsiz_sinir"] + 1,
            "ucretli_gunluk_ilk_istek": ucretli, "ilk_karli_gunluk_istek": kar,
            "ay_gun": fiyatlar["ay_gun"], "is_modeli": fiyatlar["is_modeli"]}
    (OUTPUT / "esikler.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=2), encoding="utf-8")
    x = list(range(0, 1_000_001, 10_000))
    y = [kademeli_maliyet(n, fiyatlar) for n in x]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.plot(x, y, color="#1769aa", linewidth=2.5)
    ax.scatter(SENARYOLAR, [s["api_maliyeti_usd"] for s in satirlar], color="#e76f51", zorder=3)
    ax.set(title="Günlük istek sayısına göre aylık API maliyeti", xlabel="Günlük istek", ylabel="Aylık API maliyeti (USD)")
    ax.ticklabel_format(style="plain", axis="x")
    ax.grid(alpha=.25)
    fig.tight_layout()
    fig.savefig(OUTPUT / "maliyet_grafigi.png", dpi=150)
    plt.close(fig)

    s1, s2, s3 = satirlar
    degerlendirme = (
        f"İlk {fiyatlar['ucretsiz_sinir']} aylık istek ücretsizdir; ücret {ucretli} günlük sabit istek seviyesinde başlar.\n"
        f"Günlük 1.000 istekte API maliyeti {s1['api_maliyeti_usd']:.2f} USD ve tahmini kâr {s1['tahmini_kar_usd']:.2f} USD olur.\n"
        f"Günlük 100.000 ve 1.000.000 istekte API maliyetleri sırasıyla {s2['api_maliyeti_usd']:.2f} ve {s3['api_maliyeti_usd']:.2f} USD olur.\n"
        f"Verilen abonelik modelinde pozitif tahmini kâr için ilk tam günlük istek sayısı {kar} olur.\n"
        "Bu sonuçlar tam paket kullanımı, komisyon ve sabit gider varsayımlarına dayanır; gerçek müşteri talebi, vergi ve ek giderler sonucu değiştirebilir.\n"
    )
    (OUTPUT / "degerlendirme.md").write_text(degerlendirme, encoding="utf-8")
    return satirlar


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gunluk", type=int, help="Tek günlük istek senaryosu")
    parser.add_argument("--ciktilar", action="store_true", help="Standart çıktı dosyalarını üret")
    args = parser.parse_args()
    fiyatlar = fiyatlari_oku()
    if args.ciktilar:
        for satir in ciktilari_uret(fiyatlar):
            yazdir(satir)
        print("\nÇıktılar outputs/ klasöründe.")
        return
    if args.gunluk is not None:
        yazdir(hesapla(args.gunluk, fiyatlar))
        return
    print("BULUT MALİYET HESAPLAYICI | Google Cloud Vision")
    ucretli, kar = esikler(fiyatlar)
    print(f"Ücretli katman: {ucretli} istek/gün | İlk kârlı seviye: {kar} istek/gün")
    print("Çıkmak için boş bırak; 3 senaryo için 's' yaz.")
    while True:
        secim = input("\nGünlük istek sayısı: ").strip()
        if not secim:
            break
        try:
            if secim.lower() == "s":
                for n in SENARYOLAR:
                    yazdir(hesapla(n, fiyatlar))
            else:
                yazdir(hesapla(int(secim), fiyatlar))
        except ValueError as hata:
            print("Hatalı giriş:", hata)


if __name__ == "__main__":
    main()
