




















from otel.hatalar import DogrulamaHatasi
from otel.modeller import ODA_TIPLERI






def turkce_kucult(metin):









    metin = str(metin)

    metin = metin.replace("I", "ı").replace("İ", "i")
    return metin.lower()


def turkce_buyut(metin):

    metin = str(metin)
    metin = metin.replace("i", "İ").replace("ı", "I")
    return metin.upper()


def _bas_harfleri_buyut(metin):





    kelimeler = []

    for kelime in metin.split():
        kelimeler.append(turkce_buyut(kelime[0]) + turkce_kucult(kelime[1:]))
    return " ".join(kelimeler)


def bos_mu(deger):

    return deger is None or str(deger).strip() == ""


def sadece_rakam_mi(metin):









    if metin == "":
        return False
    for karakter in metin:
        if karakter not in "0123456789":
            return False
    return True






def ad_dogrula(deger, alan_adi="Ad"):






    if bos_mu(deger):
        raise DogrulamaHatasi(alan_adi + " boş bırakılamaz.")
    metin = str(deger).strip()



    for karakter in metin:
        if not (karakter.isalpha() or karakter == " "):
            raise DogrulamaHatasi(
                alan_adi + " yalnızca harf ve boşluk içerebilir.")



    if len(metin.replace(" ", "")) < 2:
        raise DogrulamaHatasi(alan_adi + " en az 2 harf olmalıdır.")
    if len(metin) > 40:
        raise DogrulamaHatasi(alan_adi + " en fazla 40 karakter olabilir.")

    return _bas_harfleri_buyut(metin)


def soyad_dogrula(deger, alan_adi="Soyad"):


    return ad_dogrula(deger, alan_adi)






def telefon_dogrula(deger, alan_adi="Telefon numarası"):












    if bos_mu(deger):
        raise DogrulamaHatasi(alan_adi + " boş bırakılamaz.")
    metin = str(deger).strip()


    for isaret in [" ", "-", "(", ")", "."]:
        metin = metin.replace(isaret, "")


    if metin.startswith("+90"):
        metin = "0" + metin[3:]
    elif metin.startswith("0090"):
        metin = "0" + metin[4:]
    elif metin.startswith("90") and len(metin) == 12:
        metin = "0" + metin[2:]


    if not sadece_rakam_mi(metin):
        raise DogrulamaHatasi(
            alan_adi + " yalnızca rakamlardan oluşmalıdır (ör. 0532 111 22 33).")


    if len(metin) == 10 and not metin.startswith("0"):
        metin = "0" + metin


    if len(metin) != 11 or not metin.startswith("0"):
        raise DogrulamaHatasi(
            alan_adi + " 0 ile başlayan 11 haneli olmalıdır (ör. 0532 111 22 33).")



    if metin[1] not in "23458":
        raise DogrulamaHatasi(
            alan_adi + " geçerli bir Türkiye numarası olmalıdır (ör. 0532 111 22 33).")

    return metin






def tam_sayi_dogrula(deger, alan_adi, en_az=1, en_cok=None):











    if bos_mu(deger):
        raise DogrulamaHatasi(alan_adi + " boş bırakılamaz.")


    if isinstance(deger, bool):
        raise DogrulamaHatasi(alan_adi + " sayı olmalıdır.")

    if isinstance(deger, float):



        try:
            tam_degerli = deger == int(deger)
        except (ValueError, OverflowError):
            raise DogrulamaHatasi(alan_adi + " sayı olmalıdır.")
        if not tam_degerli:
            raise DogrulamaHatasi(alan_adi + " tam sayı olmalıdır.")
        sayi = int(deger)
    else:


        metin = str(deger).strip()
        rakamlar = metin
        if metin.startswith("-") or metin.startswith("+"):
            rakamlar = metin[1:]
        if not sadece_rakam_mi(rakamlar):
            raise DogrulamaHatasi(alan_adi + " sayı olmalıdır.")
        sayi = int(metin)

    if sayi < en_az:
        raise DogrulamaHatasi(
            alan_adi + " en az " + str(en_az) + " olmalıdır.")
    if en_cok is not None and sayi > en_cok:
        raise DogrulamaHatasi(
            alan_adi + " en fazla " + str(en_cok) + " olabilir.")
    return sayi


