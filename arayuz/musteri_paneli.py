










































import tkinter

from arayuz import tema
from arayuz import bilesenler
from arayuz.musteri_odalar import OdalarBolumu
from arayuz.musteri_arama import AramaBolumu
from arayuz.musteri_rezervasyon import RezervasyonBolumu
from arayuz.musteri_sorgu import SorguBolumu
from arayuz.musteri_hesap import HesapPenceresi



BOLUM_ADLARI = [
    ("odalar", "Odalarımız"),
    ("arama", "Uygun Oda Ara"),
    ("rezervasyon", "Rezervasyon Yap"),
    ("sorgu", "Rezervasyonlarım"),
]


GEZINME_SOLUK = "#CDB8EC"


class MusteriPaneli(tkinter.Frame):











    def __init__(self, ust, uygulama):
        self.t = tema.MUSTERI_TEMA
        t = self.t
        tkinter.Frame.__init__(self, ust, bg=t["zemin"])
        self.uygulama = uygulama

        self.aktif_bolum = None
        self.gezinme = {}
        self.hesap_penceresi = None

        self._ust_seridi_kur()


        self.govde = tkinter.Frame(self, bg=t["zemin"])
        self.govde.pack(fill="both", expand=True, padx=28, pady=(16, 18))



        self.bolumler = {
            "odalar": OdalarBolumu(self.govde, self),
            "arama": AramaBolumu(self.govde, self),
            "rezervasyon": RezervasyonBolumu(self.govde, self),
            "sorgu": SorguBolumu(self.govde, self),
        }
        self.bolum_goster("odalar")





    def _ust_seridi_kur(self):

        t = self.t
        serit = tkinter.Frame(self, bg=t["yuzey"])
        serit.pack(fill="x")


        tkinter.Label(serit, text="Beka Otel", bg=t["yuzey"], fg=t["ana"],
                      font=("Georgia", 18, "italic")).pack(
                          side="left", padx=(28, 10))


        bilesenler.YuvarlakButon(serit, "‹  Ana Sayfa", tur="ikincil", tema=t,
                                 zemin=t["yuzey"], yukseklik=38,
                                 command=self.ana_sayfaya_don).pack(
                                     side="right", padx=(0, 24), pady=11)

        self.hesap_dugmesi = bilesenler.YuvarlakButon(
            serit, "Üye Girişi", tur="hayalet", tema=t, zemin=t["yuzey"],
            yukseklik=38, genislik=118, command=self.hesap_penceresini_ac)
        self.hesap_dugmesi.pack(side="right", padx=(0, 8), pady=11)


        gezinme_cercevesi = tkinter.Frame(serit, bg=t["yuzey"])
        gezinme_cercevesi.pack(side="left", fill="y", padx=(18, 0))
        for ad, yazi in BOLUM_ADLARI:
            self._gezinme_dugmesi_ekle(gezinme_cercevesi, ad, yazi)

    def _gezinme_dugmesi_ekle(self, ust, ad, yazi):






        t = self.t
        kutu = tkinter.Frame(ust, bg=t["yuzey"], cursor="hand2")
        kutu.pack(side="left", fill="y")

        cizgi = tkinter.Frame(kutu, bg=t["yuzey"], height=4)
        cizgi.pack(side="bottom", fill="x", padx=12)
        etiket = tkinter.Label(kutu, text=yazi, bg=t["yuzey"], fg=t["metin_soluk"],
                               font=tema.yazi(11, kalin=True), cursor="hand2")
        etiket.configure(padx=11, pady=8)
        etiket.pack(side="left", padx=4, expand=True)
        self.gezinme[ad] = (etiket, cizgi)





        for parca in [kutu, etiket]:
            parca.bind("<Button-1>", lambda olay, a=ad: self.bolum_goster(a))
            parca.bind("<Enter>", lambda olay, a=ad: self._gezinme_rengi(a, True))
            parca.bind("<Leave>", lambda olay, a=ad: self._gezinme_rengi(a, False))




        etiket.configure(takefocus=1)
        etiket.bind("<Return>", lambda olay, a=ad: self.bolum_goster(a))
        etiket.bind("<space>", lambda olay, a=ad: self.bolum_goster(a))
        etiket.bind("<FocusIn>",
                    lambda olay, a=ad: self._gezinme_rengi(a, True))
        etiket.bind("<FocusOut>",
                    lambda olay, a=ad: self._gezinme_rengi(a, False))

    def _gezinme_rengi(self, ad, uzerinde):





        t = self.t
        etiket, cizgi = self.gezinme[ad]
        if ad == self.aktif_bolum or uzerinde:
            etiket.configure(fg=tema.BEYAZ, bg=t["ana"] if ad == self.aktif_bolum else "#8C0DCE")
        else:
            etiket.configure(fg=t["metin"], bg=t["yuzey"])
        cizgi.configure(bg=t["yuzey"])





    def bolum_goster(self, ad):




        if ad not in self.bolumler:
            return


        if self.aktif_bolum is not None:
            self.bolumler[self.aktif_bolum].pack_forget()
        self.bolumler[ad].pack(fill="both", expand=True)
        self.aktif_bolum = ad


        for bolum_adi, yazi in BOLUM_ADLARI:
            self._gezinme_rengi(bolum_adi, False)


        self.bolumler[ad].bolum_acildi()




    def rezervasyon_formuna_gec(self, oda_no, giris=None, cikis=None, kisi=None):





        self.bolumler["rezervasyon"].formu_doldur(oda_no, giris, cikis, kisi)
        self.bolum_goster("rezervasyon")
        self.uygulama.bildirim_goster(
            str(oda_no) + " numaralı oda forma aktarıldı.", "bilgi")

    def rezervasyonu_goster(self, rezervasyon_no):

        self.bolum_goster("sorgu")
        self.bolumler["sorgu"].rezervasyonu_ac(rezervasyon_no)

    def hesap_penceresini_ac(self):

        if self.hesap_penceresi is not None and self.hesap_penceresi.winfo_exists():
            self.hesap_penceresi.lift()
            return
        self.hesap_penceresi = HesapPenceresi(self)

    def uye_degisti(self):

        self.hesap_dugmesi.metin_ayarla("Hesabım" if self.uygulama.uye else "Üye Girişi")
        self.bolumler["sorgu"].uye_degisti()
        self.bolumler["rezervasyon"].uye_degisti()

    def panoya_kopyala(self, metin):



        self.clipboard_clear()
        self.clipboard_append(metin)
        self.uygulama.bildirim_goster(metin + " panoya kopyalandı.", "basari")





    def sayfa_acildi(self):








        self.uygulama.acik_biletler = set()
        for ad in self.bolumler:
            self.bolumler[ad].sifirla()
        self.bolum_goster("odalar")

    def ana_sayfaya_don(self):



        self.bolumler["rezervasyon"].bileti_kapat()
        if self.hesap_penceresi is not None and self.hesap_penceresi.winfo_exists():
            self.hesap_penceresi.destroy()
        self.uygulama.sayfa_goster("ana")
