
























import csv
import json
import os
import shutil
import sys
import tempfile
import unittest



sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from otel.depo import VeriDeposu
from otel.hatalar import VeriHatasi


class DepoTestleri(unittest.TestCase):


    def setUp(self):

        self.klasor = tempfile.mkdtemp()
        self.depo = VeriDeposu(self.klasor)

    def tearDown(self):

        shutil.rmtree(self.klasor, ignore_errors=True)

    def yol(self, dosya_adi):
        return os.path.join(self.klasor, dosya_adi)

    def dosyaya_yaz(self, dosya_adi, metin):

        with open(self.yol(dosya_adi), "w", encoding="utf-8") as dosya:
            dosya.write(metin)



    def test_dosya_yokken_varsayilan_doner(self):
        self.assertEqual(self.depo.odalari_oku(), [])
        self.assertEqual(self.depo.rezervasyonlari_oku(), [])
        self.assertEqual(self.depo.ayarlari_oku(), {})

    def test_klasor_yoksa_yazarken_olusturulur(self):
        yeni_klasor = os.path.join(self.klasor, "alt", "veri")
        depo = VeriDeposu(yeni_klasor)
        depo.odalari_yaz([{"oda_no": 101}])
        self.assertTrue(os.path.exists(os.path.join(yeni_klasor, "odalar.json")))



    def test_yaz_ve_oku(self):
        odalar = [{"oda_no": 101, "oda_tipi": "Tek Kişilik", "kapasite": 1,
                   "gecelik_fiyat": 1800.0, "aciklama": "Bahçe manzaralı"}]
        self.depo.odalari_yaz(odalar)
        self.assertEqual(self.depo.odalari_oku(), odalar)

        self.depo.rezervasyonlari_yaz([{"rezervasyon_no": "BEK-2026-0001"}])
        self.assertEqual(self.depo.rezervasyonlari_oku(), [{"rezervasyon_no": "BEK-2026-0001"}])

        self.depo.ayarlari_yaz({"rezervasyon_sayaci": 7})
        self.assertEqual(self.depo.ayarlari_oku(), {"rezervasyon_sayaci": 7})

    def test_turkce_harfler_dosyada_okunur_halde(self):

        self.depo.odalari_yaz([{"oda_tipi": "Tek Kişilik", "aciklama": "çığ öşü İI"}])
        with open(self.yol("odalar.json"), "r", encoding="utf-8") as dosya:
            icerik = dosya.read()
        self.assertIn("Tek Kişilik", icerik)
        self.assertIn("çığ öşü İI", icerik)
        self.assertNotIn("\\u", icerik)

    def test_gecici_dosya_kalmaz(self):
        self.depo.odalari_yaz([1, 2, 3])
        self.assertFalse(os.path.exists(self.yol("odalar.json.tmp")))

    def test_ikinci_yazmada_eski_hal_yedeklenir(self):
        self.depo.odalari_yaz([{"oda_no": 1}])

        self.assertFalse(os.path.exists(self.yol("odalar.json.yedek")))
        self.depo.odalari_yaz([{"oda_no": 2}])
        with open(self.yol("odalar.json.yedek"), "r", encoding="utf-8") as dosya:
            yedek = json.load(dosya)
        self.assertEqual(yedek, [{"oda_no": 1}])
        self.assertEqual(self.depo.odalari_oku(), [{"oda_no": 2}])



    def test_bozuk_json_yedekten_kurtarilir(self):
        self.depo.odalari_yaz([{"oda_no": 1}])
        self.depo.odalari_yaz([{"oda_no": 2}])
        self.dosyaya_yaz("odalar.json", "{bu geçerli bir json değil")


        self.assertEqual(self.depo.odalari_oku(), [{"oda_no": 1}])

        self.assertTrue(os.path.exists(self.yol("odalar.json.bozuk")))

        self.assertEqual(self.depo.odalari_oku(), [{"oda_no": 1}])
        self.assertTrue(os.path.exists(self.yol("odalar.json")))

    def test_dosya_silinmis_ama_yedek_varsa_yedekten_kurtarilir(self):
        self.depo.odalari_yaz([{"oda_no": 1}])
        self.depo.odalari_yaz([{"oda_no": 2}])
        os.remove(self.yol("odalar.json"))


        self.assertEqual(self.depo.odalari_oku(), [{"oda_no": 1}])
        self.assertTrue(os.path.exists(self.yol("odalar.json")))

    def test_yazma_basarisizsa_asil_dosya_bozulmaz(self):
        self.depo.odalari_yaz([{"oda_no": 1}])


        os.mkdir(self.yol("odalar.json.tmp"))
        with self.assertRaises(VeriHatasi):
            self.depo.odalari_yaz([{"oda_no": 2}])
        os.rmdir(self.yol("odalar.json.tmp"))

        self.assertEqual(self.depo.odalari_oku(), [{"oda_no": 1}])

    def test_bozuk_json_ve_yedek_yoksa_varsayilan_doner(self):
        self.dosyaya_yaz("rezervasyonlar.json", "[1, 2,")
        self.dosyaya_yaz("ayarlar.json", "")

        self.assertEqual(self.depo.rezervasyonlari_oku(), [])
        self.assertEqual(self.depo.ayarlari_oku(), {})
        self.assertTrue(os.path.exists(self.yol("rezervasyonlar.json.bozuk")))
        self.assertFalse(os.path.exists(self.yol("rezervasyonlar.json")))

    def test_yedek_de_bozuksa_varsayilan_doner(self):
        self.dosyaya_yaz("odalar.json", "bozuk")
        self.dosyaya_yaz("odalar.json.yedek", "bu da bozuk")
        self.assertEqual(self.depo.odalari_oku(), [])

    def test_yanlis_tipte_veri_bozuk_sayilir(self):

        self.dosyaya_yaz("odalar.json", '{"oda_no": 101}')
        self.assertEqual(self.depo.odalari_oku(), [])

        self.dosyaya_yaz("ayarlar.json", "[1, 2, 3]")
        self.assertEqual(self.depo.ayarlari_oku(), {})



    def test_csv_disa_aktar(self):
        dosya_yolu = self.yol("rapor.csv")
        basliklar = ["Oda No", "Müşteri", "Tutar"]
        satirlar = [[101, "Ayşe Yılmaz", 5400.0], [202, "Çağrı Öz", 8700.5]]
        self.depo.csv_disa_aktar(dosya_yolu, basliklar, satirlar)

        with open(dosya_yolu, "r", encoding="utf-8-sig", newline="") as dosya:
            okunan = list(csv.reader(dosya, delimiter=";"))
        self.assertEqual(okunan[0], basliklar)


        self.assertEqual(okunan[1], ["101", "Ayşe Yılmaz", "5400"])
        self.assertEqual(okunan[2], ["202", "Çağrı Öz", "8700,50"])
        self.assertEqual(len(okunan), 3)

    def test_csv_telefonun_basindaki_sifir_korunur(self):


        dosya_yolu = self.yol("rapor.csv")
        self.depo.csv_disa_aktar(
            dosya_yolu, ["Telefon", "Oda No", "Not"],
            [["05321112233", 101, "0"]])
        with open(dosya_yolu, "r", encoding="utf-8-sig", newline="") as dosya:
            okunan = list(csv.reader(dosya, delimiter=";"))

        self.assertEqual(okunan[1], ['="05321112233"', "101", "0"])

    def test_csv_yazilamazsa_veri_hatasi(self):

        dosya_yolu = os.path.join(self.klasor, "olmayan_klasor", "rapor.csv")
        with self.assertRaises(VeriHatasi):
            self.depo.csv_disa_aktar(dosya_yolu, ["a"], [[1]])

    def test_gunluge_yaz_sona_ekler(self):
        self.depo.gunluge_yaz("Birinci işlem")
        self.depo.gunluge_yaz("İkinci işlem")
        with open(self.yol("islem_gunlugu.txt"), "r", encoding="utf-8") as dosya:
            satirlar = dosya.readlines()
        self.assertEqual(len(satirlar), 2)
        self.assertIn("Birinci işlem", satirlar[0])
        self.assertIn("İkinci işlem", satirlar[1])

        self.assertTrue(satirlar[0].startswith("["))



    def test_varsayilan_klasor_proje_kokundeki_veri(self):

        proje_koku = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.assertEqual(os.path.normpath(VeriDeposu().klasor),
                         os.path.normpath(os.path.join(proje_koku, "veri")))
        self.assertTrue(os.path.isabs(VeriDeposu("baska").klasor))


if __name__ == "__main__":
    unittest.main()
