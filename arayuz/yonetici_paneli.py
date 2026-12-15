

































import tkinter

from arayuz import tema
from arayuz import bilesenler
from arayuz.yonetici_ozet import OzetBolumu, GunlukDurumBolumu
from arayuz.yonetici_odalar import OdalarBolumu
from arayuz.yonetici_rezervasyonlar import RezervasyonlarBolumu
from arayuz.yonetici_musteriler import MusterilerBolumu
from arayuz.yonetici_raporlar import RaporlarBolumu
from arayuz.yonetici_takvim import TakvimBolumu
from arayuz.yonetici_ayarlar import AyarlarBolumu
from otel import tarih_araclari

MENU_GENISLIGI = 214



BOLUM_TANIMLARI = [
    ("ozet", "Özet"),
    ("gunluk", "Günlük Durum"),
    ("odalar", "Odalar"),
    ("rezervasyonlar", "Rezervasyonlar"),
    ("musteriler", "Müşteriler"),
    ("raporlar", "Gelir ve İstatistik"),
    ("takvim", "Oda Takvimi"),
    ("ayarlar", "Ayarlar"),
]


class MenuDugmesi(tkinter.Frame):










    def __init__(self, ust, metin, command):
        self.t = tema.YONETICI_TEMA
        self.command = command
        self.secili = False
        self.normal_zemin = self.t["tablo_baslik_zemin"]

        tkinter.Frame.__init__(self, ust, bg=self.normal_zemin, cursor="hand2")
        self.serit = tkinter.Frame(self, bg=self.normal_zemin, width=5)
        self.serit.pack(side="left", fill="y")
        self.yazi = tkinter.Label(self, text=metin, bg=self.normal_zemin,
                                  fg=self.t["metin_soluk"], anchor="w",
                                  font=tema.yazi(12, kalin=True))
        self.yazi.pack(side="left", fill="x", expand=True, padx=(17, 8),
                       pady=11)



        for parca in [self, self.serit, self.yazi]:
            parca.bind("<Button-1>", self._tiklandi)
        self.bind("<Enter>", self._fare_girdi)
        self.bind("<Leave>", self._fare_cikti)

    def secili_yap(self, secili):

        self.secili = secili
        if secili:
            self._boya(self.t["yuzey"], self.t["altin"], tema.BEYAZ)
        else:
            self._boya(self.normal_zemin, self.normal_zemin,
                       self.t["metin_soluk"])

    def _boya(self, zemin, serit_rengi, yazi_rengi):

        self.configure(bg=zemin)
        self.serit.configure(bg=serit_rengi)
        self.yazi.configure(bg=zemin, fg=yazi_rengi)

    def _fare_girdi(self, olay):

        if not self.secili:
            self.yazi.configure(fg=self.t["metin"])

    def _fare_cikti(self, olay):
        if not self.secili:
            self.yazi.configure(fg=self.t["metin_soluk"])

    def _tiklandi(self, olay):
        self.command()


class YoneticiPaneli(tkinter.Frame):











    def __init__(self, ust, uygulama):
        self.t = tema.YONETICI_TEMA
        t = self.t
        tkinter.Frame.__init__(self, ust, bg=t["zemin"])
        self.uygulama = uygulama

        self.bolumler = {}
        self.menu_dugmeleri = {}
        self.aktif_bolum = None

        self._menuyu_kur()


        self.icerik = tkinter.Frame(self, bg=t["zemin"])
        self.icerik.pack(side="left", fill="both", expand=True)
        self._bolumleri_kur()





    def _menuyu_kur(self):

        t = self.t
        koyu = t["tablo_baslik_zemin"]

        menu = tkinter.Frame(self, bg=koyu, width=MENU_GENISLIGI)
        menu.pack(side="left", fill="y")


        menu.pack_propagate(False)


        tkinter.Label(menu, text="Beka", bg=koyu, fg=t["metin"], anchor="w",
                      font=tema.yazi(13)).pack(fill="x", padx=22, pady=(22, 0))
        tkinter.Label(menu, text="Otel", bg=koyu, fg=t["altin"], anchor="w",
                      font=tema.yazi(24, kalin=True)).pack(fill="x", padx=22)

        rozet = tkinter.Label(menu, text="YÖNETİCİ PANELİ", bg=t["eylem"],
                              fg=tema.BEYAZ, font=tema.yazi(8, kalin=True),
                              padx=8, pady=3)
        rozet.pack(anchor="w", padx=22, pady=(8, 22))


        for ad, metin in BOLUM_TANIMLARI:


            dugme = MenuDugmesi(menu, metin,
                                command=lambda a=ad: self.bolum_goster(a))
            dugme.pack(fill="x")
            self.menu_dugmeleri[ad] = dugme



        bilesenler.YuvarlakButon(menu, "Çıkış Yap", tur="hayalet", tema=t,
                                 zemin=koyu, command=self.cikis_yap).pack(
                                     side="bottom", fill="x", padx=18,
                                     pady=(8, 20))
        self.tarih_etiketi = tkinter.Label(menu, text="", bg=koyu,
                                           fg=t["metin_soluk"], anchor="w",
                                           justify="left", font=tema.yazi(9))
        self.tarih_etiketi.pack(side="bottom", fill="x", padx=22)

    def _bolumleri_kur(self):





        self.bolumler = {
            "ozet": OzetBolumu(self.icerik, self),
            "gunluk": GunlukDurumBolumu(self.icerik, self),
            "odalar": OdalarBolumu(self.icerik, self),
            "rezervasyonlar": RezervasyonlarBolumu(self.icerik, self),
            "musteriler": MusterilerBolumu(self.icerik, self),
            "raporlar": RaporlarBolumu(self.icerik, self),
            "takvim": TakvimBolumu(self.icerik, self),
            "ayarlar": AyarlarBolumu(self.icerik, self),
        }





    def bolum_goster(self, ad):


        if ad not in self.bolumler:
            return



        self.bolumler["rezervasyonlar"].pencereyi_kapat()


        if self.aktif_bolum is not None:
            self.bolumler[self.aktif_bolum].pack_forget()
        bolum = self.bolumler[ad]
        bolum.pack(fill="both", expand=True)
        self.aktif_bolum = ad


        for dugme_adi in self.menu_dugmeleri:
            self.menu_dugmeleri[dugme_adi].secili_yap(dugme_adi == ad)



        bolum.yenile()
        bolum.en_uste_don()





    def sayfa_acildi(self):





        bugun = self.uygulama.otel.bugun()
        self.tarih_etiketi.configure(
            text=tarih_araclari.gun_adi(bugun) + "\n"
            + tarih_araclari.tarih_yaz(bugun))
        self.bolumler["ozet"].bugune_don()
        self.bolumler["gunluk"].bugune_don()
        self.bolum_goster("ozet")

    def cikis_yap(self):



        self.bolumler["rezervasyonlar"].pencereyi_kapat()
        self.uygulama.yonetici_cikis()
