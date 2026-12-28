# Geliştirme notları

- Önceki proje paketindeki tek kademeli maliyet fonksiyonu korundu ve kademeli Cloud Vision hesabına bağlandı.
- Önceki paket tarama başına 0,01 USD gelir kullanıyordu; sunumdaki 2,99 USD / 500 tarama modeline uyacak şekilde değiştirildi.
- Ücretsiz kota ile kârlılık eşiğinin aynı kavram olmadığı görüldü; ikisi ayrı hesaplanmaya başlandı.
- Tam paket kullanımı varsayımını bozmamak için abone sayısı kesirli olabilen abone eşdeğeri olarak modellendi; üç standart senaryoda sonuç zaten tam sayıdır.
- Sınır testlerinde 33 ve 34 günlük istek, 5 milyon kademe geçişi ve 916/917 günlük kârlılık ayrı ayrı doğrulandı.
- Python kodu CSV, JSON, PNG ve değerlendirme çıktısını üretti; standart senaryolar sunumla karşılaştırıldı.
- Gerçek Cloud Vision çağrısı yapmak yerine maliyet simülasyonu ve çevrimdışı yerel web arayüzü seçildi.
- Bu notlar yapay zekâ desteğiyle gerçekleştirilen geliştirme ve test adımlarının kaydıdır; öğrenci sunumdan önce kodu kendi bilgisayarında çalıştırıp kişisel gözlemlerini eklemelidir.
- Yerel HTTP sunucusunda 1.000 ve 2.000 istekli sayfaların yanıtları, CSV ve PNG uçları test edildi; tarayıcı ekran görüntüsü alınamadığı için gerçek Python terminal çıktısından okunabilir yedek görsel üretildi.
