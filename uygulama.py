"""Tarayıcıda çalışan yerel arayüz. Hesaplar main.py içindeki Python kodundan gelir."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import webbrowser
import threading
from html import escape
from main import hesapla, fiyatlari_oku, esikler, SENARYOLAR, OUTPUT


def para(x):
    return (f"{x:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")) + " $"


def tam(x):
    return f"{x:,}".replace(",", ".")


def sayfa(gunluk, hata=""):
    fiyat = fiyatlari_oku()
    s = hesapla(gunluk, fiyat)
    ucretli, kar = esikler(fiyat)
    tablo = "".join(
        f"<tr><td><a href='/?gunluk={n}'>{tam(n)}</a></td><td>{tam(r['aylik_istek'])}</td><td>{para(r['api_maliyeti_usd'])}</td><td>{para(r['tahmini_kar_usd'])}</td></tr>"
        for n in SENARYOLAR for r in [hesapla(n, fiyat)]
    )
    return f"""<!doctype html><html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Bulut Maliyet Hesaplayıcı</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#eef3f8;color:#162a3e;font:16px/1.5 system-ui,sans-serif}}
main{{max-width:1100px;margin:auto;padding:35px 24px}}h1{{font-size:32px;margin:0}}h2{{font-size:19px;margin-top:0}}
header{{margin-bottom:24px}}header p,p{{color:#51677b}}.layout{{display:grid;grid-template-columns:320px 1fr;gap:20px}}
section{{background:white;border:1px solid #dbe4ee;border-radius:16px;padding:24px}}label{{display:block;font-weight:600}}
input{{width:100%;padding:12px;border:1px solid #b9c9d9;border-radius:8px;margin:8px 0 14px;font:inherit}}
button{{background:#155ca7;color:white;font-weight:700;border:0;padding:12px 18px;border-radius:8px;cursor:pointer}}
.presets{{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}}a{{color:#155ca7}}.presets a{{background:#eaf2fc;padding:6px 10px;border-radius:6px;text-decoration:none}}
.metriclist{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:20px}}
.metric{{background:#f0f5fa;border-radius:12px;padding:14px}}.metric span{{font-size:12px;color:#51677b;display:block}}.metric strong{{font-size:22px;display:block;white-space:nowrap}}
table{{width:100%;border-collapse:collapse;font-size:14px}}td,th{{padding:10px 6px;text-align:right;border-bottom:1px solid #dbe4ee}}td:first-child,th:first-child{{text-align:left}}
.note{{font-size:13px;color:#51677b}}.error{{color:#a52424}}.good{{color:#12724e}}.bad{{color:#b12727}}
img{{max-width:100%;height:auto;margin-top:14px}}@media(max-width:750px){{.layout{{grid-template-columns:1fr}}.metriclist{{grid-template-columns:1fr}}}}
</style></head><body><main><header><h1>Bulut Maliyet Hesaplayıcı</h1><p>Fotoğraftan ilan etiketi önerme · Google Cloud Vision Label Detection</p></header>
<div class="layout"><section><h2>Kullanım senaryosu</h2>
<form action="/" method="get"><label for="daily">Günlük istek sayısı</label><input id="daily" name="gunluk" type="number" min="0" required value="{gunluk}"><button>Hesapla</button></form>
<div class="error">{escape(hata)}</div><div class="presets"><a href="/?gunluk=1000">1.000</a><a href="/?gunluk=100000">100.000</a><a href="/?gunluk=1000000">1.000.000</a></div>
<hr style="border:0;border-top:1px solid #dbe4ee;margin:25px 0"><h2>İş modeli</h2><p>2,99 $ / 500 tarama<br>%15 komisyon<br>100 $ aylık sabit gider</p>
<p><b>Ücretli katman:</b> {ucretli} istek/gün<br><b>İlk kârlı seviye:</b> {kar} istek/gün</p><p class="note">Simülasyon; gerçek API çağrısı yapılmaz. Fiyatlar fiyatlar.json dosyasından okunur.</p></section>
<section><h2>Hesaplama sonucu</h2><div class="metriclist">
<div class="metric"><span>Aylık istek</span><strong>{tam(s['aylik_istek'])}</strong></div>
<div class="metric"><span>Aylık API maliyeti</span><strong>{para(s['api_maliyeti_usd'])}</strong></div>
<div class="metric"><span>Tahmini aylık kâr</span><strong class="{'good' if s['tahmini_kar_usd']>0 else 'bad'}">{para(s['tahmini_kar_usd'])}</strong></div></div>
<p>Ücretli istek: <b>{tam(s['ucretli_istek'])}</b> · Abone eşdeğeri: <b>{s['abone_esdegeri']:.2f}</b> · Net gelir: <b>{para(s['komisyon_sonrasi_gelir_usd'])}</b></p>
<h2>Standart senaryolar</h2><table><thead><tr><th>Günlük</th><th>Aylık</th><th>API maliyeti</th><th>Tahmini kâr</th></tr></thead><tbody>{tablo}</tbody></table>
<p class="note">30 günlük ay ve tam paket kullanımı varsayımı. Gerçek net kâr garantisi değildir.</p><img src="/grafik" alt="Maliyet grafiği"></section></div>
<p class="note"><a href="https://cloud.google.com/vision/pricing">Resmî fiyat kaynağı</a> · 28.12.2026 · USD · <a href="/csv">CSV çıktısı</a></p></main></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path in ("/grafik", "/csv"):
            name = "maliyet_grafigi.png" if url.path == "/grafik" else "senaryo_sonuclari.csv"
            path = OUTPUT / name
            if not path.is_file():
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "image/png" if url.path == "/grafik" else "text/csv; charset=utf-8")
            if url.path == "/csv":
                self.send_header("Content-Disposition", 'attachment; filename="senaryo_sonuclari.csv"')
            self.end_headers()
            self.wfile.write(path.read_bytes())
            return
        if url.path != "/":
            self.send_error(404)
            return
        try:
            gunluk = int(parse_qs(url.query).get("gunluk", ["1000"])[0])
            if not 0 <= gunluk <= 1_000_000_000:
                raise ValueError()
            body = sayfa(gunluk)
        except ValueError:
            body = sayfa(1000, "0 ile 1 milyar arasında tam sayı girin.")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("Uygulama: http://127.0.0.1:8765 | Kapatmak için Ctrl+C")
    threading.Timer(.5, lambda: webbrowser.open("http://127.0.0.1:8765")).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
