














































































































import tkinter
import tkinter.font
from datetime import date
from tkinter import ttk, messagebox





from arayuz import tema as tema_modulu
from otel import tarih_araclari
from otel.dogrulama import turkce_kucult, turkce_buyut
from otel.hatalar import OtelHatasi






def para_yaz(tutar):








    try:
        tutar = float(tutar)
    except (TypeError, ValueError):
        return "—"


    tutar = round(tutar, 2)
    if tutar == int(tutar):
        metin = "{:,}".format(int(tutar))
        metin = metin.replace(",", ".")
    else:
        metin = "{:,.2f}".format(tutar)


        metin = metin.replace(",", "#").replace(".", ",").replace("#", ".")
    return metin + " ₺"


def yuzde_yaz(oran):

    try:
        oran = float(oran)
    except (TypeError, ValueError):
        return "—"
    if oran == int(oran):
        return "%" + str(int(oran))
    return "%" + ("%.1f" % oran).replace(".", ",")


def turkce_buyuk_harf(metin):








    return turkce_buyut(metin)


def onay_sor(baslik, mesaj):




    return messagebox.askyesno(baslik, mesaj)


def hata_goster(baslik, mesaj):

    messagebox.showerror(baslik, mesaj)


def bilgi_goster(baslik, mesaj):

    messagebox.showinfo(baslik, mesaj)


def uyari_goster(baslik, mesaj):

    messagebox.showwarning(baslik, mesaj)


def _temayi_sec(tema):

    if tema is None:
        return tema_modulu.MUSTERI_TEMA
    return tema


def _zemini_sec(ust, zemin, tema):






    if zemin is not None:
        return zemin
    try:
        return ust["bg"]
    except tkinter.TclError:
        return tema["zemin"]


def yuvarlak_dikdortgen(tuval, x1, y1, x2, y2, yaricap, dolgu, cizgi="", kalinlik=1):








    r = yaricap
    noktalar = [
        x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1,
        x2, y1,
        x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r,
        x2, y2,
        x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2,
        x1, y2,
        x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r,
        x1, y1,
    ]
    return tuval.create_polygon(noktalar, smooth=True, fill=dolgu,
                                outline=cizgi, width=kalinlik)


def siralama_anahtari(deger):











    if isinstance(deger, (int, float)):
        return (0, deger, "")

    metin = str(deger).strip()


    parcalar = metin.split(".")
    if len(metin) == 10 and len(parcalar) == 3:
        if parcalar[0].isdigit() and parcalar[1].isdigit() and parcalar[2].isdigit():
            sayi = int(parcalar[2]) * 10000 + int(parcalar[1]) * 100 + int(parcalar[0])
            return (0, sayi, "")


    sade = metin.replace("₺", "").replace("%", "").replace(" ", "")
    sade = sade.replace(".", "").replace(",", ".")
    try:
        return (0, float(sade), "")
    except ValueError:
        pass

    return (1, 0, turkce_kucult(metin))






class YuvarlakButon(tkinter.Canvas):



















    def __init__(self, ust, metin, command=None, tur="birincil", tema=None,
                 genislik=None, yukseklik=40, yazi_boyutu=10, zemin=None):
        self.tema = _temayi_sec(tema)
        self.zemin = _zemini_sec(ust, zemin, self.tema)
        self.metin = metin
        self.command = command
        self.tur = tur
        self.yazi = tema_modulu.yazi(yazi_boyutu, kalin=True)



        if genislik is None:
            olcer = tkinter.font.Font(font=self.yazi)
            genislik = olcer.measure(metin) + 44


        tkinter.Canvas.__init__(self, ust, width=genislik, height=yukseklik,
                                bg=self.zemin, highlightthickness=0, bd=0,
                                takefocus=1, cursor="hand2")


        self.etkin = True
        self.uzerinde = False
        self.basili = False
        self.odakta = False


        self.bind("<Enter>", self._fare_girdi)
        self.bind("<Leave>", self._fare_cikti)
        self.bind("<ButtonPress-1>", self._basildi)
        self.bind("<ButtonRelease-1>", self._birakildi)

        self.bind("<FocusIn>", self._odak_geldi)
        self.bind("<FocusOut>", self._odak_gitti)
        self.bind("<Return>", self._klavyeyle_tetikle)
        self.bind("<space>", self._klavyeyle_tetikle)

        self.bind("<Configure>", self._boyut_degisti)

        self._ciz()



    def _renkleri_belirle(self):

        t = self.tema


        if not self.etkin:
            return (t["kenar"], t["metin_soluk"], "")

        if self.tur == "ikincil":
            dolgu = t["vurgu"]
            yazi_rengi = tema_modulu.BEYAZ
            cizgi = ""
        elif self.tur == "tehlike":
            dolgu = tema_modulu.KIRMIZI
            yazi_rengi = tema_modulu.BEYAZ
            cizgi = ""
        elif self.tur == "hayalet":

            dolgu = self.zemin
            yazi_rengi = t["metin"]
            cizgi = t["kenar"]
        else:
            dolgu = t["ana"] if t["stil"] == "Acik" else t["eylem"]

            yazi_rengi = tema_modulu.BEYAZ if t["stil"] == "Acik" else tema_modulu.MUREKKEP
            cizgi = ""


        if self.tur == "hayalet":
            if self.basili:
                dolgu = t["kenar"]
            elif self.uzerinde:
                dolgu = t["yuzey_2"]
        else:
            if self.basili:
                dolgu = tema_modulu.renk_karistir(dolgu, "#000000", 0.22)
            elif self.uzerinde:
                dolgu = tema_modulu.renk_karistir(dolgu, "#FFFFFF", 0.16)
        return (dolgu, yazi_rengi, cizgi)

    def _ciz(self):

        self.delete("all")



        genislik = self.winfo_width()
        yukseklik = self.winfo_height()
        if genislik <= 1:
            genislik = self.winfo_pixels(str(self["width"]))
        if yukseklik <= 1:
            yukseklik = self.winfo_pixels(str(self["height"]))

        dolgu, yazi_rengi, cizgi = self._renkleri_belirle()



        if self.odakta and self.etkin:
            yuvarlak_dikdortgen(self, 1, 1, genislik - 1, yukseklik - 1, 12,
                                self.zemin, self.tema["altin"], 2)

        yuvarlak_dikdortgen(self, 3, 3, genislik - 3, yukseklik - 3, 10,
                            dolgu, cizgi, 1)


        kayma = 0
        if self.basili:
            kayma = 1
        self.create_text(genislik // 2, yukseklik // 2 + kayma, text=self.metin,
                         fill=yazi_rengi, font=self.yazi)



    def _boyut_degisti(self, olay):
        self._ciz()

    def _fare_girdi(self, olay):
        self.uzerinde = True
        self._ciz()

    def _fare_cikti(self, olay):
        self.uzerinde = False
        self.basili = False
        self._ciz()

    def _basildi(self, olay):
        if not self.etkin:
            return
        self.basili = True
        self.focus_set()
        self._ciz()

    def _birakildi(self, olay):


        tiklandi = self.basili and self.uzerinde
        self.basili = False
        self._ciz()
        if tiklandi:
            self._tetikle()

    def _odak_geldi(self, olay):
        self.odakta = True
        self._ciz()

    def _odak_gitti(self, olay):
        self.odakta = False
        self._ciz()

    def _klavyeyle_tetikle(self, olay):
        self._tetikle()

    def _tetikle(self):

        if self.etkin and self.command is not None:
            self.command()



    def durum_ayarla(self, etkin):

        self.etkin = etkin
        if etkin:
            self.configure(cursor="hand2", takefocus=1)
        else:
            self.configure(cursor="arrow", takefocus=0)
        self._ciz()

    def metin_ayarla(self, metin):

        self.metin = metin
        self._ciz()






