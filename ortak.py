





import json
import secrets
import threading
import time

from otel.hatalar import OtelHatasi
from otel.hesaplar import Hesaplar
from web.py import kopru



kilit = threading.Lock()
oturumlar = {}
hesaplar = None
OTURUM_SURESI = 3600


def kur(klasor):
    global hesaplar
    klasor.mkdir(parents=True, exist_ok=True)
    kopru.VERI_KLASORU = str(klasor.resolve())
    kopru.baslat({"demo": not (klasor / "ayarlar.json").exists()})
    hesaplar = Hesaplar(str(klasor))
    oturumlar.clear()


def cevap(veri):
    return {"tamam": True, "veri": veri}


def hata(metin, tur="YetkiHatasi"):
    return {"tamam": False, "hata": metin, "tur": tur}


def istek(kimlik, ad, veri):
    with kilit:

        simdi = time.time()
        for anahtar in list(oturumlar):
            if oturumlar[anahtar]["son"] < simdi:
                del oturumlar[anahtar]
        if kimlik not in oturumlar or ad == "uye_cikis":
            oturumlar.pop(kimlik, None)
            kimlik = secrets.token_urlsafe(32)
            oturumlar[kimlik] = {"posta": None, "yonetici": False, "bilet": set()}
        oturum = oturumlar[kimlik]
        oturum["son"] = simdi + OTURUM_SURESI
        try:
            sonuc = isle(oturum, ad, veri)
        except OtelHatasi as h:
            sonuc = hata(h.mesaj, type(h).__name__)
        return kimlik, sonuc


def biletleri_oku(posta):

    biletler = []
    for no in hesaplar.biletler(posta):
        sonuc = json.loads(kopru.cagir("rezervasyon_bul", json.dumps({"rezervasyon_no": no})))
        if sonuc["tamam"]:
            biletler.append(sonuc["veri"])
    return biletler


def isle(oturum, ad, veri):
    posta = oturum["posta"]
    if ad == "uye_cikis":
        return cevap(True)
    if ad == "uye_kayit":
        posta = hesaplar.kayit(veri.get("posta"), veri.get("parola"), veri.get("ad"),
                               veri.get("soyad"), veri.get("telefon"))
        oturum.update(posta=posta, bilet=set(), yonetici=False)
        return cevap(True)
    if ad == "uye_giris":
        posta = hesaplar.giris(veri.get("posta"), veri.get("parola"))
        oturum.update(posta=posta, bilet=set(), yonetici=False)
        return cevap(True)

    if ad in ("profil", "parola_degistir") and not posta:
        return hata("Oturumunuz sona erdi. Hesabınıza yeniden giriş yapın.")
    if ad == "profil":
        hesaplar.profil_guncelle(posta, veri.get("ad"), veri.get("soyad"), veri.get("telefon"))
        return cevap(True)
    if ad == "parola_degistir":
        hesaplar.parola_degistir(posta, veri.get("eski_parola"), veri.get("yeni_parola"))

        for anahtar, diger in list(oturumlar.items()):
            if diger is not oturum and diger["posta"] == posta:
                del oturumlar[anahtar]
        return cevap(True)
    if ad == "hesap":
        if not posta:
            return cevap(None)
        return cevap(dict(posta=posta, profil=hesaplar.profil(posta),
                          biletler=biletleri_oku(posta)))

    if ad == "sifirla":
        return hata("Ortak kayıtlar tarayıcıdan silinemez.")
    if ad == "baslat":
        return cevap(kopru.genel_bilgi())

    kopru.yonetici_girdi = oturum["yonetici"]
    if ad in ("rezervasyon_bul", "rezervasyon_iptal") and not kopru.yonetici_girdi:
        no = str(veri.get("rezervasyon_no", "")).strip().upper()

        if not (no in oturum["bilet"] or hesaplar.bilet_acilabilir_mi(no, posta, veri.get("kod"))):
            return hata("Bilet numarasını ve misafir kodunu kontrol edin veya hesabınıza girin.")
        oturum["bilet"].add(no)
        veri["rezervasyon_no"] = no


    if ad == "rezervasyon_olustur":
        if "onay_posta" in veri and veri["onay_posta"] != posta:
            return hata("Oturumunuz değişti. Sayfayı yenileyip hesabınızı kontrol edin.")
        if "onay_fiyati" in veri:
            guncel = kopru.rezervasyon_onizle(veri)
            if guncel["fiyat"] != veri["onay_fiyati"]:
                return hata("Ücret değişti. Oda seçimine dönüp güncel tutarı kontrol edin.",
                            "FiyatDegisti")

    sonuc = json.loads(kopru.cagir(ad, json.dumps(veri)))
    if ad == "rezervasyon_onizle" and sonuc["tamam"]:

        sonuc["veri"]["onay_posta"] = posta
    if sonuc["tamam"]:
        if ad in ("yonetici_girisi", "yonetici_cikisi"):
            oturum["yonetici"] = kopru.yonetici_girdi
        if ad == "rezervasyon_olustur":
            no = sonuc["veri"]["rezervasyon_no"]
            sonuc["veri"]["kod"] = hesaplar.bilet_ekle(no, posta)
            oturum["bilet"].add(no)
        if ad == "yonetici_rezervasyon_olustur":


            sonuc["veri"]["kod"] = hesaplar.bilet_ekle(sonuc["veri"]["rezervasyon_no"])
        if ad == "yonetici_sifre_degistir":

            for diger in oturumlar.values():
                if diger is not oturum:
                    diger["yonetici"] = False
    return sonuc
