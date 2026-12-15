





























import json
import os
import shutil
import sys
import tempfile
import unittest
from datetime import date



sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from otel import tarih_araclari
from otel.depo import VeriDeposu
from otel.hatalar import (OtelHatasi, DogrulamaHatasi, OdaBulunamadiHatasi,
                          RezervasyonBulunamadiHatasi, TarihCakismasiHatasi,
                          KapasiteHatasi, YetkiHatasi, VeriHatasi)
from otel.modeller import DURUM_AKTIF, DURUM_IPTAL, DURUM_TAMAMLANDI
from otel.ornek_veri import demo_rezervasyonlari_olustur
from otel.otel_servisi import Otel


class OtelTestTemeli(unittest.TestCase):


    def setUp(self):
        self.klasor = tempfile.mkdtemp()

        self.gun = date(2026, 12, 14)
        self.otel = self.yeni_otel()

    def tearDown(self):
        shutil.rmtree(self.klasor, ignore_errors=True)

    def bugun(self):

        return self.gun

    def yeni_otel(self):


        return Otel(VeriDeposu(self.klasor), self.bugun)

    def rezervasyon_yap(self, oda_no=201, giris="20.12.2026", cikis="25.12.2026",
                        kisi_sayisi=2, telefon="0532 111 22 33"):

        return self.otel.rezervasyon_olustur(
            "Ayşe", "Yılmaz", telefon, oda_no, giris, cikis, kisi_sayisi)


class HaftalikMusaitlikTestleri(OtelTestTemeli):
    def test_yil_degisiminde_yedi_gece(self):
        self.gun = date(2026, 12, 29)
        hafta = self.otel.haftalik_musaitlik(201)
        self.assertEqual(len(hafta), 7)
        self.assertEqual(hafta[-1]["gun"], date(2027, 1, 4))
        self.assertEqual(hafta[-1]["ad"], "Pzt")

    def test_dolu_geceler_ve_iptal(self):
        kayit = self.rezervasyon_yap(giris="15.12.2026", cikis="17.12.2026")
        hafta = self.otel.haftalik_musaitlik(201)
        self.assertEqual([g["musait"] for g in hafta[:4]], [True, False, False, True])
        self.assertTrue(self.otel.haftalik_musaitlik(202)[1]["musait"])
        self.otel.rezervasyon_iptal(kayit.rezervasyon_no)
        self.assertTrue(self.otel.haftalik_musaitlik(201)[1]["musait"])


class IlkAcilisTestleri(OtelTestTemeli):


    def test_ilk_acilista_sadece_ornek_odalar_olusur(self):
        self.assertEqual(len(self.otel.odalar), 12)
        self.assertEqual(self.otel.rezervasyonlar, [])
        numaralar = [oda.oda_no for oda in self.otel.odalari_listele()]
        self.assertEqual(numaralar, [101, 102, 103, 104, 201, 202, 203, 204,
                                     301, 302, 401, 402])

    def test_ilk_acilista_dosyalar_olusur(self):
        for dosya_adi in ["odalar.json", "rezervasyonlar.json", "ayarlar.json"]:
            self.assertTrue(os.path.exists(os.path.join(self.klasor, dosya_adi)))
        with open(os.path.join(self.klasor, "rezervasyonlar.json"), encoding="utf-8") as dosya:
            self.assertEqual(json.load(dosya), [])

    def test_bugun_fonksiyonu_kullanilir(self):
        self.assertEqual(self.otel.bugun(), date(2026, 12, 14))


class OdaTestleri(OtelTestTemeli):


    def test_oda_getir(self):
        oda = self.otel.oda_getir("201")
        self.assertEqual(oda.oda_no, 201)
        self.assertEqual(oda.oda_tipi, "Çift Kişilik")
        self.assertEqual(oda.kapasite, 2)

    def test_olmayan_oda(self):
        with self.assertRaises(OdaBulunamadiHatasi):
            self.otel.oda_getir(999)
        with self.assertRaises(DogrulamaHatasi):
            self.otel.oda_getir("abc")

    def test_oda_ekle(self):
        oda = self.otel.oda_ekle("501", "Suit", "3", "9.500,50", "  Kral dairesi ")
        self.assertEqual(oda.oda_no, 501)
        self.assertEqual(oda.gecelik_fiyat, 9500.5)
        self.assertEqual(oda.aciklama, "Kral dairesi")
        self.assertEqual(len(self.otel.odalar), 13)

    def test_ayni_oda_no_eklenemez(self):
        with self.assertRaises(DogrulamaHatasi):
            self.otel.oda_ekle(101, "Tek Kişilik", 1, 1500)
        self.assertEqual(len(self.otel.odalar), 12)

    def test_oda_ekle_hatali_girisler(self):
        hatalilar = [
            ("abc", "Suit", 2, 5000),
            (-5, "Suit", 2, 5000),
            (501, "Kral Dairesi", 2, 5000),
            (501, "Suit", "iki", 5000),
            (501, "Suit", 0, 5000),
            (501, "Suit", 2, -100),
            (501, "Suit", 2, "pahalı"),
        ]
        for oda_no, tip, kapasite, fiyat in hatalilar:
            with self.assertRaises(DogrulamaHatasi):
                self.otel.oda_ekle(oda_no, tip, kapasite, fiyat)
        self.assertEqual(len(self.otel.odalar), 12)

    def test_oda_guncelle_dosyaya_da_yazilir(self):
        self.otel.oda_guncelle(101, "Tek Kişilik", 1, "2100", "Yenilendi")
        self.assertEqual(self.otel.oda_getir(101).gecelik_fiyat, 2100.0)

        self.assertEqual(self.yeni_otel().oda_getir(101).gecelik_fiyat, 2100.0)
        self.assertEqual(self.yeni_otel().oda_getir(101).aciklama, "Yenilendi")

    def test_olmayan_oda_guncellenemez(self):
        with self.assertRaises(OdaBulunamadiHatasi):
            self.otel.oda_guncelle(999, "Suit", 2, 5000)

    def test_kapasite_ileri_tarihli_rezervasyonun_altina_dusurulemez(self):
        self.rezervasyon_yap(301, kisi_sayisi=4)
        with self.assertRaises(KapasiteHatasi):
            self.otel.oda_guncelle(301, "Aile Odası", 3, 4600)
        self.assertEqual(self.otel.oda_getir(301).kapasite, 4)

        self.otel.oda_guncelle(301, "Aile Odası", 5, 4600)
        self.assertEqual(self.otel.oda_getir(301).kapasite, 5)

    def test_aktif_rezervasyonlu_oda_silinemez(self):
        self.rezervasyon_yap(201)
        with self.assertRaises(OtelHatasi):
            self.otel.oda_sil(201)
        self.assertIn(201, self.otel.odalar)

    def test_rezervasyon_iptal_edilince_oda_silinebilir(self):
        rezervasyon = self.rezervasyon_yap(201)
        self.otel.rezervasyon_iptal(rezervasyon.rezervasyon_no)
        self.otel.oda_sil(201)
        self.assertNotIn(201, self.otel.odalar)
        self.assertNotIn(201, self.yeni_otel().odalar)

    def test_konaklamasi_bitmis_oda_silinebilir(self):
        self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        self.gun = date(2026, 12, 26)
        self.otel.oda_sil(201)
        self.assertNotIn(201, self.otel.odalar)

    def test_cikis_gunu_oda_silinebilir(self):


        rezervasyon = self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        self.gun = date(2026, 12, 24)
        with self.assertRaises(OtelHatasi):
            self.otel.oda_sil(201)
        self.gun = date(2026, 12, 25)
        self.assertEqual(rezervasyon.gorunen_durum(self.gun), DURUM_TAMAMLANDI)
        self.otel.oda_sil(201)
        self.assertNotIn(201, self.otel.odalar)

    def test_olmayan_oda_silinemez(self):
        with self.assertRaises(OdaBulunamadiHatasi):
            self.otel.oda_sil(999)

    def test_butun_odalar_silinirse_ornekler_geri_gelmez(self):
        for oda in self.otel.odalari_listele():
            self.otel.oda_sil(oda.oda_no)
        self.assertEqual(len(self.yeni_otel().odalar), 0)

    def test_odalari_listele_filtreler(self):
        suitler = self.otel.odalari_listele("Suit")
        self.assertEqual([oda.oda_no for oda in suitler], [401, 402])

        self.assertEqual(len(self.otel.odalari_listele("Tümü")), 12)
        self.assertEqual(len(self.otel.odalari_listele("")), 12)

        arada = self.otel.odalari_listele(None, "2000", "3000")
        for oda in arada:
            self.assertTrue(2000 <= oda.gecelik_fiyat <= 3000)
        self.assertIn(201, [oda.oda_no for oda in arada])
        self.assertNotIn(101, [oda.oda_no for oda in arada])
        with self.assertRaises(DogrulamaHatasi):
            self.otel.odalari_listele(None, 5000, 1000)


