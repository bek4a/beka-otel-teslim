# Beka Otel

**BLM2001 · Bilgisayar Programlama II · Grup 4**  
Mini Otel Rezervasyon Sistemi · Aralık 2026

[Proje raporu (PDF)](rapor/Beka-Otel-Proje-Raporu.pdf) · [Sunum (PDF)](sunum/Beka-Otel.pdf) · [PowerPoint](sunum/Beka-Otel.pptx) · [Tüm dosyaları indir (ZIP)](https://github.com/bek4a/beka-otel-teslim/archive/refs/heads/main.zip)

![Beka Otel giriş ekranı](web/img/ekran-ana-giris.png)

Müşteri tarih ve kişi sayısıyla oda arar, fiyatı inceler ve rezervasyon oluşturur. Yönetici odaları, rezervasyonları, günlük doluluğu ve geliri takip eder. Python ile geliştirilen Tkinter uygulaması ve yerel web arayüzü ortak modda aynı otel nesnesini kullanır.

## Çalıştırma

Python 3.10 veya üzeri ve Tkinter gerekir. Ek Python paketi gerekmez.

1. ZIP dosyasının tamamını çıkarın.
2. `main.py` dosyasının bulunduğu klasörde terminal açın.
3. Masaüstü ve web arayüzünü örnek verilerle birlikte başlatın.

```shell
py birlikte.py --tarayici
```

Tarayıcı otomatik açılmazsa [yerel siteye](http://127.0.0.1:8797/) gidin. Masaüstü penceresini kapatınca sunucu da kapanır. Windows dışında `py` yerine `python3` kullanabilirsiniz.

**Yerel demo hesabı** · Kullanıcı adı `admin` · Parola `beka2026`  
Örnek kayıtlar kurgusaldır. Uygulama ders kapsamında yerel kullanım için hazırlanmıştır.

| Çalışma biçimi | Komut |
| --- | --- |
| Yalnızca Tkinter | `py main.py` |
| Sunumdaki başlangıç durumu, 12 oda ve 0 rezervasyon | `py prova.py --ortak` |
| Yalnızca yerel web arayüzü | `py web_demo.py` |

## Kaynak kodlar

| Bölüm | Dosya ve klasörler |
| --- | --- |
| Başlangıç ve ekranlar | [main.py](main.py) · [arayuz](arayuz/) |
| Sınıflar ve rezervasyon işlemleri | [modeller.py](otel/modeller.py) · [otel_servisi.py](otel/otel_servisi.py) |
| Tarih çakışması ve ücret | [tarih_araclari.py](otel/tarih_araclari.py) · [fiyatlandirma.py](otel/fiyatlandirma.py) |
| Veri saklama ve raporlama | [depo.py](otel/depo.py) · [istatistik.py](otel/istatistik.py) · [JSON örnekleri](veri/ortak/) · [CSV çıktısı](Ornek-Gelir.csv) |
| Web ve masaüstü bağlantısı | [birlikte.py](birlikte.py) · [ortak.py](ortak.py) · [web](web/) |
| Doğrulama | [Otomatik testler](testler/) · [Görsel kaynakları](web/img/KAYNAKLAR.md) |

## Testler

```shell
py -m unittest discover -s testler
py -m testler.arayuz_kontrol
```

İkinci komut grafik masaüstü ortamı gerektirir. Her iki komutu da proje klasöründe çalıştırın.
