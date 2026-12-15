





































import sqlite3
import tkinter

from arayuz import tema
from arayuz import bilesenler
from arayuz.yonetici_ortak import (YoneticiBolumu, durum_etiketi,
                                   rezervasyon_satiri, pencereyi_ortala)
from otel import tarih_araclari
from otel.hatalar import OtelHatasi
from otel.modeller import DURUM_AKTIF, DURUM_IPTAL, DURUM_TAMAMLANDI


DURUM_SECENEKLERI = ["Tümü", DURUM_AKTIF, DURUM_TAMAMLANDI, DURUM_IPTAL]

AYRAC = "  ·  "


class RezervasyonlarBolumu(YoneticiBolumu):


    def __init__(self, ust, panel):
        YoneticiBolumu.__init__(
            self, ust, panel, "Rezervasyonlar",
            "Rezervasyonları arayın, inceleyin, güncelleyin ya da iptal edin")
        t = self.t



        self.acik_pencere = None

        bilesenler.YuvarlakButon(self.arac_cubugu, "+  Yeni Rezervasyon",
                                 tema=t, command=self.yeni_rezervasyon_ac).pack(
                                     pady=(6, 0))


        filtre_satiri = tkinter.Frame(self.govde, bg=t["zemin"])
        filtre_satiri.pack(fill="x")

        self.arama = bilesenler.EtiketliGiris(
            filtre_satiri, "Ara (rezervasyon no, ad, telefon, oda no)", tema=t,
            genislik=30)
        self.arama.pack(side="left")


        self.arama.giris.bind("<KeyRelease>", self._arama_degisti)

        self.durum = bilesenler.EtiketliSecim(
            filtre_satiri, "Durum", DURUM_SECENEKLERI, tema=t, genislik=13,
            secim_geri_cagri=self._durum_degisti)
        self.durum.pack(side="left", padx=(12, 0))



        islemler = tkinter.Frame(filtre_satiri, bg=t["zemin"])
        islemler.pack(side="right", anchor="n", pady=(20, 0))
        bilesenler.YuvarlakButon(islemler, "İptal Et", tur="tehlike", tema=t,
                                 yukseklik=38,
                                 command=self.secili_iptal).pack(side="right")
        bilesenler.YuvarlakButon(islemler, "Güncelle", tur="ikincil", tema=t,
                                 yukseklik=38,
                                 command=self.secili_guncelle).pack(
                                     side="right", padx=(0, 6))
        bilesenler.YuvarlakButon(islemler, "Detay", tur="hayalet", tema=t,
                                 yukseklik=38,
                                 command=self.secili_detay).pack(
                                     side="right", padx=(0, 6))


        sutunlar = [
            {"ad": "no", "baslik": "Rezervasyon No", "genislik": 124},
            {"ad": "musteri", "baslik": "Müşteri Adı", "genislik": 150},
            {"ad": "oda", "baslik": "Oda No", "genislik": 64, "hiza": "center"},
            {"ad": "giris", "baslik": "Giriş", "genislik": 92, "hiza": "center"},
            {"ad": "cikis", "baslik": "Çıkış", "genislik": 92, "hiza": "center"},
            {"ad": "kisi", "baslik": "Kişi", "genislik": 50, "hiza": "center"},
            {"ad": "ucret", "baslik": "Toplam Ücret", "genislik": 104,
             "hiza": "e"},
            {"ad": "durum", "baslik": "Durum", "genislik": 96, "hiza": "center"},
        ]
        self.tablo = bilesenler.Tablo(
            self.govde, sutunlar, tema=t, yukseklik=10,
            cift_tik_geri_cagri=self._satira_cift_tiklandi,
            bos_mesaj="Bu ölçütlere uyan rezervasyon yok.")
        self.tablo.pack(fill="both", expand=True)

        self.sayi_etiketi = tkinter.Label(
            self.govde, text="", bg=t["zemin"], fg=t["metin_soluk"], anchor="w",
            font=tema.yazi(9))
        self.sayi_etiketi.pack(fill="x", pady=(6, 0))





    def yenile(self):

        bugun = self.otel.bugun()
        try:
            rezervasyonlar = self.otel.rezervasyonlari_listele(
                self.arama.deger(), self.durum.deger())
        except OtelHatasi as hata:
            self.hata_bildir("Liste Alınamadı", hata)
            return

        satirlar = []
        etiketler = []
        for rezervasyon in rezervasyonlar:
            satir = rezervasyon_satiri(rezervasyon, bugun)
            satirlar.append(satir)

            etiketler.append(durum_etiketi(satir[-1]))
        self.tablo.doldur(satirlar, etiketler)

        self.sayi_etiketi.configure(
            text=str(len(satirlar)) + " rezervasyon listeleniyor (toplam "
            + str(len(self.otel.rezervasyonlar)) + " kayıt)  ·  Ayrıntı için "
            "satıra çift tıklayın, sıralamak için sütun başlığına tıklayın.")

    def _arama_degisti(self, olay):
        self.yenile()

    def _durum_degisti(self, secilen):
        self.yenile()

    def _secili_no(self):




        satir = self.tablo.secili_satir()
        if satir is None:
            bilesenler.uyari_goster(
                "Rezervasyon Seçilmedi",
                "Önce tablodan bir rezervasyon satırı seçin.")
            return None
        return satir[0]





    def pencereyi_kapat(self):

        if self.acik_pencere is not None and self.acik_pencere.winfo_exists():
            self.acik_pencere.destroy()
        self.acik_pencere = None

    def _satira_cift_tiklandi(self, satir):
        self.detay_ac(satir[0])

    def secili_detay(self):

        rezervasyon_no = self._secili_no()
        if rezervasyon_no is not None:
            self.detay_ac(rezervasyon_no)

    def detay_ac(self, rezervasyon_no):

        try:
            rezervasyon = self.otel.rezervasyon_bul(rezervasyon_no)
        except OtelHatasi as hata:
            self.hata_bildir("Rezervasyon Bulunamadı", hata)
            return
        self.pencereyi_kapat()
        self.acik_pencere = RezervasyonDetayPenceresi(self, rezervasyon)

    def secili_guncelle(self):

        rezervasyon_no = self._secili_no()
        if rezervasyon_no is not None:
            self.guncelleme_ac(rezervasyon_no)

    def guncelleme_ac(self, rezervasyon_no):





        try:
            rezervasyon = self.otel.rezervasyon_bul(rezervasyon_no)
        except OtelHatasi as hata:
            self.hata_bildir("Rezervasyon Bulunamadı", hata)
            return
        durum = rezervasyon.gorunen_durum(self.otel.bugun())
        if durum != DURUM_AKTIF:
            bilesenler.uyari_goster(
                "Güncellenemez",
                "Yalnızca aktif rezervasyonlar güncellenebilir.\n"
                + rezervasyon.rezervasyon_no + " numaralı rezervasyonun durumu: "
                + durum + ".")
            return
        self.pencereyi_kapat()
        self.acik_pencere = RezervasyonFormPenceresi(self, rezervasyon)

    def yeni_rezervasyon_ac(self):

        self.pencereyi_kapat()
        self.acik_pencere = RezervasyonFormPenceresi(self, None)

    def secili_iptal(self):

        rezervasyon_no = self._secili_no()
        if rezervasyon_no is not None:
            self.rezervasyon_iptal_et(rezervasyon_no)

    def rezervasyon_iptal_et(self, rezervasyon_no):





        try:
            rezervasyon = self.otel.rezervasyon_bul(rezervasyon_no)
        except OtelHatasi as hata:
            self.hata_bildir("Rezervasyon Bulunamadı", hata)
            return




        if rezervasyon.gorunen_durum(self.otel.bugun()) == DURUM_AKTIF:
            onay = bilesenler.onay_sor(
                "Rezervasyon İptal Edilsin mi?",
                rezervasyon.rezervasyon_no + " numaralı rezervasyon iptal "
                "edilecek.\n\nMüşteri: " + rezervasyon.musteri.tam_ad()
                + "\nOda: " + str(rezervasyon.oda_no) + "\nTarih: "
                + tarih_araclari.tarih_yaz(rezervasyon.giris_tarihi) + " - "
                + tarih_araclari.tarih_yaz(rezervasyon.cikis_tarihi)
                + "\n\nBu işlem geri alınamaz. Emin misiniz?")
            if not onay:
                return

        try:
            self.otel.rezervasyon_iptal(rezervasyon.rezervasyon_no)
        except OtelHatasi as hata:
            self.hata_bildir("İptal Edilemedi", hata)
            return
        self.yenile()
        self.basari_bildir(rezervasyon.rezervasyon_no
                           + " numaralı rezervasyon iptal edildi.")

    def kayit_tamamlandi(self, rezervasyon, yeni_mi, onceki_ucret):







        self.acik_pencere = None
        self.yenile()
        yeni_ucret = bilesenler.para_yaz(rezervasyon.toplam_ucret)
        if yeni_mi:


            try:
                kod = self.uygulama.hesaplar.bilet_ekle(rezervasyon.rezervasyon_no)
                kod_satiri = "\nMisafir kodu: " + kod
            except sqlite3.Error:
                kod_satiri = "\nMisafir kodu üretilemedi (hesaplar dosyası yazılamadı)."
            self.basari_bildir("Rezervasyon oluşturuldu: "
                               + rezervasyon.rezervasyon_no)


            bilesenler.bilgi_goster(
                "Rezervasyon Oluşturuldu",
                "Rezervasyon numarası: " + rezervasyon.rezervasyon_no
                + kod_satiri
                + "\nMüşteri: " + rezervasyon.musteri.tam_ad()
                + "\nOda: " + str(rezervasyon.oda_no)
                + "\nGece sayısı: " + str(rezervasyon.gece_sayisi())
                + "\nToplam ücret: " + yeni_ucret)
        else:
            self.basari_bildir(rezervasyon.rezervasyon_no + " güncellendi.")
            bilesenler.bilgi_goster(
                "Rezervasyon Güncellendi",
                rezervasyon.rezervasyon_no + " numaralı rezervasyon güncellendi."
                "\n\nÖnceki ücret: " + bilesenler.para_yaz(onceki_ucret)
                + "\nYeni ücret: " + yeni_ucret
                + "\nGece sayısı: " + str(rezervasyon.gece_sayisi()))