class UygunlukTestleri(OtelTestTemeli):


    def test_bos_otelde_kapasiteye_gore_odalar(self):

        sonuc = self.otel.uygun_odalari_bul("20.12.2026", "22.12.2026", "3")
        numaralar = sorted([satir["oda"].oda_no for satir in sonuc])
        self.assertEqual(numaralar, [301, 302, 401, 402])

    def test_sonuc_toplam_fiyata_gore_artan(self):
        sonuc = self.otel.uygun_odalari_bul("20.12.2026", "22.12.2026", 1)
        self.assertEqual(len(sonuc), 12)
        toplamlar = [satir["fiyat"]["toplam"] for satir in sonuc]
        self.assertEqual(toplamlar, sorted(toplamlar))

        self.assertEqual(sonuc[0]["fiyat"]["gece_sayisi"], 2)

    def test_dolu_oda_listede_gorunmez(self):
        self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        sonuc = self.otel.uygun_odalari_bul("22.12.2026", "27.12.2026", 2)
        self.assertNotIn(201, [satir["oda"].oda_no for satir in sonuc])

        sonuc = self.otel.uygun_odalari_bul("25.12.2026", "27.12.2026", 2)
        self.assertIn(201, [satir["oda"].oda_no for satir in sonuc])

    def test_filtreler(self):
        sonuc = self.otel.uygun_odalari_bul("20.12.2026", "22.12.2026", 2, "Çift Kişilik")
        self.assertEqual(sorted([s["oda"].oda_no for s in sonuc]), [201, 202, 203, 204])
        sonuc = self.otel.uygun_odalari_bul("20.12.2026", "22.12.2026", 1, None, None, "1850")
        self.assertEqual(sorted([s["oda"].oda_no for s in sonuc]), [101, 102])

    def test_gecmis_tarih_aranamaz(self):
        with self.assertRaises(DogrulamaHatasi):
            self.otel.uygun_odalari_bul("13.12.2026", "15.12.2026", 1)

    def test_bugun_giris_yapilabilir(self):
        sonuc = self.otel.uygun_odalari_bul("14.12.2026", "15.12.2026", 1)
        self.assertEqual(len(sonuc), 12)

    def test_cikis_giristen_once_olamaz(self):
        try:
            self.otel.uygun_odalari_bul("20.12.2026", "18.12.2026", 1)
            self.fail("Hata bekleniyordu")
        except DogrulamaHatasi as hata:
            self.assertEqual(hata.mesaj, "Çıkış tarihi giriş tarihinden sonra olmalıdır.")

    def test_ayni_gun_giris_cikis_olamaz(self):
        with self.assertRaises(DogrulamaHatasi):
            self.otel.uygun_odalari_bul("20.12.2026", "20.12.2026", 1)

    def test_en_fazla_otuz_gece(self):

        self.otel.uygun_odalari_bul("20.12.2026", "19.01.2027", 1)
        with self.assertRaises(DogrulamaHatasi):
            self.otel.uygun_odalari_bul("20.12.2026", "20.01.2027", 1)

    def test_hatali_girisler(self):
        with self.assertRaises(DogrulamaHatasi):
            self.otel.uygun_odalari_bul("yarın", "22.12.2026", 1)
        with self.assertRaises(DogrulamaHatasi):
            self.otel.uygun_odalari_bul("20.12.2026", "22.12.2026", "iki")
        with self.assertRaises(DogrulamaHatasi):
            self.otel.uygun_odalari_bul("20.12.2026", "22.12.2026", -1)

    def test_oda_uygun_mu(self):
        rezervasyon = self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        self.assertFalse(self.otel.oda_uygun_mu(201, "22.12.2026", "27.12.2026"))
        self.assertTrue(self.otel.oda_uygun_mu(201, "25.12.2026", "27.12.2026"))
        self.assertTrue(self.otel.oda_uygun_mu(202, "22.12.2026", "27.12.2026"))

        self.assertTrue(self.otel.oda_uygun_mu(
            201, "22.12.2026", "27.12.2026", rezervasyon.rezervasyon_no))
        with self.assertRaises(OdaBulunamadiHatasi):
            self.otel.oda_uygun_mu(999, "22.12.2026", "27.12.2026")


