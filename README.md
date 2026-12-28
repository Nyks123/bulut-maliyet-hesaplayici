# Bulut Maliyet Hesaplayıcı

## Problem
İnternet satıcılarının fotoğraftan otomatik ürün etiketi önerileri almasını sağlayan bir YZ ürün fikrinin bulut maliyeti ve tahmini kârlılığı hesaplanır. Bu uygulama gerçek ürün tanıma değil, maliyet simülasyonudur.

## Fiyat kaynağı
Google Cloud Vision API **Label Detection**, standart isteğe bağlı kullanım: https://cloud.google.com/vision/pricing (erişim 28.12.2026). İlk 1.000 aylık birim ücretsiz, 1.001–5.000.000 arası bin birim başına 1,50 USD, 5.000.001 ve üzeri bin birim başına 1,00 USD. Fiyatlar ve bağlantılar `fiyatlar.json` dosyasındadır.

## Çalıştırma
Python 3.10+ gerekir. Klasörün içinde terminal aç:
```bash
python -m pip install -r requirements.txt
python main.py --ciktilar
python uygulama.py
```
Son komut tarayıcıda yerel arayüzü açar; açılmazsa http://127.0.0.1:8765 adresine git. Windows'ta `Uygulamayi_Baslat.bat` da kullanılabilir. İnternet veya API anahtarı gerekmez. Kapatmak için terminalde Ctrl+C.

Terminal alternatifi: `python main.py` (interaktif), `python main.py --gunluk 2000` (tek senaryo).
Test: `python -m unittest -v`.

## Yöntem
`aylik_maliyet(gunluk_istek, birim_fiyat, ucretsiz_sinir, gun=30)`: aylık isteği bulur, ücretsiz sınırı düşer ve ücretli isteği birim fiyatla çarpar. `kademeli_maliyet` fonksiyonu ücretli dilimleri ayrı hesaplar ve toplar. Gelir modeli: 2,99 USD/500 tarama, %15 mağaza komisyonu, 100 USD sabit gider, 30 günlük ay. Bu dört değer varsayımdır. Abone eşdeğeri = aylık istek / 500 (tam kullanım modeli). Kâr = komisyon sonrası gelir − API maliyeti − sabit gider.

![Akış şeması](docs/akis_semasi.png)

## Bulgular
| Günlük istek | Aylık istek | API maliyeti (USD) | Tahmini kâr (USD) |
|---:|---:|---:|---:|
| 1.000 | 30.000 | 43,50 | 8,99 |
| 100.000 | 3.000.000 | 4.498,50 | 10.650,50 |
| 1.000.000 | 30.000.000 | 32.498,50 | 119.891,50 |

Ücretli kullanım 1.001. aylık istekte (34 sabit günlük istek) başlar. İlk pozitif tahmini kâr 917 tam günlük istekte görülür. Yaklaşık 55 tam paket kullanan abone (27.500 aylık tarama) başabaş seviyesine karşılık gelir. Bu, gerçek net kâr garantisi değildir.

![Maliyet grafiği](outputs/maliyet_grafigi.png)

Çıktılar: [CSV](outputs/senaryo_sonuclari.csv), [eşikler](outputs/esikler.json), [beş cümlelik değerlendirme](outputs/degerlendirme.md). Bunları yeniden üretmek için `python main.py --ciktilar` çalıştır.

## Sınırlılıklar
- Bir tarama yalnızca bir Label Detection birimi olarak modellenir; diğer özellikler ayrıca ücretlendirilir.
- 2,99 USD abonelik, %15 komisyon ve 100 USD sabit gider varsayımsaldır.
- Paket hakkının tamamının kullanıldığı kabul edilir; gerçek talep ve ödeme dönüşümü ölçülmemiştir.
- Vergi, depolama, ağ, pazarlama, iade ve diğer işletme giderleri ayrıntılı dahil edilmemiştir.
- Etiketleme kesin marka/model tespiti anlamına gelmez; fiyatlar zamanla değişebilir.
