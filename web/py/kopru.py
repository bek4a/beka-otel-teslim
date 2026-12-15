




























import json
import os

from otel import dogrulama
from otel import ornek_veri
from otel import tarih_araclari
from otel.depo import VeriDeposu
from otel.hatalar import OtelHatasi, YetkiHatasi
from otel.istatistik import Raporlar
from otel.modeller import ODA_TIPLERI
from otel.otel_servisi import Otel



VERI_KLASORU = "/veri"



otel = None
raporlar = None

yonetici_girdi = False






def _iso(tarih):





    return tarih.isoformat()


def _oda_sozlugu(oda):

    return oda.sozluge_cevir()


def _rezervasyon_sozlugu(rezervasyon):







    sozluk = rezervasyon.sozluge_cevir()
    sozluk["gece_sayisi"] = rezervasyon.gece_sayisi()
    sozluk["gorunen_durum"] = rezervasyon.gorunen_durum(otel.bugun())
    sozluk["musteri_tam_ad"] = rezervasyon.musteri.tam_ad()
    sozluk["giris_iso"] = _iso(rezervasyon.giris_tarihi)
    sozluk["cikis_iso"] = _iso(rezervasyon.cikis_tarihi)

    if rezervasyon.oda_no in otel.odalar:
        sozluk["oda"] = _oda_sozlugu(otel.odalar[rezervasyon.oda_no])
    else:
        sozluk["oda"] = None
    return sozluk


def _rezervasyon_listesi(rezervasyonlar):

    sonuc = []
    for rezervasyon in rezervasyonlar:
        sonuc.append(_rezervasyon_sozlugu(rezervasyon))
    return sonuc


def _onizleme_sozlugu(onizleme):


    return {
        "oda": _oda_sozlugu(onizleme["oda"]),
        "giris": tarih_araclari.tarih_yaz(onizleme["giris"]),
        "cikis": tarih_araclari.tarih_yaz(onizleme["cikis"]),
        "giris_gun": tarih_araclari.gun_adi(onizleme["giris"]),
        "cikis_gun": tarih_araclari.gun_adi(onizleme["cikis"]),
        "kisi_sayisi": onizleme["kisi_sayisi"],
        "fiyat": onizleme["fiyat"],
    }


def _bos_ise_none(deger):

    if deger is None or str(deger).strip() == "":
        return None
    return deger

















def baslat(a):








    global otel, raporlar, yonetici_girdi
    otel = Otel(VeriDeposu(VERI_KLASORU))
    raporlar = Raporlar(otel)
    yonetici_girdi = False

    if a.get("demo"):
        ornek_veri.demo_rezervasyonlari_olustur(otel)

    return genel_bilgi()


def genel_bilgi():

    bugun = otel.bugun()
    return {
        "otel_adi": otel.ayarlar["otel_adi"],
        "bugun": tarih_araclari.tarih_yaz(bugun),
        "bugun_iso": _iso(bugun),
        "bugun_gun": tarih_araclari.gun_adi(bugun),
        "oda_tipleri": ODA_TIPLERI,
        "ay_adlari": tarih_araclari.AY_ADLARI,
    }


def sifirla(a):





    if os.path.exists(VERI_KLASORU):
        for dosya_adi in os.listdir(VERI_KLASORU):
            os.remove(os.path.join(VERI_KLASORU, dosya_adi))
    return baslat({"demo": True})






def odalari_listele(a):

    odalar = otel.odalari_listele(
        _bos_ise_none(a.get("oda_tipi")),
        _bos_ise_none(a.get("min_fiyat")),
        _bos_ise_none(a.get("max_fiyat")))
    sonuc = []
    for oda in odalar:
        bilgi = _oda_sozlugu(oda)


        if a.get("hafta"):
            bilgi["hafta"] = []
            for gece in otel.haftalik_musaitlik(oda.oda_no):
                bilgi["hafta"].append({"gun": _iso(gece["gun"]),
                                       "ad": gece["ad"], "musait": gece["musait"]})
        sonuc.append(bilgi)
    return sonuc


