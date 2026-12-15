
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
import ortak


class OrtakTest(unittest.TestCase):
    def setUp(self):
        klasor = tempfile.TemporaryDirectory()
        self.addCleanup(klasor.cleanup)
        ortak.kur(Path(klasor.name))
        self.veri = dict(ad="Deniz", soyad="Örnek", telefon="05000000000",
                         oda_no=202, kisi_sayisi=2,
                         giris=(date.today()+timedelta(days=400)).isoformat(),
                         cikis=(date.today()+timedelta(days=402)).isoformat())

    def uye(self, posta):
        oturum, cevap = ortak.istek(None, "uye_kayit", dict(
            self.veri, posta=posta, parola="deneme-uzun-parola"))
        self.assertTrue(cevap["tamam"], cevap)
        return oturum

    def test_onayda_oturum_degisti(self):
        uye = self.uye("deniz@example.test")
        _, sonuc = ortak.istek(uye, "rezervasyon_onizle", self.veri)
        ozet = sonuc["veri"]
        veri = dict(self.veri, onay_posta=ozet["onay_posta"], onay_fiyati=ozet["fiyat"])
        ortak.istek(uye, "uye_cikis", {})
        _, sonuc = ortak.istek(uye, "rezervasyon_olustur", veri)
        self.assertFalse(sonuc["tamam"])
        self.assertIn("Oturum", sonuc["hata"])
        self.assertTrue(ortak.istek(None, "rezervasyon_onizle", veri)[1]["tamam"])

    def test_onayda_fiyat_degisti(self):
        oturum, sonuc = ortak.istek(None, "rezervasyon_onizle", self.veri)
        ozet = sonuc["veri"]
        veri = dict(self.veri, onay_posta=None, onay_fiyati=ozet["fiyat"])
        otel = ortak.kopru.otel
        oda = otel.oda_getir(202)
        otel.oda_guncelle(202, oda.oda_tipi, oda.kapasite, oda.gecelik_fiyat + 100, oda.aciklama)
        _, red = ortak.istek(oturum, "rezervasyon_olustur", veri)
        self.assertEqual(red["tur"], "FiyatDegisti")

        _, yeni = ortak.istek(oturum, "rezervasyon_onizle", veri)
        veri["onay_fiyati"] = yeni["veri"]["fiyat"]
        self.assertTrue(ortak.istek(oturum, "rezervasyon_olustur", veri)[1]["tamam"])

    def test_hesap_ayrimi(self):
        a = self.uye("a@example.test")
        b = self.uye("b@example.test")
        _, r = ortak.istek(a, "rezervasyon_olustur", self.veri)
        no = dict(rezervasyon_no=r["veri"]["rezervasyon_no"])
        self.assertIsNone(r["veri"]["kod"])

        ikinci = dict(self.veri, oda_no=203)
        self.assertTrue(ortak.istek(a, "rezervasyon_olustur", ikinci)[1]["tamam"])
        biletler = ortak.istek(a, "hesap", {})[1]["veri"]["biletler"]
        self.assertEqual(len(biletler), 2)
        self.assertEqual(ortak.istek(b, "hesap", {})[1]["veri"]["biletler"], [])
        for islem in ("rezervasyon_bul", "rezervasyon_iptal", "musterileri_listele", "sifirla"):
            self.assertFalse(ortak.istek(b, islem, no)[1]["tamam"])
        self.assertTrue(ortak.istek(a, "rezervasyon_bul", no)[1]["tamam"])
        ortak.istek(a, "uye_cikis", {})
        self.assertFalse(ortak.istek(a, "rezervasyon_bul", no)[1]["tamam"])

    def test_misafir(self):
        _, r = ortak.istek(None, "rezervasyon_olustur", self.veri)
        no = dict(rezervasyon_no=r["veri"]["rezervasyon_no"], kod="yanlış")
        self.assertFalse(ortak.istek(None, "rezervasyon_bul", no)[1]["tamam"])
        no["kod"] = r["veri"]["kod"]
        self.assertTrue(ortak.istek(None, "rezervasyon_bul", no)[1]["tamam"])

    def giris(self, parola, posta="a@example.test"):
        return ortak.istek(None, "uye_giris", dict(posta=posta, parola=parola))

    def test_parola_degistirme(self):
        a = self.uye("a@example.test")
        ikinci, cevap = self.giris("deneme-uzun-parola")
        self.assertTrue(cevap["tamam"])
        degistir = lambda eski, yeni: ortak.istek(a, "parola_degistir",
                                                 dict(eski_parola=eski, yeni_parola=yeni))[1]
        self.assertEqual(degistir("yanlis-parola-1", "yepyeni-parola-1")["hata"],
                         "Mevcut şifreniz hatalı.")
        self.assertFalse(degistir("deneme-uzun-parola", "kisa")["tamam"])
        self.assertFalse(degistir("deneme-uzun-parola", "deneme-uzun-parola")["tamam"])
        self.assertTrue(degistir("deneme-uzun-parola", "yepyeni-parola-1")["tamam"])

        self.assertFalse(self.giris("deneme-uzun-parola")[1]["tamam"])
        self.assertTrue(self.giris("yepyeni-parola-1")[1]["tamam"])
        self.assertIsNone(ortak.istek(ikinci, "hesap", {})[1]["veri"])
        self.assertEqual(ortak.istek(a, "hesap", {})[1]["veri"]["posta"], "a@example.test")

    def test_girissiz_hesap_islemleri(self):
        for islem in ("profil", "parola_degistir"):
            cevap = ortak.istek(None, islem, dict(eski_parola="x", yeni_parola="y"))[1]
            self.assertIn("giriş yapın", cevap["hata"])

    def test_es_zamanli(self):
        with ThreadPoolExecutor(2) as havuz:
            talepler = [havuz.submit(ortak.istek, None, "rezervasyon_olustur", self.veri)
                        for _ in range(2)]
        self.assertEqual(sum(t.result()[1]["tamam"] for t in talepler), 1)

    def test_yonetici_islemleri(self):

        musteri = self.uye("a@example.test")
        self.assertFalse(ortak.istek(musteri, "yonetici_rezervasyon_olustur", self.veri)[1]["tamam"])
        self.assertFalse(ortak.istek(musteri, "yonetici_sifre_degistir",
                                     dict(eski_sifre="beka2026", yeni_sifre="yepyeni"))[1]["tamam"])
        yonetici, cevap = ortak.istek(None, "yonetici_girisi",
                                      dict(kullanici_adi="admin", sifre="beka2026"))
        self.assertTrue(cevap["tamam"], cevap)
        diger, _ = ortak.istek(None, "yonetici_girisi", dict(kullanici_adi="admin", sifre="beka2026"))

        r = ortak.istek(yonetici, "yonetici_rezervasyon_olustur", self.veri)[1]
        self.assertTrue(r["tamam"], r)
        self.assertEqual(len(r["veri"]["kod"]), 16)
        no = dict(rezervasyon_no=r["veri"]["rezervasyon_no"], kod=r["veri"]["kod"])
        self.assertTrue(ortak.istek(None, "rezervasyon_bul", no)[1]["tamam"])
        self.assertEqual(ortak.istek(musteri, "hesap", {})[1]["veri"]["biletler"], [])

        degistir = lambda eski, yeni: ortak.istek(
            yonetici, "yonetici_sifre_degistir", dict(eski_sifre=eski, yeni_sifre=yeni))[1]
        self.assertFalse(degistir("yanlis", "yepyeni")["tamam"])
        self.assertTrue(degistir("beka2026", "yepyeni")["tamam"])
        self.assertFalse(ortak.istek(diger, "ozet", {})[1]["tamam"])
        self.assertTrue(ortak.istek(yonetici, "ozet", {})[1]["tamam"])
        self.assertFalse(ortak.istek(None, "yonetici_girisi",
                                     dict(kullanici_adi="admin", sifre="beka2026"))[1]["tamam"])