class RezervasyonOlusturmaTestleri(OtelTestTemeli):


    def test_basarili_rezervasyon(self):

        rezervasyon = self.otel.rezervasyon_olustur(
            " ayşe ", "YILMAZ", "0532 111 22 33", "201", "21.12.2026", "24.12.2026", "2")
        self.assertEqual(rezervasyon.rezervasyon_no, "BEK-2026-0001")
        self.assertEqual(rezervasyon.musteri.tam_ad(), "Ayşe Yılmaz")
        self.assertEqual(rezervasyon.musteri.telefon, "05321112233")
        self.assertEqual(rezervasyon.oda_no, 201)
        self.assertEqual(rezervasyon.giris_tarihi, date(2026, 12, 21))
        self.assertEqual(rezervasyon.cikis_tarihi, date(2026, 12, 24))
        self.assertEqual(rezervasyon.gece_sayisi(), 3)
        self.assertEqual(rezervasyon.kisi_sayisi, 2)
        self.assertEqual(rezervasyon.toplam_ucret, 3 * 2900)
        self.assertEqual(rezervasyon.durum, DURUM_AKTIF)
        self.assertEqual(rezervasyon.fiyat_dokumu["toplam"], 3 * 2900)
        self.assertIsNotNone(rezervasyon.olusturma_zamani)
        self.assertEqual(len(self.otel.rezervasyonlar), 1)

    def test_onizleme_kaydetmez(self):
        onizleme = self.otel.rezervasyon_onizle("201", "21.12.2026", "24.12.2026", "2")
        self.assertEqual(onizleme["oda"].oda_no, 201)
        self.assertEqual(onizleme["giris"], date(2026, 12, 21))
        self.assertEqual(onizleme["cikis"], date(2026, 12, 24))
        self.assertEqual(onizleme["kisi_sayisi"], 2)
        self.assertEqual(onizleme["fiyat"]["gece_sayisi"], 3)
        self.assertEqual(onizleme["fiyat"]["toplam"], 8700)
        self.assertEqual(self.otel.rezervasyonlar, [])



    def test_cakisan_tarihlerde_rezervasyon_yapilamaz(self):
        self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")

        with self.assertRaises(TarihCakismasiHatasi):
            self.rezervasyon_yap(201, "22.12.2026", "27.12.2026")
        self.assertEqual(len(self.otel.rezervasyonlar), 1)

    def test_ic_ice_ve_kapsayan_tarihler_cakisir(self):
        self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        cakisanlar = [
            ("21.12.2026", "23.12.2026"),
            ("18.12.2026", "28.12.2026"),
            ("20.12.2026", "25.12.2026"),
            ("18.12.2026", "21.12.2026"),
            ("24.12.2026", "25.12.2026"),
        ]
        for giris, cikis in cakisanlar:
            with self.assertRaises(TarihCakismasiHatasi):
                self.rezervasyon_yap(201, giris, cikis)
        self.assertEqual(len(self.otel.rezervasyonlar), 1)

    def test_cikis_gunu_yeni_giris_serbest(self):
        self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")

        sonraki = self.rezervasyon_yap(201, "25.12.2026", "28.12.2026")

        onceki = self.rezervasyon_yap(201, "17.12.2026", "20.12.2026")
        self.assertEqual(sonraki.durum, DURUM_AKTIF)
        self.assertEqual(onceki.durum, DURUM_AKTIF)
        self.assertEqual(len(self.otel.rezervasyonlar), 3)

    def test_baska_oda_ayni_tarihte_serbest(self):
        self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        self.rezervasyon_yap(202, "20.12.2026", "25.12.2026")
        self.assertEqual(len(self.otel.rezervasyonlar), 2)

    def test_cakisma_mesaji_aciklayici(self):
        self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        try:
            self.rezervasyon_yap(201, "22.12.2026", "27.12.2026")
            self.fail("Hata bekleniyordu")
        except TarihCakismasiHatasi as hata:
            self.assertIn("201", hata.mesaj)
            self.assertIn("20.12.2026", hata.mesaj)



    def test_kapasite_asimi(self):
        with self.assertRaises(KapasiteHatasi):
            self.rezervasyon_yap(201, kisi_sayisi=3)
        with self.assertRaises(KapasiteHatasi):
            self.rezervasyon_yap(101, kisi_sayisi=2)
        self.assertEqual(self.otel.rezervasyonlar, [])

        self.rezervasyon_yap(301, kisi_sayisi=4)

    def test_gecmis_tarihe_rezervasyon_yapilamaz(self):
        with self.assertRaises(DogrulamaHatasi):
            self.rezervasyon_yap(201, "10.12.2026", "16.12.2026")

        self.rezervasyon_yap(201, "14.12.2026", "16.12.2026")

    def test_cikis_giristen_once_olamaz(self):
        with self.assertRaises(DogrulamaHatasi):
            self.rezervasyon_yap(201, "25.12.2026", "20.12.2026")
        with self.assertRaises(DogrulamaHatasi):
            self.rezervasyon_yap(201, "25.12.2026", "25.12.2026")

    def test_olmayan_odaya_rezervasyon(self):
        with self.assertRaises(OdaBulunamadiHatasi):
            self.rezervasyon_yap(999)

    def test_hatali_musteri_bilgileri(self):
        hatalilar = [
            ("", "Yılmaz", "05321112233"),
            ("Ayşe", "Y1lmaz", "05321112233"),
            ("Ayşe", "Yılmaz", "12345"),
            ("Ayşe", "Yılmaz", "telefon yok"),
        ]
        for ad, soyad, telefon in hatalilar:
            with self.assertRaises(DogrulamaHatasi):
                self.otel.rezervasyon_olustur(
                    ad, soyad, telefon, 201, "20.12.2026", "25.12.2026", 2)
        self.assertEqual(self.otel.rezervasyonlar, [])

    def test_hatali_sayi_ve_tarih_girisleri(self):
        with self.assertRaises(DogrulamaHatasi):
            self.rezervasyon_yap(201, kisi_sayisi="iki")
        with self.assertRaises(DogrulamaHatasi):
            self.rezervasyon_yap(201, kisi_sayisi=-2)
        with self.assertRaises(DogrulamaHatasi):
            self.rezervasyon_yap(201, kisi_sayisi=0)
        with self.assertRaises(DogrulamaHatasi):
            self.rezervasyon_yap("oda", "20.12.2026", "25.12.2026")
        with self.assertRaises(DogrulamaHatasi):
            self.rezervasyon_yap(201, "32.12.2026", "35.12.2026")
        self.assertEqual(self.otel.rezervasyonlar, [])

    def test_butun_hatalar_otel_hatasi_olarak_yakalanabilir(self):

        denemeler = [
            (999, "20.12.2026", "25.12.2026", 2),
            (201, "25.12.2026", "20.12.2026", 2),
            (201, "20.12.2026", "25.12.2026", 9),
            (201, "abc", "25.12.2026", 2),
        ]
        for oda_no, giris, cikis, kisi in denemeler:
            try:
                self.rezervasyon_yap(oda_no, giris, cikis, kisi)
                self.fail("Hata bekleniyordu")
            except OtelHatasi as hata:
                self.assertTrue(len(hata.mesaj) > 0)


class RezervasyonNoTestleri(OtelTestTemeli):


    def test_numaralar_sirali_ve_benzersiz(self):
        numaralar = []
        for gun in range(15, 25):
            rezervasyon = self.rezervasyon_yap(
                101, str(gun) + ".12.2026", str(gun + 1) + ".12.2026", 1)
            numaralar.append(rezervasyon.rezervasyon_no)
        self.assertEqual(numaralar[0], "BEK-2026-0001")
        self.assertEqual(numaralar[9], "BEK-2026-0010")

        self.assertEqual(len(set(numaralar)), 10)

    def test_iptal_edilen_numara_yeniden_kullanilmaz(self):
        birinci = self.rezervasyon_yap(201)
        self.otel.rezervasyon_iptal(birinci.rezervasyon_no)
        ikinci = self.rezervasyon_yap(201)
        self.assertEqual(birinci.rezervasyon_no, "BEK-2026-0001")
        self.assertEqual(ikinci.rezervasyon_no, "BEK-2026-0002")

    def test_sayac_program_yeniden_acilinca_devam_eder(self):
        self.rezervasyon_yap(201)
        self.rezervasyon_yap(202)
        self.otel = self.yeni_otel()
        ucuncu = self.rezervasyon_yap(203)
        self.assertEqual(ucuncu.rezervasyon_no, "BEK-2026-0003")

    def test_ayar_dosyasi_silinse_de_numara_tekrar_etmez(self):
        self.rezervasyon_yap(201)
        self.rezervasyon_yap(202)
        os.remove(os.path.join(self.klasor, "ayarlar.json"))
        self.otel = self.yeni_otel()
        ucuncu = self.rezervasyon_yap(203)
        self.assertEqual(ucuncu.rezervasyon_no, "BEK-2026-0003")

    def test_yil_numaraya_yansir(self):
        self.gun = date(2027, 1, 5)
        rezervasyon = self.rezervasyon_yap(201, "10.01.2027", "12.01.2027")
        self.assertEqual(rezervasyon.rezervasyon_no, "BEK-2027-0001")