class RezervasyonDetayPenceresi(tkinter.Toplevel):











    def __init__(self, bolum, rezervasyon):
        tkinter.Toplevel.__init__(self, bolum)
        t = tema.YONETICI_TEMA
        self.title("Rezervasyon Detayı")
        self.configure(bg=t["yuzey"])
        self.resizable(False, False)


        self.transient(bolum.winfo_toplevel())

        otel = bolum.otel
        durum = rezervasyon.gorunen_durum(otel.bugun())


        serit = tkinter.Frame(self, bg=t["tablo_baslik_zemin"])
        serit.pack(fill="x")
        tkinter.Label(serit, text="REZERVASYON", bg=t["tablo_baslik_zemin"],
                      fg=t["metin_soluk"], font=tema.yazi(8, kalin=True),
                      anchor="w").pack(fill="x", padx=22, pady=(16, 0))
        tkinter.Label(serit, text=rezervasyon.rezervasyon_no,
                      bg=t["tablo_baslik_zemin"], fg=t["altin"],
                      font=tema.yazi(22, kalin=True), anchor="w").pack(
                          side="left", padx=22, pady=(0, 14))
        if durum == DURUM_AKTIF:
            durum_rengi = t["basari"]
        elif durum == DURUM_IPTAL:
            durum_rengi = t["hata"]
        else:
            durum_rengi = t["metin_soluk"]
        tkinter.Label(serit, text=bilesenler.turkce_buyuk_harf(durum),
                      bg=t["tablo_baslik_zemin"], fg=durum_rengi,
                      font=tema.yazi(11, kalin=True)).pack(
                          side="right", padx=22, pady=(0, 14))



        if rezervasyon.oda_no in otel.odalar:
            oda = otel.odalar[rezervasyon.oda_no]
            oda_metni = (str(oda.oda_no) + AYRAC + oda.oda_tipi + AYRAC
                         + str(oda.kapasite) + " kişilik")
        else:
            oda_metni = str(rezervasyon.oda_no) + " (oda sonradan silinmiş)"

        satirlar = [
            ("Müşteri", rezervasyon.musteri.tam_ad()),
            ("Telefon", rezervasyon.musteri.telefon),
            ("Oda", oda_metni),
            ("Giriş tarihi",
             tarih_araclari.tarih_yaz(rezervasyon.giris_tarihi) + "  "
             + tarih_araclari.gun_adi(rezervasyon.giris_tarihi)),
            ("Çıkış tarihi",
             tarih_araclari.tarih_yaz(rezervasyon.cikis_tarihi) + "  "
             + tarih_araclari.gun_adi(rezervasyon.cikis_tarihi)),
            ("Gece sayısı", str(rezervasyon.gece_sayisi()) + " gece"),
            ("Kişi sayısı", str(rezervasyon.kisi_sayisi) + " kişi"),
        ]



        dokum = rezervasyon.fiyat_dokumu
        if isinstance(dokum, dict):
            satirlar.append(("Gecelik fiyat",
                             bilesenler.para_yaz(dokum.get("gecelik_fiyat"))))
            if dokum.get("hafta_sonu_farki", 0) > 0:
                satirlar.append((
                    "Hafta sonu farkı",
                    "+ " + bilesenler.para_yaz(dokum["hafta_sonu_farki"])
                    + "  (" + str(dokum.get("hafta_sonu_gece", 0)) + " gece)"))
            if dokum.get("indirim_tutari", 0) > 0:
                satirlar.append((
                    "Uzun konaklama indirimi",
                    "- " + bilesenler.para_yaz(dokum["indirim_tutari"])))
        satirlar.append(("Toplam ücret",
                         bilesenler.para_yaz(rezervasyon.toplam_ucret)))
        if rezervasyon.olusturma_zamani:
            satirlar.append(("Kayıt zamanı", str(rezervasyon.olusturma_zamani)))
        if rezervasyon.iptal_zamani:
            satirlar.append(("İptal zamanı", str(rezervasyon.iptal_zamani)))

        govde = tkinter.Frame(self, bg=t["yuzey"])
        govde.pack(fill="both", expand=True, padx=22, pady=(14, 6))
        sira = 0
        for etiket, deger in satirlar:

            deger_rengi = t["metin"]
            kalin = False
            if etiket == "Toplam ücret":
                deger_rengi = t["altin"]
                kalin = True
            tkinter.Label(govde, text=etiket, bg=t["yuzey"], fg=t["metin_soluk"],
                          font=tema.yazi(10), anchor="w").grid(
                              row=sira, column=0, sticky="w", pady=3)
            tkinter.Label(govde, text=deger, bg=t["yuzey"], fg=deger_rengi,
                          font=tema.yazi(11, kalin=kalin), anchor="w").grid(
                              row=sira, column=1, sticky="w", padx=(26, 0),
                              pady=3)
            sira = sira + 1

        bilesenler.YuvarlakButon(self, "Kapat", tur="hayalet", tema=t,
                                 zemin=t["yuzey"], yukseklik=38,
                                 command=self.destroy).pack(
                                     anchor="e", padx=22, pady=(8, 16))

        self.bind("<Escape>", self._esc_basildi)
        pencereyi_ortala(self, bolum)
        self.focus_set()

    def _esc_basildi(self, olay):
        self.destroy()