class Kart(tkinter.Frame):












    def __init__(self, ust, baslik="", tema=None, alt_baslik="", dolgu=16):
        self.tema = _temayi_sec(tema)
        t = self.tema




        tkinter.Frame.__init__(self, ust, bg=t["yuzey"], highlightthickness=1,
                               highlightbackground=t["kenar"],
                               highlightcolor=t["kenar"])

        if baslik != "":
            ust_satir = tkinter.Frame(self, bg=t["yuzey"])
            ust_satir.pack(fill="x", padx=dolgu, pady=(dolgu - 2, 0))

            tkinter.Frame(ust_satir, bg=t["altin"], width=4, height=18).pack(
                side="left", padx=(0, 10))
            self.baslik_etiketi = tkinter.Label(
                ust_satir, text=baslik, bg=t["yuzey"], fg=t["metin"],
                font=tema_modulu.yazi(12, kalin=True))
            self.baslik_etiketi.pack(side="left")
            self.alt_baslik_etiketi = tkinter.Label(
                ust_satir, text=alt_baslik, bg=t["yuzey"], fg=t["metin_soluk"],
                font=tema_modulu.yazi(9))
            self.alt_baslik_etiketi.pack(side="left", padx=(10, 0), pady=(3, 0))


        self.govde = tkinter.Frame(self, bg=t["yuzey"])
        self.govde.pack(fill="both", expand=True, padx=dolgu, pady=(10, dolgu))

    def baslik_ayarla(self, baslik, alt_baslik=None):

        self.baslik_etiketi.configure(text=baslik)
        if alt_baslik is not None:
            self.alt_baslik_etiketi.configure(text=alt_baslik)


class IstatistikKarti(tkinter.Frame):













    def __init__(self, ust, etiket, deger="—", alt_bilgi="", tema=None,
                 vurgu_rengi=None):
        self.tema = _temayi_sec(tema)
        t = self.tema
        if vurgu_rengi is None:
            vurgu_rengi = t["altin"]

        tkinter.Frame.__init__(self, ust, bg=t["yuzey"], highlightthickness=1,
                               highlightbackground=t["kenar"],
                               highlightcolor=t["kenar"])


        tkinter.Frame(self, bg=vurgu_rengi, width=6).pack(side="left", fill="y")

        icerik = tkinter.Frame(self, bg=t["yuzey"])
        icerik.pack(side="left", fill="both", expand=True, padx=16, pady=12)

        tkinter.Label(icerik, text=turkce_buyuk_harf(etiket), bg=t["yuzey"],
                      fg=t["metin_soluk"], font=tema_modulu.yazi(9, kalin=True),
                      anchor="w").pack(fill="x")



        if t["stil"] == "Koyu":
            rakam_rengi = vurgu_rengi
        else:
            rakam_rengi = t["metin"]
        self.deger_etiketi = tkinter.Label(
            icerik, text=deger, bg=t["yuzey"], fg=rakam_rengi,
            font=tema_modulu.yazi(24, kalin=True), anchor="w")
        self.deger_etiketi.pack(fill="x")

        self.alt_bilgi_etiketi = tkinter.Label(
            icerik, text=alt_bilgi, bg=t["yuzey"], fg=t["metin_soluk"],
            font=tema_modulu.yazi(9), anchor="w")
        self.alt_bilgi_etiketi.pack(fill="x")

    def guncelle(self, deger, alt_bilgi=None):

        self.deger_etiketi.configure(text=str(deger))
        if alt_bilgi is not None:
            self.alt_bilgi_etiketi.configure(text=alt_bilgi)