class RezervasyonBulVeIptalTestleri(OtelTestTemeli):


    def test_rezervasyon_bul(self):
        rezervasyon = self.rezervasyon_yap(201)
        bulunan = self.otel.rezervasyon_bul("BEK-2026-0001")
        self.assertIs(bulunan, rezervasyon)

    def test_marka_degisiminde_eski_bilet_gecerli_kalir(self):

        self.rezervasyon_yap(201)
        depo = self.otel.depo
        ayarlar = depo.ayarlari_oku()
        ayarlar["otel_adi"] = "Otel Erguvan"
        depo.ayarlari_yaz(ayarlar)
        kayitlar = depo.rezervasyonlari_oku()
        kayitlar[0]["rezervasyon_no"] = "ERG-2026-0001"
        depo.rezervasyonlari_yaz(kayitlar)

        yeni = self.yeni_otel()
        self.assertEqual(yeni.ayarlar["otel_adi"], "Beka Otel")
        self.assertEqual(yeni.rezervasyon_bul("erg-2026-0001").oda_no, 201)
        self.assertEqual(yeni.ayarlar["yonetici"], ayarlar["yonetici"])

    def test_bul_buyuk_kucuk_harf_ve_bosluk_toleransli(self):
        rezervasyon = self.rezervasyon_yap(201)
        for yazim in ["bek-2026-0001", "  BEK-2026-0001  ", "Bek-2026-0001", "bek - 2026 - 0001"]:
            self.assertIs(self.otel.rezervasyon_bul(yazim), rezervasyon)

    def test_olmayan_rezervasyon(self):
        with self.assertRaises(RezervasyonBulunamadiHatasi):
            self.otel.rezervasyon_bul("BEK-2026-9999")
        with self.assertRaises(DogrulamaHatasi):
            self.otel.rezervasyon_bul("")

    def test_iptal_durumu_gunceller(self):
        rezervasyon = self.rezervasyon_yap(201)
        sonuc = self.otel.rezervasyon_iptal("bek-2026-0001")
        self.assertIs(sonuc, rezervasyon)
        self.assertEqual(rezervasyon.durum, DURUM_IPTAL)
        self.assertFalse(rezervasyon.aktif_mi())
        self.assertIsNotNone(rezervasyon.iptal_zamani)
        self.assertEqual(rezervasyon.gorunen_durum(self.gun), "İptal")

        self.assertEqual(len(self.otel.rezervasyonlar), 1)

    def test_iptal_sonrasi_oda_yeniden_musait(self):
        rezervasyon = self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        with self.assertRaises(TarihCakismasiHatasi):
            self.rezervasyon_yap(201, "22.12.2026", "27.12.2026")
        self.otel.rezervasyon_iptal(rezervasyon.rezervasyon_no)

        self.assertTrue(self.otel.oda_uygun_mu(201, "22.12.2026", "27.12.2026"))
        yeni = self.rezervasyon_yap(201, "22.12.2026", "27.12.2026")
        self.assertEqual(yeni.durum, DURUM_AKTIF)
        uygunlar = self.otel.uygun_odalari_bul("28.12.2026", "30.12.2026", 2)
        self.assertIn(201, [satir["oda"].oda_no for satir in uygunlar])

    def test_iki_kez_iptal_edilemez(self):
        rezervasyon = self.rezervasyon_yap(201)
        self.otel.rezervasyon_iptal(rezervasyon.rezervasyon_no)
        with self.assertRaises(OtelHatasi):
            self.otel.rezervasyon_iptal(rezervasyon.rezervasyon_no)

    def test_tamamlanmis_rezervasyon_iptal_edilemez(self):
        rezervasyon = self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        self.gun = date(2026, 12, 25)
        self.assertEqual(rezervasyon.gorunen_durum(self.gun), DURUM_TAMAMLANDI)
        with self.assertRaises(OtelHatasi):
            self.otel.rezervasyon_iptal(rezervasyon.rezervasyon_no)
        self.assertEqual(rezervasyon.durum, DURUM_AKTIF)

    def test_olmayan_rezervasyon_iptal_edilemez(self):
        with self.assertRaises(RezervasyonBulunamadiHatasi):
            self.otel.rezervasyon_iptal("BEK-2026-0042")


class RezervasyonGuncellemeTestleri(OtelTestTemeli):


    def test_kendi_tarihleriyle_cakismaz(self):


        rezervasyon = self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        self.otel.rezervasyon_guncelle(
            rezervasyon.rezervasyon_no, 201, "21.12.2026", "26.12.2026", 2)
        self.assertEqual(rezervasyon.giris_tarihi, date(2026, 12, 21))
        self.assertEqual(rezervasyon.cikis_tarihi, date(2026, 12, 26))

    def test_baska_rezervasyonla_cakisirsa_guncellenmez(self):
        birinci = self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        self.rezervasyon_yap(201, "25.12.2026", "28.12.2026")
        with self.assertRaises(TarihCakismasiHatasi):
            self.otel.rezervasyon_guncelle(
                birinci.rezervasyon_no, 201, "20.12.2026", "26.12.2026", 2)

        self.assertEqual(birinci.cikis_tarihi, date(2026, 12, 25))

    def test_oda_degisikliginde_yeni_oda_kontrol_edilir(self):
        birinci = self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        self.rezervasyon_yap(202, "22.12.2026", "24.12.2026")
        with self.assertRaises(TarihCakismasiHatasi):
            self.otel.rezervasyon_guncelle(
                birinci.rezervasyon_no, 202, "20.12.2026", "25.12.2026", 2)
        self.assertEqual(birinci.oda_no, 201)

        self.otel.rezervasyon_guncelle(
            birinci.rezervasyon_no, 203, "20.12.2026", "25.12.2026", 2)
        self.assertEqual(birinci.oda_no, 203)
        self.assertTrue(self.otel.oda_uygun_mu(201, "20.12.2026", "25.12.2026"))

    def test_kapasite_kontrolu(self):
        rezervasyon = self.rezervasyon_yap(201, kisi_sayisi=2)
        with self.assertRaises(KapasiteHatasi):
            self.otel.rezervasyon_guncelle(
                rezervasyon.rezervasyon_no, 201, "20.12.2026", "25.12.2026", 3)
        with self.assertRaises(KapasiteHatasi):
            self.otel.rezervasyon_guncelle(
                rezervasyon.rezervasyon_no, 101, "20.12.2026", "25.12.2026", 2)
        self.assertEqual(rezervasyon.kisi_sayisi, 2)
        self.assertEqual(rezervasyon.oda_no, 201)

    def test_ucret_yeniden_hesaplanir(self):

        rezervasyon = self.rezervasyon_yap(201, "21.12.2026", "23.12.2026")
        self.assertEqual(rezervasyon.toplam_ucret, 5800)

        self.otel.rezervasyon_guncelle(
            rezervasyon.rezervasyon_no, 201, "21.12.2026", "24.12.2026", 2)
        self.assertEqual(rezervasyon.toplam_ucret, 8700)
        self.assertEqual(rezervasyon.fiyat_dokumu["gece_sayisi"], 3)

    def test_musteri_bilgileri_guncellenir(self):
        rezervasyon = self.rezervasyon_yap(201)
        self.otel.rezervasyon_guncelle(
            rezervasyon.rezervasyon_no, 201, "20.12.2026", "25.12.2026", 2,
            "fatma", "kaya", "+90 555 444 33 22")
        self.assertEqual(rezervasyon.musteri.tam_ad(), "Fatma Kaya")
        self.assertEqual(rezervasyon.musteri.telefon, "05554443322")

    def test_musteri_bilgisi_verilmezse_degismez(self):
        rezervasyon = self.rezervasyon_yap(201)
        self.otel.rezervasyon_guncelle(
            rezervasyon.rezervasyon_no, 201, "20.12.2026", "25.12.2026", 1)
        self.assertEqual(rezervasyon.musteri.tam_ad(), "Ayşe Yılmaz")
        self.assertEqual(rezervasyon.kisi_sayisi, 1)

    def test_hatali_musteri_bilgisiyle_hicbir_sey_degismez(self):
        rezervasyon = self.rezervasyon_yap(201)
        with self.assertRaises(DogrulamaHatasi):
            self.otel.rezervasyon_guncelle(
                rezervasyon.rezervasyon_no, 202, "21.12.2026", "23.12.2026", 1,
                "Fatma", "Kaya", "123")
        self.assertEqual(rezervasyon.oda_no, 201)
        self.assertEqual(rezervasyon.musteri.ad, "Ayşe")

    def test_iptal_edilmis_rezervasyon_guncellenemez(self):
        rezervasyon = self.rezervasyon_yap(201)
        self.otel.rezervasyon_iptal(rezervasyon.rezervasyon_no)
        with self.assertRaises(OtelHatasi):
            self.otel.rezervasyon_guncelle(
                rezervasyon.rezervasyon_no, 201, "20.12.2026", "26.12.2026", 2)

    def test_yeni_giris_gecmise_alinamaz_ama_cikis_uzatilabilir(self):
        rezervasyon = self.rezervasyon_yap(201, "15.12.2026", "18.12.2026")
        self.gun = date(2026, 12, 16)
        with self.assertRaises(DogrulamaHatasi):
            self.otel.rezervasyon_guncelle(
                rezervasyon.rezervasyon_no, 201, "14.12.2026", "18.12.2026", 2)

        self.otel.rezervasyon_guncelle(
            rezervasyon.rezervasyon_no, 201, "15.12.2026", "20.12.2026", 2)
        self.assertEqual(rezervasyon.cikis_tarihi, date(2026, 12, 20))

    def test_guncelleme_dosyaya_yazilir(self):
        rezervasyon = self.rezervasyon_yap(201)
        self.otel.rezervasyon_guncelle(
            rezervasyon.rezervasyon_no, 202, "21.12.2026", "23.12.2026", 1)
        yuklenen = self.yeni_otel().rezervasyon_bul(rezervasyon.rezervasyon_no)
        self.assertEqual(yuklenen.oda_no, 202)
        self.assertEqual(yuklenen.giris_tarihi, date(2026, 12, 21))
        self.assertEqual(yuklenen.kisi_sayisi, 1)