def ondalik_sayiya_cevir(deger, alan_adi):

















    hata_mesaji = alan_adi + " sayı olmalıdır (ör. 1800 veya 1800,50)."

    if isinstance(deger, bool):
        raise DogrulamaHatasi(hata_mesaji)
    if isinstance(deger, int) or isinstance(deger, float):
        sayi = float(deger)


        if sayi != sayi or sayi == float("inf") or sayi == float("-inf"):
            raise DogrulamaHatasi(hata_mesaji)
        return sayi


    metin = str(deger).strip()
    for fazlalik in ["TL", "tl", "₺", "%", " "]:
        metin = metin.replace(fazlalik, "")



    isaret = ""
    if metin.startswith("-"):
        isaret = "-"
        metin = metin[1:]

    parcalar = metin.replace(",", ".").split(".")

    for parca in parcalar:
        if not sadece_rakam_mi(parca):
            raise DogrulamaHatasi(hata_mesaji)


    if len(parcalar) >= 3:
        if len(parcalar[0]) > 3:
            raise DogrulamaHatasi(hata_mesaji)
        for parca in parcalar[1:-1]:
            if len(parca) != 3:
                raise DogrulamaHatasi(hata_mesaji)

    if len(parcalar) == 1:
        tam_kisim = parcalar[0]
        kurus_kisim = "0"
    elif len(parcalar[-1]) == 3 and parcalar[0] != "0":


        tam_kisim = "".join(parcalar)
        kurus_kisim = "0"
    else:

        tam_kisim = "".join(parcalar[:-1])
        kurus_kisim = parcalar[-1]


    return float(isaret + tam_kisim + "." + kurus_kisim)


def fiyat_dogrula(deger, alan_adi="Gecelik fiyat", sifir_olabilir=False):






    if bos_mu(deger):
        raise DogrulamaHatasi(alan_adi + " boş bırakılamaz.")


    sayi = round(ondalik_sayiya_cevir(deger, alan_adi), 2)

    if sayi < 0:
        raise DogrulamaHatasi(alan_adi + " negatif olamaz.")
    if sayi == 0 and not sifir_olabilir:
        raise DogrulamaHatasi(alan_adi + " sıfırdan büyük olmalıdır.")
    if sayi > 1000000:
        raise DogrulamaHatasi(alan_adi + " en fazla 1.000.000 TL olabilir.")
    return sayi


def oran_dogrula(deger, alan_adi, en_cok=1.0):












    if bos_mu(deger):
        raise DogrulamaHatasi(alan_adi + " boş bırakılamaz.")
    sayi = ondalik_sayiya_cevir(deger, alan_adi)

    if sayi < 0:
        raise DogrulamaHatasi(alan_adi + " negatif olamaz.")


    if "%" in str(deger) or sayi > 1:
        sayi = sayi / 100
    if sayi > en_cok:
        raise DogrulamaHatasi(
            alan_adi + " en fazla %" + str(int(en_cok * 100)) + " olabilir.")
    return round(sayi, 4)






def oda_tipi_dogrula(deger, alan_adi="Oda tipi"):





    if bos_mu(deger):
        raise DogrulamaHatasi(alan_adi + " seçilmelidir.")
    aranan = turkce_kucult(str(deger).strip())
    for tip in ODA_TIPLERI:
        if turkce_kucult(tip) == aranan:
            return tip
    raise DogrulamaHatasi(
        alan_adi + " şunlardan biri olmalıdır: " + ", ".join(ODA_TIPLERI) + ".")