class Tablo(tkinter.Frame):


















    def __init__(self, ust, sutunlar, tema=None, yukseklik=10,
                 secim_geri_cagri=None, cift_tik_geri_cagri=None,
                 bos_mesaj="Gösterilecek kayıt yok."):
        self.tema = _temayi_sec(tema)
        t = self.tema
        tkinter.Frame.__init__(self, ust, bg=t["yuzey"], highlightthickness=1,
                               highlightbackground=t["kenar"],
                               highlightcolor=t["kenar"])

        self.sutunlar = sutunlar
        self.secim_geri_cagri = secim_geri_cagri
        self.cift_tik_geri_cagri = cift_tik_geri_cagri




        self._satirlar = []
        self._etiketler = []

        self._sirali_sutun = None
        self._ters_sira = False


        sutun_adlari = []
        for sutun in sutunlar:
            sutun_adlari.append(sutun["ad"])



        self.agac = ttk.Treeview(self, columns=sutun_adlari, show="headings",
                                 height=yukseklik, selectmode="browse",
                                 style=tema_modulu.stil_adi(t, "Treeview"))

        for sutun in sutunlar:
            ad = sutun["ad"]
            genislik = sutun.get("genislik", 120)
            hiza = sutun.get("hiza", "w")



            self.agac.heading(ad, text=sutun["baslik"], anchor=hiza,
                              command=lambda a=ad: self._basliga_tiklandi(a))
            self.agac.column(ad, width=genislik, minwidth=40, anchor=hiza)



        self.cubuk = ttk.Scrollbar(
            self, orient="vertical", command=self.agac.yview,
            style=tema_modulu.stil_adi(t, "Vertical.TScrollbar"))
        self.agac.configure(yscrollcommand=self.cubuk.set)
        self.cubuk.pack(side="right", fill="y")
        self.agac.pack(side="left", fill="both", expand=True)




        self.agac.tag_configure("tek", background=t["yuzey"])
        self.agac.tag_configure("cift", background=t["zebra"])
        self.agac.tag_configure("soluk", foreground=t["metin_soluk"])
        if t["stil"] == "Koyu":
            self.agac.tag_configure("vurgulu", foreground=t["altin"])
        else:
            self.agac.tag_configure("vurgulu", foreground=t["eylem"])
        self.agac.tag_configure("tehlike", foreground=t["hata"])
        self.agac.tag_configure("basari", foreground=t["basari"])


        self.bos_etiket = tkinter.Label(self, text=bos_mesaj, bg=t["yuzey"],
                                        fg=t["metin_soluk"],
                                        font=tema_modulu.yazi(10, italik=True))

        self.agac.bind("<<TreeviewSelect>>", self._secim_degisti)
        self.agac.bind("<Double-1>", self._cift_tiklandi)

        self._yeniden_yaz()



    def doldur(self, satirlar, etiketler=None):









        self._satirlar = list(satirlar)
        if etiketler is None:

            self._etiketler = [None] * len(self._satirlar)
        else:
            self._etiketler = list(etiketler)



        if self._sirali_sutun is not None:
            self._sirala()
        self._yeniden_yaz()

    def temizle(self):

        self.doldur([])

    def _yeniden_yaz(self):


        for kimlik in self.agac.get_children():
            self.agac.delete(kimlik)

        sira = 0
        for satir in self._satirlar:

            if sira % 2 == 0:
                satir_etiketleri = ["tek"]
            else:
                satir_etiketleri = ["cift"]
            if self._etiketler[sira] is not None:
                satir_etiketleri.append(self._etiketler[sira])


            self.agac.insert("", "end", iid=str(sira), values=list(satir),
                             tags=satir_etiketleri)
            sira = sira + 1


        if len(self._satirlar) == 0:
            self.bos_etiket.place(relx=0.5, rely=0.55, anchor="center")
        else:
            self.bos_etiket.place_forget()



    def _basliga_tiklandi(self, sutun_adi):

        if self._sirali_sutun == sutun_adi:
            self._ters_sira = not self._ters_sira
        else:
            self._sirali_sutun = sutun_adi
            self._ters_sira = False
        self._sirala()
        self._yeniden_yaz()
        self._basliklari_guncelle()

    def _sutun_sirasi(self, sutun_adi):

        sira = 0
        for sutun in self.sutunlar:
            if sutun["ad"] == sutun_adi:
                return sira
            sira = sira + 1
        return 0

    def _sirala(self):

        sira = self._sutun_sirasi(self._sirali_sutun)



        ciftler = []
        for i in range(len(self._satirlar)):
            ciftler.append((self._satirlar[i], self._etiketler[i]))




        ciftler.sort(key=lambda cift: siralama_anahtari(cift[0][sira]),
                     reverse=self._ters_sira)

        self._satirlar = []
        self._etiketler = []
        for satir, etiket in ciftler:
            self._satirlar.append(satir)
            self._etiketler.append(etiket)

    def _basliklari_guncelle(self):

        for sutun in self.sutunlar:
            baslik = sutun["baslik"]
            if sutun["ad"] == self._sirali_sutun:
                if self._ters_sira:
                    baslik = baslik + "  ▼"
                else:
                    baslik = baslik + "  ▲"
            self.agac.heading(sutun["ad"], text=baslik)



    def secili_satir(self):




        secim = self.agac.selection()
        if len(secim) == 0:
            return None

        return self._satirlar[int(secim[0])]

    def secimi_kaldir(self):

        for kimlik in self.agac.selection():
            self.agac.selection_remove(kimlik)

    def satir_sayisi(self):

        return len(self._satirlar)

    def _secim_degisti(self, olay):
        satir = self.secili_satir()
        if self.secim_geri_cagri is not None and satir is not None:
            self.secim_geri_cagri(satir)

    def _cift_tiklandi(self, olay):

        if self.agac.identify_region(olay.x, olay.y) != "cell":
            return
        satir = self.secili_satir()
        if self.cift_tik_geri_cagri is not None and satir is not None:
            self.cift_tik_geri_cagri(satir)






