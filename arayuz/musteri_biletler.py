























import tkinter
import tkinter.font

from arayuz import tema
from arayuz import bilesenler
from otel import tarih_araclari
from otel.modeller import DURUM_AKTIF, DURUM_IPTAL


GOVDE_AKTIF = tema.DERIN_MOR
GOVDE_UZERINDE = "#41108A"
GOVDE_IPTAL = "#4A3F5C"
GOVDE_BITTI = "#4B2A74"
ETIKET_RENGI = "#D9C6F2"
CIZGI_RENGI = "#5D3E8C"
KOCAN_ZEMIN = "#F1EADF"
KOCAN_CIZGI = "#B697BA"
KOCAN_SOLUK = "#6A5A82"


ROZET_RENKLERI = {
    DURUM_AKTIF: ("#E3F4EA", "#176342"),
    DURUM_IPTAL: ("#F6E1DC", "#92301E"),
}
ROZET_TAMAMLANDI = ("#ECE6F2", "#655470")


def _govde_rengi(durum):
    if durum == DURUM_IPTAL:
        return GOVDE_IPTAL
    if durum == DURUM_AKTIF:
        return GOVDE_AKTIF
    return GOVDE_BITTI


def _sigdir(metin, yazi_tipi, genislik):

    olcu = tkinter.font.Font(font=yazi_tipi)
    if olcu.measure(metin) <= genislik:
        return metin
    while metin and olcu.measure(metin + "…") > genislik:
        metin = metin[:-1]
    return metin + "…"


class _BiletTuvali(tkinter.Canvas):


    YUKSEKLIK = 130
    KOCAN = 150

    def __init__(self, ust, zemin):
        tkinter.Canvas.__init__(self, ust, height=self.YUKSEKLIK, bg=zemin,
                                highlightthickness=0, bd=0)
        self.zemin = zemin
        self.bind("<Configure>", lambda olay: self.ciz())

    def _iskelet(self, govde_rengi, odakli=False):




        g = max(self.winfo_width(), 300)
        y = self.YUKSEKLIK
        x = g - self.KOCAN
        if odakli:
            bilesenler.yuvarlak_dikdortgen(self, 1, 1, g - 1, y - 1, 16,
                                           "", tema.ALTIN, 2)
        bilesenler.yuvarlak_dikdortgen(self, 4, 4, g - 4, y - 4, 14,
                                       govde_rengi, govde_rengi)
        bilesenler.yuvarlak_dikdortgen(self, x, 4, g - 4, y - 4, 14,
                                       KOCAN_ZEMIN, KOCAN_ZEMIN)
        self.create_rectangle(x, 4, x + 16, y - 4, fill=KOCAN_ZEMIN,
                              outline=KOCAN_ZEMIN)
        r = 9
        for merkez in (4, y - 4):
            self.create_oval(x - r, merkez - r, x + r, merkez + r,
                             fill=self.zemin, outline=self.zemin)
        self.create_line(x, 18, x, y - 18, fill=KOCAN_CIZGI, dash=(4, 4),
                         width=2)
        return x

    def _rozet(self, sag, y, durum):

        zemin, yazi = ROZET_RENKLERI.get(durum, ROZET_TAMAMLANDI)
        yazi_tipi = tema.yazi(9, kalin=True)
        genislik = tkinter.font.Font(font=yazi_tipi).measure(durum) + 20
        bilesenler.yuvarlak_dikdortgen(self, sag - genislik, y - 11, sag, y + 11,
                                       11, zemin, zemin)
        self.create_text(sag - genislik / 2, y, text=durum, fill=yazi,
                         font=yazi_tipi)

    def _cift(self, x, y, baslik, deger, genislik, deger_boyutu=11):

        self.create_text(x, y, text=bilesenler.turkce_buyuk_harf(baslik),
                         anchor="w", fill=ETIKET_RENGI,
                         font=tema.yazi(8, kalin=True))
        yazi_tipi = tema.yazi(deger_boyutu, kalin=True)
        self.create_text(x, y + 21, text=_sigdir(str(deger), yazi_tipi, genislik),
                         anchor="w", fill=tema.KREM, font=yazi_tipi)

    def _plaka(self, cx, cy, oda_no, boyut, soluk=False):

        yazi_tipi = ("Georgia", boyut)
        metin = str(oda_no)
        en = tkinter.font.Font(font=yazi_tipi).measure(metin) / 2 + 12
        boy = boyut * 0.9 + 6
        zemin = GOVDE_IPTAL if soluk else tema.DERIN_MOR
        cerceve = "#8D7F9C" if soluk else tema.TURUNCU
        self.create_rectangle(cx - en, cy - boy, cx + en, cy + boy, fill=zemin,
                              outline=cerceve, width=2)
        self.create_text(cx, cy, text=metin, font=yazi_tipi,
                         fill=ETIKET_RENGI if soluk else tema.ALTIN)

    def _numara(self, x, y, numara, durum, boyut):

        bicim = "bold overstrike" if durum == DURUM_IPTAL else "bold"
        renk = tema.KREM if durum == DURUM_IPTAL else tema.ALTIN
        self.create_text(x, y, text=numara, anchor="w", fill=renk,
                         font=(tema.yazi_ailesi(), boyut, bicim))