def uygun_odalari_bul(a):

    bulunanlar = otel.uygun_odalari_bul(
        a.get("giris"), a.get("cikis"), a.get("kisi_sayisi"),
        _bos_ise_none(a.get("oda_tipi")),
        _bos_ise_none(a.get("min_fiyat")),
        _bos_ise_none(a.get("max_fiyat")))
    sonuc = []
    for satir in bulunanlar:
        sonuc.append({"oda": _oda_sozlugu(satir["oda"]), "fiyat": satir["fiyat"]})
    return sonuc


def rezervasyon_onizle(a):

    onizleme = otel.rezervasyon_onizle(
        a.get("oda_no"), a.get("giris"), a.get("cikis"), a.get("kisi_sayisi"))
    return _onizleme_sozlugu(onizleme)


def musteri_dogrula(a):








    return {
        "ad": dogrulama.ad_dogrula(a.get("ad")),
        "soyad": dogrulama.soyad_dogrula(a.get("soyad")),
        "telefon": dogrulama.telefon_dogrula(a.get("telefon")),
    }


def rezervasyon_olustur(a):

    rezervasyon = otel.rezervasyon_olustur(
        a.get("ad"), a.get("soyad"), a.get("telefon"), a.get("oda_no"),
        a.get("giris"), a.get("cikis"), a.get("kisi_sayisi"))
    return _rezervasyon_sozlugu(rezervasyon)


def yonetici_rezervasyon_olustur(a):





    return rezervasyon_olustur(a)


def rezervasyon_bul(a):

    return _rezervasyon_sozlugu(otel.rezervasyon_bul(a.get("rezervasyon_no")))


def rezervasyon_iptal(a):

    return _rezervasyon_sozlugu(otel.rezervasyon_iptal(a.get("rezervasyon_no")))






def yonetici_girisi(a):





    global yonetici_girdi
    otel.yonetici_girisi(a.get("kullanici_adi"), a.get("sifre"))
    yonetici_girdi = True
    return True


def yonetici_cikisi(a):

    global yonetici_girdi
    yonetici_girdi = False
    return True


def yonetici_sifre_degistir(a):

    otel.yonetici_sifre_degistir(a.get("eski_sifre"), a.get("yeni_sifre"))
    return True


def oda_ekle(a):

    oda = otel.oda_ekle(a.get("oda_no"), a.get("oda_tipi"), a.get("kapasite"),
                        a.get("gecelik_fiyat"), a.get("aciklama", ""))
    return _oda_sozlugu(oda)


def oda_guncelle(a):

    oda = otel.oda_guncelle(a.get("oda_no"), a.get("oda_tipi"), a.get("kapasite"),
                            a.get("gecelik_fiyat"), a.get("aciklama", ""))
    return _oda_sozlugu(oda)


def oda_sil(a):

    otel.oda_sil(a.get("oda_no"))
    return True


def rezervasyonlari_listele(a):

    return _rezervasyon_listesi(
        otel.rezervasyonlari_listele(a.get("arama", ""), a.get("durum")))


def rezervasyon_guncelle(a):


    rezervasyon = otel.rezervasyon_guncelle(
        a.get("rezervasyon_no"), a.get("oda_no"), a.get("giris"), a.get("cikis"),
        a.get("kisi_sayisi"), a.get("ad"), a.get("soyad"), a.get("telefon"))
    return _rezervasyon_sozlugu(rezervasyon)


def musterileri_listele(a):

    return otel.musterileri_listele(a.get("arama", ""))


def musteri_gecmisi(a):

    return _rezervasyon_listesi(otel.musteri_gecmisi(a.get("telefon")))


def ozet(a):

    return raporlar.ozet(_bos_ise_none(a.get("tarih")))


