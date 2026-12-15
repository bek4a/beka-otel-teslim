

























import os
import shutil
import sys
import tempfile
import unittest
from datetime import date



sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from otel.depo import VeriDeposu
from otel.hatalar import DogrulamaHatasi
from otel.istatistik import Raporlar
from otel.modeller import ODA_TIPLERI
from otel.ornek_veri import demo_rezervasyonlari_olustur
from otel.otel_servisi import Otel


class RaporTestTemeli(unittest.TestCase):


    def setUp(self):
        self.klasor = tempfile.mkdtemp()
        self.gun = date(2026, 12, 14)
        self.otel = Otel(VeriDeposu(self.klasor), self.bugun)

        self.otel.fiyat_ayarlarini_guncelle(0, 7, 0)
        self.raporlar = Raporlar(self.otel)

    def tearDown(self):
        shutil.rmtree(self.klasor, ignore_errors=True)

    def bugun(self):
        return self.gun

    def rezervasyon_yap(self, oda_no, giris, cikis, kisi_sayisi=1,
                        telefon="05321112233"):
        return self.otel.rezervasyon_olustur(
            "Ayşe", "Yılmaz", telefon, oda_no, giris, cikis, kisi_sayisi)


class BosOtelTestleri(RaporTestTemeli):


    def test_ozet_bos_otel(self):
        ozet = self.raporlar.ozet()
        self.assertEqual(ozet["toplam_oda"], 12)
        self.assertEqual(ozet["dolu_oda"], 0)
        self.assertEqual(ozet["bos_oda"], 12)
        self.assertEqual(ozet["doluluk_orani"], 0.0)
        self.assertEqual(ozet["toplam_rezervasyon"], 0)
        self.assertEqual(ozet["toplam_musteri"], 0)
        self.assertEqual(ozet["toplam_gelir"], 0)

    def test_ozet_anahtarlari_eksiksiz(self):
        beklenen = ["toplam_oda", "dolu_oda", "bos_oda", "doluluk_orani",
                    "toplam_rezervasyon", "aktif_rezervasyon", "iptal_rezervasyon",
                    "tamamlanan_rezervasyon", "toplam_musteri", "toplam_gelir",
                    "bugun_giris", "bugun_cikis"]
        self.assertEqual(sorted(self.raporlar.ozet().keys()), sorted(beklenen))

    def test_istatistikler_bos_otel(self):
        self.assertIsNone(self.raporlar.en_cok_tercih_edilen_oda_tipi())
        self.assertIsNone(self.raporlar.en_cok_rezerve_edilen_oda())
        self.assertEqual(self.raporlar.ortalama_konaklama_suresi(), 0.0)
        self.assertEqual(self.raporlar.aylik_gelir(2026), [0.0] * 12)
        for tip in ODA_TIPLERI:
            self.assertEqual(self.raporlar.oda_tipine_gore_gelir()[tip], 0)
            self.assertEqual(self.raporlar.oda_tipine_gore_rezervasyon()[tip], 0)

    def test_hic_oda_yokken_sifira_bolme_olmaz(self):
        for oda in self.otel.odalari_listele():
            self.otel.oda_sil(oda.oda_no)
        ozet = self.raporlar.ozet()
        self.assertEqual(ozet["toplam_oda"], 0)
        self.assertEqual(ozet["doluluk_orani"], 0.0)


