






















from datetime import timedelta

from otel.hatalar import OtelHatasi
from otel.modeller import Oda




ORNEK_ODALAR = [
    (101, "Tek Kişilik", 1, 1800, "Bahçe manzaralı, tek kişilik yatak"),
    (102, "Tek Kişilik", 1, 1800, "Bahçe manzaralı, çalışma masalı"),
    (103, "Tek Kişilik", 1, 1900, "Sokak cepheli, geniş pencereli"),
    (104, "Tek Kişilik", 1, 2000, "Köşe oda, deniz manzaralı"),
    (201, "Çift Kişilik", 2, 2900, "Çift kişilik yatak, bahçe manzaralı"),
    (202, "Çift Kişilik", 2, 2900, "İki ayrı yatak, bahçe manzaralı"),
    (203, "Çift Kişilik", 2, 3100, "Çift kişilik yatak, balkonlu"),
    (204, "Çift Kişilik", 2, 3300, "Çift kişilik yatak, deniz manzaralı"),
    (301, "Aile Odası", 4, 4600, "Bir çift kişilik ve iki tek kişilik yatak"),
    (302, "Aile Odası", 4, 4800, "Ara kapılı iki bölüm, balkonlu"),
    (401, "Suit", 3, 7500, "Oturma alanı ve jakuzi, deniz manzaralı"),
    (402, "Suit", 4, 8200, "Çatı katı, teraslı, iki yatak odalı"),
]







DEMO_REZERVASYONLAR = [

    ("Zeynep", "Kaya", "05321234567", 101, -40, 3, 1, False),
    ("Mehmet", "Demir", "05423456789", 202, -35, 5, 2, False),
    ("Elif", "Şahin", "05057654321", 301, -30, 7, 4, False),
    ("Burak", "Çelik", "05334567890", 401, -21, 2, 2, False),
    ("Ayşe", "Yıldız", "05539876543", 103, -18, 4, 1, True),
    ("Emre", "Aydın", "05462345678", 204, -12, 3, 2, False),

    ("Selin", "Öztürk", "05358765432", 102, -2, 5, 1, False),
    ("Hasan", "Arslan", "05443217654", 201, -1, 3, 2, False),
    ("Gülşen", "Doğan", "05066543210", 302, -3, 6, 3, False),
    ("Can", "Kılıç", "05327891234", 402, 0, 2, 4, False),

    ("Deniz", "Özkan", "05415678901", 203, 3, 4, 2, False),
    ("Zeynep", "Kaya", "05321234567", 101, 5, 2, 1, False),
    ("Murat", "Polat", "05523456781", 401, 9, 8, 3, False),
    ("İrem", "Güneş", "05367890123", 301, 12, 5, 4, True),
    ("Oğuz", "Kurt", "05438901234", 104, 20, 3, 1, False),
]


def ornek_odalari_olustur():

    odalar = []
    for oda_no, oda_tipi, kapasite, fiyat, aciklama in ORNEK_ODALAR:
        odalar.append(Oda(oda_no, oda_tipi, kapasite, fiyat, aciklama))
    return odalar


def demo_rezervasyonlari_olustur(otel):










    bugun = otel.bugun()
    eklenenler = []

    for ad, soyad, telefon, oda_no, gun_farki, gece, kisi, iptal in DEMO_REZERVASYONLAR:

        giris = bugun + timedelta(days=gun_farki)
        cikis = giris + timedelta(days=gece)



        zaten_var = False
        for rezervasyon in otel.rezervasyonlar:
            if (rezervasyon.musteri.telefon == telefon
                    and rezervasyon.oda_no == oda_no
                    and rezervasyon.giris_tarihi == giris):
                zaten_var = True
        if zaten_var:
            continue

        try:
            rezervasyon = otel.gecmis_kayit_ekle(
                ad, soyad, telefon, oda_no, giris, cikis, kisi, iptal)
            eklenenler.append(rezervasyon)
        except OtelHatasi:

            continue

    return eklenenler
