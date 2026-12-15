






















import tkinter
from pathlib import Path
from datetime import timedelta

from arayuz import tema
from arayuz import bilesenler
from arayuz import musteri_ortak
from otel import tarih_araclari
from otel.hatalar import OtelHatasi
from otel.modeller import ODA_TIPLERI


FORM_GENISLIGI = 310

BOS_MESAJ = "Arama yapmak için soldaki formu doldurup \"Uygun Oda Ara\"ya basın."
SONUC_YOK_MESAJI = ("Bu tarihlerde ve kişi sayısında uygun oda bulunamadı.\n"
                    "Tarihleri ya da filtreleri değiştirip yeniden deneyin.")


class AramaBolumu(tkinter.Frame):





    def __init__(self, ust, panel):
        self.panel = panel
        self.t = panel.t
        self.otel = panel.uygulama.otel
        t = self.t
        tkinter.Frame.__init__(self, ust, bg=t["zemin"])





        self.son_arama = None

        musteri_ortak.bolum_basligi(
            self, t, "02", "Uygun Oda Ara",
            "Tarihlerinizi ve kişi sayısını girin; boş odaları fiyatıyla "
            "birlikte listeleyelim.")

        govde = tkinter.Frame(self, bg=t["zemin"])
        govde.pack(fill="both", expand=True)
        self._formu_kur(govde)
        self._sonuclari_kur(govde)


        self.degiskenler = []
        kutular = [alan.giris for alan in self.alanlar] + [self.tip.secim]
        for kutu in kutular:
            deger = tkinter.StringVar(master=self, value=kutu.get())
            kutu.configure(textvariable=deger)
            deger.trace_add("write", self._arama_degisti)
            self.degiskenler.append(deger)

    def _arama_degisti(self, *olay):

        if self.son_arama is not None:
            self._sonuclari_bosalt("Yeni ölçütlerle uygun odaları arayın.")
            self.ozet_etiketi.configure(text="Arama bilgileri değişti.")
            self.panel.uygulama.bildirim.gizle()

    def sure_sec(self, gece):

        giris = self.giris.tarih()
        if giris is None or giris < self.otel.bugun():
            self.giris.hata_goster("Geçerli bir giriş tarihi seçin.")
            self.giris.odaklan()
            return
        try:
            self.cikis.ayarla(giris + timedelta(days=gece))
        except OverflowError:
            self.cikis.hata_goster("Tarih sınırı aşıldı.")
            return
        self.ara()





    def _formu_kur(self, govde):

        t = self.t
        kart = bilesenler.Kart(govde, baslik="Arama Bilgileri", tema=t)
        kart.pack(side="left", fill="y")


        tkinter.Frame(kart.govde, bg=t["yuzey"], width=FORM_GENISLIGI - 34,
                      height=0).pack()
        form = kart.govde
        bugun = self.otel.bugun()


        self.giris = bilesenler.TarihGirisi(
            form, "Giriş Tarihi", tema=t, en_erken=bugun,
            degisim_geri_cagri=self.giris_tarihi_secildi)
        self.giris.pack(fill="x")
        self.cikis = bilesenler.TarihGirisi(
            form, "Çıkış Tarihi", tema=t, en_erken=bugun + timedelta(days=1))
        self.cikis.pack(fill="x")


        satir1 = tkinter.Frame(form, bg=t["yuzey"])
        satir1.pack(fill="x")
        self.kisi = bilesenler.EtiketliGiris(satir1, "Kişi Sayısı", tema=t,
                                             genislik=7)
        self.kisi.pack(side="left")
        self.tip = bilesenler.EtiketliSecim(
            satir1, "Oda Tipi (isteğe bağlı)", ["Tümü"] + ODA_TIPLERI, tema=t,
            genislik=14)
        self.tip.pack(side="left", fill="x", expand=True, padx=(12, 0))


        satir2 = tkinter.Frame(form, bg=t["yuzey"])
        satir2.pack(fill="x")
        self.en_dusuk = bilesenler.EtiketliGiris(
            satir2, "En Düşük Gecelik (₺)", tema=t, genislik=11)
        self.en_dusuk.pack(side="left", fill="x", expand=True)
        self.en_yuksek = bilesenler.EtiketliGiris(
            satir2, "En Yüksek Gecelik (₺)", tema=t, genislik=11)
        self.en_yuksek.pack(side="left", fill="x", expand=True, padx=(12, 0))



        self.alanlar = [self.giris, self.cikis, self.kisi, self.en_dusuk,
                        self.en_yuksek]
        musteri_ortak.hata_genisligi_ayarla(self.alanlar, FORM_GENISLIGI - 40)

        musteri_ortak.hata_genisligi_ayarla(
            [self.kisi, self.en_dusuk, self.en_yuksek], 130)
        musteri_ortak.enter_bagla(self.alanlar, self.ara)

        self.giris.giris.bind("<KeyRelease>", self.giris_tarihi_yazildi)

        bilesenler.YuvarlakButon(form, "Uygun Oda Ara", tema=t,
                                 command=self.ara).pack(fill="x", pady=(6, 0))
        bilesenler.YuvarlakButon(form, "Formu Temizle", tur="hayalet", tema=t,
                                 yukseklik=34, yazi_boyutu=9,
                                 command=self.formu_temizle).pack(
                                     fill="x", pady=(6, 0))

    def _sonuclari_kur(self, govde):

        t = self.t
        sag = tkinter.Frame(govde, bg=t["zemin"])
        sag.pack(side="left", fill="both", expand=True, padx=(18, 0))


        sureler = tkinter.Frame(sag, bg=t["zemin"])
        sureler.pack(fill="x", pady=(0, 12))
        tkinter.Label(sureler, text="Konaklama", bg=t["zemin"], fg=t["ana"],
                      font=tema.yazi(11, kalin=True)).pack(side="left", padx=(0, 10))
        for sayi in (1, 2, 3, 7):
            bilesenler.YuvarlakButon(sureler, str(sayi) + " gece", tema=t,
                tur="hayalet", command=lambda n=sayi: self.sure_sec(n)).pack(
                    side="left", padx=3)


        self.ozet_etiketi = tkinter.Label(sag, text="", bg=t["zemin"],
                                          fg=t["metin"], anchor="w",
                                          justify="left",
                                          font=tema.yazi(11, kalin=True))
        self.ozet_etiketi.pack(fill="x", pady=(0, 8))


        alt = tkinter.Frame(sag, bg=t["zemin"])
        alt.pack(side="bottom", fill="x", pady=(10, 0))
        self.devam_butonu = bilesenler.YuvarlakButon(
            alt, "Seçili Odayla Devam Et  ›", tema=t,
            command=self.secili_odayla_devam_et)
        self.devam_butonu.pack(side="right")
        tkinter.Label(alt, text="Toplam tutara hafta sonu farkı ve uzun "
                                "konaklama indirimi dahildir.\nBir odaya çift "
                                "tıklayarak da rezervasyon formuna geçebilirsiniz.",
                      bg=t["zemin"], fg=t["metin_soluk"], justify="left",
                      anchor="w", font=tema.yazi(9)).pack(side="left")

        sutunlar = [
            {"ad": "oda_no", "baslik": "Oda No", "genislik": 75, "hiza": "center"},
            {"ad": "tip", "baslik": "Oda Tipi", "genislik": 130},
            {"ad": "kapasite", "baslik": "Kapasite", "genislik": 85,
             "hiza": "center"},
            {"ad": "gecelik", "baslik": "Gecelik Fiyat", "genislik": 115,
             "hiza": "e"},
            {"ad": "gece", "baslik": "Gece", "genislik": 65, "hiza": "center"},
            {"ad": "toplam", "baslik": "Toplam Tutar", "genislik": 125,
             "hiza": "e"},
        ]
        self.tablo = bilesenler.Tablo(
            sag, sutunlar, tema=t, yukseklik=8,
            secim_geri_cagri=self.oda_secildi,
            cift_tik_geri_cagri=self.oda_cift_tiklandi, bos_mesaj=BOS_MESAJ)

        self.ilk_satir = None
        self.resimler = {}
        self.oda_ozeti = tkinter.Frame(sag, bg=t["yuzey"], height=116)
        self.oda_ozeti.pack_propagate(False)
        self.oda_fotografi = tkinter.Label(self.oda_ozeti, bg=t["yuzey"], bd=0)
        self.oda_fotografi.pack(side="left", fill="y")
        self.tutar = tkinter.Label(self.oda_ozeti, bg=t["yuzey"], fg=t["ana"],
                                   font=tema.yazi(13, kalin=True), justify="right")
        self.tutar.pack(side="right", padx=14)
        self.oda_adi = tkinter.Label(self.oda_ozeti, bg=t["yuzey"], fg=t["ana"],
                                     font=tema.yazi(11, kalin=True), justify="left")
        self.oda_adi.pack(side="left", padx=14)
        self.tablo.pack(fill="both", expand=True)
        sag.bind("<Configure>", lambda olay: self._ozeti_yerlestir())




        self.tablo.agac.bind("<<TreeviewSelect>>", self._secim_kontrol,
                             add="+")

        self._sonuclari_bosalt()





    def giris_tarihi_secildi(self, metin):








        musteri_ortak.cikisi_girise_uydur(self.giris, self.cikis,
                                          self.otel.bugun())

    def giris_tarihi_yazildi(self, olay):





        musteri_ortak.cikis_takvimini_ayarla(self.giris, self.cikis,
                                             self.otel.bugun())

    def _sonuclari_bosalt(self, mesaj=BOS_MESAJ):

        self.son_arama = None
        self.tablo.bos_etiket.configure(text=mesaj)
        self.ilk_satir = None
        self.oda_ozeti.pack_forget()
        self.tablo.temizle()
        self.ozet_etiketi.configure(text="Henüz arama yapılmadı.",
                                    fg=self.t["metin_soluk"])
        self.devam_butonu.durum_ayarla(False)

    def ara(self):







        musteri_ortak.hatalari_temizle(self.alanlar)
        try:
            sonuclar = self.otel.uygun_odalari_bul(
                self.giris.deger(), self.cikis.deger(), self.kisi.deger(),
                self.tip.deger(), self.en_dusuk.deger(), self.en_yuksek.deger())
        except OtelHatasi as hata:
            self._sonuclari_bosalt()
            musteri_ortak.hata_bildir(
                self.panel.uygulama, hata,
                [("Giriş tarihi", self.giris),
                 ("Çıkış tarihi", self.cikis),

                 ("Bir rezervasyon", self.cikis),
                 ("Kişi sayısı", self.kisi),
                 ("En düşük fiyat", self.en_dusuk),
                 ("En yüksek fiyat", self.en_yuksek)])
            return





        self.giris.ayarla(self.giris.tarih())
        self.cikis.ayarla(self.cikis.tarih())
        self.kisi.ayarla(int(self.kisi.deger()))
        musteri_ortak.cikis_takvimini_ayarla(self.giris, self.cikis,
                                             self.otel.bugun())



        self.son_arama = {"giris": self.giris.deger(),
                          "cikis": self.cikis.deger(),
                          "kisi": self.kisi.deger(),
                          "tip": self.tip.deger(),
                          "en_dusuk": self.en_dusuk.deger(),
                          "en_yuksek": self.en_yuksek.deger()}

        self._sonuclari_goster(sonuclar)

    def _sonuclari_goster(self, sonuclar):







        arama = self.son_arama
        gece = tarih_araclari.gece_sayisi(
            tarih_araclari.tarih_coz(arama["giris"]),
            tarih_araclari.tarih_coz(arama["cikis"]))
        aralik = (arama["giris"] + " – " + arama["cikis"] + "  ·  "
                  + str(gece) + " gece  ·  " + arama["kisi"] + " kişi")


        if len(sonuclar) == 0:
            self._sonuclari_bosalt(SONUC_YOK_MESAJI)
            self.ozet_etiketi.configure(text=aralik + "  ·  uygun oda yok",
                                        fg=self.t["hata"])
            return 0


        sonuclar.sort(key=lambda sonuc: sonuc["fiyat"]["toplam"])
        satirlar = []
        for sonuc in sonuclar:
            oda = sonuc["oda"]
            fiyat = sonuc["fiyat"]
            satirlar.append((oda.oda_no, oda.oda_tipi,
                             str(oda.kapasite) + " kişi",
                             bilesenler.para_yaz(oda.gecelik_fiyat),
                             fiyat["gece_sayisi"],
                             bilesenler.para_yaz(fiyat["toplam"])))
        self.ilk_satir = satirlar[0]
        self.tablo.doldur(satirlar)
        self._odayi_goster(self.ilk_satir, False)
        self.devam_butonu.durum_ayarla(False)
        self.ozet_etiketi.configure(
            text=aralik + "  ·  " + str(len(sonuclar)) + " uygun oda   ·   En düşük tutar önce",
            fg=self.t["metin"])
        return len(sonuclar)

    def _sonuclari_tazele(self):







        if self.son_arama is None:
            return
        arama = self.son_arama
        try:
            sonuclar = self.otel.uygun_odalari_bul(
                arama["giris"], arama["cikis"], arama["kisi"], arama["tip"],
                arama["en_dusuk"], arama["en_yuksek"])
        except OtelHatasi:


            self._sonuclari_bosalt()
            return
        self._sonuclari_goster(sonuclar)

    def _ozeti_yerlestir(self):
        alan = self.oda_ozeti.master
        if self.ilk_satir and alan.winfo_height() >= 430 and alan.winfo_width() >= 640:
            if not self.oda_ozeti.winfo_manager():
                self.oda_ozeti.pack(before=self.tablo, side="bottom", fill="x", pady=(10, 0))
        else:
            self.oda_ozeti.pack_forget()

    def _odayi_goster(self, satir, secili):

        no, tip, kapasite, gecelik, gece, toplam = satir
        baslik = "Seçili oda" if secili else "En düşük toplam"
        self.oda_adi.configure(text=f"{baslik} · {no}\n{tip} · {kapasite}")
        self.tutar.configure(text=f"{gece} gece\n{toplam}")

        if tip not in self.resimler:
            try:
                yol = Path(__file__).resolve().parents[1] / "web" / "img"
                kaynak = tkinter.PhotoImage(file=str(yol / f"konaklama-{ODA_TIPLERI.index(tip)}.png"))
                self.resimler[tip] = kaynak.subsample(7)
            except (tkinter.TclError, ValueError):
                self.resimler[tip] = ""
        self.oda_fotografi.configure(image=self.resimler[tip])
        self._ozeti_yerlestir()

    def _secim_kontrol(self, olay):

        if self.tablo.secili_satir() is None:
            if self.ilk_satir:
                self._odayi_goster(self.ilk_satir, False)
            self.devam_butonu.durum_ayarla(False)

    def oda_secildi(self, satir):

        self._odayi_goster(satir, True)
        self.devam_butonu.durum_ayarla(True)

    def oda_cift_tiklandi(self, satir):

        self.secili_odayla_devam_et()

    def secili_odayla_devam_et(self):

        satir = self.tablo.secili_satir()
        if satir is None or self.son_arama is None:
            bilesenler.uyari_goster(
                "Oda Seçilmedi",
                "Lütfen önce arama yapıp listeden bir oda seçin.")
            return


        self.panel.rezervasyon_formuna_gec(
            satir[0], self.son_arama["giris"], self.son_arama["cikis"],
            self.son_arama["kisi"])

    def formu_temizle(self):

        bugun = self.otel.bugun()
        yarin = bugun + timedelta(days=1)
        musteri_ortak.hatalari_temizle(self.alanlar)
        self.giris.en_erken_ayarla(bugun)
        self.cikis.en_erken_ayarla(yarin)
        self.giris.ayarla(bugun)
        self.cikis.ayarla(yarin)
        self.kisi.ayarla("2")
        self.tip.ayarla("Tümü")
        self.en_dusuk.ayarla("")
        self.en_yuksek.ayarla("")
        self._sonuclari_bosalt()





    def sifirla(self):

        self.formu_temizle()

    def bolum_acildi(self):






        if self.son_arama is None:
            self.ara()
        else:
            self._sonuclari_tazele()
        self.giris.odaklan()
