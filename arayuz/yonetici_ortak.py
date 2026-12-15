

























import tkinter

from arayuz import tema
from arayuz import bilesenler
from otel import tarih_araclari
from otel.modeller import DURUM_AKTIF, DURUM_IPTAL


def durum_etiketi(durum):






    if durum == DURUM_AKTIF:
        return "basari"
    if durum == DURUM_IPTAL:
        return "tehlike"
    return "soluk"


def rezervasyon_satiri(rezervasyon, bugun):








    return (rezervasyon.rezervasyon_no,
            rezervasyon.musteri.tam_ad(),
            rezervasyon.oda_no,
            tarih_araclari.tarih_yaz(rezervasyon.giris_tarihi),
            tarih_araclari.tarih_yaz(rezervasyon.cikis_tarihi),
            rezervasyon.kisi_sayisi,
            bilesenler.para_yaz(rezervasyon.toplam_ucret),
            rezervasyon.gorunen_durum(bugun))


def oda_satiri(oda):







    return (oda.oda_no, oda.oda_tipi, str(oda.kapasite) + " kişi",
            bilesenler.para_yaz(oda.gecelik_fiyat), oda.aciklama)


def pencereyi_ortala(pencere, ust):









    pencere.update_idletasks()
    ana = ust.winfo_toplevel()
    genislik = pencere.winfo_reqwidth()
    yukseklik = pencere.winfo_reqheight()
    x = ana.winfo_rootx() + (ana.winfo_width() - genislik) // 2
    y = ana.winfo_rooty() + (ana.winfo_height() - yukseklik) // 2
    if x < 0:
        x = 0
    if y < 0:
        y = 0
    pencere.geometry("+" + str(x) + "+" + str(y))


class YoneticiBolumu(tkinter.Frame):






















    def __init__(self, ust, panel, baslik, aciklama):
        self.t = tema.YONETICI_TEMA
        t = self.t
        tkinter.Frame.__init__(self, ust, bg=t["zemin"])
        self.panel = panel
        self.uygulama = panel.uygulama
        self.otel = panel.uygulama.otel
        self.raporlar = panel.uygulama.raporlar
        self.kaydirma = None


        baslik_satiri = tkinter.Frame(self, bg=t["zemin"])
        baslik_satiri.pack(fill="x", padx=28, pady=(18, 0))

        yazilar = tkinter.Frame(baslik_satiri, bg=t["zemin"])
        yazilar.pack(side="left", anchor="n")
        tkinter.Label(yazilar, text=baslik, bg=t["zemin"], fg=t["metin"],
                      font=tema.yazi(22, kalin=True), anchor="w").pack(fill="x")
        tkinter.Label(yazilar, text=aciklama, bg=t["zemin"],
                      fg=t["metin_soluk"], font=tema.yazi(10),
                      anchor="w").pack(fill="x")

        self.arac_cubugu = tkinter.Frame(baslik_satiri, bg=t["zemin"])
        self.arac_cubugu.pack(side="right", anchor="n")


        tkinter.Frame(self, bg=t["altin"], height=2).pack(
            fill="x", padx=28, pady=(10, 0))

        self.govde = tkinter.Frame(self, bg=t["zemin"])
        self.govde.pack(fill="both", expand=True, padx=28, pady=(14, 18))

    def kart_izgarasi_kur(self, cerceve, tanimlar):










        kartlar = {}
        sira = 0
        for anahtar, etiket, renk in tanimlar:
            kart = bilesenler.IstatistikKarti(cerceve, etiket, tema=self.t,
                                              vurgu_rengi=renk)


            kart.grid(row=sira // 4, column=sira % 4, sticky="nsew",
                      padx=(0, 12), pady=(0, 12))
            kartlar[anahtar] = kart
            sira = sira + 1

        for sutun in range(4):
            cerceve.columnconfigure(sutun, weight=1, uniform="kart")
        return kartlar

    def en_uste_don(self):







        if self.kaydirma is not None:
            self.kaydirma.basa_don()

    def yenile(self):






        pass

    def basari_bildir(self, mesaj):

        self.uygulama.bildirim_goster(mesaj, "basari")

    def hata_bildir(self, baslik, hata):





        bilesenler.hata_goster(baslik, hata.mesaj)
