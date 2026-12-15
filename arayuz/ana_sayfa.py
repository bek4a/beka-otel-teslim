




















import tkinter
from pathlib import Path
from datetime import datetime

from arayuz import tema
from otel import tarih_araclari

SURUM = "Sürüm 1.0"

AFIS_GENISLIGI = 512


class SecenekKutusu(tkinter.Frame):















    def __init__(self, ust, numara, baslik, aciklama, command, ikincil=False):
        self.command = command


        baslik_rengi = tema.MUREKKEP
        if ikincil:
            self.zemin = tema.KREM
            self.uzerinde_zemin = tema.ACIK_LILA
            numara_rengi = tema.DERIN_MOR
            aciklama_rengi = tema.MUSTERI_TEMA["metin_soluk"]
        else:
            self.zemin = tema.DERIN_MOR
            self.uzerinde_zemin = tema.CANLI_MOR
            numara_rengi = tema.ALTIN
            baslik_rengi = tema.KREM
            aciklama_rengi = tema.KREM
        kenar_rengi = self.zemin




        tkinter.Frame.__init__(self, ust, bg=self.zemin, cursor="hand2",
                               highlightthickness=2,
                               highlightbackground=kenar_rengi,
                               highlightcolor=tema.TURUNCU, takefocus=1)

        numara_etiketi = tkinter.Label(self, text=numara, bg=self.zemin,
                                       fg=numara_rengi,
                                       font=tema.yazi(12, kalin=True))
        numara_etiketi.pack(side="left", padx=(24, 20), pady=14)

        ok_etiketi = tkinter.Label(self, text="›", bg=self.zemin,
                                   fg=numara_rengi,
                                   font=tema.yazi(22, kalin=True))
        ok_etiketi.pack(side="right", padx=(12, 28))

        yazilar = tkinter.Frame(self, bg=self.zemin)
        yazilar.pack(side="left", fill="x", expand=True, pady=14)
        baslik_etiketi = tkinter.Label(yazilar, text=baslik, bg=self.zemin,
                                       fg=baslik_rengi, anchor="w",
                                       font=tema.yazi(17, kalin=True))
        baslik_etiketi.pack(fill="x")
        aciklama_etiketi = tkinter.Label(yazilar, text=aciklama, bg=self.zemin,
                                         fg=aciklama_rengi, anchor="w",
                                         justify="left", font=tema.yazi(10))
        aciklama_etiketi.pack(fill="x", pady=(4, 0))


        self.boyanacaklar = [self, numara_etiketi, ok_etiketi, yazilar,
                             baslik_etiketi, aciklama_etiketi]




        for parca in self.boyanacaklar:
            parca.bind("<Button-1>", self._tiklandi)
        self.bind("<Enter>", self._fare_girdi)
        self.bind("<Leave>", self._fare_cikti)
        self.bind("<Return>", self._tiklandi)
        self.bind("<space>", self._tiklandi)

    def _zemini_boya(self, renk):

        for parca in self.boyanacaklar:
            parca.configure(bg=renk)

    def _fare_girdi(self, olay):
        self._zemini_boya(self.uzerinde_zemin)

    def _fare_cikti(self, olay):



        fare_x, fare_y = self.winfo_pointerxy()
        sol = self.winfo_rootx()
        ust = self.winfo_rooty()
        iceride = (sol <= fare_x < sol + self.winfo_width()
                   and ust <= fare_y < ust + self.winfo_height())
        if not iceride:
            self._zemini_boya(self.zemin)

    def _tiklandi(self, olay):


        self._zemini_boya(self.zemin)
        if self.command is not None:
            self.command()