class RezervasyonFormPenceresi(tkinter.Toplevel):













    def __init__(self, bolum, rezervasyon):
        tkinter.Toplevel.__init__(self, bolum)
        self.bolum = bolum
        self.otel = bolum.otel
        self.rezervasyon = rezervasyon
        self.t = tema.YONETICI_TEMA
        t = self.t
        zemin = t["yuzey"]

        if rezervasyon is None:
            baslik = "Yeni Rezervasyon"
            aciklama = "Telefonla ya da resepsiyondan gelen müşteri için"
        else:
            baslik = "Rezervasyonu Güncelle"
            aciklama = rezervasyon.rezervasyon_no
        self.title(baslik)
        self.configure(bg=zemin)
        self.resizable(False, False)
        self.transient(bolum.winfo_toplevel())


        tkinter.Label(self, text=baslik, bg=zemin, fg=t["metin"],
                      font=tema.yazi(17, kalin=True), anchor="w").pack(
                          fill="x", padx=22, pady=(18, 0))
        tkinter.Label(self, text=aciklama, bg=zemin, fg=t["altin"],
                      font=tema.yazi(10, kalin=True), anchor="w").pack(
                          fill="x", padx=22, pady=(0, 10))


        form = tkinter.Frame(self, bg=zemin)
        form.pack(fill="x", padx=22)
        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)

        self.ad = bilesenler.EtiketliGiris(form, "Ad", tema=t, zemin=zemin)
        self.ad.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.soyad = bilesenler.EtiketliGiris(form, "Soyad", tema=t, zemin=zemin)
        self.soyad.grid(row=0, column=1, sticky="ew", padx=(8, 0))

        self.telefon = bilesenler.EtiketliGiris(form, "Telefon", tema=t,
                                                zemin=zemin)
        self.telefon.grid(row=1, column=0, sticky="ew", padx=(0, 8))
        self.kisi_sayisi = bilesenler.EtiketliGiris(form, "Kişi Sayısı", tema=t,
                                                    zemin=zemin)
        self.kisi_sayisi.grid(row=1, column=1, sticky="ew", padx=(8, 0))

        self.oda = bilesenler.EtiketliSecim(form, "Oda", self._oda_secenekleri(),
                                            tema=t, genislik=46, zemin=zemin)
        self.oda.grid(row=2, column=0, columnspan=2, sticky="ew")



        en_erken = None
        if rezervasyon is None:
            en_erken = self.otel.bugun()
        self.giris = bilesenler.TarihGirisi(form, "Giriş Tarihi", tema=t,
                                            en_erken=en_erken, zemin=zemin)
        self.giris.grid(row=3, column=0, sticky="ew", padx=(0, 8))
        self.cikis = bilesenler.TarihGirisi(form, "Çıkış Tarihi", tema=t,
                                            en_erken=en_erken, zemin=zemin)
        self.cikis.grid(row=3, column=1, sticky="ew", padx=(8, 0))


        self.ucret_etiketi = tkinter.Label(
            self, text="Tutarı görmek için \"Ücreti Hesapla\" butonuna basın.",
            bg=t["giris_zemin"], fg=t["metin_soluk"], font=tema.yazi(10),
            anchor="w", justify="left", wraplength=470, padx=12, pady=10)
        self.ucret_etiketi.pack(fill="x", padx=22, pady=(2, 0))


        butonlar = tkinter.Frame(self, bg=zemin)
        butonlar.pack(fill="x", padx=22, pady=(14, 18))
        bilesenler.YuvarlakButon(butonlar, "Ücreti Hesapla", tur="ikincil",
                                 tema=t, zemin=zemin, yukseklik=38,
                                 command=self.ucreti_hesapla).pack(side="left")
        bilesenler.YuvarlakButon(butonlar, "Kaydet", tema=t, zemin=zemin,
                                 yukseklik=38, genislik=110,
                                 command=self.kaydet).pack(side="right")
        bilesenler.YuvarlakButon(butonlar, "Vazgeç", tur="hayalet", tema=t,
                                 zemin=zemin, yukseklik=38,
                                 command=self.destroy).pack(
                                     side="right", padx=(0, 6))

        if rezervasyon is not None:
            self._formu_doldur()

        self.bind("<Escape>", self._esc_basildi)
        pencereyi_ortala(self, bolum)
        self.ad.odaklan()



    def _oda_secenekleri(self):





        secenekler = []
        for oda in self.otel.odalari_listele():
            secenekler.append(self._oda_metni(oda))
        return secenekler

    def _oda_metni(self, oda):

        return (str(oda.oda_no) + AYRAC + oda.oda_tipi + AYRAC
                + str(oda.kapasite) + " kişi" + AYRAC
                + bilesenler.para_yaz(oda.gecelik_fiyat))

    def _secili_oda_no(self):







        return self.oda.deger().split("·")[0].strip()

    def _formu_doldur(self):

        r = self.rezervasyon
        self.ad.ayarla(r.musteri.ad)
        self.soyad.ayarla(r.musteri.soyad)
        self.telefon.ayarla(r.musteri.telefon)
        self.kisi_sayisi.ayarla(r.kisi_sayisi)
        self.giris.ayarla(r.giris_tarihi)
        self.cikis.ayarla(r.cikis_tarihi)


        if r.oda_no in self.otel.odalar:
            self.oda.ayarla(self._oda_metni(self.otel.odalar[r.oda_no]))
        else:
            self.oda.ayarla(r.oda_no)
        self.ucret_etiketi.configure(
            text="Mevcut ücret: " + bilesenler.para_yaz(r.toplam_ucret)
            + "  (" + str(r.gece_sayisi()) + " gece). Oda ya da tarih "
            "değişirse ücret yeniden hesaplanır.")

    def _mesaj_yaz(self, metin, renk):

        self.ucret_etiketi.configure(text=metin, fg=renk)



    def ucreti_hesapla(self):




















        try:
            if self.rezervasyon is None:
                onizleme = self.otel.rezervasyon_onizle(
                    self._secili_oda_no(), self.giris.deger(),
                    self.cikis.deger(), self.kisi_sayisi.deger())
            else:


                yeni_giris = tarih_araclari.tarih_coz(self.giris.deger(),
                                                      "Giriş tarihi")
                giris_degisti = yeni_giris != self.rezervasyon.giris_tarihi
                onizleme = self.otel._rezervasyon_kontrolleri(
                    self._secili_oda_no(), self.giris.deger(),
                    self.cikis.deger(), self.kisi_sayisi.deger(),
                    giris_degisti, self.rezervasyon.rezervasyon_no)
            dokum = onizleme["fiyat"]
        except OtelHatasi as hata:
            self._mesaj_yaz(hata.mesaj, self.t["hata"])
            return


        metin = (str(dokum["gece_sayisi"]) + " gece x "
                 + bilesenler.para_yaz(dokum["gecelik_fiyat"]))
        if dokum["hafta_sonu_farki"] > 0:
            metin = (metin + "  +  hafta sonu farkı "
                     + bilesenler.para_yaz(dokum["hafta_sonu_farki"]))
        if dokum["indirim_tutari"] > 0:
            metin = (metin + "  -  uzun konaklama indirimi "
                     + bilesenler.para_yaz(dokum["indirim_tutari"]))
        metin = metin + "  =  " + bilesenler.para_yaz(dokum["toplam"])
        if self.rezervasyon is not None:
            metin = (metin + "\nÖnceki ücret: "
                     + bilesenler.para_yaz(self.rezervasyon.toplam_ucret))
        self._mesaj_yaz(metin, self.t["altin"])



    def kaydet(self):





        onceki_ucret = None
        try:
            if self.rezervasyon is None:
                sonuc = self.otel.rezervasyon_olustur(
                    self.ad.deger(), self.soyad.deger(), self.telefon.deger(),
                    self._secili_oda_no(), self.giris.deger(),
                    self.cikis.deger(), self.kisi_sayisi.deger())
            else:
                onceki_ucret = self.rezervasyon.toplam_ucret
                sonuc = self.otel.rezervasyon_guncelle(
                    self.rezervasyon.rezervasyon_no, self._secili_oda_no(),
                    self.giris.deger(), self.cikis.deger(),
                    self.kisi_sayisi.deger(), self.ad.deger(),
                    self.soyad.deger(), self.telefon.deger())
        except OtelHatasi as hata:
            self._mesaj_yaz(hata.mesaj, self.t["hata"])
            bilesenler.hata_goster("Rezervasyon Kaydedilemedi", hata.mesaj)
            return

        yeni_mi = self.rezervasyon is None
        self.destroy()
        self.bolum.kayit_tamamlandi(sonuc, yeni_mi, onceki_ucret)

    def _esc_basildi(self, olay):
        self.destroy()
