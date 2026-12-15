



























import sqlite3
import tkinter
from datetime import timedelta

from arayuz import tema
from arayuz import bilesenler
from arayuz import musteri_ortak
from arayuz.musteri_bilet import BiletPenceresi
from otel import dogrulama
from otel import tarih_araclari
from otel.hatalar import (OtelHatasi, OdaBulunamadiHatasi, KapasiteHatasi,
                          TarihCakismasiHatasi)


OZET_GENISLIGI = 370

OZET_BEKLIYOR = "Formu doldurup \"Özeti Gör\"e basın."
OZET_HAZIR = "Bilgiler doğruysa rezervasyonu onaylayın."


class RezervasyonBolumu(tkinter.Frame):





    def __init__(self, ust, panel):
        self.panel = panel
        self.t = panel.t
        self.otel = panel.uygulama.otel
        t = self.t
        tkinter.Frame.__init__(self, ust, bg=t["zemin"])




        self.onizlenen_degerler = None


        self.son_rezervasyon = None
        self.son_oda = None
        self.son_kod = None
        self.bilet = None

        musteri_ortak.bolum_basligi(
            self, t, "03", "Rezervasyon Yap",
            "Bilgilerinizi girin, özeti kontrol edin ve onaylayın.")

        govde = tkinter.Frame(self, bg=t["zemin"])
        govde.pack(fill="both", expand=True)




        form_karti = self._formu_kur(govde)
        self._ozeti_kur(govde)
        form_karti.pack(side="left", fill="both", expand=True)



        self.degiskenler = []
        self.bekleyen_fiyat = None
        for alan in self.alanlar:
            deger = tkinter.StringVar(master=self, value=alan.deger())
            alan.giris.configure(textvariable=deger)
            deger.trace_add("write", self._form_degisti)
            self.degiskenler.append(deger)

    def _form_degisti(self, *olay):

        if self.onizlenen_degerler is not None:
            self._ozeti_bosalt()

        if self.bekleyen_fiyat is None:
            self.bekleyen_fiyat = self.after_idle(self._fiyati_goster)

    def destroy(self):





        if self.bekleyen_fiyat is not None:
            self.after_cancel(self.bekleyen_fiyat)
            self.bekleyen_fiyat = None
        tkinter.Frame.destroy(self)

    def _fiyati_goster(self):

        self.bekleyen_fiyat = None
        if self.onizlenen_degerler is not None:
            return
        self._ozeti_bosalt()
        alanlar = (self.oda_no, self.giris, self.cikis, self.kisi)
        for alan in alanlar:
            if not alan.deger():
                return
        try:
            sonuc = self.otel.rezervasyon_onizle(
                self.oda_no.deger(), self.giris.deger(), self.cikis.deger(),
                self.kisi.deger())
        except OtelHatasi:


            self.ozet_durumu.configure(text="Oda, tarih ve kişi sayısını kontrol edin.")
            return
        self._ozeti_doldur("Konaklama", sonuc, onaylanabilir=False)





    def _formu_kur(self, govde):











        t = self.t
        kart = bilesenler.Kart(govde, baslik="Rezervasyon Bilgileri", tema=t,
                               alt_baslik="Bütün alanlar zorunludur")
        form = kart.govde


        form.columnconfigure(0, weight=1, uniform="sutun")
        form.columnconfigure(1, weight=1, uniform="sutun")
        bugun = self.otel.bugun()

        self.ad = bilesenler.EtiketliGiris(form, "Ad", tema=t)
        self.soyad = bilesenler.EtiketliGiris(form, "Soyad", tema=t)
        self.telefon = bilesenler.EtiketliGiris(
            form, "Telefon (ör. 0532 111 22 33)", tema=t)
        self.oda_no = bilesenler.EtiketliGiris(form, "Oda Numarası", tema=t)
        self.giris = bilesenler.TarihGirisi(
            form, "Giriş Tarihi", tema=t, en_erken=bugun,
            degisim_geri_cagri=self.giris_tarihi_secildi)
        self.cikis = bilesenler.TarihGirisi(
            form, "Çıkış Tarihi", tema=t, en_erken=bugun + timedelta(days=1))
        self.kisi = bilesenler.EtiketliGiris(form, "Kişi Sayısı", tema=t)



        self.ad.grid(row=0, column=0, sticky="ew", padx=(0, 8),
                     pady=(0, 4))
        self.soyad.grid(row=0, column=1, sticky="ew", padx=(8, 0),
                        pady=(0, 4))
        self.telefon.grid(row=1, column=0, sticky="ew", padx=(0, 8),
                          pady=(0, 4))
        self.oda_no.grid(row=1, column=1, sticky="ew", padx=(8, 0),
                         pady=(0, 4))
        self.giris.grid(row=2, column=0, sticky="ew", padx=(0, 8),
                        pady=(0, 4))
        self.cikis.grid(row=2, column=1, sticky="ew", padx=(8, 0),
                        pady=(0, 4))
        self.kisi.grid(row=3, column=0, sticky="ew", padx=(0, 8),
                       pady=(0, 4))
        tkinter.Label(form, text="Gece sayısı ve toplam tutar tarihlerden\n"
                                 "otomatik hesaplanır; ayrıca girmeniz gerekmez.",
                      bg=t["yuzey"], fg=t["metin_soluk"], justify="left",
                      anchor="w", font=tema.yazi(9)).grid(
                          row=3, column=1, sticky="w", padx=(8, 0))


        self.alanlar = [self.ad, self.soyad, self.telefon, self.oda_no,
                        self.giris, self.cikis, self.kisi]
        musteri_ortak.hata_genisligi_ayarla(self.alanlar, 270)

        musteri_ortak.enter_bagla(self.alanlar, self.ozeti_gor)

        self.giris.giris.bind("<KeyRelease>", self.giris_tarihi_yazildi)

        butonlar = tkinter.Frame(form, bg=t["yuzey"])
        butonlar.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        bilesenler.YuvarlakButon(butonlar, "Özeti Gör", tur="ikincil", tema=t,
                                 genislik=150, command=self.ozeti_gor).pack(
                                     side="left")
        bilesenler.YuvarlakButon(butonlar, "Formu Temizle", tur="hayalet",
                                 tema=t, command=self.formu_temizle).pack(
                                     side="left", padx=(10, 0))
        bilesenler.YuvarlakButon(butonlar, "Uygun Oda Ara", tur="hayalet",
                                 tema=t, command=self.aramaya_git).pack(
                                     side="right")
        return kart

    def _ozeti_kur(self, govde):

        t = self.t
        sag = tkinter.Frame(govde, bg=t["zemin"], width=OZET_GENISLIGI)
        sag.pack(side="right", fill="y", padx=(18, 0))
        sag.pack_propagate(False)

        kart = bilesenler.Kart(sag, baslik="Onay Özeti", tema=t)
        kart.pack(fill="x")
        ozet = kart.govde




        self.ozet = {}
        satirlar = [
            ("musteri", "Müşteri"),
            ("oda", "Seçilen oda"),
            ("giris", "Giriş tarihi"),
            ("cikis", "Çıkış tarihi"),
            ("gece", "Toplam gece"),
            ("gecelik", "Gecelik fiyat"),
            ("konaklama", "Konaklama bedeli"),
            ("hafta_sonu", "Hafta sonu farkı"),
            ("indirim", "Uzun konaklama indirimi"),
        ]
        for anahtar, etiket in satirlar:
            self.ozet[anahtar] = musteri_ortak.bilgi_satiri(ozet, t, etiket)


        cizgi = tkinter.Canvas(ozet, height=12, bg=t["yuzey"],
                               highlightthickness=0, bd=0)
        cizgi.pack(fill="x", pady=(4, 0))
        cizgi.create_line(0, 6, 1000, 6, fill=t["kenar"], dash=(5, 4))


        toplam_satiri = tkinter.Frame(ozet, bg=t["yuzey"])
        toplam_satiri.pack(fill="x")
        tkinter.Label(toplam_satiri, text="TOPLAM TUTAR", bg=t["yuzey"],
                      fg=t["metin"], font=tema.yazi(10, kalin=True)).pack(
                          side="left")
        self.toplam_etiketi = tkinter.Label(
            toplam_satiri, text="—", bg=t["yuzey"], fg=t["eylem"],
            font=tema.yazi(20, kalin=True))
        self.toplam_etiketi.pack(side="right")

        self.onay_butonu = bilesenler.YuvarlakButon(
            ozet, "Rezervasyonu Onayla", tema=t, command=self.onayla)
        self.onay_butonu.pack(fill="x", pady=(8, 0))
        self.ozet_durumu = tkinter.Label(ozet, text=OZET_BEKLIYOR,
                                         bg=t["yuzey"], fg=t["metin_soluk"],
                                         font=tema.yazi(9))
        self.ozet_durumu.pack(pady=(4, 0))


        self.son_serit = tkinter.Frame(sag, bg=t["ana"])
        tkinter.Label(self.son_serit, text="SON REZERVASYON NUMARANIZ",
                      bg=t["ana"], fg=t["altin"],
                      font=tema.yazi(9, kalin=True)).pack(
                          anchor="w", padx=16, pady=(12, 4))
        alt = tkinter.Frame(self.son_serit, bg=t["ana"])
        alt.pack(fill="x", padx=16, pady=(0, 14))

        self.son_numara = tkinter.Entry(
            alt, width=13, font=tema.yazi(15, kalin=True), relief="flat", bd=5,
            fg=t["ana"], readonlybackground=tema.BEYAZ, justify="center",
            highlightthickness=0, state="readonly")
        self.son_numara.pack(side="left")
        bilesenler.YuvarlakButon(alt, "Kopyala", tur="ikincil", tema=t,
                                 zemin=t["ana"], genislik=78, yukseklik=36,
                                 yazi_boyutu=9,
                                 command=self.son_numarayi_kopyala).pack(
                                     side="left", padx=(8, 0))
        bilesenler.YuvarlakButon(alt, "Bilet", tema=t, zemin=t["ana"],
                                 genislik=62, yukseklik=36, yazi_boyutu=9,
                                 command=self.bileti_goster).pack(
                                     side="left", padx=(4, 0))





    def giris_tarihi_secildi(self, metin):






        musteri_ortak.cikisi_girise_uydur(self.giris, self.cikis,
                                          self.otel.bugun())

    def giris_tarihi_yazildi(self, olay):






        musteri_ortak.cikis_takvimini_ayarla(self.giris, self.cikis,
                                             self.otel.bugun())

    def _form_degerleri(self):

        return (self.ad.deger(), self.soyad.deger(), self.telefon.deger(),
                self.oda_no.deger(), self.giris.deger(), self.cikis.deger(),
                self.kisi.deger())

    def formu_doldur(self, oda_no, giris=None, cikis=None, kisi=None):






        musteri_ortak.hatalari_temizle(self.alanlar)
        self.oda_no.ayarla(oda_no)
        if giris is not None:
            self.giris.ayarla(giris)
        if cikis is not None:
            self.cikis.ayarla(cikis)
        if kisi is not None:
            self.kisi.ayarla(kisi)


        musteri_ortak.cikis_takvimini_ayarla(self.giris, self.cikis,
                                             self.otel.bugun())

        self._ozeti_bosalt()

    def profili_doldur(self):

        uygulama = self.panel.uygulama
        if not uygulama.uye or any((self.ad.deger(), self.soyad.deger(), self.telefon.deger())):
            return
        try:
            profil = uygulama.hesaplar.profil(uygulama.uye)
        except (OtelHatasi, sqlite3.Error):
            return
        self.ad.ayarla(profil["ad"])
        self.soyad.ayarla(profil["soyad"])
        self.telefon.ayarla(profil["telefon"])

    def uye_degisti(self):

        for alan in (self.ad, self.soyad, self.telefon):
            alan.ayarla("")
        self._ozeti_bosalt()
        self.profili_doldur()

    def formu_temizle(self):

        musteri_ortak.hatalari_temizle(self.alanlar)
        for alan in self.alanlar:
            alan.ayarla("")
        bugun = self.otel.bugun()
        self.giris.en_erken_ayarla(bugun)
        self.cikis.en_erken_ayarla(bugun + timedelta(days=1))
        self._ozeti_bosalt()
        self.profili_doldur()

    def aramaya_git(self):

        self.panel.bolum_goster("arama")





    def _ozeti_bosalt(self):

        for anahtar in self.ozet:
            self.ozet[anahtar].configure(text="—", fg=self.t["metin"])
        self.toplam_etiketi.configure(text="—")
        self.ozet_durumu.configure(text=OZET_BEKLIYOR, fg=self.t["metin_soluk"])
        self.onay_butonu.durum_ayarla(False)
        self.onizlenen_degerler = None

    def _ozeti_doldur(self, ad_soyad, onizleme, onaylanabilir=True):














        t = self.t
        oda = onizleme["oda"]
        fiyat = onizleme["fiyat"]
        giris = onizleme["giris"]
        cikis = onizleme["cikis"]
        para = bilesenler.para_yaz



        self.ozet["musteri"].configure(
            text=musteri_ortak.tek_satira_sigdir(
                self.ozet["musteri"], ad_soyad,
                "  ·  " + str(onizleme["kisi_sayisi"]) + " kişi"))
        self.ozet["oda"].configure(
            text=str(oda.oda_no) + "  ·  " + oda.oda_tipi)
        self.ozet["giris"].configure(
            text=tarih_araclari.tarih_yaz(giris) + " "
            + tarih_araclari.gun_adi(giris))
        self.ozet["cikis"].configure(
            text=tarih_araclari.tarih_yaz(cikis) + " "
            + tarih_araclari.gun_adi(cikis))
        self.ozet["gece"].configure(text=str(fiyat["gece_sayisi"]) + " gece")
        self.ozet["gecelik"].configure(text=para(fiyat["gecelik_fiyat"]))

        self.ozet["konaklama"].configure(
            text=str(fiyat["gece_sayisi"]) + " × " + para(fiyat["gecelik_fiyat"])
            + " = " + para(fiyat["gece_sayisi"] * fiyat["gecelik_fiyat"]))


        if fiyat["hafta_sonu_farki"] > 0:
            self.ozet["hafta_sonu"].configure(
                text="+ " + para(fiyat["hafta_sonu_farki"]) + "  ("
                + str(fiyat["hafta_sonu_gece"]) + " gece)", fg=t["metin"])
        else:
            self.ozet["hafta_sonu"].configure(text="Yok", fg=t["metin_soluk"])
        if fiyat["indirim_tutari"] > 0:
            self.ozet["indirim"].configure(
                text="− " + para(fiyat["indirim_tutari"]) + "  ("
                + bilesenler.yuzde_yaz(fiyat["indirim_orani"] * 100) + ")",
                fg=t["basari"])
        else:
            self.ozet["indirim"].configure(text="Yok", fg=t["metin_soluk"])

        self.toplam_etiketi.configure(text=para(fiyat["toplam"]))
        if onaylanabilir:
            self.ozet_durumu.configure(text=OZET_HAZIR, fg=t["basari"])
        else:
            self.ozet_durumu.configure(text="Onay için önce Özeti Gör’e basın.",
                                       fg=tema.DERIN_MOR)
        self.onay_butonu.durum_ayarla(onaylanabilir)

    def _alani_dogrula(self, alan, dogrulama_fonksiyonu, alan_adi):












        try:
            return dogrulama_fonksiyonu(alan.deger(), alan_adi)
        except OtelHatasi as hata:
            alan.hata_goster(hata.mesaj)
            return None

    def _rezervasyon_hatasini_goster(self, hata):






        uygulama = self.panel.uygulama
        if isinstance(hata, OdaBulunamadiHatasi):

            self.oda_no.hata_goster(hata.mesaj)
            self.oda_no.odaklan()
            uygulama.bildirim_goster(hata.mesaj, "hata")
        elif isinstance(hata, KapasiteHatasi):

            self.kisi.hata_goster(hata.mesaj)
            self.kisi.odaklan()
            uygulama.bildirim_goster(hata.mesaj, "hata")
        elif isinstance(hata, TarihCakismasiHatasi):


            self.giris.hata_goster("Oda bu tarihlerde dolu.")
            self.cikis.hata_goster("Oda bu tarihlerde dolu.")
            bilesenler.hata_goster("Oda Bu Tarihlerde Dolu", hata.mesaj)
        else:


            musteri_ortak.hata_bildir(
                uygulama, hata,
                [("Ad ", self.ad), ("Soyad", self.soyad),
                 ("Telefon", self.telefon),
                 ("Oda numarası", self.oda_no),
                 ("Giriş tarihi", self.giris),
                 ("Çıkış tarihi", self.cikis),
                 ("Bir rezervasyon", self.cikis),
                 ("Kişi sayısı", self.kisi)])





    def ozeti_gor(self):




        musteri_ortak.hatalari_temizle(self.alanlar)
        self._ozeti_bosalt()




        ad = self._alani_dogrula(self.ad, dogrulama.ad_dogrula, "Ad")
        soyad = self._alani_dogrula(self.soyad, dogrulama.soyad_dogrula, "Soyad")
        sonuclar = [
            ad,
            soyad,
            self._alani_dogrula(self.telefon, dogrulama.telefon_dogrula,
                                "Telefon numarası"),
            self._alani_dogrula(self.oda_no, dogrulama.tam_sayi_dogrula,
                                "Oda numarası"),
            self._alani_dogrula(self.giris, tarih_araclari.tarih_coz,
                                "Giriş tarihi"),
            self._alani_dogrula(self.cikis, tarih_araclari.tarih_coz,
                                "Çıkış tarihi"),
            self._alani_dogrula(self.kisi, dogrulama.tam_sayi_dogrula,
                                "Kişi sayısı"),
        ]

        if None in sonuclar:


            self.alanlar[sonuclar.index(None)].odaklan()
            self.panel.uygulama.bildirim_goster(
                "Lütfen kırmızıyla işaretli alanları düzeltin.", "hata")
            return False





        try:
            onizleme = self.otel.rezervasyon_onizle(
                self.oda_no.deger(), self.giris.deger(), self.cikis.deger(),
                self.kisi.deger())
        except OtelHatasi as hata:
            self._rezervasyon_hatasini_goster(hata)
            return False


        self.onay_fiyati = onizleme["fiyat"].copy()
        self._ozeti_doldur(ad + " " + soyad, onizleme)
        self.onizlenen_degerler = self._form_degerleri()
        self.panel.uygulama.bildirim_goster(
            "Özet hazır. Kontrol edip onaylayabilirsiniz.", "bilgi")
        return True

    def onayla(self):




        if (self.onizlenen_degerler is None
                or self._form_degerleri() != self.onizlenen_degerler):
            if self.ozeti_gor():
                bilesenler.bilgi_goster(
                    "Özet Yenilendi",
                    "Formdaki bilgiler değiştiği için özet yeniden hesaplandı.\n"
                    "Lütfen kontrol edip yeniden onaylayın.")
            return

        ad, soyad, telefon, oda_no, giris, cikis, kisi = self.onizlenen_degerler
        try:

            guncel = self.otel.rezervasyon_onizle(oda_no, giris, cikis, kisi)
            if guncel["fiyat"] != self.onay_fiyati:
                self.ozeti_gor()
                bilesenler.bilgi_goster("Ücret değişti", "Yeni tutarı kontrol edip yeniden onaylayın.")
                return


            rezervasyon = self.otel.rezervasyon_olustur(
                ad, soyad, telefon, oda_no, giris, cikis, kisi)
            oda = self.otel.oda_getir(rezervasyon.oda_no)
        except OtelHatasi as hata:
            self._ozeti_bosalt()
            self._rezervasyon_hatasini_goster(hata)
            return



        uygulama = self.panel.uygulama
        try:
            self.son_kod = uygulama.hesaplar.bilet_ekle(rezervasyon.rezervasyon_no, uygulama.uye)
        except sqlite3.Error:
            self.son_kod = None
            bilesenler.uyari_goster(
                "Bilet Hesaba Bağlanamadı",
                "Rezervasyonunuz kaydedildi ancak bilet bilgisi hesaplar dosyasına yazılamadı. "
                "Rezervasyon numaranızı saklayın ve resepsiyona başvurun.")
        uygulama.acik_biletler.add(rezervasyon.rezervasyon_no)


        self.son_rezervasyon = rezervasyon
        self.son_oda = oda
        self._son_seridi_guncelle()
        self.formu_temizle()
        self.panel.uygulama.bildirim_goster(
            "Rezervasyon oluşturuldu: " + rezervasyon.rezervasyon_no, "basari")
        self.bileti_goster()

    def _son_seridi_guncelle(self):

        if self.son_rezervasyon is None:
            self.son_serit.pack_forget()
            return

        self.son_numara.configure(state="normal")
        self.son_numara.delete(0, "end")
        self.son_numara.insert(0, self.son_rezervasyon.rezervasyon_no)
        self.son_numara.configure(state="readonly")
        self.son_serit.pack(fill="x", pady=(12, 0))

    def son_numarayi_kopyala(self):

        if self.son_rezervasyon is not None:
            self.panel.panoya_kopyala(self.son_rezervasyon.rezervasyon_no)

    def bileti_kapat(self):

        if self.bilet is not None and self.bilet.winfo_exists():
            self.bilet.destroy()
        self.bilet = None

    def bileti_goster(self):





        if self.son_rezervasyon is None:
            return
        self.bileti_kapat()
        self.bilet = BiletPenceresi(self.panel, self.son_rezervasyon,
                                    self.son_oda, self.son_kod)





    def sifirla(self):





        self.bileti_kapat()
        self.son_rezervasyon = None
        self.son_oda = None
        self.son_kod = None
        self._son_seridi_guncelle()
        self.formu_temizle()

    def bolum_acildi(self):

        if self.ad.deger() == "":
            self.ad.odaklan()
        else:
            self.kisi.odaklan()