class ListelemeVeMusteriTestleri(OtelTestTemeli):


    def setUp(self):
        OtelTestTemeli.setUp(self)

        self.r1 = self.otel.rezervasyon_olustur(
            "Işık", "Çınar", "0532 111 22 33", 101, "20.12.2026", "22.12.2026", 1)
        self.r2 = self.otel.rezervasyon_olustur(
            "Mehmet", "Yılmaz", "0544 222 33 44", 201, "20.12.2026", "23.12.2026", 2)
        self.r3 = self.otel.rezervasyon_olustur(
            "İrem", "Şahin", "0555 333 44 55", 301, "21.12.2026", "24.12.2026", 3)
        self.r4 = self.otel.rezervasyon_olustur(
            "Işık", "Çınar", "+90 532 111 22 33", 102, "26.12.2026", "28.12.2026", 1)

    def test_hepsi_en_yeni_ustte(self):
        liste = self.otel.rezervasyonlari_listele()
        self.assertEqual(liste, [self.r4, self.r3, self.r2, self.r1])

    def test_ada_gore_arama_turkce_harf_duyarsiz(self):
        self.assertEqual(self.otel.rezervasyonlari_listele("ışık"), [self.r4, self.r1])
        self.assertEqual(self.otel.rezervasyonlari_listele("IŞIK ÇINAR"), [self.r4, self.r1])
        self.assertEqual(self.otel.rezervasyonlari_listele("İREM"), [self.r3])
        self.assertEqual(self.otel.rezervasyonlari_listele("irem"), [self.r3])
        self.assertEqual(self.otel.rezervasyonlari_listele("YILMAZ"), [self.r2])

    def test_numara_telefon_ve_odaya_gore_arama(self):
        self.assertEqual(self.otel.rezervasyonlari_listele("bek-2026-0002"), [self.r2])
        self.assertEqual(self.otel.rezervasyonlari_listele("0544"), [self.r2])
        self.assertEqual(self.otel.rezervasyonlari_listele("0555 333"), [self.r3])
        self.assertEqual(self.otel.rezervasyonlari_listele("301"), [self.r3])
        self.assertEqual(self.otel.rezervasyonlari_listele("böyle biri yok"), [])

    def test_duruma_gore_suzme(self):
        self.otel.rezervasyon_iptal(self.r2.rezervasyon_no)
        self.assertEqual(self.otel.rezervasyonlari_listele("", "İptal"), [self.r2])
        self.assertEqual(len(self.otel.rezervasyonlari_listele("", "Aktif")), 3)
        self.assertEqual(len(self.otel.rezervasyonlari_listele("", "Tümü")), 4)
        self.assertEqual(len(self.otel.rezervasyonlari_listele(durum=None)), 4)

        self.gun = date(2026, 12, 24)
        tamamlananlar = self.otel.rezervasyonlari_listele("", "Tamamlandı")
        self.assertEqual(tamamlananlar, [self.r3, self.r1])

    def test_musteri_gecmisi(self):
        self.assertEqual(self.otel.musteri_gecmisi("0532-111-22-33"), [self.r4, self.r1])
        self.assertEqual(self.otel.musteri_gecmisi("0599 999 99 99"), [])

    def test_musterileri_listele(self):
        satirlar = self.otel.musterileri_listele()
        self.assertEqual(len(satirlar), 4)
        satir = satirlar[-1]
        self.assertEqual(sorted(satir.keys()),
                         sorted(["ad", "soyad", "telefon", "rezervasyon_no",
                                 "oda_no", "giris", "cikis", "durum"]))
        self.assertEqual(satir["ad"], "Işık")
        self.assertEqual(satir["soyad"], "Çınar")
        self.assertEqual(satir["telefon"], "05321112233")
        self.assertEqual(satir["rezervasyon_no"], "BEK-2026-0001")
        self.assertEqual(satir["oda_no"], 101)
        self.assertEqual(satir["giris"], "20.12.2026")
        self.assertEqual(satir["cikis"], "22.12.2026")
        self.assertEqual(satir["durum"], "Aktif")
        self.assertEqual(len(self.otel.musterileri_listele("şahin")), 1)

    def test_benzersiz_musteri_sayisi(self):

        self.assertEqual(self.otel.benzersiz_musteri_sayisi(), 3)


