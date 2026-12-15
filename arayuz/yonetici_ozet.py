
































import tkinter
from datetime import timedelta

from arayuz import tema
from arayuz import bilesenler
from arayuz.yonetici_ortak import YoneticiBolumu, oda_satiri
from otel import tarih_araclari
from otel.hatalar import OtelHatasi


KUTU_GENISLIK = 86
KUTU_YUKSEKLIK = 58
KUTU_ARALIK = 8


class OzetBolumu(YoneticiBolumu):






    BASLIK = "Özet"
    ACIKLAMA = "Seçilen tarihte otelin durumu: doluluk, gelir, girişler ve çıkışlar"

    def __init__(self, ust, panel):
        YoneticiBolumu.__init__(self, ust, panel, self.BASLIK, self.ACIKLAMA)
        t = self.t


        self.secili_tarih = self.otel.bugun()

        self.son_durum = None

        self._tarih_secicisini_kur()



        self.kaydirma = bilesenler.KaydirmaliCerceve(self.govde, tema=t)
        self.kaydirma.pack(fill="both", expand=True)
        alan = self.kaydirma.icerik

        self._icerigi_kur(alan)

    def _icerigi_kur(self, alan):

        self._haftayi_kur(alan)
        self._kartlari_kur(alan)
        self._orta_satiri_kur(alan)





    def _tarih_secicisini_kur(self):

        t = self.t

        self.tarih_girisi = bilesenler.TarihGirisi(
            self.arac_cubugu, "Tarih", tema=t,
            degisim_geri_cagri=self._takvimden_secildi)
        self.tarih_girisi.pack(side="left")

        self.tarih_girisi.giris.bind("<Return>", self._enter_basildi)

        butonlar = tkinter.Frame(self.arac_cubugu, bg=t["zemin"])
        butonlar.pack(side="left", padx=(10, 0), pady=(20, 0), anchor="n")
        bilesenler.YuvarlakButon(butonlar, "Göster", tema=t, yukseklik=38,
                                 command=self.tarihi_uygula).pack(side="left")
        bilesenler.YuvarlakButon(butonlar, "Bugün", tur="hayalet", tema=t,
                                 yukseklik=38,
                                 command=self.bugune_don_ve_yenile).pack(
                                     side="left", padx=(6, 0))

    def _haftayi_kur(self, alan):

        t = self.t
        satir = tkinter.Frame(alan, bg=t["zemin"])
        satir.pack(fill="x", padx=(0, 12), pady=(0, 14))
        self.hafta_dugmeleri = []
        for i in range(7):
            satir.columnconfigure(i, weight=1, uniform="hafta")
            dugme = tkinter.Button(satir, font=tema.yazi(10, kalin=True),
                bd=0, padx=1, pady=10, cursor="hand2",
                activebackground=tema.ALTIN, activeforeground=tema.MUREKKEP,
                highlightcolor=tema.TURUNCU, highlightthickness=1)
            dugme.grid(row=0, column=i, sticky="ew", padx=1)
            self.hafta_dugmeleri.append(dugme)

    def _haftayi_yenile(self):

        pazartesi = self.secili_tarih - timedelta(days=self.secili_tarih.weekday())

        gun_sayisi = min(7, (pazartesi.max - pazartesi).days + 1)
        seri = self.raporlar.doluluk_serisi(pazartesi, gun_sayisi)
        adlar = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
        for i, dugme in enumerate(self.hafta_dugmeleri):
            if i >= len(seri):
                dugme.grid_remove()
                continue
            dugme.grid()
            gun = seri[i]["tarih"]
            secili = gun == self.secili_tarih
            baslik = adlar[i] + "  " + gun.strftime("%d.%m")
            oran = bilesenler.yuzde_yaz(seri[i]["oran"])
            dugme.configure(text=baslik + "\n" + oran + " dolu",
                bg=tema.ALTIN if secili else self.t["yuzey"],
                fg=tema.MUREKKEP if secili else self.t["metin"],
                command=lambda tarih=gun: self._gunu_goster(tarih))

    def _gunu_goster(self, tarih):

        self.secili_tarih = tarih
        self.yenile()

    def _kartlari_kur(self, alan):

        t = self.t
        cerceve = tkinter.Frame(alan, bg=t["zemin"])
        cerceve.pack(fill="x")


        tanimlar = [
            ("aktif_rezervasyon", "Aktif Rezervasyon", "#B463F0"),
            ("toplam_musteri", "Toplam Müşteri", "#B463F0"),
            ("toplam_gelir", "Toplam Gelir", t["altin"]),
            ("giris_cikis", "Giriş / Çıkış", t["eylem"]),
        ]

        self.kartlar = self.kart_izgarasi_kur(cerceve, tanimlar)



        self.kartlar["toplam_gelir"].deger_etiketi.configure(
            font=tema.yazi(18, kalin=True), pady=6)

    def _orta_satiri_kur(self, alan):


        t = self.t
        satir = tkinter.Frame(alan, bg=t["zemin"])
        satir.pack(fill="x", pady=(2, 12))


        halka_karti = bilesenler.Kart(satir, baslik="Doluluk", tema=t)
        halka_karti.pack(side="left", fill="y", padx=(0, 12))



        halka_temasi = dict(t)
        halka_temasi["grafik_renkleri"] = [t["eylem"], t["basari"]]
        self.halka = bilesenler.HalkaGrafik(halka_karti.govde,
                                            tema=halka_temasi, genislik=330,
                                            yukseklik=190, orta_etiket="Oda")
        self.halka.pack()


        sag = tkinter.Frame(satir, bg=t["zemin"])
        sag.pack(side="left", fill="both", expand=True, padx=(0, 12))
        sutunlar = [
            {"ad": "oda", "baslik": "Oda", "genislik": 64, "hiza": "center"},
            {"ad": "musteri", "baslik": "Müşteri", "genislik": 200},
            {"ad": "gece", "baslik": "Gece", "genislik": 70, "hiza": "center"},
            {"ad": "kisi", "baslik": "Kişi", "genislik": 70, "hiza": "center"},
        ]
        self.giris_karti = bilesenler.Kart(sag, baslik="Seçilen Günün Girişleri",
                                           tema=t, alt_baslik="")
        self.giris_karti.pack(fill="x", pady=(0, 12))
        self.giris_tablosu = bilesenler.Tablo(
            self.giris_karti.govde, sutunlar, tema=t, yukseklik=3,
            bos_mesaj="Bu tarihte giriş yapacak müşteri yok.")
        self.giris_tablosu.pack(fill="x")
        self.cikis_karti = bilesenler.Kart(sag, baslik="Seçilen Günün Çıkışları",
                                           tema=t, alt_baslik="")
        self.cikis_karti.pack(fill="x")
        self.cikis_tablosu = bilesenler.Tablo(
            self.cikis_karti.govde, sutunlar, tema=t, yukseklik=3,
            bos_mesaj="Bu tarihte çıkış yapacak müşteri yok.")
        self.cikis_tablosu.pack(fill="x")

    def _tablolari_kur(self, alan):

        t = self.t

        self.dolu_karti = bilesenler.Kart(alan, baslik="Otelde Bulunan Müşteriler",
                                          tema=t, alt_baslik="")
        self.dolu_karti.pack(fill="x", padx=(0, 12), pady=(0, 12))
        dolu_sutunlari = [
            {"ad": "oda", "baslik": "Oda", "genislik": 64, "hiza": "center"},
            {"ad": "tip", "baslik": "Oda Tipi", "genislik": 110},
            {"ad": "musteri", "baslik": "Müşteri", "genislik": 160},
            {"ad": "telefon", "baslik": "Telefon", "genislik": 120},
            {"ad": "giris", "baslik": "Giriş", "genislik": 100, "hiza": "center"},
            {"ad": "cikis", "baslik": "Çıkış", "genislik": 100, "hiza": "center"},
            {"ad": "kisi", "baslik": "Kişi", "genislik": 60, "hiza": "center"},
        ]
        self.dolu_tablosu = bilesenler.Tablo(
            self.dolu_karti.govde, dolu_sutunlari, tema=t, yukseklik=5,
            bos_mesaj="Bu tarihte dolu oda yok.")
        self.dolu_tablosu.pack(fill="x")

        self.bos_karti = bilesenler.Kart(alan, baslik="Boş Odalar", tema=t,
                                         alt_baslik="")
        self.bos_karti.pack(fill="x", padx=(0, 12), pady=(0, 6))
        bos_sutunlari = [
            {"ad": "oda", "baslik": "Oda", "genislik": 64, "hiza": "center"},
            {"ad": "tip", "baslik": "Oda Tipi", "genislik": 110},
            {"ad": "kapasite", "baslik": "Kapasite", "genislik": 90,
             "hiza": "center"},
            {"ad": "fiyat", "baslik": "Gecelik Fiyat", "genislik": 110,
             "hiza": "e"},
            {"ad": "aciklama", "baslik": "Açıklama", "genislik": 330},
        ]
        self.bos_tablosu = bilesenler.Tablo(
            self.bos_karti.govde, bos_sutunlari, tema=t, yukseklik=5,
            bos_mesaj="Bu tarihte boş oda yok.")
        self.bos_tablosu.pack(fill="x")





    def tarihi_uygula(self):






        self.tarih_girisi.hata_temizle()
        try:
            self.secili_tarih = tarih_araclari.tarih_coz(
                self.tarih_girisi.deger(), "Tarih")
        except OtelHatasi as hata:
            self.tarih_girisi.hata_goster("Geçersiz tarih")
            self.uygulama.bildirim_goster(hata.mesaj, "hata")
            return
        self.yenile()

    def _takvimden_secildi(self, metin):
        self.tarihi_uygula()

    def _enter_basildi(self, olay):
        self.tarihi_uygula()

    def bugune_don(self):

        self.secili_tarih = self.otel.bugun()
        self.tarih_girisi.hata_temizle()

    def bugune_don_ve_yenile(self):

        self.bugune_don()
        self.yenile()





    def yenile(self):

        tarih = self.secili_tarih


        self.tarih_girisi.ayarla(tarih)
        self.tarih_girisi.hata_temizle()


        ozet = self.raporlar.ozet(tarih)
        durum = self.raporlar.gunluk_durum(tarih)
        self.son_durum = durum
        self._icerigi_doldur(tarih, ozet, durum)

    def _icerigi_doldur(self, tarih, ozet, durum):

        tarih_metni = tarih_araclari.tarih_yaz(tarih)


        self._haftayi_yenile()
        self.kartlar["aktif_rezervasyon"].guncelle(
            ozet["aktif_rezervasyon"],
            "toplam " + str(ozet["toplam_rezervasyon"]) + " kayıt içinde")
        self.kartlar["toplam_musteri"].guncelle(ozet["toplam_musteri"],
                                                "farklı telefon numarası")
        self.kartlar["toplam_gelir"].guncelle(
            bilesenler.para_yaz(ozet["toplam_gelir"]), "iptaller hariç")
        self.kartlar["giris_cikis"].guncelle(
            str(ozet["bugun_giris"]) + " / " + str(ozet["bugun_cikis"]),
            tarih_metni + " giriş / çıkış")


        self.halka.veri_ayarla([("Dolu", ozet["dolu_oda"]),
                                ("Boş", ozet["bos_oda"])])


        for liste, tablo, kart, baslik in (
                (durum["girisler"], self.giris_tablosu, self.giris_karti,
                 "Seçilen Günün Girişleri"),
                (durum["cikislar"], self.cikis_tablosu, self.cikis_karti,
                 "Seçilen Günün Çıkışları")):
            satirlar = []
            for rezervasyon in liste:
                satirlar.append((rezervasyon.oda_no,
                                 rezervasyon.musteri.tam_ad(),
                                 rezervasyon.gece_sayisi(),
                                 rezervasyon.kisi_sayisi))
            tablo.doldur(satirlar)
            kart.baslik_ayarla(baslik, tarih_metni + "  ·  "
                               + str(len(satirlar)) + " müşteri")


