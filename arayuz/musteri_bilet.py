






















import tkinter

from arayuz import tema
from arayuz import bilesenler
from arayuz.musteri_biletler import BuyukBilet
from otel.modeller import DURUM_AKTIF


BILET_GENISLIK = 820


class BiletPenceresi(tkinter.Toplevel):









    def __init__(self, panel, rezervasyon, oda, kod=None):
        tkinter.Toplevel.__init__(self, panel)
        self.panel = panel
        self.t = panel.t
        self.rezervasyon = rezervasyon
        self.oda = oda
        self.kod = kod
        t = self.t

        self.title("Rezervasyon Onayı — " + rezervasyon.rezervasyon_no)
        self.configure(bg=t["zemin"])
        self.resizable(False, False)


        self.transient(panel.winfo_toplevel())


        tkinter.Label(self, text="Rezervasyonunuz oluşturuldu", bg=t["zemin"],
                      fg=t["ana"], font=tema.yazi(18, kalin=True)).pack(
                          anchor="w", padx=24, pady=(20, 0))
        tkinter.Label(self, text="İyi tatiller dileriz. Bilgileriniz aşağıdadır.",
                      bg=t["zemin"], fg=t["metin_soluk"],
                      font=tema.yazi(10)).pack(anchor="w", padx=24, pady=(2, 10))


        self.tuval = BuyukBilet(self, t["zemin"])
        self.tuval.configure(width=BILET_GENISLIK)
        self.tuval.pack(padx=24)
        self.tuval.goster(rezervasyon, oda, DURUM_AKTIF)


        self._numara_satirini_kur()


        butonlar = tkinter.Frame(self, bg=t["zemin"])
        butonlar.pack(fill="x", padx=24, pady=(14, 20))
        bilesenler.YuvarlakButon(butonlar, "Kapat", tur="hayalet", tema=t,
                                 command=self.destroy).pack(side="right")
        bilesenler.YuvarlakButon(butonlar, "Rezervasyonumu Görüntüle",
                                 tur="ikincil", tema=t,
                                 command=self.rezervasyonu_goruntule).pack(
                                     side="right", padx=(0, 10))


        self.bind("<Escape>", self._esc_basildi)
        self._ortala()
        self.focus_set()

    def _numara_satirini_kur(self):





        t = self.t
        satir = tkinter.Frame(self, bg=t["zemin"])
        satir.pack(fill="x", padx=24, pady=(14, 0))

        tkinter.Label(satir, text="REZERVASYON NUMARANIZ", bg=t["zemin"],
                      fg=t["metin_soluk"], font=tema.yazi(9, kalin=True)).pack(
                          anchor="w")
        alt = tkinter.Frame(satir, bg=t["zemin"])
        alt.pack(fill="x", pady=(4, 0))
        self.numara_kutusu = tkinter.Entry(
            alt, width=15, font=tema.yazi(20, kalin=True), relief="flat", bd=6,
            fg=t["ana"], readonlybackground=t["yuzey"], justify="center",
            highlightthickness=1, highlightbackground=t["kenar"],
            highlightcolor=t["vurgu"])
        self.numara_kutusu.insert(0, self.rezervasyon.rezervasyon_no)
        self.numara_kutusu.configure(state="readonly")
        self.numara_kutusu.pack(side="left")
        self.kopyala_butonu = bilesenler.YuvarlakButon(
            alt, "Panoya Kopyala", tema=t, command=self.numarayi_kopyala)
        self.kopyala_butonu.pack(side="left", padx=(12, 0))

        if self.kod:

            kod_satiri = tkinter.Frame(satir, bg=tema.ALTIN)
            kod_satiri.pack(fill="x", pady=(10, 0))
            tkinter.Label(kod_satiri, text="MİSAFİR KODUNUZ", bg=tema.ALTIN, fg=t["ana"],
                          font=tema.yazi(9, kalin=True)).pack(side="left", padx=(12, 8), pady=8)
            kod_kutusu = tkinter.Entry(kod_satiri, width=18, font=tema.yazi(14, kalin=True),
                                       relief="flat", fg=t["ana"], readonlybackground=tema.ALTIN,
                                       highlightthickness=0, bd=0)
            kod_kutusu.insert(0, self.kod)
            kod_kutusu.configure(state="readonly")
            kod_kutusu.pack(side="left", pady=8)
            metin = ("Bilet numaranızı ve misafir kodunuzu saklayın. Rezervasyonunuzu "
                     "daha sonra sorgulamak ve iptal etmek için ikisi de gerekir.")
        else:
            metin = ("Bu rezervasyon hesabınıza kaydedildi. Rezervasyonlarım "
                     "bölümünden istediğiniz zaman açabilirsiniz.")
        tkinter.Label(satir, text=metin, bg=t["zemin"], fg=t["metin_soluk"], justify="left",
                      wraplength=BILET_GENISLIK, font=tema.yazi(9)).pack(anchor="w", pady=(6, 0))

    def _ortala(self):



        self.update_idletasks()
        ana = self.panel.winfo_toplevel()
        x = ana.winfo_rootx() + (ana.winfo_width() - self.winfo_reqwidth()) // 2
        y = ana.winfo_rooty() + (ana.winfo_height() - self.winfo_reqheight()) // 2
        if x < 0:
            x = 0
        if y < 0:
            y = 0
        self.geometry("+" + str(x) + "+" + str(y))



    def numarayi_kopyala(self):

        metin = self.rezervasyon.rezervasyon_no
        if self.kod:
            metin = metin + " · Misafir kodu: " + self.kod
        self.panel.panoya_kopyala(metin)
        self.kopyala_butonu.metin_ayarla("Kopyalandı ✓")

    def rezervasyonu_goruntule(self):

        numara = self.rezervasyon.rezervasyon_no
        self.destroy()
        self.panel.rezervasyonu_goster(numara)

    def _esc_basildi(self, olay):
        self.destroy()
