























import os
import sys
import unittest
from datetime import date



sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from otel import tarih_araclari
from otel.hatalar import DogrulamaHatasi


class TarihCozmeTestleri(unittest.TestCase):


    def test_standart_bicim(self):
        self.assertEqual(tarih_araclari.tarih_coz("14.12.2026"), date(2026, 12, 14))

    def test_farkli_yazimlar_kabul_edilir(self):

        beklenen = date(2026, 12, 14)
        for metin in ["14/12/2026", "14-12-2026", "2026-12-14", " 14.12.2026 ", "14.12.2026"]:
            self.assertEqual(tarih_araclari.tarih_coz(metin), beklenen)

    def test_tek_haneli_gun_ve_ay(self):
        self.assertEqual(tarih_araclari.tarih_coz("5.1.2027"), date(2027, 1, 5))

    def test_date_nesnesi_aynen_doner(self):
        tarih = date(2026, 12, 14)
        self.assertEqual(tarih_araclari.tarih_coz(tarih), tarih)

    def test_hatali_tarihler_dogrulama_hatasi_verir(self):

        hatalilar = ["31.02.2026", "14.13.2026", "abc", "14.12", "", None,
                     "14.aralık.2026", "14.12.26", "0.0.0"]
        for metin in hatalilar:
            with self.assertRaises(DogrulamaHatasi):
                tarih_araclari.tarih_coz(metin)

    def test_hata_mesajinda_alan_adi_gecer(self):
        try:
            tarih_araclari.tarih_coz("yarın", "Giriş tarihi")
            self.fail("Hata bekleniyordu")
        except DogrulamaHatasi as hata:
            self.assertIn("Giriş tarihi", hata.mesaj)

    def test_tarih_yaz(self):
        self.assertEqual(tarih_araclari.tarih_yaz(date(2026, 1, 5)), "05.01.2026")

    def test_yaz_ve_coz_birbirinin_tersidir(self):
        tarih = date(2026, 12, 14)
        self.assertEqual(tarih_araclari.tarih_coz(tarih_araclari.tarih_yaz(tarih)), tarih)

    def test_alt_cizgili_ve_isaretli_yazimlar_reddedilir(self):

        for metin in ["1_4.12.2026", "14.1_2.2026", "+14.12.2026", "14..2026"]:
            with self.assertRaises(DogrulamaHatasi):
                tarih_araclari.tarih_coz(metin)

        self.assertEqual(tarih_araclari.tarih_coz(" 14 . 12 . 2026 "),
                         date(2026, 12, 14))


class GeceSayisiTestleri(unittest.TestCase):


    def test_bes_gece(self):

        self.assertEqual(
            tarih_araclari.gece_sayisi(date(2026, 11, 10), date(2026, 11, 15)), 5)

    def test_ay_gecisi(self):

        self.assertEqual(
            tarih_araclari.gece_sayisi(date(2026, 11, 29), date(2026, 12, 2)), 3)

    def test_metin_de_kabul_eder(self):
        self.assertEqual(tarih_araclari.gece_sayisi("14.12.2026", "16.12.2026"), 2)

    def test_geceleri_listele(self):
        geceler = tarih_araclari.geceleri_listele(date(2026, 11, 10), date(2026, 11, 13))

        self.assertEqual(geceler, [date(2026, 11, 10), date(2026, 11, 11), date(2026, 11, 12)])

    def test_ayni_gun_icin_gece_yok(self):
        self.assertEqual(
            tarih_araclari.geceleri_listele(date(2026, 11, 10), date(2026, 11, 10)), [])


class CakismaTestleri(unittest.TestCase):


    def setUp(self):
        self.giris = date(2026, 11, 10)
        self.cikis = date(2026, 11, 15)

    def cakisiyor_mu(self, gun1, gun2):

        return tarih_araclari.tarihler_cakisiyor_mu(
            date(2026, 11, gun1), date(2026, 11, gun2), self.giris, self.cikis)

    def test_odevdeki_ornek_cakisir(self):

        self.assertTrue(self.cakisiyor_mu(12, 17))

    def test_cikis_gunu_giris_serbest(self):

        self.assertFalse(self.cakisiyor_mu(15, 18))

    def test_giris_gununde_biten_cakismaz(self):

        self.assertFalse(self.cakisiyor_mu(5, 10))

    def test_ic_ice(self):

        self.assertTrue(self.cakisiyor_mu(11, 13))

    def test_kapsayan(self):

        self.assertTrue(self.cakisiyor_mu(8, 20))

    def test_ayni_tarihler(self):
        self.assertTrue(self.cakisiyor_mu(10, 15))

    def test_bastan_tasan(self):

        self.assertTrue(self.cakisiyor_mu(8, 11))

    def test_tek_gecelik_son_gece(self):

        self.assertTrue(self.cakisiyor_mu(14, 15))

    def test_tamamen_once_ve_sonra(self):
        self.assertFalse(self.cakisiyor_mu(1, 5))
        self.assertFalse(self.cakisiyor_mu(20, 25))

    def test_sira_onemsiz(self):

        self.assertEqual(
            tarih_araclari.tarihler_cakisiyor_mu(
                self.giris, self.cikis, date(2026, 11, 12), date(2026, 11, 17)),
            self.cakisiyor_mu(12, 17))


class DigerTarihTestleri(unittest.TestCase):


    def test_hafta_sonu_cuma_ve_cumartesi_geceleri(self):

        self.assertFalse(tarih_araclari.hafta_sonu_mu(date(2026, 12, 14)))
        self.assertFalse(tarih_araclari.hafta_sonu_mu(date(2026, 12, 17)))
        self.assertTrue(tarih_araclari.hafta_sonu_mu(date(2026, 12, 18)))
        self.assertTrue(tarih_araclari.hafta_sonu_mu(date(2026, 12, 19)))
        self.assertFalse(tarih_araclari.hafta_sonu_mu(date(2026, 12, 20)))

    def test_ay_adi(self):
        self.assertEqual(tarih_araclari.ay_adi(1), "Ocak")
        self.assertEqual(tarih_araclari.ay_adi(8), "Ağustos")
        self.assertEqual(tarih_araclari.ay_adi(12), "Aralık")

    def test_gecersiz_ay_numarasi(self):
        for ay in [0, 13, "abc"]:
            with self.assertRaises(DogrulamaHatasi):
                tarih_araclari.ay_adi(ay)

    def test_gun_adi(self):
        self.assertEqual(tarih_araclari.gun_adi(date(2026, 12, 14)), "Pazartesi")

    def test_ayin_gun_sayisi(self):
        self.assertEqual(tarih_araclari.ayin_gun_sayisi(2026, 12), 31)
        self.assertEqual(tarih_araclari.ayin_gun_sayisi(2026, 2), 28)
        self.assertEqual(tarih_araclari.ayin_gun_sayisi(2028, 2), 29)

    def test_bugun_date_dondurur(self):
        self.assertIsInstance(tarih_araclari.bugun(), date)


if __name__ == "__main__":
    unittest.main()