class DolulukTestleri(RaporTestTemeli):


    def test_yuzde_yetmis_bes_ornegi(self):


        for oda_no in range(501, 509):
            self.otel.oda_ekle(oda_no, "Tek Kişilik", 1, 1500)
        self.assertEqual(len(self.otel.odalar), 20)


        odalar = self.otel.odalari_listele()
        for sira in range(15):
            self.rezervasyon_yap(odalar[sira].oda_no, "20.12.2026", "22.12.2026",
                                 1, "0532111" + str(1000 + sira))

        durum = self.raporlar.gunluk_durum("20.12.2026")
        self.assertEqual(len(durum["dolu"]), 15)
        self.assertEqual(len(durum["bos"]), 5)
        self.assertEqual(durum["doluluk_orani"], 75.0)

        ozet = self.raporlar.ozet(date(2026, 12, 21))
        self.assertEqual(ozet["toplam_oda"], 20)
        self.assertEqual(ozet["dolu_oda"], 15)
        self.assertEqual(ozet["bos_oda"], 5)
        self.assertEqual(ozet["doluluk_orani"], 75.0)


        self.assertEqual(self.raporlar.gunluk_durum("22.12.2026")["doluluk_orani"], 0.0)

    def test_gunluk_durum_ayrintilari(self):
        r1 = self.rezervasyon_yap(101, "20.12.2026", "23.12.2026")
        r2 = self.rezervasyon_yap(201, "18.12.2026", "20.12.2026", 2)
        iptal = self.rezervasyon_yap(301, "20.12.2026", "23.12.2026", 3)
        self.otel.rezervasyon_iptal(iptal.rezervasyon_no)

        durum = self.raporlar.gunluk_durum(date(2026, 12, 20))
        self.assertEqual(durum["tarih"], date(2026, 12, 20))

        self.assertEqual(len(durum["dolu"]), 1)
        self.assertEqual(durum["dolu"][0]["oda"].oda_no, 101)
        self.assertIs(durum["dolu"][0]["rezervasyon"], r1)
        bos_numaralar = [oda.oda_no for oda in durum["bos"]]
        self.assertIn(201, bos_numaralar)
        self.assertIn(301, bos_numaralar)
        self.assertEqual(len(durum["bos"]), 11)

        self.assertEqual(durum["girisler"], [r1])
        self.assertEqual(durum["cikislar"], [r2])

        self.assertEqual(durum["doluluk_orani"], 8.3)

    def test_ozet_bugun_giris_ve_cikis(self):
        self.rezervasyon_yap(101, "14.12.2026", "16.12.2026")
        self.rezervasyon_yap(102, "14.12.2026", "15.12.2026")
        ozet = self.raporlar.ozet()
        self.assertEqual(ozet["bugun_giris"], 2)
        self.assertEqual(ozet["bugun_cikis"], 0)
        self.assertEqual(ozet["dolu_oda"], 2)
        self.gun = date(2026, 12, 15)
        ozet = self.raporlar.ozet()
        self.assertEqual(ozet["bugun_cikis"], 1)
        self.assertEqual(ozet["dolu_oda"], 1)

    def test_doluluk_serisi(self):

        for oda_no in [101, 102, 103]:
            self.rezervasyon_yap(oda_no, "20.12.2026", "22.12.2026")
        seri = self.raporlar.doluluk_serisi("19.12.2026", 4)
        self.assertEqual(len(seri), 4)
        self.assertEqual([nokta["tarih"] for nokta in seri],
                         [date(2026, 12, 19), date(2026, 12, 20),
                          date(2026, 12, 21), date(2026, 12, 22)])
        self.assertEqual([nokta["oran"] for nokta in seri], [0.0, 25.0, 25.0, 0.0])

    def test_oda_takvimi(self):
        r1 = self.rezervasyon_yap(101, "20.12.2026", "23.12.2026")
        iptal = self.rezervasyon_yap(102, "20.12.2026", "23.12.2026")
        self.otel.rezervasyon_iptal(iptal.rezervasyon_no)

        takvim = self.raporlar.oda_takvimi(2026, 12)
        self.assertEqual(len(takvim), 12)
        self.assertEqual(len(takvim[101]), 31)

        self.assertIsNone(takvim[101][18])
        self.assertEqual(takvim[101][19], r1.rezervasyon_no)
        self.assertEqual(takvim[101][21], r1.rezervasyon_no)
        self.assertIsNone(takvim[101][22])

        self.assertEqual(takvim[102], [None] * 31)
        self.assertEqual(len(self.raporlar.oda_takvimi(2027, 2)[101]), 28)


