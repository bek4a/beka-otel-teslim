





















import tkinter

from arayuz import tema
from arayuz import bilesenler
from arayuz.yonetici_ortak import YoneticiBolumu, durum_etiketi
from otel import tarih_araclari
from otel.hatalar import OtelHatasi
from otel.modeller import DURUM_IPTAL


class MusterilerBolumu(YoneticiBolumu):


    def __init__(self, ust, panel):
        YoneticiBolumu.__init__(
            self, ust, panel, "Müşteriler",
            "Rezervasyon yapmış müşteriler ve konaklama geçmişleri")
        t = self.t


        arama_satiri = tkinter.Frame(self.govde, bg=t["zemin"])
        arama_satiri.pack(fill="x")
        self.arama = bilesenler.EtiketliGiris(
            arama_satiri, "Ara (ad, soyad, telefon, rezervasyon no, oda no)",
            tema=t, genislik=36)
        self.arama.pack(side="left")

        self.arama.giris.bind("<KeyRelease>", self._arama_degisti)
        self.sayi_etiketi = tkinter.Label(arama_satiri, text="", bg=t["zemin"],
                                          fg=t["metin_soluk"],
                                          font=tema.yazi(10))
        self.sayi_etiketi.pack(side="right", anchor="s", pady=(0, 24))




        self.gecmis_karti = bilesenler.Kart(
            self.govde, baslik="Müşteri Geçmişi", tema=t,
            alt_baslik="Geçmişini görmek için yukarıdan bir müşteri seçin",
            dolgu=14)
        self.gecmis_karti.pack(side="bottom", fill="x", pady=(12, 0))
        gecmis_sutunlari = [
            {"ad": "no", "baslik": "Rezervasyon No", "genislik": 130},
            {"ad": "oda", "baslik": "Oda No", "genislik": 70, "hiza": "center"},
            {"ad": "giris", "baslik": "Giriş", "genislik": 100, "hiza": "center"},
            {"ad": "cikis", "baslik": "Çıkış", "genislik": 100, "hiza": "center"},
            {"ad": "gece", "baslik": "Gece", "genislik": 60, "hiza": "center"},
            {"ad": "ucret", "baslik": "Ücret", "genislik": 110, "hiza": "e"},
            {"ad": "durum", "baslik": "Durum", "genislik": 110, "hiza": "center"},
        ]
        self.gecmis_tablosu = bilesenler.Tablo(
            self.gecmis_karti.govde, gecmis_sutunlari, tema=t, yukseklik=3,
            bos_mesaj="Müşteri seçilmedi.")
        self.gecmis_tablosu.pack(fill="x")


        sutunlar = [
            {"ad": "ad", "baslik": "Ad", "genislik": 100},
            {"ad": "soyad", "baslik": "Soyad", "genislik": 100},
            {"ad": "telefon", "baslik": "Telefon", "genislik": 110},
            {"ad": "no", "baslik": "Rezervasyon No", "genislik": 124},
            {"ad": "oda", "baslik": "Oda No", "genislik": 64, "hiza": "center"},
            {"ad": "giris", "baslik": "Giriş", "genislik": 92, "hiza": "center"},
            {"ad": "cikis", "baslik": "Çıkış", "genislik": 92, "hiza": "center"},
            {"ad": "durum", "baslik": "Durum", "genislik": 96, "hiza": "center"},
        ]
        self.tablo = bilesenler.Tablo(
            self.govde, sutunlar, tema=t, yukseklik=6,
            secim_geri_cagri=self.satir_secildi,
            bos_mesaj="Bu ölçütlere uyan müşteri kaydı yok.")
        self.tablo.pack(fill="both", expand=True)





    def yenile(self):

        try:
            kayitlar = self.otel.musterileri_listele(self.arama.deger())
        except OtelHatasi as hata:
            self.hata_bildir("Liste Alınamadı", hata)
            return

        satirlar = []
        etiketler = []
        for kayit in kayitlar:


            satirlar.append((kayit["ad"], kayit["soyad"], kayit["telefon"],
                             kayit["rezervasyon_no"], kayit["oda_no"],
                             kayit["giris"], kayit["cikis"], kayit["durum"]))
            etiketler.append(durum_etiketi(kayit["durum"]))
        self.tablo.doldur(satirlar, etiketler)

        self.sayi_etiketi.configure(
            text=str(len(satirlar)) + " kayıt  ·  "
            + str(self.otel.benzersiz_musteri_sayisi()) + " farklı müşteri")


        self.gecmis_tablosu.temizle()
        self.gecmis_karti.baslik_ayarla(
            "Müşteri Geçmişi", "Geçmişini görmek için yukarıdan bir müşteri seçin")

    def _arama_degisti(self, olay):
        self.yenile()





    def satir_secildi(self, satir):




        self.gecmisi_goster(satir[0] + " " + satir[1], satir[2])

    def gecmisi_goster(self, ad_soyad, telefon):







        try:
            gecmis = self.otel.musteri_gecmisi(telefon)
        except OtelHatasi as hata:
            self.hata_bildir("Geçmiş Alınamadı", hata)
            return

        bugun = self.otel.bugun()
        satirlar = []
        etiketler = []
        toplam_harcama = 0
        for rezervasyon in gecmis:
            durum = rezervasyon.gorunen_durum(bugun)
            satirlar.append((
                rezervasyon.rezervasyon_no, rezervasyon.oda_no,
                tarih_araclari.tarih_yaz(rezervasyon.giris_tarihi),
                tarih_araclari.tarih_yaz(rezervasyon.cikis_tarihi),
                rezervasyon.gece_sayisi(),
                bilesenler.para_yaz(rezervasyon.toplam_ucret), durum))
            etiketler.append(durum_etiketi(durum))
            if durum != DURUM_IPTAL:
                toplam_harcama = toplam_harcama + rezervasyon.toplam_ucret
        self.gecmis_tablosu.doldur(satirlar, etiketler)

        self.gecmis_karti.baslik_ayarla(
            ad_soyad,
            telefon + "  ·  " + str(len(satirlar)) + " rezervasyon  ·  "
            "toplam harcama " + bilesenler.para_yaz(toplam_harcama))