class EtiketliAlan(tkinter.Frame):








    def __init__(self, ust, etiket, tema=None, zemin=None):
        self.tema = _temayi_sec(tema)
        self.zemin = _zemini_sec(ust, zemin, self.tema)
        t = self.tema
        tkinter.Frame.__init__(self, ust, bg=self.zemin)


        if etiket != "":
            self.etiket = tkinter.Label(self, text=etiket, bg=self.zemin,
                                        fg=t["metin_soluk"], anchor="w",
                                        font=tema_modulu.yazi(9, kalin=True))
            self.etiket.pack(fill="x", pady=(0, 4))


        self.orta = tkinter.Frame(self, bg=self.zemin)
        self.orta.pack(fill="x")









        self.hata_etiketi = tkinter.Label(self, text="", bg=self.zemin,
                                          fg=t["hata"], anchor="w",
                                          justify="left", width=1,
                                          font=tema_modulu.yazi(9))
        self.hata_etiketi.pack(fill="x")
        self.hata_etiketi.bind("<Configure>", self._hata_genisligi_degisti)

    def _hata_genisligi_degisti(self, olay):








        satir_genisligi = olay.width - 6
        if satir_genisligi < 1:
            return



        mevcut = self.hata_etiketi.winfo_pixels(str(self.hata_etiketi.cget("wraplength")))
        if mevcut != satir_genisligi:
            self.hata_etiketi.configure(wraplength=satir_genisligi)

    def hata_goster(self, mesaj):

        self.hata_etiketi.configure(text=mesaj)
        self._cerceve_rengi(self.tema["hata"])

    def hata_temizle(self):

        self.hata_etiketi.configure(text="")
        self._cerceve_rengi(self.tema["kenar"])

    def _cerceve_rengi(self, renk):





        pass


def _giris_kutusu_olustur(ust, tema, genislik, gizli=False):





    t = tema
    kutu = tkinter.Entry(
        ust, width=genislik, font=tema_modulu.yazi(11),


        relief="flat", bd=7,
        bg=t["giris_zemin"], fg=t["metin"],
        insertbackground=t["metin"],
        disabledbackground=t["yuzey_2"], disabledforeground=t["metin_soluk"],


        highlightthickness=1, highlightbackground=t["kenar"],
        highlightcolor=t["vurgu"])
    if gizli:
        kutu.configure(show="•")
    return kutu


class EtiketliGiris(EtiketliAlan):









    def __init__(self, ust, etiket, tema=None, genislik=24, gizli=False,
                 zemin=None):
        EtiketliAlan.__init__(self, ust, etiket, tema, zemin)
        self.giris = _giris_kutusu_olustur(self.orta, self.tema, genislik, gizli)

        self.giris.pack(fill="x", ipady=1)

    def deger(self):

        return self.giris.get().strip()

    def ayarla(self, metin):


        onceki_durum = self.giris["state"]
        self.giris.configure(state="normal")
        self.giris.delete(0, "end")
        if metin is not None:
            self.giris.insert(0, str(metin))
        self.giris.configure(state=onceki_durum)

    def odaklan(self):

        self.giris.focus_set()

    def durum_ayarla(self, etkin):

        if etkin:
            self.giris.configure(state="normal")
        else:
            self.giris.configure(state="disabled")

    def _cerceve_rengi(self, renk):
        self.giris.configure(highlightbackground=renk)


class EtiketliSecim(EtiketliAlan):










    def __init__(self, ust, etiket, secenekler, tema=None, genislik=22,
                 secim_geri_cagri=None, zemin=None):
        EtiketliAlan.__init__(self, ust, etiket, tema, zemin)
        self.secim_geri_cagri = secim_geri_cagri

        self.secim = ttk.Combobox(
            self.orta, values=list(secenekler), width=genislik,
            state="readonly", font=tema_modulu.yazi(11),
            style=tema_modulu.stil_adi(self.tema, "TCombobox"))
        self.secim.pack(fill="x")

        if len(secenekler) > 0:
            self.secim.current(0)

        self.secim.bind("<<ComboboxSelected>>", self._secim_degisti)

    def deger(self):

        return self.secim.get().strip()

    def ayarla(self, deger):

        self.secim.set(str(deger))

    def secenekleri_ayarla(self, secenekler):




        secenekler = list(secenekler)
        self.secim.configure(values=secenekler)
        if self.secim.get() not in secenekler:
            if len(secenekler) > 0:
                self.secim.current(0)
            else:
                self.secim.set("")

    def _secim_degisti(self, olay):

        self.secim.selection_clear()
        if self.secim_geri_cagri is not None:
            self.secim_geri_cagri(self.deger())








TAKVIM_ALT_PAYI = 80


TAKVIM_BASLIK_PAYI = 46


class TarihGirisi(EtiketliAlan):













    def __init__(self, ust, etiket="", tema=None, en_erken=None,
                 degisim_geri_cagri=None, zemin=None, genislik=12):
        EtiketliAlan.__init__(self, ust, etiket, tema, zemin)
        self.en_erken = en_erken
        self.degisim_geri_cagri = degisim_geri_cagri
        self.takvim = None

        self.giris = _giris_kutusu_olustur(self.orta, self.tema, genislik)
        self.giris.pack(side="left", fill="x", expand=True, ipady=1)


        t = self.tema
        self.buton = tkinter.Canvas(self.orta, width=38, height=36,
                                    bg=t["vurgu"], highlightthickness=0,
                                    cursor="hand2", takefocus=1)
        self.buton.pack(side="left", padx=(6, 0))
        self._simgeyi_ciz()
        self.buton.bind("<Button-1>", self._takvimi_ac)
        self.buton.bind("<Return>", self._takvimi_ac)
        self.buton.bind("<space>", self._takvimi_ac)

    def _simgeyi_ciz(self):

        b = self.buton
        beyaz = tema_modulu.BEYAZ
        b.create_rectangle(10, 10, 28, 27, outline=beyaz, width=2)
        b.create_rectangle(10, 10, 28, 15, fill=beyaz, outline=beyaz)

        for satir in range(2):
            for sutun in range(3):
                x = 14 + sutun * 5
                y = 18 + satir * 4
                b.create_rectangle(x, y, x + 1, y + 1, fill=beyaz, outline=beyaz)



    def deger(self):

        return self.giris.get().strip()

    def ayarla(self, tarih):




        onceki_durum = self.giris["state"]
        self.giris.configure(state="normal")
        self.giris.delete(0, "end")
        if tarih is not None:
            if isinstance(tarih, date):
                self.giris.insert(0, tarih_araclari.tarih_yaz(tarih))
            else:
                self.giris.insert(0, str(tarih))
        self.giris.configure(state=onceki_durum)

    def tarih(self):





        try:
            return tarih_araclari.tarih_coz(self.deger())
        except OtelHatasi:
            return None

    def en_erken_ayarla(self, tarih):





        self.en_erken = tarih

    def odaklan(self):

        self.giris.focus_set()

    def durum_ayarla(self, etkin):

        if etkin:
            self.giris.configure(state="normal")
            self.buton.configure(bg=self.tema["vurgu"], cursor="hand2")
        else:
            self.giris.configure(state="disabled")
            self.buton.configure(bg=self.tema["kenar"], cursor="arrow")

    def _cerceve_rengi(self, renk):
        self.giris.configure(highlightbackground=renk)



    def _takvimi_ac(self, olay=None):

        if self.giris["state"] == "disabled":
            return

        if self.takvim is not None and self.takvim.winfo_exists():
            self.takvim.lift()
            return

        self.takvim = TakvimPenceresi(self, self.tema, secili=self.tarih(),
                                      en_erken=self.en_erken,
                                      secim_geri_cagri=self._takvimden_secildi)


        x = self.giris.winfo_rootx()
        kutu_ust = self.giris.winfo_rooty()
        y = kutu_ust + self.giris.winfo_height() + 6






        self.takvim.update_idletasks()
        takvim_yuksekligi = self.takvim.winfo_reqheight()
        en_alt = self.winfo_screenheight() - TAKVIM_ALT_PAYI

        ustteki_y = kutu_ust - takvim_yuksekligi - TAKVIM_BASLIK_PAYI
        if y + takvim_yuksekligi > en_alt and ustteki_y >= 0:
            y = ustteki_y
        self.takvim.konumlandir(x, y)

    def _takvimden_secildi(self, secilen_tarih):

        self.ayarla(secilen_tarih)
        self.hata_temizle()
        if self.degisim_geri_cagri is not None:
            self.degisim_geri_cagri(self.deger())