class YoneticiTestleri(OtelTestTemeli):


    def test_varsayilan_bilgilerle_giris(self):
        self.assertTrue(self.otel.yonetici_girisi("admin", "beka2026"))

    def test_yanlis_sifre(self):
        with self.assertRaises(YetkiHatasi):
            self.otel.yonetici_girisi("admin", "yanlis")
        with self.assertRaises(YetkiHatasi):
            self.otel.yonetici_girisi("admin", "BEKA2026")

    def test_yanlis_kullanici_adi_ve_bos_giris(self):
        with self.assertRaises(YetkiHatasi):
            self.otel.yonetici_girisi("mudur", "beka2026")
        with self.assertRaises(YetkiHatasi):
            self.otel.yonetici_girisi("", "")
        with self.assertRaises(YetkiHatasi):
            self.otel.yonetici_girisi("admin", None)

    def test_sifre_dosyada_duz_metin_degil(self):
        with open(os.path.join(self.klasor, "ayarlar.json"), encoding="utf-8") as dosya:
            icerik = dosya.read()
        self.assertNotIn("beka2026", icerik)
        yonetici = json.loads(icerik)["yonetici"]

        self.assertEqual(len(yonetici["sifre_ozeti"]), 64)
        self.assertTrue(len(yonetici["tuz"]) > 0)

    def test_sifre_degistir(self):
        self.otel.yonetici_sifre_degistir("beka2026", "yeniSifre1")
        with self.assertRaises(YetkiHatasi):
            self.otel.yonetici_girisi("admin", "beka2026")
        self.assertTrue(self.otel.yonetici_girisi("admin", "yeniSifre1"))

        self.assertTrue(self.yeni_otel().yonetici_girisi("admin", "yeniSifre1"))

    def test_sifre_degistir_hatalari(self):
        with self.assertRaises(YetkiHatasi):
            self.otel.yonetici_sifre_degistir("yanlis", "yeniSifre1")
        with self.assertRaises(DogrulamaHatasi):
            self.otel.yonetici_sifre_degistir("beka2026", "kisa")
        with self.assertRaises(DogrulamaHatasi):
            self.otel.yonetici_sifre_degistir("beka2026", "")
        self.assertTrue(self.otel.yonetici_girisi("admin", "beka2026"))

    def test_fiyat_ayarlarini_guncelle(self):

        self.otel.fiyat_ayarlarini_guncelle("20", "3", "0,5")
        ayarlar = self.otel.ayarlar["fiyatlandirma"]
        self.assertEqual(ayarlar["hafta_sonu_zam_orani"], 0.2)
        self.assertEqual(ayarlar["uzun_konaklama_gece"], 3)
        self.assertEqual(ayarlar["uzun_konaklama_indirim_orani"], 0.5)

        onizleme = self.otel.rezervasyon_onizle(201, "21.12.2026", "24.12.2026", 2)
        self.assertEqual(onizleme["fiyat"]["toplam"], 4350)

        self.assertEqual(
            self.yeni_otel().ayarlar["fiyatlandirma"]["uzun_konaklama_gece"], 3)

    def test_oranlar_sifirlaninca_temel_formul(self):
        self.otel.fiyat_ayarlarini_guncelle(0, 7, 0)

        onizleme = self.otel.rezervasyon_onizle(201, "18.12.2026", "28.12.2026", 2)
        self.assertEqual(onizleme["fiyat"]["toplam"], 10 * 2900)

    def test_fiyat_ayari_hatali_girisler(self):
        for zam, gece, indirim in [("abc", 7, 0.1), (0.15, "yedi", 0.1),
                                   (0.15, 0, 0.1), (-1, 7, 0.1), (0.15, 7, 95)]:
            with self.assertRaises(DogrulamaHatasi):
                self.otel.fiyat_ayarlarini_guncelle(zam, gece, indirim)
        self.assertEqual(self.otel.ayarlar["fiyatlandirma"]["hafta_sonu_zam_orani"], 0.15)


class KalicilikTestleri(OtelTestTemeli):


    def test_yeni_otel_nesnesi_ayni_kayitlari_yukler(self):
        self.otel.oda_ekle(501, "Suit", 3, 9000, "Yeni suit")
        r1 = self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        r2 = self.rezervasyon_yap(301, "21.12.2026", "23.12.2026", 4, "0544 222 33 44")
        self.otel.rezervasyon_iptal(r2.rezervasyon_no)


        yeni = self.yeni_otel()
        self.assertEqual(len(yeni.odalar), 13)
        self.assertEqual(yeni.oda_getir(501).aciklama, "Yeni suit")
        self.assertEqual(len(yeni.rezervasyonlar), 2)

        yuklenen = yeni.rezervasyon_bul(r1.rezervasyon_no)
        self.assertEqual(yuklenen.musteri.tam_ad(), "Ayşe Yılmaz")
        self.assertEqual(yuklenen.musteri.telefon, "05321112233")
        self.assertEqual(yuklenen.oda_no, 201)
        self.assertEqual(yuklenen.giris_tarihi, date(2026, 12, 20))
        self.assertEqual(yuklenen.cikis_tarihi, date(2026, 12, 25))
        self.assertEqual(yuklenen.toplam_ucret, r1.toplam_ucret)
        self.assertEqual(yuklenen.fiyat_dokumu, r1.fiyat_dokumu)
        self.assertEqual(yuklenen.durum, DURUM_AKTIF)
        self.assertEqual(yeni.rezervasyon_bul(r2.rezervasyon_no).durum, DURUM_IPTAL)


        self.assertFalse(yeni.oda_uygun_mu(201, "22.12.2026", "27.12.2026"))
        self.assertTrue(yeni.oda_uygun_mu(301, "21.12.2026", "23.12.2026"))

    def test_json_dosyasinda_tarihler_metin_olarak_durur(self):
        self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        with open(os.path.join(self.klasor, "rezervasyonlar.json"), encoding="utf-8") as dosya:
            kayitlar = json.load(dosya)
        self.assertEqual(kayitlar[0]["giris_tarihi"], "20.12.2026")
        self.assertEqual(kayitlar[0]["cikis_tarihi"], "25.12.2026")
        self.assertEqual(kayitlar[0]["musteri"]["ad"], "Ayşe")
        self.assertEqual(kayitlar[0]["durum"], "Aktif")

    def test_bozuk_rezervasyon_dosyasi_yedekten_kurtarilir(self):
        self.rezervasyon_yap(201)
        self.rezervasyon_yap(202)
        with open(os.path.join(self.klasor, "rezervasyonlar.json"), "w", encoding="utf-8") as dosya:
            dosya.write("{{{ bozuk")
        yeni = self.yeni_otel()
        self.assertEqual(len(yeni.rezervasyonlar), 1)
        self.assertEqual(len(yeni.odalar), 12)
        self.assertTrue(os.path.exists(os.path.join(self.klasor, "rezervasyonlar.json.bozuk")))

    def test_butun_dosyalar_bozuk_olsa_da_program_acilir(self):
        for dosya_adi in ["odalar.json", "rezervasyonlar.json", "ayarlar.json",
                          "odalar.json.yedek", "rezervasyonlar.json.yedek",
                          "ayarlar.json.yedek"]:
            with open(os.path.join(self.klasor, dosya_adi), "w", encoding="utf-8") as dosya:
                dosya.write("bozuk içerik ]]]")
        yeni = self.yeni_otel()


        self.assertEqual(len(yeni.odalar), 12)
        self.assertEqual(yeni.rezervasyonlar, [])
        self.assertTrue(yeni.yonetici_girisi("admin", "beka2026"))

        yeni.rezervasyon_olustur("Ali", "Veli", "05321112233", 201,
                                 "20.12.2026", "22.12.2026", 2)

    def test_eksik_alanli_kayit_atlanir(self):
        self.rezervasyon_yap(201)
        yol = os.path.join(self.klasor, "rezervasyonlar.json")
        with open(yol, encoding="utf-8") as dosya:
            kayitlar = json.load(dosya)
        kayitlar.append({"rezervasyon_no": "BEK-2026-0099"})
        kayitlar.append("bu bir sözlük bile değil")
        with open(yol, "w", encoding="utf-8") as dosya:
            json.dump(kayitlar, dosya, ensure_ascii=False)
        yeni = self.yeni_otel()
        self.assertEqual(len(yeni.rezervasyonlar), 1)


