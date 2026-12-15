






















import os
import sys
import unittest
from datetime import date



sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from otel.fiyatlandirma import FiyatHesaplayici
from otel.modeller import Oda


class FiyatHesaplamaTestleri(unittest.TestCase):


    def setUp(self):


        self.oda = Oda(201, "Çift Kişilik", 2, 2000)
        self.ayarlar = {
            "hafta_sonu_zam_orani": 0.15,
            "uzun_konaklama_gece": 7,
            "uzun_konaklama_indirim_orani": 0.10,
        }
        self.hesaplayici = FiyatHesaplayici(self.ayarlar)

    def test_hafta_ici_temel_formul(self):

        dokum = self.hesaplayici.hesapla(self.oda, date(2026, 12, 14), date(2026, 12, 17))
        self.assertEqual(dokum["gece_sayisi"], 3)
        self.assertEqual(dokum["hafta_ici_gece"], 3)
        self.assertEqual(dokum["hafta_sonu_gece"], 0)
        self.assertEqual(dokum["hafta_sonu_farki"], 0)
        self.assertEqual(dokum["indirim_tutari"], 0)
        self.assertEqual(dokum["toplam"], 6000)

    def test_hafta_sonu_farki(self):


        dokum = self.hesaplayici.hesapla(self.oda, date(2026, 12, 18), date(2026, 12, 20))
        self.assertEqual(dokum["hafta_sonu_gece"], 2)
        self.assertEqual(dokum["hafta_ici_gece"], 0)
        self.assertEqual(dokum["hafta_sonu_farki"], 600)
        self.assertEqual(dokum["toplam"], 4600)

    def test_pazar_gecesi_hafta_ici_sayilir(self):
        dokum = self.hesaplayici.hesapla(self.oda, date(2026, 12, 20), date(2026, 12, 21))
        self.assertEqual(dokum["hafta_sonu_gece"], 0)
        self.assertEqual(dokum["toplam"], 2000)

    def test_uzun_konaklama_indirimi(self):


        dokum = self.hesaplayici.hesapla(self.oda, date(2026, 12, 14), date(2026, 12, 21))
        self.assertEqual(dokum["gece_sayisi"], 7)
        self.assertEqual(dokum["ara_toplam"], 14600)
        self.assertEqual(dokum["indirim_orani"], 0.10)
        self.assertEqual(dokum["indirim_tutari"], 1460)
        self.assertEqual(dokum["toplam"], 13140)

    def test_alti_gecede_indirim_yok(self):

        dokum = self.hesaplayici.hesapla(self.oda, date(2026, 12, 14), date(2026, 12, 20))
        self.assertEqual(dokum["indirim_orani"], 0)
        self.assertEqual(dokum["indirim_tutari"], 0)
        self.assertEqual(dokum["toplam"], dokum["ara_toplam"])

    def test_oranlar_sifirsa_odevdeki_temel_formul(self):

        hesaplayici = FiyatHesaplayici({
            "hafta_sonu_zam_orani": 0,
            "uzun_konaklama_gece": 7,
            "uzun_konaklama_indirim_orani": 0,
        })
        dokum = hesaplayici.hesapla(self.oda, date(2026, 12, 14), date(2026, 12, 24))
        self.assertEqual(dokum["gece_sayisi"], 10)
        self.assertEqual(dokum["toplam"], 10 * 2000)

    def test_dokum_anahtarlari_eksiksiz(self):
        dokum = self.hesaplayici.hesapla(self.oda, date(2026, 12, 14), date(2026, 12, 15))
        beklenen = ["gece_sayisi", "gecelik_fiyat", "hafta_ici_gece",
                    "hafta_sonu_gece", "hafta_sonu_farki", "ara_toplam",
                    "indirim_orani", "indirim_tutari", "toplam"]
        self.assertEqual(sorted(dokum.keys()), sorted(beklenen))
        self.assertEqual(dokum["gecelik_fiyat"], 2000)

    def test_bos_ayarlarda_varsayilanlar_kullanilir(self):

        dokum = FiyatHesaplayici({}).hesapla(self.oda, date(2026, 12, 14), date(2026, 12, 21))
        self.assertEqual(dokum["toplam"], 13140)

    def test_butun_ayarlar_sozlugu_de_verilebilir(self):

        hesaplayici = FiyatHesaplayici({"fiyatlandirma": {
            "hafta_sonu_zam_orani": 0.5,
            "uzun_konaklama_gece": 7,
            "uzun_konaklama_indirim_orani": 0,
        }})
        dokum = hesaplayici.hesapla(self.oda, date(2026, 12, 18), date(2026, 12, 19))
        self.assertEqual(dokum["toplam"], 3000)

    def test_ayar_degisince_hesap_da_degisir(self):

        self.ayarlar["hafta_sonu_zam_orani"] = 0
        dokum = self.hesaplayici.hesapla(self.oda, date(2026, 12, 18), date(2026, 12, 20))
        self.assertEqual(dokum["toplam"], 4000)

    def test_metin_tarih_kabul_eder(self):
        dokum = self.hesaplayici.hesapla(self.oda, "14.12.2026", "17.12.2026")
        self.assertEqual(dokum["toplam"], 6000)

    def test_kuruslu_fiyat_yuvarlanir(self):
        oda = Oda(102, "Tek Kişilik", 1, 1999.99)
        dokum = self.hesaplayici.hesapla(oda, date(2026, 12, 18), date(2026, 12, 19))

        self.assertEqual(dokum["toplam"], 2299.99)

    def test_kuruslu_fiyatta_dokum_elle_toplaninca_tutar(self):


        hesaplayici = FiyatHesaplayici(self.ayarlar)
        oda = Oda(1, "Suit", 2, 1000.98)
        dokum = hesaplayici.hesapla(oda, date(2026, 12, 14), date(2026, 12, 21))
        self.assertEqual(dokum["ara_toplam"], 7307.15)
        self.assertEqual(dokum["indirim_tutari"], 730.72)
        self.assertEqual(dokum["toplam"], 6576.43)

        for kurus in range(100000, 100200):
            oda = Oda(1, "Suit", 2, kurus / 100)
            dokum = hesaplayici.hesapla(oda, date(2026, 12, 14), date(2026, 12, 21))
            beklenen = round(dokum["ara_toplam"] - dokum["indirim_tutari"], 2)
            self.assertEqual(dokum["toplam"], beklenen)


if __name__ == "__main__":
    unittest.main()