class TakvimPenceresi(tkinter.Toplevel):











    GUN_KISALTMALARI = ["Pt", "Sa", "Ça", "Pe", "Cu", "Ct", "Pz"]

    def __init__(self, ust, tema, secili=None, en_erken=None,
                 secim_geri_cagri=None):
        tkinter.Toplevel.__init__(self, ust)
        self.tema = _temayi_sec(tema)
        self.secili = secili
        self.en_erken = en_erken
        self.secim_geri_cagri = secim_geri_cagri
        self.bugun = tarih_araclari.bugun()



        baslangic = secili
        if baslangic is None:
            baslangic = self.bugun
            if en_erken is not None and en_erken > baslangic:
                baslangic = en_erken
        self.yil = baslangic.year
        self.ay = baslangic.month

        t = self.tema
        self.title("Tarih Seç")
        self.configure(bg=t["yuzey"], padx=12, pady=12)
        self.resizable(False, False)


        self.transient(ust.winfo_toplevel())


        ust_satir = tkinter.Frame(self, bg=t["yuzey"])
        ust_satir.pack(fill="x")
        geri = tkinter.Button(ust_satir, text="‹", command=self._onceki_ay)
        ileri = tkinter.Button(ust_satir, text="›", command=self._sonraki_ay)
        for dugme in [geri, ileri]:
            dugme.configure(font=tema_modulu.yazi(13, kalin=True), width=3,
                            relief="flat", bd=0, cursor="hand2",
                            bg=t["yuzey_2"], fg=t["metin"],
                            activebackground=t["vurgu"],
                            activeforeground=tema_modulu.BEYAZ)
        geri.pack(side="left")
        ileri.pack(side="right")
        self.ay_etiketi = tkinter.Label(ust_satir, text="", bg=t["yuzey"],
                                        fg=t["metin"],
                                        font=tema_modulu.yazi(12, kalin=True))
        self.ay_etiketi.pack(side="left", expand=True)


        self.izgara = tkinter.Frame(self, bg=t["yuzey"])
        self.izgara.pack(pady=(10, 8))


        alt_satir = tkinter.Frame(self, bg=t["yuzey"])
        alt_satir.pack(fill="x")
        YuvarlakButon(alt_satir, "Bugün", command=self._bugune_git,
                      tur="ikincil", tema=t, yukseklik=34,
                      yazi_boyutu=9).pack(side="left")
        YuvarlakButon(alt_satir, "Kapat", command=self.destroy,
                      tur="hayalet", tema=t, yukseklik=34,
                      yazi_boyutu=9).pack(side="right")

        self.bind("<Escape>", self._esc_basildi)
        self._gunleri_ciz()



        self.grab_set()
        self.focus_set()

    def konumlandir(self, x, y):

        self.update_idletasks()
        genislik = self.winfo_reqwidth()
        yukseklik = self.winfo_reqheight()
        en_sag = self.winfo_screenwidth() - genislik - 16
        en_alt = self.winfo_screenheight() - yukseklik - TAKVIM_ALT_PAYI
        if x > en_sag:
            x = en_sag
        if y > en_alt:
            y = en_alt
        if x < 0:
            x = 0
        if y < 0:
            y = 0
        self.geometry("+" + str(x) + "+" + str(y))

    def _gunleri_ciz(self):

        t = self.tema

        for eski in self.izgara.winfo_children():
            eski.destroy()

        self.ay_etiketi.configure(
            text=tarih_araclari.ay_adi(self.ay) + " " + str(self.yil))


        for sutun in range(7):
            tkinter.Label(self.izgara, text=self.GUN_KISALTMALARI[sutun],
                          bg=t["yuzey"], fg=t["metin_soluk"], width=4,
                          font=tema_modulu.yazi(9, kalin=True)).grid(
                              row=0, column=sutun, pady=(0, 4))




        ilk_gun_sutunu = date(self.yil, self.ay, 1).weekday()
        gun_sayisi = tarih_araclari.ayin_gun_sayisi(self.yil, self.ay)

        satir = 1
        sutun = ilk_gun_sutunu
        for gun in range(1, gun_sayisi + 1):
            gunun_tarihi = date(self.yil, self.ay, gun)
            secilebilir = True
            if self.en_erken is not None and gunun_tarihi < self.en_erken:
                secilebilir = False


            zemin = t["yuzey"]
            yazi_rengi = t["metin"]
            cerceve = t["yuzey"]
            if not secilebilir:
                yazi_rengi = t["kenar"]
            if gunun_tarihi == self.bugun:
                cerceve = t["altin"]
            if self.secili is not None and gunun_tarihi == self.secili:
                zemin = t["vurgu"]
                yazi_rengi = tema_modulu.BEYAZ

            kutu = tkinter.Label(self.izgara, text=str(gun), width=4, height=2,
                                 bg=zemin, fg=yazi_rengi,
                                 font=tema_modulu.yazi(10),
                                 highlightthickness=2,
                                 highlightbackground=cerceve)
            kutu.grid(row=satir, column=sutun, padx=1, pady=1)

            if secilebilir:
                kutu.configure(cursor="hand2")


                kutu.bind("<Button-1>",
                          lambda olay, g=gunun_tarihi: self._gun_secildi(g))


            sutun = sutun + 1
            if sutun == 7:
                sutun = 0
                satir = satir + 1

    def _onceki_ay(self):

        if self.ay == 1:
            self.ay = 12
            self.yil = self.yil - 1
        else:
            self.ay = self.ay - 1
        self._gunleri_ciz()

    def _sonraki_ay(self):

        if self.ay == 12:
            self.ay = 1
            self.yil = self.yil + 1
        else:
            self.ay = self.ay + 1
        self._gunleri_ciz()

    def _bugune_git(self):

        self.yil = self.bugun.year
        self.ay = self.bugun.month
        self._gunleri_ciz()

    def _gun_secildi(self, secilen_tarih):

        if self.secim_geri_cagri is not None:
            self.secim_geri_cagri(secilen_tarih)
        self.destroy()

    def _esc_basildi(self, olay):
        self.destroy()