def gunluk_durum(a):

    tarih = _bos_ise_none(a.get("tarih"))
    if tarih is None:
        tarih = otel.bugun()
    durum = raporlar.gunluk_durum(tarih)


    dolu = []
    for satir in durum["dolu"]:
        dolu.append({
            "oda": _oda_sozlugu(satir["oda"]),
            "rezervasyon": _rezervasyon_sozlugu(satir["rezervasyon"]),
        })
    bos = []
    for oda in durum["bos"]:
        bos.append(_oda_sozlugu(oda))

    return {
        "tarih": tarih_araclari.tarih_yaz(durum["tarih"]),
        "tarih_iso": _iso(durum["tarih"]),
        "gun_adi": tarih_araclari.gun_adi(durum["tarih"]),
        "dolu": dolu,
        "bos": bos,
        "doluluk_orani": durum["doluluk_orani"],
        "girisler": _rezervasyon_listesi(durum["girisler"]),
        "cikislar": _rezervasyon_listesi(durum["cikislar"]),
    }


def istatistikler(a):





    yil = _bos_ise_none(a.get("yil"))
    if yil is None:
        yil = otel.bugun().year
    yil = int(yil)


    seri = []
    for nokta in raporlar.doluluk_serisi(otel.bugun(), 14):
        seri.append({
            "tarih": tarih_araclari.tarih_yaz(nokta["tarih"]),
            "oran": nokta["oran"],
        })

    return {
        "yil": yil,
        "aylik_gelir": raporlar.aylik_gelir(yil),
        "tip_gelir": raporlar.oda_tipine_gore_gelir(),
        "tip_adet": raporlar.oda_tipine_gore_rezervasyon(),
        "en_cok_tip": raporlar.en_cok_tercih_edilen_oda_tipi(),
        "en_cok_oda": raporlar.en_cok_rezerve_edilen_oda(),
        "ortalama_konaklama": raporlar.ortalama_konaklama_suresi(),
        "doluluk_serisi": seri,
        "ozet": raporlar.ozet(),
    }


def oda_takvimi(a):






    yil = int(a.get("yil"))
    ay = int(a.get("ay"))
    takvim = raporlar.oda_takvimi(yil, ay)
    satirlar = []
    for oda_no in sorted(takvim):
        satirlar.append({
            "oda_no": oda_no,
            "oda_tipi": otel.odalar[oda_no].oda_tipi,
            "gunler": takvim[oda_no],
        })
    return {
        "yil": yil,
        "ay": ay,
        "ay_adi": tarih_araclari.ay_adi(ay),
        "gun_sayisi": tarih_araclari.ayin_gun_sayisi(yil, ay),
        "satirlar": satirlar,
    }


def fiyat_ayarlari(a):

    return otel.ayarlar["fiyatlandirma"]


def fiyat_ayarlarini_guncelle(a):

    return otel.fiyat_ayarlarini_guncelle(
        a.get("hafta_sonu_zam_orani"), a.get("uzun_konaklama_gece"),
        a.get("uzun_konaklama_indirim_orani"))


def gelir_raporu_csv(a):







    basliklar, satirlar = raporlar.gelir_raporu_satirlari()
    return _csv_metni("gelir_raporu.csv", basliklar, satirlar)


def rezervasyon_listesi_csv(a):





    basliklar, satirlar = raporlar.rezervasyon_listesi_satirlari()
    return _csv_metni("rezervasyon_listesi.csv", basliklar, satirlar)


def _csv_metni(dosya_adi, basliklar, satirlar):


    yol = os.path.join(VERI_KLASORU, dosya_adi)
    otel.depo.csv_disa_aktar(yol, basliklar, satirlar)
    with open(yol, "r", encoding="utf-8-sig", newline="") as dosya:
        metin = dosya.read()
    os.remove(yol)
    return {"dosya_adi": dosya_adi, "icerik": metin}






def cakisma_kontrol(a):





    cakisiyor = tarih_araclari.tarihler_cakisiyor_mu(
        tarih_araclari.tarih_coz(a.get("giris1")),
        tarih_araclari.tarih_coz(a.get("cikis1")),
        tarih_araclari.tarih_coz(a.get("giris2")),
        tarih_araclari.tarih_coz(a.get("cikis2")))
    return {"cakisiyor": cakisiyor}









