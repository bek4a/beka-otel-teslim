





















import os
import sys
import unittest



sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from otel import dogrulama
from otel.hatalar import DogrulamaHatasi, OtelHatasi


class AdSoyadTestleri(unittest.TestCase):


    def test_gecerli_adlar_duzeltilerek_doner(self):
        self.assertEqual(dogrulama.ad_dogrula("Ayşe"), "Ayşe")

        self.assertEqual(dogrulama.ad_dogrula("  mehmet   ali "), "Mehmet Ali")

    def test_turkce_harfler(self):
        self.assertEqual(dogrulama.ad_dogrula("ığdır"), "Iğdır")
        self.assertEqual(dogrulama.ad_dogrula("İREM"), "İrem")
        self.assertEqual(dogrulama.soyad_dogrula("çağlayan"), "Çağlayan")
        self.assertEqual(dogrulama.soyad_dogrula("öztürk"), "Öztürk")

    def test_hatali_adlar(self):

        for deger in ["", "   ", None, "A", "Ali3", "Ali_Veli", "123", "@yşe"]:
            with self.assertRaises(DogrulamaHatasi):
                dogrulama.ad_dogrula(deger)

    def test_mesajda_alan_adi_gecer(self):
        try:
            dogrulama.soyad_dogrula("")
            self.fail("Hata bekleniyordu")
        except DogrulamaHatasi as hata:
            self.assertIn("Soyad", hata.mesaj)


class TelefonTestleri(unittest.TestCase):


    def test_farkli_yazimlar_ayni_numaraya_cevrilir(self):
        yazimlar = ["05321112233", "0532 111 22 33", "0532-111-22-33",
                    "(0532) 111 22 33", "+90 532 111 22 33", "+905321112233",
                    "0090 532 111 22 33", "90 532 111 22 33", "532 111 22 33"]
        for yazim in yazimlar:
            self.assertEqual(dogrulama.telefon_dogrula(yazim), "05321112233")

    def test_sabit_hat(self):
        self.assertEqual(dogrulama.telefon_dogrula("0212 555 44 33"), "02125554433")

    def test_hatali_telefonlar(self):

        hatalilar = ["", None, "abc", "0532 111 22", "0532 111 22 333",
                     "0132 111 22 33", "0532 111 2a 33", "12345"]
        for deger in hatalilar:
            with self.assertRaises(DogrulamaHatasi):
                dogrulama.telefon_dogrula(deger)


class TamSayiTestleri(unittest.TestCase):


    def test_gecerli_sayilar(self):
        self.assertEqual(dogrulama.tam_sayi_dogrula("3", "Kişi sayısı"), 3)
        self.assertEqual(dogrulama.tam_sayi_dogrula(" 12 ", "Kişi sayısı"), 12)
        self.assertEqual(dogrulama.tam_sayi_dogrula(4, "Kişi sayısı"), 4)

    def test_metin_yazilirsa_aciklayici_mesaj(self):

        try:
            dogrulama.tam_sayi_dogrula("abc", "Kişi sayısı")
            self.fail("Hata bekleniyordu")
        except DogrulamaHatasi as hata:
            self.assertEqual(hata.mesaj, "Kişi sayısı sayı olmalıdır.")

    def test_negatif_ve_sifir_kabul_edilmez(self):
        for deger in ["-2", "0", -1, 0]:
            with self.assertRaises(DogrulamaHatasi):
                dogrulama.tam_sayi_dogrula(deger, "Kişi sayısı")

    def test_ondalikli_ve_bos_kabul_edilmez(self):
        for deger in ["2.5", "2,5", "", None, True]:
            with self.assertRaises(DogrulamaHatasi):
                dogrulama.tam_sayi_dogrula(deger, "Kişi sayısı")

    def test_sinirlar(self):
        self.assertEqual(dogrulama.tam_sayi_dogrula("0", "Sayaç", 0), 0)
        self.assertEqual(dogrulama.tam_sayi_dogrula("10", "Kapasite", 1, 10), 10)
        with self.assertRaises(DogrulamaHatasi):
            dogrulama.tam_sayi_dogrula("11", "Kapasite", 1, 10)