class Bildirim:




















    RENKLER = {"basari": tema_modulu.YESIL, "hata": tema_modulu.KIRMIZI,
               "bilgi": tema_modulu.CANLI_MOR}
    BASLIKLAR = {"basari": "Başarılı", "hata": "Hata", "bilgi": "Bilgi"}

    def __init__(self, pencere):

        self.pencere = pencere
        self.cerceve = None
        self.zamanlayici = None

    def goster(self, mesaj, tur="basari", sure=3500):







        self.gizle()

        if tur not in self.RENKLER:
            tur = "bilgi"
        renk = self.RENKLER[tur]
        beyaz = tema_modulu.BEYAZ

        self.cerceve = tkinter.Frame(self.pencere, bg=renk)

        tkinter.Frame(self.cerceve, bg=tema_modulu.ALTIN, width=6).pack(
            side="left", fill="y")


        kapat = tkinter.Label(self.cerceve, text="×", bg=renk, fg=beyaz,
                              font=tema_modulu.yazi(14, kalin=True))
        kapat.pack(side="right", anchor="n", padx=(0, 10), pady=6)

        yazilar = tkinter.Frame(self.cerceve, bg=renk)
        yazilar.pack(side="left", padx=(14, 10), pady=10)
        baslik = tkinter.Label(yazilar, text=self.BASLIKLAR[tur], bg=renk,
                               fg=beyaz, anchor="w",
                               font=tema_modulu.yazi(10, kalin=True))
        baslik.pack(fill="x")

        metin = tkinter.Label(yazilar, text=mesaj, bg=renk, fg=beyaz,
                              font=tema_modulu.yazi(10), anchor="w",
                              justify="left", wraplength=380)
        metin.pack(fill="x")




        for parca in [self.cerceve, kapat, yazilar, baslik, metin]:
            parca.configure(cursor="hand2")
            parca.bind("<Button-1>", self._kapata_tiklandi)




        self.cerceve.place(relx=0.5, rely=1.0, anchor="s", y=-24)
        self.cerceve.lift()


        self.zamanlayici = self.pencere.after(sure, self.gizle)

    def gizle(self):

        if self.zamanlayici is not None:
            self.pencere.after_cancel(self.zamanlayici)
            self.zamanlayici = None
        if self.cerceve is not None:
            self.cerceve.destroy()
            self.cerceve = None

    def _kapata_tiklandi(self, olay):
        self.gizle()






def guzel_ust_sinir(en_buyuk, adim_sayisi=4):









    if en_buyuk <= 0:
        return adim_sayisi

    kaba_adim = en_buyuk / adim_sayisi


    buyukluk = 1
    while buyukluk * 10 <= kaba_adim:
        buyukluk = buyukluk * 10
    while buyukluk > kaba_adim:
        buyukluk = buyukluk / 10

    adim = buyukluk * 10
    for carpan in [1, 2, 2.5, 5, 10]:
        if carpan * buyukluk >= kaba_adim:
            adim = carpan * buyukluk
            break

    if en_buyuk >= 1 and adim < 1:
        adim = 1
    return adim * adim_sayisi