class GelirTestleri(RaporTestTemeli):


    def setUp(self):
        RaporTestTemeli.setUp(self)

        self.r1 = self.rezervasyon_yap(101, "20.12.2026", "22.12.2026", 1, "05321110001")

        self.r2 = self.rezervasyon_yap(201, "20.12.2026", "23.12.2026", 2, "05321110002")

        self.r3 = self.rezervasyon_yap(201, "30.12.2026", "03.01.2027", 2, "05321110003")

        self.r4 = self.rezervasyon_yap(401, "20.12.2026", "22.12.2026", 2, "05321110004")
        self.otel.rezervasyon_iptal(self.r4.rezervasyon_no)
        self.beklenen_gelir = 3600 + 8700 + 11600

    def test_iptaller_gelire_girmez(self):
        ozet = self.raporlar.ozet()
        self.assertEqual(ozet["toplam_gelir"], self.beklenen_gelir)
        self.assertEqual(ozet["toplam_rezervasyon"], 4)
        self.assertEqual(ozet["aktif_rezervasyon"], 3)
        self.assertEqual(ozet["iptal_rezervasyon"], 1)
        self.assertEqual(ozet["tamamlanan_rezervasyon"], 0)
        self.assertEqual(ozet["toplam_musteri"], 4)

    def test_iptal_edince_gelir_duser(self):
        self.otel.rezervasyon_iptal(self.r1.rezervasyon_no)
        self.assertEqual(self.raporlar.ozet()["toplam_gelir"], self.beklenen_gelir - 3600)

    def test_tamamlananlar_gelire_dahil(self):
        self.gun = date(2026, 12, 24)
        ozet = self.raporlar.ozet()
        self.assertEqual(ozet["tamamlanan_rezervasyon"], 2)
        self.assertEqual(ozet["aktif_rezervasyon"], 1)
        self.assertEqual(ozet["iptal_rezervasyon"], 1)
        self.assertEqual(ozet["toplam_gelir"], self.beklenen_gelir)

        self.assertEqual(ozet["aktif_rezervasyon"] + ozet["iptal_rezervasyon"]
                         + ozet["tamamlanan_rezervasyon"], ozet["toplam_rezervasyon"])

    def test_oda_tipine_gore_gelir(self):
        gelirler = self.raporlar.oda_tipine_gore_gelir()
        self.assertEqual(gelirler["Tek Kişilik"], 3600)
        self.assertEqual(gelirler["Çift Kişilik"], 8700 + 11600)
        self.assertEqual(gelirler["Aile Odası"], 0)
        self.assertEqual(gelirler["Suit"], 0)

        self.assertEqual(sum(gelirler.values()), self.beklenen_gelir)

    def test_oda_tipine_gore_rezervasyon(self):
        adetler = self.raporlar.oda_tipine_gore_rezervasyon()
        self.assertEqual(adetler, {"Tek Kişilik": 1, "Çift Kişilik": 2,
                                   "Aile Odası": 0, "Suit": 0})

    def test_aylik_gelir_gecelere_bolunur(self):
        aylik_2026 = self.raporlar.aylik_gelir(2026)
        aylik_2027 = self.raporlar.aylik_gelir(2027)
        self.assertEqual(len(aylik_2026), 12)

        self.assertEqual(aylik_2026[11], 3600 + 8700 + 5800)

        self.assertEqual(aylik_2027[0], 5800)

        self.assertEqual(sum(aylik_2026[:11]), 0)
        self.assertEqual(sum(aylik_2027[1:]), 0)

    def test_aylik_gelir_toplami_toplam_gelire_esit(self):
        toplam = sum(self.raporlar.aylik_gelir(2026)) + sum(self.raporlar.aylik_gelir(2027))
        self.assertAlmostEqual(toplam, self.raporlar.ozet()["toplam_gelir"], places=2)

    def test_demo_verisinde_de_aylik_toplam_tutar(self):

        self.otel.fiyat_ayarlarini_guncelle(0.15, 7, 0.10)
        demo_rezervasyonlari_olustur(self.otel)
        toplam = 0
        for yil in [2026, 2027]:
            toplam = toplam + sum(self.raporlar.aylik_gelir(yil))
        self.assertAlmostEqual(toplam, self.raporlar.ozet()["toplam_gelir"], delta=0.5)
        tipler_toplami = sum(self.raporlar.oda_tipine_gore_gelir().values())
        self.assertAlmostEqual(tipler_toplami, self.raporlar.ozet()["toplam_gelir"], places=2)

    def test_en_cok_tercih_edilenler(self):
        self.assertEqual(self.raporlar.en_cok_tercih_edilen_oda_tipi(), "Çift Kişilik")
        self.assertEqual(self.raporlar.en_cok_rezerve_edilen_oda(), 201)

    def test_ortalama_konaklama_suresi(self):

        self.assertEqual(self.raporlar.ortalama_konaklama_suresi(), 3.0)

    def test_silinmis_oda_raporu_bozmaz(self):
        self.gun = date(2026, 12, 24)
        self.otel.oda_sil(101)
        gelirler = self.raporlar.oda_tipine_gore_gelir()
        self.assertEqual(gelirler["Silinmiş Oda"], 3600)
        self.assertEqual(self.raporlar.ozet()["toplam_gelir"], self.beklenen_gelir)

    def test_gelir_raporu_satirlari_ve_csv(self):
        basliklar, satirlar = self.raporlar.gelir_raporu_satirlari()

        self.assertEqual(len(satirlar), 5)
        for satir in satirlar:
            self.assertEqual(len(satir), len(basliklar))
        self.assertEqual(satirlar[0][0], "BEK-2026-0001")
        self.assertEqual(satirlar[0][1], "Ayşe Yılmaz")
        self.assertIn("İptal", satirlar[3])
        self.assertEqual(satirlar[-1][0], "TOPLAM GELİR")
        self.assertIn(self.beklenen_gelir, satirlar[-1])


        dosya_yolu = os.path.join(self.klasor, "gelir.csv")
        self.otel.depo.csv_disa_aktar(dosya_yolu, basliklar, satirlar)
        with open(dosya_yolu, encoding="utf-8-sig") as dosya:
            icerik = dosya.read()
        self.assertIn("Rezervasyon No", icerik)
        self.assertIn("BEK-2026-0004", icerik)

    def test_rezervasyon_listesi_satirlari(self):


        basliklar, satirlar = self.raporlar.rezervasyon_listesi_satirlari()
        self.assertEqual(basliklar[0], "Rezervasyon No")
        self.assertEqual(len(satirlar), len(self.otel.rezervasyonlar))
        for satir in satirlar:
            self.assertEqual(len(satir), len(basliklar))
        numaralar = [satir[0] for satir in satirlar]
        self.assertEqual(sorted(numaralar), sorted(
            r.rezervasyon_no for r in self.otel.rezervasyonlar))
        self.assertIn("İptal", [satir[-1] for satir in satirlar])