class MiniBilet(_BiletTuvali):









    YUKSEKLIK = 132
    KOCAN = 150

    def __init__(self, ust, rezervasyon, oda, durum, komut, zemin):
        self.rezervasyon = rezervasyon
        self.oda = oda
        self.durum = durum
        self.komut = komut
        self.uzerinde = False
        _BiletTuvali.__init__(self, ust, zemin)
        self.configure(cursor="hand2", takefocus=1)
        self.bind("<Enter>", lambda olay: self._uzerinde(True))
        self.bind("<Leave>", lambda olay: self._uzerinde(False))
        self.bind("<ButtonRelease-1>", lambda olay: self.komut())
        self.bind("<Return>", lambda olay: self.komut())
        self.bind("<space>", lambda olay: self.komut())
        self.bind("<FocusIn>", lambda olay: self.ciz())
        self.bind("<FocusOut>", lambda olay: self.ciz())

    def _uzerinde(self, durum):
        self.uzerinde = durum
        self.ciz()

    def ciz(self):
        self.delete("all")
        r = self.rezervasyon
        govde = _govde_rengi(self.durum)
        if self.uzerinde and self.durum == DURUM_AKTIF:
            govde = GOVDE_UZERINDE
        odakli = self.focus_get() is self
        x = self._iskelet(govde, odakli)
        sol, sag = 26, x - 22
        self.create_text(sol, 26, text="REZERVASYON NUMARASI", anchor="w",
                         fill=ETIKET_RENGI, font=tema.yazi(8, kalin=True))
        self._rozet(sag, 26, self.durum)
        self._numara(sol, 54, r.rezervasyon_no, self.durum, 18)
        self.create_line(sol, 76, sag, 76, fill=CIZGI_RENGI)
        sutun = (sag - sol) / 4
        bilgiler = [
            ("Giriş", tarih_araclari.tarih_yaz(r.giris_tarihi)),
            ("Çıkış", tarih_araclari.tarih_yaz(r.cikis_tarihi)),
            ("Gece", r.gece_sayisi()),
            ("Oda tipi", self.oda.oda_tipi if self.oda else "Silinmiş oda"),
        ]
        for sira, (baslik, deger) in enumerate(bilgiler):
            self._cift(sol + sira * sutun, 94, baslik, deger, sutun - 10)


        cx = x + self.KOCAN / 2
        self.create_text(cx, 22, text="ODA", fill=KOCAN_SOLUK,
                         font=tema.yazi(8, kalin=True))
        self._plaka(cx, 58, r.oda_no, 20, soluk=self.durum == DURUM_IPTAL)
        self.create_text(cx, 102, text=bilesenler.para_yaz(r.toplam_ucret),
                         fill=tema.DERIN_MOR, font=("Georgia", 13))


class BuyukBilet(_BiletTuvali):


    YUKSEKLIK = 262
    KOCAN = 200

    def __init__(self, ust, zemin):
        self.rezervasyon = None
        self.oda = None
        self.durum = ""
        _BiletTuvali.__init__(self, ust, zemin)

    def goster(self, rezervasyon, oda, durum):
        self.rezervasyon = rezervasyon
        self.oda = oda
        self.durum = durum
        self.ciz()

    def ciz(self):
        self.delete("all")
        r = self.rezervasyon
        if r is None:
            return
        x = self._iskelet(_govde_rengi(self.durum))
        sol, sag = 30, x - 26
        self.create_text(sol, 30, text="REZERVASYON NUMARASI", anchor="w",
                         fill=ETIKET_RENGI, font=tema.yazi(8, kalin=True))
        self._rozet(sag, 30, self.durum)
        self._numara(sol, 64, r.rezervasyon_no, self.durum, 24)
        self.create_line(sol, 94, sag, 94, fill=CIZGI_RENGI)

        if self.oda is not None:
            oda_metni = str(self.oda.oda_no) + " · " + self.oda.oda_tipi
            kapasite = "En fazla " + str(self.oda.kapasite) + " kişi"
        else:
            oda_metni, kapasite = str(r.oda_no), "Oda kaydı silinmiş"
        satirlar = [
            [("Misafir", r.musteri.tam_ad()), ("Telefon", r.musteri.telefon),
             ("Kişi", str(r.kisi_sayisi) + " kişi")],
            [("Giriş", tarih_araclari.tarih_yaz(r.giris_tarihi)),
             ("Çıkış", tarih_araclari.tarih_yaz(r.cikis_tarihi)),
             ("Gece", str(r.gece_sayisi()) + " gece")],
            [("Oda", oda_metni), ("Oda özellikleri", kapasite),
             ("Durum", self.durum)],
        ]
        sutun = (sag - sol) / 3
        for satir_no, satir in enumerate(satirlar):
            for sira, (baslik, deger) in enumerate(satir):
                self._cift(sol + sira * sutun, 116 + satir_no * 50, baslik,
                           deger, sutun - 14, deger_boyutu=12)


        cx = x + self.KOCAN / 2
        self.create_text(cx, 30, text="ODA", fill=KOCAN_SOLUK,
                         font=tema.yazi(8, kalin=True))
        self._plaka(cx, 80, r.oda_no, 30, soluk=self.durum == DURUM_IPTAL)
        self.create_text(cx, 160, text="TOPLAM ÜCRET", fill=KOCAN_SOLUK,
                         font=tema.yazi(8, kalin=True))
        self.create_text(cx, 192, text=bilesenler.para_yaz(r.toplam_ucret),
                         fill=tema.DERIN_MOR, font=("Georgia", 20))
        if r.olusturma_zamani:
            self.create_text(cx, 232, text="Kayıt: " + r.olusturma_zamani,
                             fill=KOCAN_SOLUK, font=tema.yazi(8))
