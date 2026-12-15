



























from otel import tarih_araclari


ODA_TIPLERI = ["Tek Kişilik", "Çift Kişilik", "Aile Odası", "Suit"]




DURUM_AKTIF = "Aktif"
DURUM_IPTAL = "İptal"
DURUM_TAMAMLANDI = "Tamamlandı"


class Oda:


    def __init__(self, oda_no, oda_tipi, kapasite, gecelik_fiyat, aciklama=""):


        self.oda_no = int(oda_no)
        self.oda_tipi = oda_tipi
        self.kapasite = int(kapasite)
        self.gecelik_fiyat = float(gecelik_fiyat)
        self.aciklama = aciklama

    def sozluge_cevir(self):

        return {
            "oda_no": self.oda_no,
            "oda_tipi": self.oda_tipi,
            "kapasite": self.kapasite,
            "gecelik_fiyat": self.gecelik_fiyat,
            "aciklama": self.aciklama,
        }




    @staticmethod
    def sozlukten_olustur(veri):

        return Oda(
            veri["oda_no"],
            veri["oda_tipi"],
            veri["kapasite"],
            veri["gecelik_fiyat"],

            veri.get("aciklama", ""),
        )


class Musteri:


    def __init__(self, ad, soyad, telefon):
        self.ad = ad
        self.soyad = soyad

        self.telefon = telefon

    def tam_ad(self):

        return self.ad + " " + self.soyad

    def sozluge_cevir(self):

        return {"ad": self.ad, "soyad": self.soyad, "telefon": self.telefon}

    @staticmethod
    def sozlukten_olustur(veri):

        return Musteri(veri["ad"], veri["soyad"], veri["telefon"])


class Rezervasyon:















    def __init__(self, rezervasyon_no, musteri, oda_no, giris_tarihi,
                 cikis_tarihi, kisi_sayisi, toplam_ucret, durum=DURUM_AKTIF,
                 olusturma_zamani=None, fiyat_dokumu=None, iptal_zamani=None):
        self.rezervasyon_no = rezervasyon_no
        self.musteri = musteri
        self.oda_no = int(oda_no)

        self.giris_tarihi = tarih_araclari.tarih_coz(giris_tarihi, "Giriş tarihi")
        self.cikis_tarihi = tarih_araclari.tarih_coz(cikis_tarihi, "Çıkış tarihi")
        self.kisi_sayisi = int(kisi_sayisi)
        self.toplam_ucret = float(toplam_ucret)
        self.durum = durum
        self.olusturma_zamani = olusturma_zamani
        self.fiyat_dokumu = fiyat_dokumu
        self.iptal_zamani = iptal_zamani

    def gece_sayisi(self):

        return tarih_araclari.gece_sayisi(self.giris_tarihi, self.cikis_tarihi)

    def aktif_mi(self):





        return self.durum == DURUM_AKTIF

    def tarihi_kapsiyor_mu(self, tarih):





        return self.giris_tarihi <= tarih and tarih < self.cikis_tarihi

    def gorunen_durum(self, bugun=None):








        if bugun is None:
            bugun = tarih_araclari.bugun()
        if self.durum == DURUM_IPTAL:
            return DURUM_IPTAL
        if self.cikis_tarihi <= bugun:
            return DURUM_TAMAMLANDI
        return DURUM_AKTIF

    def sozluge_cevir(self):





        return {
            "rezervasyon_no": self.rezervasyon_no,
            "musteri": self.musteri.sozluge_cevir(),
            "oda_no": self.oda_no,
            "giris_tarihi": tarih_araclari.tarih_yaz(self.giris_tarihi),
            "cikis_tarihi": tarih_araclari.tarih_yaz(self.cikis_tarihi),
            "kisi_sayisi": self.kisi_sayisi,
            "toplam_ucret": self.toplam_ucret,
            "durum": self.durum,
            "olusturma_zamani": self.olusturma_zamani,
            "fiyat_dokumu": self.fiyat_dokumu,
            "iptal_zamani": self.iptal_zamani,
        }

    @staticmethod
    def sozlukten_olustur(veri):

        return Rezervasyon(
            veri["rezervasyon_no"],
            Musteri.sozlukten_olustur(veri["musteri"]),
            veri["oda_no"],
            veri["giris_tarihi"],
            veri["cikis_tarihi"],
            veri["kisi_sayisi"],
            veri["toplam_ucret"],
            veri.get("durum", DURUM_AKTIF),
            veri.get("olusturma_zamani"),
            veri.get("fiyat_dokumu"),
            veri.get("iptal_zamani"),
        )
