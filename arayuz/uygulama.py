































import sqlite3
import tkinter
import traceback
from tkinter import ttk, messagebox

from arayuz import tema
from arayuz import bilesenler
from arayuz.ana_sayfa import AnaSayfa
from arayuz.musteri_paneli import MusteriPaneli
from arayuz.yonetici_girisi import YoneticiGirisi
from arayuz.yonetici_paneli import YoneticiPaneli
from otel.hatalar import OtelHatasi
from otel.hesaplar import Hesaplar
from otel.istatistik import Raporlar
from otel.otel_servisi import Otel

PENCERE_BASLIGI = "Beka Otel — Rezervasyon Sistemi"
BASLANGIC_GENISLIK = 1280
BASLANGIC_YUKSEKLIK = 800


EKRAN_PAYI = 80



EN_AZ_GENISLIK = 1100
EN_AZ_YUKSEKLIK = 700


class Uygulama(tkinter.Tk):











    def __init__(self, depo=None):




        tkinter.Tk.__init__(self)

        self.otel = None
        self.raporlar = None
        self.yonetici_oturumu_acik = False

        self.hesaplar = None
        self.uye = None
        self.acik_biletler = set()
        self.aktif_sayfa = None
        self.sayfalar = {}
        self._depo = depo
        self._hata_kutusu_acik = False

        self._pencereyi_kur()

        tema.temayi_kur(self)

        self.bildirim = bilesenler.Bildirim(self)


        self._tasiyiciyi_kur()



        if self._veriyi_yukle():
            self._sayfalari_kur()
            self.sayfa_goster("ana")





    def _pencereyi_kur(self):

        self.title(PENCERE_BASLIGI)
        self.configure(bg=tema.KREM)





        ekran_genislik = self.winfo_screenwidth()
        ekran_yukseklik = self.winfo_screenheight()
        kullanilabilir_yukseklik = ekran_yukseklik - EKRAN_PAYI
        genislik = BASLANGIC_GENISLIK
        yukseklik = BASLANGIC_YUKSEKLIK
        if genislik > ekran_genislik - 40:
            genislik = ekran_genislik - 40
        if yukseklik > kullanilabilir_yukseklik:
            yukseklik = kullanilabilir_yukseklik





        x = (ekran_genislik - genislik) // 2
        y = (kullanilabilir_yukseklik - yukseklik) // 2
        if x < 0:
            x = 0
        if y < 0:
            y = 0

        self.geometry(str(genislik) + "x" + str(yukseklik)
                      + "+" + str(x) + "+" + str(y))




        en_az_genislik = EN_AZ_GENISLIK
        en_az_yukseklik = EN_AZ_YUKSEKLIK
        if en_az_genislik > genislik:
            en_az_genislik = genislik
        if en_az_yukseklik > yukseklik:
            en_az_yukseklik = yukseklik
        self.minsize(en_az_genislik, en_az_yukseklik)


        self.protocol("WM_DELETE_WINDOW", self.kapat)

    def _tasiyiciyi_kur(self):













        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.dis_tuval = tkinter.Canvas(self, bg=tema.KREM,
                                        highlightthickness=0, bd=0)
        self.dis_tuval.grid(row=0, column=0, sticky="nsew")


        cubuk_stili = tema.stil_adi(tema.MUSTERI_TEMA, "Vertical.TScrollbar")
        self.dikey_cubuk = ttk.Scrollbar(self, orient="vertical",
                                         command=self.dis_tuval.yview,
                                         style=cubuk_stili)
        cubuk_stili = tema.stil_adi(tema.MUSTERI_TEMA, "Horizontal.TScrollbar")
        self.yatay_cubuk = ttk.Scrollbar(self, orient="horizontal",
                                         command=self.dis_tuval.xview,
                                         style=cubuk_stili)
        self.dis_tuval.configure(yscrollcommand=self.dikey_cubuk.set,
                                 xscrollcommand=self.yatay_cubuk.set)



        self.tasiyici = tkinter.Frame(self.dis_tuval, bg=tema.KREM)
        self.tasiyici_no = self.dis_tuval.create_window(
            0, 0, window=self.tasiyici, anchor="nw")



        self.dis_tuval.bind("<Configure>", self._alan_degisti)

    def _alan_degisti(self, olay):






        genislik = olay.width
        yukseklik = olay.height
        dar = genislik < EN_AZ_GENISLIK
        kisa = yukseklik < EN_AZ_YUKSEKLIK
        if dar:
            genislik = EN_AZ_GENISLIK
        if kisa:
            yukseklik = EN_AZ_YUKSEKLIK

        self.dis_tuval.itemconfigure(self.tasiyici_no, width=genislik,
                                     height=yukseklik)

        self.dis_tuval.configure(scrollregion=(0, 0, genislik, yukseklik))



        if kisa:
            self.dikey_cubuk.grid(row=0, column=1, sticky="ns")
        else:
            self.dikey_cubuk.grid_remove()
        if dar:
            self.yatay_cubuk.grid(row=1, column=0, sticky="ew")
        else:
            self.yatay_cubuk.grid_remove()





    def _veriyi_yukle(self):






        try:
            self.otel = Otel(self._depo)
            self.raporlar = Raporlar(self.otel)
            self.hesaplar = Hesaplar(self.otel.depo.klasor)
        except (OtelHatasi, OSError, ValueError, KeyError, TypeError, sqlite3.Error) as hata:
            self.otel = None
            self.raporlar = None
            self.hesaplar = None
            if isinstance(hata, OtelHatasi):
                ayrinti = hata.mesaj
            else:
                ayrinti = str(hata)
            self._yukleme_hatasi_ekrani(ayrinti)
            messagebox.showerror(
                "Veriler Yüklenemedi",
                "Otel verileri yüklenirken bir sorun oluştu.\n\n" + ayrinti)
            return False

        self.otel.depo.gunluge_yaz("Program açıldı.")
        return True

    def _yukleme_hatasi_ekrani(self, ayrinti):





        self._tasiyiciyi_bosalt()
        t = tema.MUSTERI_TEMA
        kutu = tkinter.Frame(self.tasiyici, bg=t["zemin"])
        kutu.pack(expand=True)

        tkinter.Label(kutu, text="Veriler yüklenemedi", bg=t["zemin"],
                      fg=t["ana"], font=tema.yazi(24, kalin=True)).pack()
        tkinter.Label(kutu, text=ayrinti, bg=t["zemin"], fg=t["metin_soluk"],
                      font=tema.yazi(11), wraplength=620,
                      justify="center").pack(pady=(10, 24))

        butonlar = tkinter.Frame(kutu, bg=t["zemin"])
        butonlar.pack()
        bilesenler.YuvarlakButon(butonlar, "Yeniden Dene", tema=t,
                                 command=self._yeniden_yukle).pack(side="left")
        bilesenler.YuvarlakButon(butonlar, "Programı Kapat", tur="hayalet",
                                 tema=t, command=self.kapat).pack(
                                     side="left", padx=(12, 0))

    def _yeniden_yukle(self):

        if self._veriyi_yukle():
            self._tasiyiciyi_bosalt()
            self._sayfalari_kur()
            self.sayfa_goster("ana")

    def _tasiyiciyi_bosalt(self):

        for eski in self.tasiyici.winfo_children():
            eski.destroy()





    def _sayfalari_kur(self):






        self.sayfalar = {
            "ana": AnaSayfa(self.tasiyici, self),
            "musteri": MusteriPaneli(self.tasiyici, self),
            "yonetici_giris": YoneticiGirisi(self.tasiyici, self),
            "yonetici": YoneticiPaneli(self.tasiyici, self),
        }

    def sayfa_goster(self, ad):









        if ad == "yonetici" and not self.yonetici_oturumu_acik:
            ad = "yonetici_giris"

        elif ad == "yonetici_giris" and self.yonetici_oturumu_acik:
            ad = "yonetici"

        if ad not in self.sayfalar:
            return




        if self.aktif_sayfa is not None:

            self.bildirim.gizle()
            self.sayfalar[self.aktif_sayfa].pack_forget()
        sayfa = self.sayfalar[ad]
        sayfa.pack(fill="both", expand=True)
        self.aktif_sayfa = ad

        sayfa.focus_set()



        try:
            sayfa.sayfa_acildi()
        except OtelHatasi as hata:
            bilesenler.hata_goster("Hata", hata.mesaj)

    def uye_ayarla(self, posta):

        self.uye = posta
        self.acik_biletler = set()
        if "musteri" in self.sayfalar:
            self.sayfalar["musteri"].uye_degisti()

    def yonetici_cikis(self):





        self.yonetici_oturumu_acik = False
        self.otel.depo.gunluge_yaz("Yönetici oturumu kapatıldı.")
        self.sayfa_goster("ana")
        self.bildirim_goster("Yönetici oturumu kapatıldı.", "bilgi")





    def bildirim_goster(self, mesaj, tur="basari", sure=3500):





        self.bildirim.goster(mesaj, tur, sure)

    def report_callback_exception(self, hata_tipi, hata, iz):












        ayrinti = "".join(traceback.format_exception(hata_tipi, hata, iz))
        if self.otel is not None:
            self.otel.depo.gunluge_yaz("BEKLENMEYEN HATA:\n" + ayrinti)


        if isinstance(hata, OtelHatasi):
            mesaj = hata.mesaj
        else:
            mesaj = ("Beklenmeyen bir sorun oluştu, işlem tamamlanamadı.\n"
                     "Program çalışmaya devam ediyor; işlemi yeniden "
                     "deneyebilirsiniz.\n\nAyrıntı: " + str(hata))



        if self._hata_kutusu_acik:
            return
        self._hata_kutusu_acik = True
        try:
            messagebox.showerror("Beklenmeyen Hata", mesaj)
        except tkinter.TclError:

            pass
        self._hata_kutusu_acik = False

    def kapat(self):






        self.bildirim.gizle()
        if self.otel is not None:
            self.otel.depo.gunluge_yaz("Program kapatıldı.")

        self.destroy()