class DemoVerisiTestleri(OtelTestTemeli):


    def test_demo_rezervasyonlari(self):
        eklenenler = demo_rezervasyonlari_olustur(self.otel)
        self.assertTrue(len(eklenenler) >= 12)
        self.assertEqual(len(self.otel.rezervasyonlar), len(eklenenler))


        durumlar = [r.gorunen_durum(self.gun) for r in self.otel.rezervasyonlar]
        self.assertTrue(durumlar.count(DURUM_TAMAMLANDI) >= 3)
        self.assertTrue(durumlar.count(DURUM_AKTIF) >= 5)
        self.assertTrue(durumlar.count(DURUM_IPTAL) >= 2)

        bugun_otelde = []
        for r in self.otel.rezervasyonlar:
            if r.aktif_mi() and r.tarihi_kapsiyor_mu(self.gun):
                bugun_otelde.append(r)
        self.assertTrue(len(bugun_otelde) >= 3)


        numaralar = [r.rezervasyon_no for r in self.otel.rezervasyonlar]
        self.assertEqual(len(set(numaralar)), len(numaralar))

    def test_demo_ikinci_kez_cagrilinca_kayit_cogalmaz(self):
        ilk = demo_rezervasyonlari_olustur(self.otel)
        ikinci = demo_rezervasyonlari_olustur(self.otel)
        self.assertEqual(ikinci, [])
        self.assertEqual(len(self.otel.rezervasyonlar), len(ilk))

    def test_demo_verisi_kalicidir(self):
        eklenenler = demo_rezervasyonlari_olustur(self.otel)
        self.assertEqual(len(self.yeni_otel().rezervasyonlar), len(eklenenler))

    def test_gecmis_kayit_normal_kurallara_uyar(self):

        self.otel.gecmis_kayit_ekle("Ali", "Veli", "05321112233", 201,
                                    date(2026, 11, 10), date(2026, 11, 15), 2)
        with self.assertRaises(TarihCakismasiHatasi):
            self.otel.gecmis_kayit_ekle("Can", "Öz", "05442223344", 201,
                                        date(2026, 11, 12), date(2026, 11, 17), 2)
        with self.assertRaises(KapasiteHatasi):
            self.otel.gecmis_kayit_ekle("Can", "Öz", "05442223344", 202,
                                        date(2026, 11, 12), date(2026, 11, 17), 5)


class GirdiSinirTestleri(OtelTestTemeli):



    def test_oda_uygun_mu_ters_tarih_araliginda_hata_verir(self):
        self.rezervasyon_yap(101, "20.12.2026", "25.12.2026", 1)

        with self.assertRaises(DogrulamaHatasi):
            self.otel.oda_uygun_mu(101, "26.12.2026", "19.12.2026")
        with self.assertRaises(DogrulamaHatasi):
            self.otel.oda_uygun_mu(101, "30.12.2026", "30.12.2026")

        self.assertFalse(self.otel.oda_uygun_mu(101, "19.12.2026", "26.12.2026"))
        self.assertTrue(self.otel.oda_uygun_mu(101, "25.12.2026", "28.12.2026"))

    def test_devam_eden_konaklamanin_cikisi_gecmise_cekilemez(self):

        rezervasyon = self.otel.gecmis_kayit_ekle(
            "Ali", "Veli", "05321112233", 102, "12.12.2026", "16.12.2026", 1)
        no = rezervasyon.rezervasyon_no
        with self.assertRaises(DogrulamaHatasi):
            self.otel.rezervasyon_guncelle(no, 102, "12.12.2026", "13.12.2026", 1)

        self.assertEqual(rezervasyon.cikis_tarihi, date(2026, 12, 16))
        self.assertEqual(rezervasyon.gorunen_durum(self.gun), DURUM_AKTIF)

        self.otel.rezervasyon_guncelle(no, 102, "12.12.2026", "18.12.2026", 1)
        self.assertEqual(rezervasyon.cikis_tarihi, date(2026, 12, 18))
        self.otel.rezervasyon_guncelle(no, 102, "12.12.2026", "14.12.2026", 1)
        self.assertEqual(rezervasyon.cikis_tarihi, date(2026, 12, 14))

    def test_rezervasyon_no_sekme_ve_satir_sonu_ile_de_bulunur(self):
        no = self.rezervasyon_yap(201).rezervasyon_no

        self.assertEqual(self.otel.rezervasyon_bul(no + "\n").rezervasyon_no, no)
        self.assertEqual(self.otel.rezervasyon_bul("\t" + no.lower() + " ").rezervasyon_no, no)

    def test_telefon_ulke_koduyla_da_aranabilir(self):
        self.rezervasyon_yap(201, telefon="+90 532 111 22 33")
        self.assertEqual(len(self.otel.rezervasyonlari_listele("+90 532")), 1)
        self.assertEqual(len(self.otel.rezervasyonlari_listele("0090 532 111")), 1)
        self.assertEqual(len(self.otel.rezervasyonlari_listele("0532 111")), 1)
        self.assertEqual(len(self.otel.rezervasyonlari_listele("+90 555")), 0)

    def test_demo_kayit_ve_iptal_zamani_gelecekte_olamaz(self):
        demo_rezervasyonlari_olustur(self.otel)
        for r in self.otel.rezervasyonlar:


            kayit_gunu = tarih_araclari.tarih_coz(r.olusturma_zamani[:10])
            self.assertTrue(kayit_gunu < self.gun)
            if r.iptal_zamani is not None:
                iptal_gunu = tarih_araclari.tarih_coz(r.iptal_zamani[:10])
                self.assertTrue(iptal_gunu < self.gun)

                self.assertTrue(iptal_gunu >= kayit_gunu)
                self.assertEqual(r.durum, DURUM_IPTAL)

        yeni = self.yeni_otel()
        self.assertEqual(len(yeni.rezervasyonlar), len(self.otel.rezervasyonlar))
        self.assertEqual(yeni.rezervasyonlar[-1].olusturma_zamani,
                         self.otel.rezervasyonlar[-1].olusturma_zamani)


class YazmaHatasiTestleri(OtelTestTemeli):






    def yazilamaz(self, veri):

        raise VeriHatasi("Dosyaya yazılamadı (test).")

    def test_rezervasyon_kaydedilemezse_listeye_eklenmez(self):
        self.otel.depo.rezervasyonlari_yaz = self.yazilamaz
        with self.assertRaises(VeriHatasi):
            self.rezervasyon_yap(201)
        self.assertEqual(self.otel.rezervasyonlar, [])
        self.assertEqual(self.otel.ayarlar["rezervasyon_sayaci"], 0)

        self.assertTrue(self.otel.oda_uygun_mu(201, "20.12.2026", "25.12.2026"))

        self.assertEqual(self.yeni_otel().rezervasyonlar, [])

    def test_sayac_kaydedilemezse_rezervasyon_olusmaz(self):
        self.otel.depo.ayarlari_yaz = self.yazilamaz
        with self.assertRaises(VeriHatasi):
            self.rezervasyon_yap(201)
        self.assertEqual(self.otel.rezervasyonlar, [])
        self.assertEqual(self.otel.ayarlar["rezervasyon_sayaci"], 0)
        self.assertEqual(self.yeni_otel().rezervasyonlar, [])

    def test_iptal_kaydedilemezse_rezervasyon_aktif_kalir(self):
        rezervasyon = self.rezervasyon_yap(201)
        self.otel.depo.rezervasyonlari_yaz = self.yazilamaz
        with self.assertRaises(VeriHatasi):
            self.otel.rezervasyon_iptal(rezervasyon.rezervasyon_no)
        self.assertEqual(rezervasyon.durum, DURUM_AKTIF)
        self.assertIsNone(rezervasyon.iptal_zamani)

    def test_guncelleme_kaydedilemezse_eski_degerler_kalir(self):
        rezervasyon = self.rezervasyon_yap(201, "20.12.2026", "25.12.2026")
        eski_ucret = rezervasyon.toplam_ucret
        self.otel.depo.rezervasyonlari_yaz = self.yazilamaz
        with self.assertRaises(VeriHatasi):
            self.otel.rezervasyon_guncelle(
                rezervasyon.rezervasyon_no, 202, "21.12.2026", "23.12.2026", 1,
                "Fatma", "Kara", "0544 222 33 44")
        self.assertEqual(rezervasyon.oda_no, 201)
        self.assertEqual(rezervasyon.giris_tarihi, date(2026, 12, 20))
        self.assertEqual(rezervasyon.cikis_tarihi, date(2026, 12, 25))
        self.assertEqual(rezervasyon.kisi_sayisi, 2)
        self.assertEqual(rezervasyon.toplam_ucret, eski_ucret)
        self.assertEqual(rezervasyon.musteri.tam_ad(), "Ayşe Yılmaz")
        self.assertEqual(rezervasyon.musteri.telefon, "05321112233")

    def test_oda_islemleri_kaydedilemezse_geri_alinir(self):
        self.otel.depo.odalari_yaz = self.yazilamaz
        with self.assertRaises(VeriHatasi):
            self.otel.oda_ekle(900, "Suit", 2, 5000)
        self.assertNotIn(900, self.otel.odalar)

        with self.assertRaises(VeriHatasi):
            self.otel.oda_sil(101)
        self.assertIn(101, self.otel.odalar)

        with self.assertRaises(VeriHatasi):
            self.otel.oda_guncelle(101, "Suit", 3, 9999, "değişti")
        oda = self.otel.oda_getir(101)
        self.assertEqual(oda.oda_tipi, "Tek Kişilik")
        self.assertEqual(oda.kapasite, 1)
        self.assertEqual(oda.gecelik_fiyat, 1800)
        self.assertEqual(oda.aciklama, "Bahçe manzaralı, tek kişilik yatak")

    def test_ayarlar_kaydedilemezse_geri_alinir(self):
        self.otel.depo.ayarlari_yaz = self.yazilamaz
        with self.assertRaises(VeriHatasi):
            self.otel.fiyat_ayarlarini_guncelle("0,5", 3, "0,2")
        fiyat = self.otel.ayarlar["fiyatlandirma"]
        self.assertEqual(fiyat["hafta_sonu_zam_orani"], 0.15)
        self.assertEqual(fiyat["uzun_konaklama_gece"], 7)
        self.assertEqual(fiyat["uzun_konaklama_indirim_orani"], 0.10)

        with self.assertRaises(VeriHatasi):
            self.otel.yonetici_sifre_degistir("beka2026", "yenisifre1")

        self.assertTrue(self.otel.yonetici_girisi("admin", "beka2026"))


