



import traceback
from pathlib import Path
from datetime import timedelta
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch

from arayuz.uygulama import Uygulama
from otel.depo import VeriDeposu
from otel.otel_servisi import Otel


class ArayuzKontrolu(TestCase):
    def setUp(self):


        self.klasor = TemporaryDirectory()
        self.addCleanup(self.klasor.cleanup)

        for kutu in ("showinfo", "showwarning", "showerror"):
            yama = patch("tkinter.messagebox." + kutu)
            yama.start()
            self.addCleanup(yama.stop)
        self.app = Uygulama(depo=VeriDeposu(self.klasor.name))
        self.addCleanup(self.app.kapat)



        self.yakalanmayan = []
        self.app.report_callback_exception = lambda tip, hata, iz: self.yakalanmayan.append(
            "".join(traceback.format_exception(tip, hata, iz)))
        self.addCleanup(lambda: self.assertEqual(
            self.yakalanmayan, [], "".join(self.yakalanmayan)))
        self.app.update()

    def test_afis_ve_giris(self):

        ana = self.app.sayfalar["ana"]
        self.assertIsNotNone(ana.afis)
        self.assertEqual((ana.afis.width(), ana.afis.height()), (512, 768))
        ana.sorguya_git()
        self.app.update()
        bolum = self.app.sayfalar["musteri"].bolumler["sorgu"]
        self.assertFalse(bolum.detay_alani.winfo_ismapped())
        self.assertFalse(bolum.liste_alani.winfo_ismapped())
        self.assertTrue(bolum.karsilama.winfo_ismapped())
        self.assertGreater(bolum.resim.width(), 1000)
        self.assertEqual(self.app.aktif_sayfa, "musteri")
        self.assertEqual(self.app.sayfalar["musteri"].aktif_bolum, "sorgu")
        self.app.sayfa_goster("ana")
        self.app.sayfa_goster("yonetici")
        self.assertEqual(self.app.aktif_sayfa, "yonetici_giris")
        giris = self.app.sayfalar["yonetici_giris"]
        giris.kullanici_adi.ayarla("admin")
        giris.sifre.ayarla("yanlis")

        with patch("tkinter.messagebox.showerror") as uyari:
            giris.giris_yap()
            uyari.assert_called_once()
        self.assertFalse(self.app.yonetici_oturumu_acik)
        giris.sifre.ayarla("beka2026")
        giris.giris_yap()
        self.assertEqual(self.app.aktif_sayfa, "yonetici")

        ozet = self.app.sayfalar["yonetici"].bolumler["ozet"]
        bugun = self.app.otel.bugun()
        ilk_gun = bugun - timedelta(days=bugun.weekday())
        ozet.hafta_dugmeleri[6].invoke()
        self.assertEqual(ozet.secili_tarih, ilk_gun + timedelta(days=6))
        self.assertEqual(ozet.tarih_girisi.tarih(), ozet.secili_tarih)
        ozet.bugune_don_ve_yenile()
        self.assertEqual(ozet.secili_tarih, bugun)
        self.app.yonetici_cikis()
        self.assertFalse(self.app.yonetici_oturumu_acik)
        self.assertEqual(self.app.aktif_sayfa, "ana")

    def test_haftadan_gece_secimi(self):

        self.app.sayfa_goster("musteri")
        panel = self.app.sayfalar["musteri"]
        odalar = panel.bolumler["odalar"]
        self.app.update()
        self.assertEqual(len(odalar.geceler), 7)
        oda = odalar.secili_oda
        odalar.geceler[2].invoke()
        form = panel.bolumler["rezervasyon"]
        giris = self.app.otel.bugun() + timedelta(days=2)
        self.assertEqual(form.giris.tarih(), giris)
        self.assertEqual(form.cikis.tarih(), giris + timedelta(days=1))
        self.assertEqual(int(form.oda_no.deger()), oda.oda_no)


        self.app.update()
        self.assertNotEqual(form.toplam_etiketi.cget("text"), "—")
        self.assertIsNone(form.onizlenen_degerler)
        form.kisi.ayarla("9")
        self.app.update()
        self.assertEqual(form.toplam_etiketi.cget("text"), "—")
        self.assertEqual(len(self.app.otel.rezervasyonlar), 0)

    def test_yonetici_menusu_siteyle_ayni(self):


        import re
        from pathlib import Path
        from arayuz.yonetici_paneli import BOLUM_TANIMLARI
        html = (Path(__file__).resolve().parent.parent / "index.html").read_text(encoding="utf-8")
        site = re.findall(r'data-y-bolum="[a-z]+"[^>]*>([^<]+)<', html)
        self.assertEqual([metin for _, metin in BOLUM_TANIMLARI], site)
        site_musteri = re.findall(r'data-m-sekme="[a-z]+"[^>]*>([^<]+)<', html)
        masaustu_musteri = ["Odalarımız", "Uygun Oda Ara", "Rezervasyonlarım"]
        self.assertEqual(site_musteri, masaustu_musteri)

        from otel.ornek_veri import demo_rezervasyonlari_olustur
        demo_rezervasyonlari_olustur(self.app.otel)
        self.app.yonetici_oturumu_acik = True
        self.app.sayfa_goster("yonetici")
        panel = self.app.sayfalar["yonetici"]
        for ad, _ in BOLUM_TANIMLARI:
            panel.bolum_goster(ad)
            self.app.update()
        takvim = panel.bolumler["takvim"]
        takvim.bu_ay()
        self.app.update()
        hucre, odalar, gunler = takvim.son_cizim
        satir = next(i for i, oda in enumerate(odalar) if any(gunler[oda]))
        gun = next(i for i, no in enumerate(gunler[odalar[satir]]) if no)
        from arayuz.yonetici_takvim import TAKVIM_SOL_BOSLUK, TAKVIM_UST_BOSLUK, TAKVIM_SATIR_YUKSEKLIGI
        x = TAKVIM_SOL_BOSLUK + gun * hucre + hucre / 2
        y = TAKVIM_UST_BOSLUK + satir * TAKVIM_SATIR_YUKSEKLIGI + 5
        self.assertEqual(takvim._kutudaki_rezervasyon(x, y), gunler[odalar[satir]][gun])
        takvim._takvime_tiklandi(type("Olay", (), {"x": x, "y": y})())
        rez = panel.bolumler["rezervasyonlar"]
        self.assertIsNotNone(rez.acik_pencere)
        self.assertEqual(rez.acik_pencere.winfo_class(), "Toplevel")
        with patch.object(rez, "detay_ac") as detay:
            takvim._takvime_tiklandi(type("Olay", (), {"x": x, "y": y})())
            detay.assert_called_once_with(gunler[odalar[satir]][gun])
        self.assertIsNone(takvim._kutudaki_rezervasyon(5, 5))
        rez.pencereyi_kapat()

    def test_yonetici_oda_islemleri(self):

        self.app.sayfa_goster("yonetici_giris")
        giris = self.app.sayfalar["yonetici_giris"]
        giris.kullanici_adi.ayarla("admin")
        giris.sifre.ayarla("beka2026")
        giris.giris_yap()
        panel = self.app.sayfalar["yonetici"]
        panel.bolum_goster("odalar")
        form = panel.bolumler["odalar"]
        form.oda_no.ayarla(501)
        form.oda_tipi.ayarla("Suit")
        form.kapasite.ayarla(3)
        form.fiyat.ayarla(5000)
        form.oda_ekle()
        self.assertEqual(self.app.otel.oda_getir(501).kapasite, 3)
        form.satir_secildi((501,))
        form.fiyat.ayarla(5500)
        form.oda_guncelle()
        kopya = Otel(depo=VeriDeposu(self.klasor.name))
        self.assertEqual(kopya.oda_getir(501).gecelik_fiyat, 5500)


        form.satir_secildi((501,))
        form.oda_no.ayarla(101)
        with patch("arayuz.bilesenler.uyari_goster") as uyari, patch("arayuz.bilesenler.onay_sor") as onay:
            form.oda_sil()
            uyari.assert_called_once()
            onay.assert_not_called()
        self.assertIn(101, self.app.otel.odalar)


        gun = self.app.otel.bugun()
        kayit = self.app.otel.rezervasyon_olustur("Deneme", "Örnek", "05000000000",
            501, gun, gun + timedelta(days=1), 1)
        form.satir_secildi((501,))
        with patch("arayuz.bilesenler.onay_sor", return_value=True):
            with patch("arayuz.bilesenler.uyari_goster") as uyari:
                form.oda_sil()
                uyari.assert_called_once()
            self.assertIn(501, self.app.otel.odalar)
            self.app.otel.rezervasyon_iptal(kayit.rezervasyon_no)
            form.oda_sil()
        self.assertNotIn(501, self.app.otel.odalar)

    def test_arama_onizleme_ve_bildirim(self):
        self.app.sayfa_goster("musteri")
        panel = self.app.sayfalar["musteri"]
        panel.bolum_goster("arama")
        self.app.update()
        arama = panel.bolumler["arama"]
        self.assertIsNone(self.app.bildirim.cerceve)
        self.assertIsNone(arama.tablo.secili_satir())
        self.assertIn("En düşük toplam", arama.oda_adi.cget("text"))
        arama.tablo.agac.selection_set(arama.tablo.agac.get_children()[-1])
        self.app.update()
        self.assertIn("Seçili oda", arama.oda_adi.cget("text"))
        self.assertIn(arama.tablo.secili_satir()[-1], arama.tutar.cget("text"))
        arama.kisi.ayarla("4")
        self.assertIsNone(arama.ilk_satir)
        self.assertFalse(arama.oda_ozeti.winfo_manager())
        panel.bolum_goster("sorgu")
        self.assertIsNone(self.app.bildirim.cerceve)

    def test_sure_ve_filtre_degistirme(self):

        self.app.sayfa_goster("musteri")
        panel = self.app.sayfalar["musteri"]
        panel.bolum_goster("arama")
        arama = panel.bolumler["arama"]
        giris = self.app.otel.bugun() + timedelta(days=3)
        self.assertIsNotNone(arama.son_arama)
        arama.giris.ayarla(giris)
        arama.sure_sec(7)
        self.assertEqual(arama.cikis.tarih(), giris + timedelta(days=7))
        self.assertGreater(arama.tablo.satir_sayisi(), 0)
        arama.kisi.ayarla("4")
        self.assertIsNone(arama.son_arama)
        self.assertEqual(arama.tablo.satir_sayisi(), 0)
        arama.sure_sec(2)
        self.assertEqual(arama.son_arama["kisi"], "4")
        arama.tip.ayarla("Suit")
        self.assertIsNone(arama.son_arama)

    def test_sorguda_kayit_fiyati(self):

        from arayuz.bilesenler import para_yaz
        otel = self.app.otel
        giris = otel.bugun() + timedelta(days=1)
        kayit = otel.rezervasyon_olustur("Deneme", "Örnek", "05000000000",
            101, giris, giris + timedelta(days=7), 1)
        eski = kayit.fiyat_dokumu["gecelik_fiyat"]
        oda = otel.oda_getir(101)
        otel.oda_guncelle(101, oda.oda_tipi, oda.kapasite, eski + 100)
        self.app.sayfa_goster("musteri")
        panel = self.app.sayfalar["musteri"]

        self.app.acik_biletler.add(kayit.rezervasyon_no)
        panel.rezervasyonu_goster(kayit.rezervasyon_no)
        sorgu = panel.bolumler["sorgu"]
        metin = sorgu.dokum.cget("text")
        self.assertIn(para_yaz(eski), metin)
        self.assertIn("Hafta sonu", metin)
        self.assertIn("İndirim", metin)
        sorgu.numara.ayarla("BEK-0000")
        self.assertIsNone(sorgu.gosterilen)
        self.assertNotIn(para_yaz(eski), sorgu.dokum.cget("text"))

    def test_ortak_modda_iki_yonlu_kayit(self):

        from types import SimpleNamespace
        from concurrent.futures import ThreadPoolExecutor
        from time import monotonic, sleep
        from birlikte import bagla
        sunucu = SimpleNamespace()
        bagla(self.app, sunucu)
        havuz = ThreadPoolExecutor(1)
        self.addCleanup(havuz.shutdown)

        def web(ad, veri):
            istek = havuz.submit(sunucu.isle, None, ad, veri)
            son = monotonic() + 5
            while not istek.done() and monotonic() < son:
                self.app.update()
                sleep(.005)
            return istek.result(timeout=1)[1]

        self.app.sayfa_goster("musteri")
        panel = self.app.sayfalar["musteri"]
        giris = self.app.otel.bugun() + timedelta(days=400)
        cikis = giris + timedelta(days=7)
        veri = dict(ad="Deniz", soyad="Örnek", telefon="05000000000",
                    oda_no=202, kisi_sayisi=2, giris=giris.isoformat(), cikis=cikis.isoformat())
        panel.rezervasyon_formuna_gec(202, giris, cikis, 2)
        form = panel.bolumler["rezervasyon"]
        for ad in ("ad", "soyad", "telefon"):
            getattr(form, ad).ayarla(veri[ad])
        form.ozeti_gor()
        self.assertTrue(web("baslat", {})["tamam"])
        oda = self.app.otel.oda_getir(202)
        self.app.otel.oda_guncelle(202, oda.oda_tipi, oda.kapasite, oda.gecelik_fiyat + 50, oda.aciklama)
        form.onayla()
        self.assertTrue(self.app.otel.oda_uygun_mu(202, giris, cikis))
        form.onayla()
        no = form.son_rezervasyon.rezervasyon_no
        form.bileti_kapat()
        self.assertFalse(web("rezervasyon_olustur", veri)["tamam"])
        self.assertTrue(web("baslat", {})["tamam"])
        self.assertFalse(web("rezervasyon_onizle", veri)["tamam"])
        self.app.otel.rezervasyon_iptal(no)
        bilet = web("rezervasyon_olustur", veri)["veri"]
        self.assertFalse(self.app.otel.oda_uygun_mu(202, giris, cikis))
        self.assertTrue(web("rezervasyon_iptal", bilet)["tamam"])
        self.assertTrue(self.app.otel.oda_uygun_mu(202, giris, cikis))


    def test_web_ve_masaustu_ayni_ucret(self):

        import ortak
        self.app.sayfa_goster("musteri")
        panel = self.app.sayfalar["musteri"]
        giris = self.app.otel.bugun() + timedelta(days=400)
        cikis = giris + timedelta(days=7)
        panel.rezervasyon_formuna_gec(202, giris, cikis, 2)
        form = panel.bolumler["rezervasyon"]
        form.ad.ayarla("Deniz")
        form.soyad.ayarla("Örnek")
        form.telefon.ayarla("05000000000")
        form.ozeti_gor()
        form.onayla()
        kayit = form.son_rezervasyon
        form.bileti_kapat()
        with TemporaryDirectory() as dizin:
            ortak.kur(Path(dizin))
            veri = dict(ad="Deniz", soyad="Örnek", telefon="05000000000",
                        oda_no=202, kisi_sayisi=2, giris=giris.isoformat(), cikis=cikis.isoformat())
            kimlik, ozet = ortak.istek(None, "rezervasyon_onizle", veri)
            fiyat = ozet["veri"]["fiyat"]
            self.assertEqual(kayit.fiyat_dokumu, fiyat)
            veri.update(onay_fiyati=fiyat, onay_posta=None)
            _, bilet = ortak.istek(kimlik, "rezervasyon_olustur", veri)
            self.assertEqual(kayit.toplam_ucret, bilet["veri"]["toplam_ucret"])

    def test_kayit_ve_iptal(self):

        self.app.sayfa_goster("musteri")
        panel = self.app.sayfalar["musteri"]
        giris = self.app.otel.bugun() + timedelta(days=2)
        cikis = giris + timedelta(days=2)
        panel.rezervasyon_formuna_gec(101, giris, cikis, 1)
        form = panel.bolumler["rezervasyon"]
        form.ad.ayarla("Deneme")
        form.soyad.ayarla("Örnek")
        form.telefon.ayarla("05000000000")
        form.ozeti_gor()
        self.assertIsNotNone(form.onizlenen_degerler)
        form.ad.ayarla("Örnek")
        self.assertIsNone(form.onizlenen_degerler)
        form.ozeti_gor()
        form.onayla()
        self.app.update()
        kayit = form.son_rezervasyon
        self.assertIsNotNone(kayit)
        form.bileti_kapat()


        otel = Otel(depo=VeriDeposu(self.klasor.name))
        self.assertFalse(otel.oda_uygun_mu(101, giris, cikis))
        self.assertTrue(otel.oda_uygun_mu(101, cikis, cikis + timedelta(days=1)))

        panel.bolum_goster("odalar")
        gunler = panel.bolumler["odalar"].geceler
        self.assertEqual([str(g["state"]) for g in gunler[2:5]],
                         ["disabled", "disabled", "normal"])
        panel.rezervasyonu_goster(kayit.rezervasyon_no)
        with patch("arayuz.bilesenler.onay_sor", return_value=True):
            panel.bolumler["sorgu"].iptal_et()
        otel = Otel(depo=VeriDeposu(self.klasor.name))
        self.assertTrue(otel.oda_uygun_mu(101, giris, cikis))
        self.app.sayfa_goster("ana")
        self.assertIsNone(self.app.bildirim.cerceve)

    def rezervasyon_yap(self, panel, oda, gun):
        giris = self.app.otel.bugun() + timedelta(days=gun)
        panel.rezervasyon_formuna_gec(oda, giris, giris + timedelta(days=2), 1)
        form = panel.bolumler["rezervasyon"]
        if not form.ad.deger():
            form.ad.ayarla("Ece")
            form.soyad.ayarla("Deneme")
            form.telefon.ayarla("05000000001")
        form.ozeti_gor()
        form.onayla()
        self.app.update()
        form.bileti_kapat()
        return form.son_rezervasyon, form.son_kod

    def test_uyelik_akisi(self):

        self.app.sayfa_goster("musteri")
        panel = self.app.sayfalar["musteri"]
        sorgu = panel.bolumler["sorgu"]
        panel.hesap_penceresini_ac()
        pencere = panel.hesap_penceresi
        pencere.goster("uye_kayit")
        pencere.posta.ayarla("uye@example.test")
        pencere.ad.ayarla("Deniz")
        pencere.soyad.ayarla("Örnek")
        pencere.telefon.ayarla("05000000000")
        pencere.parola.ayarla("kisa")
        pencere.gonder()
        self.assertIn("10–128", pencere.durum.cget("text"))
        pencere.parola.ayarla("deneme-uzun-parola")
        pencere.gonder()
        self.assertEqual(self.app.uye, "uye@example.test")
        self.assertEqual(panel.hesap_dugmesi.metin, "Hesabım")


        birinci, kod = self.rezervasyon_yap(panel, 101, 3)
        self.assertIsNone(kod)
        self.assertEqual(panel.bolumler["rezervasyon"].ad.deger(), "Deniz")
        ikinci, _ = self.rezervasyon_yap(panel, 102, 5)
        self.assertEqual(birinci.musteri.ad, "Deniz")
        panel.bolum_goster("sorgu")
        self.app.update()
        self.assertTrue(sorgu.liste_alani.winfo_ismapped())
        self.assertEqual(len(sorgu.mini_biletler), 2)

        self.assertEqual(sorgu.mini_biletler[0].rezervasyon.rezervasyon_no, ikinci.rezervasyon_no)
        sorgu.mini_biletler[0].komut()
        self.app.update()
        self.assertEqual(sorgu.gosterilen.rezervasyon_no, ikinci.rezervasyon_no)
        self.assertTrue(sorgu.detay_alani.winfo_ismapped())
        self.assertFalse(sorgu.liste_alani.winfo_ismapped())
        sorgu.listeye_geri_don()
        self.app.update()
        self.assertIsNone(sorgu.gosterilen)
        self.assertTrue(sorgu.liste_alani.winfo_ismapped())


        panel.hesap_penceresini_ac()
        pencere = panel.hesap_penceresi
        pencere.eski_parola.ayarla("deneme-uzun-parola")
        pencere.yeni_parola.ayarla("yepyeni-parola-1")
        pencere.tekrar.ayarla("yepyeni-parola-2")
        pencere.parolayi_degistir()
        self.assertIn("aynı değil", pencere.sifre_durumu.cget("text"))
        pencere.tekrar.ayarla("yepyeni-parola-1")
        pencere.parolayi_degistir()
        self.assertIn("değiştirildi", pencere.sifre_durumu.cget("text"))
        pencere.cikis_yap()
        self.assertIsNone(self.app.uye)
        self.assertFalse(sorgu.liste_alani.winfo_ismapped())
        self.assertEqual(panel.bolumler["rezervasyon"].ad.deger(), "")


        misafir, kod = self.rezervasyon_yap(panel, 103, 7)
        self.assertEqual(len(kod), 16)
        self.app.sayfa_goster("ana")
        self.app.sayfa_goster("musteri")
        panel.bolum_goster("sorgu")
        for numara, deneme in ((ikinci.rezervasyon_no, ""), (misafir.rezervasyon_no, ""),
                               (misafir.rezervasyon_no, "yanlis"), ("BEK-2026-9999", "")):
            sorgu.numara.ayarla(numara)
            sorgu.kod.ayarla(deneme)
            self.assertFalse(sorgu.sorgula(), numara)
        sorgu.kod.ayarla(kod)
        sorgu.numara.ayarla(misafir.rezervasyon_no.lower())
        sorgu.kod.ayarla(kod)
        self.assertTrue(sorgu.sorgula())


        hesaplar = self.app.hesaplar
        with self.assertRaises(Exception):
            hesaplar.giris("uye@example.test", "deneme-uzun-parola")
        self.app.uye_ayarla(hesaplar.giris("uye@example.test", "yepyeni-parola-1"))
        self.assertEqual(len(sorgu.mini_biletler), 2)


if __name__ == "__main__":
    main()