class FiyatTestleri(unittest.TestCase):


    def test_virgul_ve_nokta_toleransi(self):
        self.assertEqual(dogrulama.fiyat_dogrula("1800"), 1800.0)
        self.assertEqual(dogrulama.fiyat_dogrula("1800,50"), 1800.5)
        self.assertEqual(dogrulama.fiyat_dogrula("1800.5"), 1800.5)
        self.assertEqual(dogrulama.fiyat_dogrula(2900), 2900.0)

    def test_binlik_ayirici(self):

        self.assertEqual(dogrulama.fiyat_dogrula("1.800"), 1800.0)
        self.assertEqual(dogrulama.fiyat_dogrula("1.800,50"), 1800.5)
        self.assertEqual(dogrulama.fiyat_dogrula("12.500 TL"), 12500.0)

    def test_pozitif_olmali(self):
        for deger in ["0", "-100", "-1,5"]:
            with self.assertRaises(DogrulamaHatasi):
                dogrulama.fiyat_dogrula(deger)

    def test_sayi_olmayan_ve_bos(self):
        for deger in ["abc", "", None, "12a", "1,2,3x"]:
            with self.assertRaises(DogrulamaHatasi):
                dogrulama.fiyat_dogrula(deger)

    def test_sifir_izni(self):
        self.assertEqual(dogrulama.fiyat_dogrula("0", "En düşük fiyat", True), 0.0)

    def test_oran(self):

        self.assertEqual(dogrulama.oran_dogrula("0.15", "Zam"), 0.15)
        self.assertEqual(dogrulama.oran_dogrula("0,15", "Zam"), 0.15)
        self.assertEqual(dogrulama.oran_dogrula("15", "Zam"), 0.15)
        self.assertEqual(dogrulama.oran_dogrula("%15", "Zam"), 0.15)
        self.assertEqual(dogrulama.oran_dogrula(0, "Zam"), 0.0)
        for deger in ["-5", "abc", "250", ""]:
            with self.assertRaises(DogrulamaHatasi):
                dogrulama.oran_dogrula(deger, "Zam")

    def test_oran_yuzde_isareti_her_zaman_yuzdedir(self):

        self.assertEqual(dogrulama.oran_dogrula("%1", "Zam"), 0.01)
        self.assertEqual(dogrulama.oran_dogrula("%0,5", "Zam"), 0.005)
        self.assertEqual(dogrulama.oran_dogrula("% 100", "Zam"), 1.0)

        self.assertEqual(dogrulama.oran_dogrula("1", "Zam"), 1.0)
        self.assertEqual(dogrulama.oran_dogrula("0,5", "Zam"), 0.5)
        with self.assertRaises(DogrulamaHatasi):
            dogrulama.oran_dogrula("%250", "Zam")

    def test_fiyat_yuvarlaninca_sifir_oluyorsa_reddedilir(self):

        for deger in ["0,001", "0,004", 0.001]:
            with self.assertRaises(DogrulamaHatasi):
                dogrulama.fiyat_dogrula(deger)
        self.assertEqual(dogrulama.fiyat_dogrula("0,01"), 0.01)
        self.assertEqual(dogrulama.fiyat_dogrula("0,006", "En düşük fiyat", True), 0.01)

    def test_garip_sayi_yazimlari_reddedilir(self):

        for deger in ["1.5.3", "1,5,3", "1.2.3", "1..5", "5,", ",5", "1_800",
                      "1e3", "inf", "nan", "12.34.567", "1234.567.890",
                      float("inf"), float("nan")]:
            with self.assertRaises(DogrulamaHatasi):
                dogrulama.fiyat_dogrula(deger)

        self.assertEqual(
            dogrulama.ondalik_sayiya_cevir("1.250.000", "Fiyat"), 1250000.0)
        self.assertEqual(dogrulama.fiyat_dogrula("1.250,50"), 1250.5)
        self.assertEqual(dogrulama.fiyat_dogrula("12.345,6"), 12345.6)
        self.assertEqual(dogrulama.ondalik_sayiya_cevir("0.125", "Fiyat"), 0.125)

    def test_tam_sayida_alt_cizgi_ve_sonsuz_reddedilir(self):
        for deger in ["1_0", "1 0", "²", "٣", "3.0", "+", "-", float("inf"),
                      float("nan")]:
            with self.assertRaises(DogrulamaHatasi):
                dogrulama.tam_sayi_dogrula(deger, "Kişi sayısı")
        self.assertEqual(dogrulama.tam_sayi_dogrula(" 12 ", "Kişi sayısı"), 12)
        self.assertEqual(dogrulama.tam_sayi_dogrula("+3", "Kişi sayısı"), 3)
        self.assertEqual(dogrulama.tam_sayi_dogrula("-3", "Fark", -5), -3)

    def test_telefonda_yalnizca_duz_rakamlar_kabul_edilir(self):

        for deger in ["0532111223²", "05٣٢1112233"]:
            with self.assertRaises(DogrulamaHatasi):
                dogrulama.telefon_dogrula(deger)
        self.assertTrue(dogrulama.sadece_rakam_mi("0123456789"))
        self.assertFalse(dogrulama.sadece_rakam_mi(""))
        self.assertFalse(dogrulama.sadece_rakam_mi("12a"))


class OdaTipiTestleri(unittest.TestCase):


    def test_gecerli_tipler(self):
        self.assertEqual(dogrulama.oda_tipi_dogrula("Suit"), "Suit")
        self.assertEqual(dogrulama.oda_tipi_dogrula("Aile Odası"), "Aile Odası")

    def test_buyuk_kucuk_harf_onemsiz(self):
        self.assertEqual(dogrulama.oda_tipi_dogrula("tek kişilik"), "Tek Kişilik")
        self.assertEqual(dogrulama.oda_tipi_dogrula("ÇİFT KİŞİLİK"), "Çift Kişilik")

    def test_gecersiz_tip(self):
        for deger in ["Kral Dairesi", "", None]:
            with self.assertRaises(DogrulamaHatasi):
                dogrulama.oda_tipi_dogrula(deger)


class TurkceHarfTestleri(unittest.TestCase):


    def test_kucultme(self):
        self.assertEqual(dogrulama.turkce_kucult("IŞIK"), "ışık")
        self.assertEqual(dogrulama.turkce_kucult("İSTANBUL"), "istanbul")
        self.assertEqual(dogrulama.turkce_kucult("ÇĞÖŞÜ"), "çğöşü")

    def test_buyutme(self):
        self.assertEqual(dogrulama.turkce_buyut("ışık"), "IŞIK")
        self.assertEqual(dogrulama.turkce_buyut("istanbul"), "İSTANBUL")


class HataSinifiTestleri(unittest.TestCase):


    def test_kalitim_ve_mesaj(self):

        hata = DogrulamaHatasi("Deneme mesajı")
        self.assertIsInstance(hata, OtelHatasi)
        self.assertIsInstance(hata, Exception)
        self.assertEqual(hata.mesaj, "Deneme mesajı")
        self.assertEqual(str(hata), "Deneme mesajı")


if __name__ == "__main__":
    unittest.main()