class ElleBozulmusDosyaTestleri(OtelTestTemeli):



    def dosyayi_oku(self, dosya_adi):
        with open(os.path.join(self.klasor, dosya_adi), encoding="utf-8") as dosya:
            return json.load(dosya)

    def dosyaya_yaz(self, dosya_adi, veri):
        with open(os.path.join(self.klasor, dosya_adi), "w", encoding="utf-8") as dosya:
            json.dump(veri, dosya, ensure_ascii=False)

    def test_anlamsiz_rezervasyon_kayitlari_atlanir(self):
        self.rezervasyon_yap(201)
        kayitlar = self.dosyayi_oku("rezervasyonlar.json")
        saglam = kayitlar[0]



        bozuklar = []
        for alan, deger in [
                ("musteri", {"ad": None, "soyad": None, "telefon": None}),
                ("musteri", {"ad": "Ali", "soyad": "Veli", "telefon": 5321112233}),
                ("rezervasyon_no", 5),
                ("cikis_tarihi", "19.12.2026"),
                ("kisi_sayisi", 0),
                ("toplam_ucret", -100),
                ("durum", "Uydurma"),
                ("olusturma_zamani", 12345)]:
            bozuk = dict(saglam)
            bozuk[alan] = deger
            bozuklar.append(bozuk)
        self.dosyaya_yaz("rezervasyonlar.json", kayitlar + bozuklar)

        yeni = self.yeni_otel()
        self.assertEqual(len(yeni.rezervasyonlar), 1)

        self.assertEqual(len(yeni.rezervasyonlari_listele("a")), 1)
        self.assertEqual(len(yeni.rezervasyonlari_listele("0555")), 0)
        self.assertEqual(len(yeni.musterileri_listele()), 1)

    def test_fiyat_dokumu_bozuksa_kayit_dokumsuz_yuklenir(self):
        self.rezervasyon_yap(201)
        kayitlar = self.dosyayi_oku("rezervasyonlar.json")
        kayitlar[0]["fiyat_dokumu"] = "bozuk"
        self.dosyaya_yaz("rezervasyonlar.json", kayitlar)
        yeni = self.yeni_otel()
        self.assertEqual(len(yeni.rezervasyonlar), 1)
        self.assertIsNone(yeni.rezervasyonlar[0].fiyat_dokumu)

    def test_anlamsiz_oda_kayitlari_atlanir(self):
        odalar = self.dosyayi_oku("odalar.json")
        odalar.append({"oda_no": 901, "oda_tipi": "Uzay", "kapasite": 2,
                       "gecelik_fiyat": 1000})
        odalar.append({"oda_no": 902, "oda_tipi": "Suit", "kapasite": -3,
                       "gecelik_fiyat": 1000})
        odalar.append({"oda_no": 903, "oda_tipi": "Suit", "kapasite": 2,
                       "gecelik_fiyat": -50})
        odalar.append({"oda_no": 904, "oda_tipi": None, "kapasite": 2,
                       "gecelik_fiyat": 1000})
        odalar.append({"oda_no": 905, "oda_tipi": "Suit", "kapasite": 2,
                       "gecelik_fiyat": 1000, "aciklama": 7})
        self.dosyaya_yaz("odalar.json", odalar)
        yeni = self.yeni_otel()
        self.assertEqual(len(yeni.odalar), 12)
        for oda_no in [901, 902, 903, 904, 905]:
            self.assertNotIn(oda_no, yeni.odalar)

    def test_bozuk_yonetici_bilgisi_varsayilana_doner(self):
        ayarlar = self.dosyayi_oku("ayarlar.json")
        ayarlar["yonetici"] = {"kullanici_adi": "admin", "tuz": 123,
                               "sifre_ozeti": None}
        self.dosyaya_yaz("ayarlar.json", ayarlar)
        yeni = self.yeni_otel()

        self.assertTrue(yeni.yonetici_girisi("admin", "beka2026"))

    def test_sinir_disi_fiyat_ayarlari_varsayilana_doner(self):
        ayarlar = self.dosyayi_oku("ayarlar.json")
        ayarlar["fiyatlandirma"] = {"hafta_sonu_zam_orani": 50,
                                    "uzun_konaklama_gece": 0,
                                    "uzun_konaklama_indirim_orani": 5}
        self.dosyaya_yaz("ayarlar.json", ayarlar)
        yeni = self.yeni_otel()
        fiyat = yeni.ayarlar["fiyatlandirma"]
        self.assertEqual(fiyat["hafta_sonu_zam_orani"], 0.15)
        self.assertEqual(fiyat["uzun_konaklama_gece"], 7)
        self.assertEqual(fiyat["uzun_konaklama_indirim_orani"], 0.10)

        onizleme = yeni.rezervasyon_onizle(201, "20.12.2026", "30.12.2026", 2)
        self.assertTrue(onizleme["fiyat"]["toplam"] > 0)

    def test_gecerli_fiyat_ayarlari_korunur(self):
        self.otel.fiyat_ayarlarini_guncelle("0,25", 5, 0)
        fiyat = self.yeni_otel().ayarlar["fiyatlandirma"]
        self.assertEqual(fiyat["hafta_sonu_zam_orani"], 0.25)
        self.assertEqual(fiyat["uzun_konaklama_gece"], 5)
        self.assertEqual(fiyat["uzun_konaklama_indirim_orani"], 0)

    def test_rezervasyon_dosyasi_silinirse_yedekten_yuklenir(self):
        self.rezervasyon_yap(201)
        self.rezervasyon_yap(202)
        os.remove(os.path.join(self.klasor, "rezervasyonlar.json"))
        yeni = self.yeni_otel()
        self.assertEqual(len(yeni.rezervasyonlar), 1)

        r = yeni.rezervasyon_olustur("Ali", "Veli", "05321112233", 203,
                                     "20.12.2026", "22.12.2026", 2)
        self.assertEqual(r.rezervasyon_no, "BEK-2026-0003")


if __name__ == "__main__":
    unittest.main()