class AnaSayfa(tkinter.Frame):







    def __init__(self, ust, uygulama):
        tkinter.Frame.__init__(self, ust, bg=tema.KREM)
        self.uygulama = uygulama
        self.saat_sayaci = None



        dosya = Path(__file__).resolve().parents[1] / "web" / "img" / "erguvan.png"
        try:
            self.afis = tkinter.PhotoImage(file=str(dosya)).subsample(2)
        except tkinter.TclError:

            self.afis = None

        self.tuval = tkinter.Canvas(self, bg=tema.DERIN_MOR, width=AFIS_GENISLIGI,
                                     highlightthickness=0, bd=0)
        self.tuval.pack(side="left", fill="y")
        self.tuval.bind("<Configure>", self._kimligi_ciz)
        sag = tkinter.Frame(self, bg=tema.KREM)
        sag.pack(side="left", fill="both", expand=True)
        self._sag_blogu_kur(sag)



    def _sag_blogu_kur(self, sag):




        alt = tkinter.Frame(sag, bg=tema.KREM)
        alt.pack(side="bottom", fill="x", padx=36, pady=(0, 28))
        tkinter.Frame(alt, bg=tema.MUSTERI_TEMA["kenar"], height=1).pack(
            fill="x", pady=(0, 12))
        self.zaman_etiketi = tkinter.Label(alt, text="", bg=tema.KREM,
                                           fg=tema.MUREKKEP,
                                           font=tema.yazi(10, kalin=True))
        self.zaman_etiketi.pack(side="left")
        tkinter.Label(alt, text=SURUM, bg=tema.KREM,
                      fg=tema.MUSTERI_TEMA["metin_soluk"],
                      font=tema.yazi(9)).pack(side="right")


        alan = tkinter.Frame(sag, bg=tema.KREM)
        alan.pack(fill="both", expand=True, padx=36)
        icerik = tkinter.Frame(alan, bg=tema.KREM)
        icerik.place(relx=0.5, rely=0.5, relwidth=1, anchor="center")
        ust = tkinter.Frame(icerik, bg=tema.KREM)
        ust.pack(fill="x")
        tkinter.Frame(ust, bg=tema.TURUNCU, width=38, height=3).pack(side="left", padx=(0, 12))
        self.oda_ozeti = tkinter.Label(ust, bg=tema.KREM, fg=tema.CANLI_MOR,
                                       font=tema.yazi(10, kalin=True))
        self.oda_ozeti.pack(side="left")
        tkinter.Label(icerik, text="Hoş geldiniz", bg=tema.KREM, fg=tema.DERIN_MOR,
                      anchor="w", font=("Georgia", 36, "italic")).pack(fill="x", pady=(6, 25))


        secenekler = [
            ("Müşteri Paneli", "Odaları inceleyin ve yer ayırtın.", self.musteri_paneline_git),
            ("Rezervasyonlarım", "Biletlerinizi görün, sorgulayın veya iptal edin.", self.sorguya_git),
            ("Üyelik", "Üye olun ya da hesabınıza giriş yapın.", self.uyelige_git),
            ("Yönetici Girişi", "Odaları, doluluğu ve geliri yönetin.", self.yonetici_girisine_git),
        ]
        for sira, (baslik, bilgi, komut) in enumerate(secenekler, 1):
            SecenekKutusu(icerik, f"{sira:02}", baslik, bilgi, komut,
                          ikincil=sira > 1).pack(fill="x")
            tkinter.Frame(icerik, bg=tema.MUSTERI_TEMA["kenar"], height=1).pack(fill="x")

    def sorguya_git(self):
        self.musteri_paneline_git()
        self.uygulama.sayfalar["musteri"].bolum_goster("sorgu")

    def _kimligi_ciz(self, olay=None):

        tuval = self.tuval
        tuval.delete("all")
        orta = AFIS_GENISLIGI // 2
        yukseklik = tuval.winfo_height()

        if self.afis is not None:
            tuval.create_image(orta, yukseklik, image=self.afis, anchor="s")
        baslik_y = max(80, (yukseklik - 500) // 2)
        tuval.create_text(orta, baslik_y, text="Beka",
                          fill=tema.ALTIN, font=("Georgia", 78, "italic"))
        tuval.create_text(orta, baslik_y + 76, text="O   T   E   L",
                          fill=tema.KREM, font=tema.yazi(13, kalin=True))

    def _otel_bilgisi(self):





        odalar = self.uygulama.otel.odalari_listele()

        tipler = []
        for oda in odalar:
            if oda.oda_tipi not in tipler:
                tipler.append(oda.oda_tipi)
        return (str(len(odalar)) + " ODA   ·   " + str(len(tipler))
                + " ODA TİPİ")



    def _zamani_guncelle(self):






        if self.uygulama.aktif_sayfa != "ana":
            self.saat_sayaci = None
            return

        bugun = self.uygulama.otel.bugun()

        metin = (tarih_araclari.gun_adi(bugun) + ", " + str(bugun.day) + " "
                 + tarih_araclari.ay_adi(bugun.month) + " " + str(bugun.year)
                 + "   ·   " + datetime.now().strftime("%H:%M"))
        self.zaman_etiketi.configure(text=metin)
        self.saat_sayaci = self.after(1000, self._zamani_guncelle)



    def uyelige_git(self):
        self.musteri_paneline_git()
        self.uygulama.sayfalar["musteri"].hesap_penceresini_ac()

    def sayfa_acildi(self):


        self.oda_ozeti.configure(text=self._otel_bilgisi())
        self._kimligi_ciz()

        if self.saat_sayaci is not None:
            self.after_cancel(self.saat_sayaci)
            self.saat_sayaci = None
        self._zamani_guncelle()

    def destroy(self):

        if self.saat_sayaci is not None:
            self.after_cancel(self.saat_sayaci)
            self.saat_sayaci = None
        super().destroy()

    def musteri_paneline_git(self):
        self.uygulama.sayfa_goster("musteri")

    def yonetici_girisine_git(self):
        self.uygulama.sayfa_goster("yonetici_giris")