ISLEMLER = {
    "baslat": baslat,
    "sifirla": sifirla,
    "odalari_listele": odalari_listele,
    "uygun_odalari_bul": uygun_odalari_bul,
    "rezervasyon_onizle": rezervasyon_onizle,
    "musteri_dogrula": musteri_dogrula,
    "rezervasyon_olustur": rezervasyon_olustur,
    "yonetici_rezervasyon_olustur": yonetici_rezervasyon_olustur,
    "yonetici_sifre_degistir": yonetici_sifre_degistir,
    "rezervasyon_bul": rezervasyon_bul,
    "rezervasyon_iptal": rezervasyon_iptal,
    "yonetici_girisi": yonetici_girisi,
    "yonetici_cikisi": yonetici_cikisi,
    "oda_ekle": oda_ekle,
    "oda_guncelle": oda_guncelle,
    "oda_sil": oda_sil,
    "rezervasyonlari_listele": rezervasyonlari_listele,
    "rezervasyon_guncelle": rezervasyon_guncelle,
    "musterileri_listele": musterileri_listele,
    "musteri_gecmisi": musteri_gecmisi,
    "ozet": ozet,
    "gunluk_durum": gunluk_durum,
    "istatistikler": istatistikler,
    "oda_takvimi": oda_takvimi,
    "fiyat_ayarlari": fiyat_ayarlari,
    "fiyat_ayarlarini_guncelle": fiyat_ayarlarini_guncelle,
    "gelir_raporu_csv": gelir_raporu_csv,
    "rezervasyon_listesi_csv": rezervasyon_listesi_csv,
    "cakisma_kontrol": cakisma_kontrol,
}



YONETICI_ISLEMLERI = [
    "oda_ekle", "oda_guncelle", "oda_sil", "rezervasyonlari_listele",
    "rezervasyon_guncelle", "musterileri_listele", "musteri_gecmisi", "ozet",
    "gunluk_durum", "istatistikler", "oda_takvimi", "fiyat_ayarlari",
    "fiyat_ayarlarini_guncelle", "gelir_raporu_csv", "rezervasyon_listesi_csv",
    "yonetici_rezervasyon_olustur", "yonetici_sifre_degistir",
]



DEGISTIREN_ISLEMLER = [
    "baslat", "sifirla", "rezervasyon_olustur", "rezervasyon_iptal",
    "oda_ekle", "oda_guncelle", "oda_sil", "rezervasyon_guncelle",
    "fiyat_ayarlarini_guncelle", "yonetici_rezervasyon_olustur",
    "yonetici_sifre_degistir",
]


OTELSIZ_ISLEMLER = ["baslat", "sifirla", "cakisma_kontrol"]


def _json_yap(sozluk):

    return json.dumps(sozluk, ensure_ascii=False)


def cagir(islem_adi, argumanlar_metni="{}"):
















    try:
        argumanlar = json.loads(argumanlar_metni)

        if islem_adi not in ISLEMLER:
            raise OtelHatasi("Bilinmeyen işlem: " + str(islem_adi))
        if otel is None and islem_adi not in OTELSIZ_ISLEMLER:
            raise OtelHatasi("Otel verileri henüz yüklenmedi.")

        if islem_adi in YONETICI_ISLEMLERI and not yonetici_girdi:
            raise YetkiHatasi("Bu işlem için yönetici girişi yapmalısınız.")

        veri = ISLEMLER[islem_adi](argumanlar)
        return _json_yap({
            "tamam": True,
            "veri": veri,
            "degisti": islem_adi in DEGISTIREN_ISLEMLER,
        })
    except OtelHatasi as hata:

        return _json_yap({
            "tamam": False,
            "hata": hata.mesaj,
            "tur": type(hata).__name__,
        })
    except Exception as hata:

        return _json_yap({
            "tamam": False,
            "hata": "Beklenmeyen bir hata oluştu: " + str(hata),
            "tur": type(hata).__name__,
        })
