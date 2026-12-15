






























import tkinter
from tkinter import ttk, filedialog

from arayuz import tema
from arayuz import bilesenler
from arayuz.yonetici_ortak import YoneticiBolumu
from otel import tarih_araclari
from otel.hatalar import OtelHatasi


DOLULUK_GUN_SAYISI = 14


class RaporlarBolumu(YoneticiBolumu):


    def __init__(self, ust, panel):
        YoneticiBolumu.__init__(
            self, ust, panel, "Gelir ve İstatistik",
            "Gelir, rezervasyon istatistikleri ve doluluk; iptaller gelire dahil değildir")
        t = self.t


        bilesenler.YuvarlakButon(
            self.arac_cubugu, "Gelir Raporu (CSV)", tema=t, yukseklik=38,
            command=self.gelir_raporunu_disa_aktar).pack(
                side="right", pady=(8, 0))
        bilesenler.YuvarlakButon(
            self.arac_cubugu, "Rezervasyon Listesi (CSV)", tur="ikincil",
            tema=t, yukseklik=38,
            command=self.rezervasyonlari_disa_aktar).pack(
                side="right", padx=(0, 6), pady=(8, 0))


        self.kaydirma = bilesenler.KaydirmaliCerceve(self.govde, tema=t)
        self.kaydirma.pack(fill="both", expand=True)
        alan = self.kaydirma.icerik

        self._kartlari_kur(alan)
        self._gelir_grafiklerini_kur(alan)
        self._doluluk_grafigini_kur(alan)





    def _kartlari_kur(self, alan):

        t = self.t
        cerceve = tkinter.Frame(alan, bg=t["zemin"])
        cerceve.pack(fill="x")

        tanimlar = [
            ("toplam_rezervasyon", "Toplam Rezervasyon", t["altin"]),
            ("aktif_rezervasyon", "Aktif", t["basari"]),
            ("iptal_rezervasyon", "İptal Edilen", t["hata"]),
            ("tamamlanan_rezervasyon", "Tamamlanan", "#B463F0"),
            ("toplam_gelir", "Toplam Gelir", t["altin"]),
            ("en_cok_tip", "En Çok Tercih Edilen", t["eylem"]),
            ("en_cok_oda", "En Çok Rezerve Edilen", t["eylem"]),
            ("ortalama", "Ortalama Konaklama", "#B463F0"),
        ]

        self.kartlar = self.kart_izgarasi_kur(cerceve, tanimlar)



        for anahtar in ["toplam_gelir", "en_cok_tip", "en_cok_oda", "ortalama"]:
            self.kartlar[anahtar].deger_etiketi.configure(
                font=tema.yazi(17, kalin=True), pady=7)

    def _gelir_grafiklerini_kur(self, alan):


        t = self.t
        satir = tkinter.Frame(alan, bg=t["zemin"])
        satir.pack(fill="x", pady=(2, 12))
        satir.columnconfigure(0, weight=1)


        self.aylik_karti = bilesenler.Kart(satir, baslik="Aylık Gelir", tema=t,
                                           alt_baslik="", dolgu=14)
        self.aylik_karti.grid(row=0, column=0, sticky="nsew", padx=(0, 12))


        tip_satiri = tkinter.Frame(alan, bg=t["zemin"])
        tip_satiri.pack(fill="x", pady=(0, 12))
        tip_satiri.columnconfigure(0, weight=1, uniform="tip")
        tip_satiri.columnconfigure(1, weight=1, uniform="tip")
        yil_satiri = tkinter.Frame(self.aylik_karti.govde, bg=t["yuzey"])
        yil_satiri.pack(fill="x")
        tkinter.Label(yil_satiri, text="Yıl", bg=t["yuzey"], fg=t["metin_soluk"],
                      font=tema.yazi(9, kalin=True)).pack(side="left")

        self.yil_secimi = ttk.Combobox(
            yil_satiri, values=[], width=7, state="readonly",
            font=tema.yazi(10), style=tema.stil_adi(t, "TCombobox"))
        self.yil_secimi.pack(side="left", padx=(8, 0))
        self.yil_secimi.bind("<<ComboboxSelected>>", self._yil_degisti)
        self.aylik_grafik = bilesenler.CubukGrafik(
            self.aylik_karti.govde, tema=t, genislik=380, yukseklik=220,
            para=True)
        self.aylik_grafik.pack(fill="x", pady=(4, 0))


        tip_karti = bilesenler.Kart(tip_satiri, baslik="Oda Tipine Göre Gelir",
                                    tema=t, dolgu=14)
        tip_karti.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self.tip_grafik = bilesenler.HalkaGrafik(
            tip_karti.govde, tema=t, genislik=300, yukseklik=250, para=True)
        self.tip_grafik.pack(fill="both", expand=True)


        adet_karti = bilesenler.Kart(tip_satiri, baslik="Oda Tipine Göre Rezervasyon",
                                     tema=t, dolgu=14)
        adet_karti.grid(row=0, column=1, sticky="nsew", padx=(0, 12))
        self.adet_grafik = bilesenler.HalkaGrafik(
            adet_karti.govde, tema=t, genislik=300, yukseklik=250,
            orta_etiket="Rezervasyon")
        self.adet_grafik.pack(fill="both", expand=True)

    def _doluluk_grafigini_kur(self, alan):

        t = self.t
        kart = bilesenler.Kart(
            alan, baslik="Önümüzdeki " + str(DOLULUK_GUN_SAYISI)
            + " Günün Doluluk Oranı", tema=t,
            alt_baslik="bugünden başlayarak, gün gün", dolgu=14)
        kart.pack(fill="x", padx=(0, 12), pady=(0, 12))

        self.doluluk_grafik = bilesenler.CizgiGrafik(
            kart.govde, tema=t, genislik=600, yukseklik=210, birim="%",
            ust_sinir=100)
        self.doluluk_grafik.pack(fill="x")





    def yenile(self):

        ozet = self.raporlar.ozet()


        self.kartlar["toplam_rezervasyon"].guncelle(
            ozet["toplam_rezervasyon"], "aktif + iptal + tamamlanan")
        self.kartlar["aktif_rezervasyon"].guncelle(
            ozet["aktif_rezervasyon"], "konaklaması bitmemiş")
        self.kartlar["iptal_rezervasyon"].guncelle(
            ozet["iptal_rezervasyon"], "gelire dahil değil")
        self.kartlar["tamamlanan_rezervasyon"].guncelle(
            ozet["tamamlanan_rezervasyon"], "çıkışı yapılmış")
        self.kartlar["toplam_gelir"].guncelle(
            bilesenler.para_yaz(ozet["toplam_gelir"]), "iptaller hariç")


        en_cok_tip = self.raporlar.en_cok_tercih_edilen_oda_tipi()
        if en_cok_tip is None:
            self.kartlar["en_cok_tip"].guncelle("—", "henüz rezervasyon yok")
        else:
            adet = self.raporlar.oda_tipine_gore_rezervasyon()[en_cok_tip]
            self.kartlar["en_cok_tip"].guncelle(
                en_cok_tip, "oda tipi  ·  " + str(adet) + " rezervasyon")

        en_cok_oda = self.raporlar.en_cok_rezerve_edilen_oda()
        if en_cok_oda is None:
            self.kartlar["en_cok_oda"].guncelle("—", "henüz rezervasyon yok")
        else:

            self.kartlar["en_cok_oda"].guncelle("Oda " + str(en_cok_oda),
                                                "en çok rezervasyon alan")

        ortalama = self.raporlar.ortalama_konaklama_suresi()

        self.kartlar["ortalama"].guncelle(
            str(ortalama).replace(".", ",") + " gece", "rezervasyon başına")


        self._yil_listesini_guncelle()
        self._aylik_grafigi_ciz()
        self.tip_grafik.veri_ayarla(self.raporlar.oda_tipine_gore_gelir())
        self.adet_grafik.veri_ayarla(
            self.raporlar.oda_tipine_gore_rezervasyon())

        seri = self.raporlar.doluluk_serisi(self.otel.bugun(),
                                            DOLULUK_GUN_SAYISI)
        noktalar = []
        for gun in seri:

            etiket = tarih_araclari.tarih_yaz(gun["tarih"])[:5]
            noktalar.append((etiket, gun["oran"]))
        self.doluluk_grafik.veri_ayarla(noktalar)



    def _yil_listesini_guncelle(self):





        bu_yil = self.otel.bugun().year
        yillar = [bu_yil]
        for rezervasyon in self.otel.rezervasyonlar:
            for yil in [rezervasyon.giris_tarihi.year,
                        rezervasyon.cikis_tarihi.year]:
                if yil not in yillar:
                    yillar.append(yil)
        yillar.sort()


        yil_metinleri = []
        for yil in yillar:
            yil_metinleri.append(str(yil))
        self.yil_secimi.configure(values=yil_metinleri)
        if self.yil_secimi.get() not in yil_metinleri:
            self.yil_secimi.set(str(bu_yil))

    def _aylik_grafigi_ciz(self):

        yil = int(self.yil_secimi.get())
        gelirler = self.raporlar.aylik_gelir(yil)

        veriler = []
        yil_toplami = 0
        for ay in range(1, 13):

            etiket = tarih_araclari.ay_adi(ay)[:3]
            veriler.append((etiket, gelirler[ay - 1]))
            yil_toplami = yil_toplami + gelirler[ay - 1]
        self.aylik_grafik.veri_ayarla(veriler)
        self.aylik_karti.baslik_ayarla(
            "Aylık Gelir",
            str(yil) + " toplamı: " + bilesenler.para_yaz(yil_toplami))

    def _yil_degisti(self, olay):

        self.yil_secimi.selection_clear()
        self._aylik_grafigi_ciz()





    def _dosya_yolu_sor(self, baslik, onerilen_ad):




        yol = filedialog.asksaveasfilename(
            parent=self.winfo_toplevel(), title=baslik,
            initialfile=onerilen_ad, defaultextension=".csv",
            filetypes=[("CSV dosyası", "*.csv"), ("Tüm dosyalar", "*.*")])

        if not yol:
            return ""
        return yol

    def _csv_yaz(self, yol, basliklar, satirlar, aciklama):






        try:
            self.otel.depo.csv_disa_aktar(yol, basliklar, satirlar)
        except OtelHatasi as hata:
            self.hata_bildir("Dışa Aktarılamadı", hata)
            return
        self.basari_bildir(aciklama + " kaydedildi: " + yol)

    def rezervasyonlari_disa_aktar(self):

        yol = self._dosya_yolu_sor("Rezervasyon Listesini Kaydet",
                                   "rezervasyon_listesi.csv")
        if yol == "":
            return


        basliklar, satirlar = self.raporlar.rezervasyon_listesi_satirlari()
        self._csv_yaz(yol, basliklar, satirlar, "Rezervasyon listesi")

    def gelir_raporunu_disa_aktar(self):

        yol = self._dosya_yolu_sor("Gelir Raporunu Kaydet", "gelir_raporu.csv")
        if yol == "":
            return

        basliklar, satirlar = self.raporlar.gelir_raporu_satirlari()
        self._csv_yaz(yol, basliklar, satirlar, "Gelir raporu")