class HataliGirdiTestleri(RaporTestTemeli):



    def test_aylik_gelir_hatali_yil(self):
        for yil in ["abc", None, "", 0, 99999, "20_26"]:
            with self.assertRaises(DogrulamaHatasi):
                self.raporlar.aylik_gelir(yil)
        self.assertEqual(len(self.raporlar.aylik_gelir("2026")), 12)

    def test_oda_takvimi_hatali_yil_ve_ay(self):
        for yil, ay in [("2026", "13"), (2026, 0), (0, 1), ("abc", 1),
                        (2026, "ocak"), (2026, None)]:
            with self.assertRaises(DogrulamaHatasi):
                self.raporlar.oda_takvimi(yil, ay)
        self.assertEqual(len(self.raporlar.oda_takvimi("2026", "12")[101]), 31)

    def test_doluluk_serisi_hatali_gun_sayisi(self):
        for gun_sayisi in ["abc", None, -1, 100000]:
            with self.assertRaises(DogrulamaHatasi):
                self.raporlar.doluluk_serisi("14.12.2026", gun_sayisi)
        self.assertEqual(self.raporlar.doluluk_serisi("14.12.2026", 0), [])
        self.assertEqual(len(self.raporlar.doluluk_serisi("14.12.2026", "3")), 3)


if __name__ == "__main__":
    unittest.main()