class GunlukDurumBolumu(OzetBolumu):



    BASLIK = "Günlük Durum"
    ACIKLAMA = "Seçilen günde hangi oda dolu, kim kalıyor, hangi oda boş"

    def _icerigi_kur(self, alan):

        t = self.t
        self.ozet_cumlesi = tkinter.Label(alan, bg=t["zemin"], fg=t["metin"],
                                          font=tema.yazi(11), anchor="w")
        self.ozet_cumlesi.pack(fill="x", padx=(0, 12), pady=(0, 12))

        self.izgara_karti = bilesenler.Kart(alan, baslik="Oda Durumu", tema=t,
                                            alt_baslik="")
        self.izgara_karti.pack(fill="x", padx=(0, 12), pady=(0, 12))
        self.izgara = tkinter.Canvas(self.izgara_karti.govde, bg=t["yuzey"],
                                     highlightthickness=0, height=140)
        self.izgara.pack(fill="both", expand=True)

        self.izgara.bind("<Configure>", self._izgara_boyutu_degisti)

        self._tablolari_kur(alan)

    def _icerigi_doldur(self, tarih, ozet, durum):

        self.ozet_cumlesi.configure(
            text=tarih_araclari.gun_adi(tarih) + ", "
            + tarih_araclari.tarih_yaz(tarih) + ":  "
            + str(ozet["toplam_oda"]) + " odanın " + str(ozet["dolu_oda"])
            + " tanesi dolu, " + str(ozet["bos_oda"]) + " tanesi boş.  Doluluk oranı "
            + bilesenler.yuzde_yaz(ozet["doluluk_orani"]) + ".")


        self.izgara_karti.baslik_ayarla(
            "Oda Durumu", str(ozet["toplam_oda"]) + " oda   ·   " +
            str(ozet["dolu_oda"]) + " dolu   ·   " + str(ozet["bos_oda"]) + " boş")
        self._izgarayi_ciz()


        dolu_satirlari = []
        for kayit in durum["dolu"]:
            oda = kayit["oda"]
            rezervasyon = kayit["rezervasyon"]
            dolu_satirlari.append((
                oda.oda_no, oda.oda_tipi, rezervasyon.musteri.tam_ad(),
                rezervasyon.musteri.telefon,
                tarih_araclari.tarih_yaz(rezervasyon.giris_tarihi),
                tarih_araclari.tarih_yaz(rezervasyon.cikis_tarihi),
                rezervasyon.kisi_sayisi))
        self.dolu_tablosu.doldur(dolu_satirlari)
        self.dolu_karti.baslik_ayarla(
            "Otelde Bulunan Müşteriler", str(len(dolu_satirlari)) + " dolu oda")


        bos_satirlari = []
        for oda in durum["bos"]:
            bos_satirlari.append(oda_satiri(oda))
        self.bos_tablosu.doldur(bos_satirlari)
        self.bos_karti.baslik_ayarla("Boş Odalar",
                                     str(len(bos_satirlari)) + " oda")





    def _izgara_boyutu_degisti(self, olay):
        self._izgarayi_ciz()

    def _izgarayi_ciz(self):









        if self.son_durum is None:
            return
        t = self.t
        tuval = self.izgara
        tuval.delete("all")



        kutular = []
        for kayit in self.son_durum["dolu"]:
            kutular.append((kayit["oda"], kayit["rezervasyon"]))
        for oda in self.son_durum["bos"]:
            kutular.append((oda, None))

        kutular.sort(key=lambda cift: cift[0].oda_no)

        if len(kutular) == 0:
            tuval.create_text(20, 30, anchor="w", text="Otelde kayıtlı oda yok.",
                              fill=t["metin_soluk"],
                              font=tema.yazi(10, italik=True))
            return

        genislik = tuval.winfo_width()
        if genislik <= 1:
            genislik = 560
        sutun_sayisi = (genislik + KUTU_ARALIK) // (KUTU_GENISLIK + KUTU_ARALIK)
        if sutun_sayisi < 1:
            sutun_sayisi = 1

        sira = 0
        for oda, rezervasyon in kutular:
            satir = sira // sutun_sayisi
            sutun = sira % sutun_sayisi
            x = sutun * (KUTU_GENISLIK + KUTU_ARALIK) + 1
            y = satir * (KUTU_YUKSEKLIK + KUTU_ARALIK) + 1

            if rezervasyon is not None:

                dolgu = t["eylem"]
                cizgi = t["eylem"]
                numara_rengi = tema.MUREKKEP
                alt_yazi = rezervasyon.musteri.soyad
                alt_renk = tema.MUREKKEP
            else:

                dolgu = t["giris_zemin"]
                cizgi = t["basari"]
                numara_rengi = t["metin"]
                alt_yazi = "BOŞ"
                alt_renk = t["basari"]

            bilesenler.yuvarlak_dikdortgen(
                tuval, x, y, x + KUTU_GENISLIK, y + KUTU_YUKSEKLIK, 8,
                dolgu, cizgi, 2)
            tuval.create_text(x + KUTU_GENISLIK / 2, y + 21, text=str(oda.oda_no),
                              fill=numara_rengi, font=tema.yazi(15, kalin=True))

            if len(alt_yazi) > 10:
                alt_yazi = alt_yazi[:9] + "."
            tuval.create_text(x + KUTU_GENISLIK / 2, y + 43, text=alt_yazi,
                              fill=alt_renk, font=tema.yazi(8, kalin=True))
            sira = sira + 1




        satir_sayisi = (len(kutular) + sutun_sayisi - 1) // sutun_sayisi
        gereken = satir_sayisi * (KUTU_YUKSEKLIK + KUTU_ARALIK) + 2
        if gereken < 60:
            gereken = 60
        if tuval.winfo_pixels(str(tuval["height"])) != gereken:
            tuval.configure(height=gereken)