class GrafikTemeli(tkinter.Canvas):















    def __init__(self, ust, tema=None, baslik="", genislik=420, yukseklik=260,
                 zemin=None, para=False, birim=""):
        self.tema = _temayi_sec(tema)
        if zemin is None:
            zemin = self.tema["yuzey"]
        tkinter.Canvas.__init__(self, ust, width=genislik, height=yukseklik,
                                bg=zemin, highlightthickness=0, bd=0)
        self.baslik = baslik
        self.para = para
        self.birim = birim

        self.veriler = []


        self.bind("<Configure>", self._boyut_degisti)



    def veri_ayarla(self, veriler):







        self.veriler = self._listeye_cevir(veriler)
        self.ciz()

    def _listeye_cevir(self, veriler):

        sonuc = []
        if veriler is None:
            return sonuc
        if isinstance(veriler, dict):
            for anahtar in veriler:
                sonuc.append((str(anahtar), veriler[anahtar]))
            return sonuc
        sira = 1
        for eleman in veriler:
            if isinstance(eleman, (tuple, list)):
                sonuc.append((str(eleman[0]), eleman[1]))
            else:
                sonuc.append((str(sira), eleman))
            sira = sira + 1
        return sonuc

    def _bos_mu(self):

        toplam = 0
        for etiket, deger in self.veriler:
            toplam = toplam + deger
        return len(self.veriler) == 0 or toplam <= 0

    def _deger_metni(self, deger):

        if self.para:
            return para_yaz(round(deger))
        if deger == int(deger):
            metin = "{:,}".format(int(deger)).replace(",", ".")
        else:
            metin = ("%.1f" % deger).replace(".", ",")
        if self.birim == "%":
            return "%" + metin
        return metin + self.birim



    def _boyut_degisti(self, olay):
        self.ciz()

    def ciz(self):

        self.delete("all")
        t = self.tema

        genislik = self.winfo_width()
        yukseklik = self.winfo_height()
        if genislik <= 1:
            genislik = self.winfo_pixels(str(self["width"]))
        if yukseklik <= 1:
            yukseklik = self.winfo_pixels(str(self["height"]))


        ust_bosluk = 14
        if self.baslik != "":
            self.create_text(14, 12, text=self.baslik, anchor="nw",
                             fill=t["metin"],
                             font=tema_modulu.yazi(11, kalin=True))
            ust_bosluk = 46

        if self._bos_mu():
            self.create_text(genislik // 2, (yukseklik + ust_bosluk) // 2,
                             text="Henüz veri yok", fill=t["metin_soluk"],
                             font=tema_modulu.yazi(11, italik=True))
            return

        self._grafigi_ciz(genislik, yukseklik, ust_bosluk)

    def _grafigi_ciz(self, genislik, yukseklik, ust_bosluk):

        pass

    def _eksenleri_ciz(self, sol, ust, sag, alt, ust_sinir, adim_sayisi=4):






        t = self.tema
        for i in range(adim_sayisi + 1):
            deger = ust_sinir * i / adim_sayisi


            y = alt - (alt - ust) * i / adim_sayisi
            self.create_line(sol, y, sag, y, fill=t["kenar"])
            self.create_text(sol - 8, y, text=self._deger_metni(deger),
                             anchor="e", fill=t["metin_soluk"],
                             font=tema_modulu.yazi(8))

    def _sol_bosluk(self, ust_sinir):

        olcer = tkinter.font.Font(font=tema_modulu.yazi(8))
        return olcer.measure(self._deger_metni(ust_sinir)) + 22

    def _en_buyuk_deger(self):

        en_buyuk = 0
        for etiket, deger in self.veriler:
            if deger > en_buyuk:
                en_buyuk = deger
        return en_buyuk


class CubukGrafik(GrafikTemeli):






    def _grafigi_ciz(self, genislik, yukseklik, ust_bosluk):
        t = self.tema
        en_buyuk = self._en_buyuk_deger()
        ust_sinir = guzel_ust_sinir(en_buyuk)


        sol = self._sol_bosluk(ust_sinir)
        sag = genislik - 16
        ust = ust_bosluk + 14
        alt = yukseklik - 34
        self._eksenleri_ciz(sol, ust, sag, alt, ust_sinir)


        adet = len(self.veriler)
        dilim = (sag - sol) / adet
        kalinlik = dilim * 0.58
        if kalinlik > 54:
            kalinlik = 54

        olcer = tkinter.font.Font(font=tema_modulu.yazi(8, kalin=True))
        sira = 0
        for etiket, deger in self.veriler:
            orta_x = sol + dilim * sira + dilim / 2


            boy = (alt - ust) * deger / ust_sinir
            en_yuksek = (deger == en_buyuk)
            if en_yuksek:
                renk = t["eylem"]
            else:
                renk = t["grafik_renkleri"][0]

            if deger > 0:
                self.create_rectangle(orta_x - kalinlik / 2, alt - boy,
                                      orta_x + kalinlik / 2, alt,
                                      fill=renk, outline=renk)


                metin = self._deger_metni(deger)
                if olcer.measure(metin) < dilim - 4 or en_yuksek:
                    self.create_text(orta_x, alt - boy - 9, text=metin,
                                     fill=t["metin"],
                                     font=tema_modulu.yazi(8, kalin=True))


            self.create_text(orta_x, alt + 14, text=etiket,
                             fill=t["metin_soluk"], font=tema_modulu.yazi(8))
            sira = sira + 1


        self.create_line(sol, alt, sag, alt, fill=t["metin_soluk"])


class CizgiGrafik(GrafikTemeli):







    def __init__(self, ust, tema=None, baslik="", genislik=420, yukseklik=260,
                 zemin=None, para=False, birim="", ust_sinir=None):
        GrafikTemeli.__init__(self, ust, tema, baslik, genislik, yukseklik,
                              zemin, para, birim)
        self.sabit_ust_sinir = ust_sinir

    def _bos_mu(self):


        return len(self.veriler) == 0

    def _grafigi_ciz(self, genislik, yukseklik, ust_bosluk):
        t = self.tema
        if self.sabit_ust_sinir is not None:
            ust_sinir = self.sabit_ust_sinir
        else:
            ust_sinir = guzel_ust_sinir(self._en_buyuk_deger())

        sol = self._sol_bosluk(ust_sinir)
        sag = genislik - 22
        ust = ust_bosluk + 14
        alt = yukseklik - 34
        self._eksenleri_ciz(sol, ust, sag, alt, ust_sinir)
        self.create_line(sol, alt, sag, alt, fill=t["metin_soluk"])


        adet = len(self.veriler)
        if adet > 1:
            aralik = (sag - sol) / (adet - 1)
        else:
            aralik = 0


        noktalar = []
        sira = 0
        for etiket, deger in self.veriler:
            if adet > 1:
                x = sol + aralik * sira
            else:
                x = (sol + sag) / 2
            y = alt - (alt - ust) * deger / ust_sinir
            noktalar.append((x, y))
            sira = sira + 1



        cizgi_rengi = t["grafik_renkleri"][0]
        if adet > 1:
            koordinatlar = []
            for x, y in noktalar:
                koordinatlar.append(x)
                koordinatlar.append(y)
            self.create_line(koordinatlar, fill=cizgi_rengi, width=3)



        sigabilen = int((sag - sol) / 52)
        if sigabilen < 1:
            sigabilen = 1
        atlama = 1
        while adet / atlama > sigabilen:
            atlama = atlama + 1

        sira = 0
        for etiket, deger in self.veriler:
            x, y = noktalar[sira]

            self.create_oval(x - 4, y - 4, x + 4, y + 4, fill=self["bg"],
                             outline=cizgi_rengi, width=2)
            if sira % atlama == 0:
                self.create_text(x, alt + 14, text=etiket,
                                 fill=t["metin_soluk"], font=tema_modulu.yazi(8))

                if adet <= 16:
                    self.create_text(x, y - 13, text=self._deger_metni(deger),
                                     fill=t["metin"],
                                     font=tema_modulu.yazi(8, kalin=True))
            sira = sira + 1


