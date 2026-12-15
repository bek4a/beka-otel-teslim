
























from datetime import date, datetime, timedelta

from otel.hatalar import DogrulamaHatasi


TARIH_BICIMI = "%d.%m.%Y"


AY_ADLARI = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
             "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUN_ADLARI = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma",
              "Cumartesi", "Pazar"]


def bugun():





    return date.today()


def tarih_coz(metin, alan_adi="Tarih"):












    if isinstance(metin, datetime):
        return metin.date()
    if isinstance(metin, date):
        return metin


    if metin is None or str(metin).strip() == "":
        raise DogrulamaHatasi(alan_adi + " boş bırakılamaz.")

    hata_mesaji = (alan_adi + " GG.AA.YYYY biçiminde geçerli bir tarih "
                   "olmalıdır (ör. 14.12.2026).")



    temiz = str(metin).strip().replace("/", ".").replace("-", ".")
    parcalar = temiz.split(".")
    if len(parcalar) != 3:
        raise DogrulamaHatasi(hata_mesaji)




    for parca in parcalar:
        if not parca.strip().isdigit():
            raise DogrulamaHatasi(hata_mesaji)
    try:
        birinci = int(parcalar[0])
        ikinci = int(parcalar[1])
        ucuncu = int(parcalar[2])
    except ValueError:
        raise DogrulamaHatasi(hata_mesaji)


    if len(parcalar[0].strip()) == 4:
        yil, ay, gun = birinci, ikinci, ucuncu
    else:
        gun, ay, yil = birinci, ikinci, ucuncu


    if yil < 1900 or yil > 2200:
        raise DogrulamaHatasi(hata_mesaji)



    try:
        return date(yil, ay, gun)
    except ValueError:
        raise DogrulamaHatasi(hata_mesaji)


def tarih_yaz(tarih):





    if tarih is None:
        return ""
    if not isinstance(tarih, date):
        tarih = tarih_coz(tarih)
    return tarih.strftime(TARIH_BICIMI)


def gece_sayisi(giris, cikis):








    giris = tarih_coz(giris, "Giriş tarihi")
    cikis = tarih_coz(cikis, "Çıkış tarihi")
    return (cikis - giris).days


def tarihler_cakisiyor_mu(giris1, cikis1, giris2, cikis2):






















    return giris1 < cikis2 and giris2 < cikis1


def geceleri_listele(giris, cikis):








    geceler = []
    gun = giris
    while gun < cikis:
        geceler.append(gun)

        gun = gun + timedelta(days=1)
    return geceler


def hafta_sonu_mu(tarih):






    return tarih.weekday() == 4 or tarih.weekday() == 5


def ay_adi(ay_no):

    try:
        ay_no = int(ay_no)
    except (ValueError, TypeError):
        raise DogrulamaHatasi("Ay numarası 1 ile 12 arasında olmalıdır.")
    if ay_no < 1 or ay_no > 12:
        raise DogrulamaHatasi("Ay numarası 1 ile 12 arasında olmalıdır.")
    return AY_ADLARI[ay_no - 1]


def gun_adi(tarih):

    return GUN_ADLARI[tarih.weekday()]


def ayin_gun_sayisi(yil, ay):





    ilk_gun = date(yil, ay, 1)
    if ay == 12:
        sonraki_ayin_ilk_gunu = date(yil + 1, 1, 1)
    else:
        sonraki_ayin_ilk_gunu = date(yil, ay + 1, 1)
    return (sonraki_ayin_ilk_gunu - ilk_gun).days


def simdi_metni():




    return datetime.now().strftime(TARIH_BICIMI + " %H:%M")