class HalkaGrafik(GrafikTemeli):









    def __init__(self, ust, tema=None, baslik="", genislik=420, yukseklik=260,
                 zemin=None, para=False, birim="", orta_etiket="Toplam"):
        GrafikTemeli.__init__(self, ust, tema, baslik, genislik, yukseklik,
                              zemin, para, birim)
        self.orta_etiket = orta_etiket

    def _grafigi_ciz(self, genislik, yukseklik, ust_bosluk):
        t = self.tema
        renkler = t["grafik_renkleri"]

        toplam = 0
        for etiket, deger in self.veriler:
            toplam = toplam + deger



        cap = yukseklik - ust_bosluk - 30
        if cap > genislik * 0.42:
            cap = genislik * 0.42
        kalinlik = cap * 0.2
        sol = 22 + kalinlik / 2
        ust = ust_bosluk + (yukseklik - ust_bosluk - cap) / 2
        kutu = (sol, ust, sol + cap, ust + cap)





        baslangic = 90
        sira = 0
        for etiket, deger in self.veriler:
            if deger > 0:
                aci = 360 * deger / toplam

                if aci >= 360:
                    aci = 359.9
                renk = renkler[sira % len(renkler)]
                self.create_arc(kutu, start=baslangic, extent=-aci,
                                style="arc", outline=renk, width=kalinlik)
                baslangic = baslangic - aci
            sira = sira + 1


        orta_x = sol + cap / 2
        orta_y = ust + cap / 2
        self.create_text(orta_x, orta_y - 8, text=self._deger_metni(toplam),
                         fill=t["metin"], font=tema_modulu.yazi(12, kalin=True))
        self.create_text(orta_x, orta_y + 12, text=self.orta_etiket,
                         fill=t["metin_soluk"], font=tema_modulu.yazi(8))


        liste_x = sol + cap + kalinlik / 2 + 26
        satir_yuksekligi = 30
        liste_y = orta_y - (len(self.veriler) * satir_yuksekligi) / 2 + 6
        sira = 0
        for etiket, deger in self.veriler:
            renk = renkler[sira % len(renkler)]
            y = liste_y + sira * satir_yuksekligi
            self.create_rectangle(liste_x, y, liste_x + 12, y + 12,
                                  fill=renk, outline=renk)
            self.create_text(liste_x + 20, y - 2, text=etiket, anchor="nw",
                             fill=t["metin"], font=tema_modulu.yazi(9, kalin=True))
            yuzde = 100 * deger / toplam
            alt_yazi = self._deger_metni(deger) + "  ·  " + yuzde_yaz(round(yuzde, 1))
            self.create_text(liste_x + 20, y + 12, text=alt_yazi, anchor="nw",
                             fill=t["metin_soluk"], font=tema_modulu.yazi(8))
            sira = sira + 1






class KaydirmaliCerceve(tkinter.Frame):











    def __init__(self, ust, tema=None, zemin=None):
        self.tema = _temayi_sec(tema)
        self.zemin = _zemini_sec(ust, zemin, self.tema)
        tkinter.Frame.__init__(self, ust, bg=self.zemin)

        self.tuval = tkinter.Canvas(self, bg=self.zemin, highlightthickness=0,
                                    bd=0)
        self.cubuk = ttk.Scrollbar(
            self, orient="vertical", command=self.tuval.yview,
            style=tema_modulu.stil_adi(self.tema, "Vertical.TScrollbar"))
        self.tuval.configure(yscrollcommand=self.cubuk.set)
        self.cubuk.pack(side="right", fill="y")
        self.tuval.pack(side="left", fill="both", expand=True)



        self.icerik = tkinter.Frame(self.tuval, bg=self.zemin)
        self.pencere_no = self.tuval.create_window(0, 0, window=self.icerik,
                                                   anchor="nw")

        self.icerik.bind("<Configure>", self._icerik_degisti)
        self.tuval.bind("<Configure>", self._tuval_degisti)




        self.bind_all("<MouseWheel>", self._tekerlek_dondu, add="+")

    def _icerik_degisti(self, olay):


        self.tuval.configure(scrollregion=self.tuval.bbox("all"))

    def _tuval_degisti(self, olay):

        self.tuval.itemconfigure(self.pencere_no, width=olay.width)

    def _fare_ustunde_mi(self):

        fare_x, fare_y = self.winfo_pointerxy()
        sol = self.winfo_rootx()
        ust = self.winfo_rooty()
        sag = sol + self.winfo_width()
        alt = ust + self.winfo_height()
        return sol <= fare_x < sag and ust <= fare_y < alt

    def _tekerlek_dondu(self, olay):

        if not self.winfo_exists() or not self.winfo_viewable():
            return
        if not self._fare_ustunde_mi():
            return


        if not isinstance(olay.widget, str):
            if olay.widget.winfo_class() in ["Treeview", "Listbox", "Text"]:
                return

        if self.icerik.winfo_height() <= self.tuval.winfo_height():
            return


        self.tuval.yview_scroll(int(-olay.delta / 120), "units")

    def basa_don(self):






        self.tuval.yview_moveto(0)
