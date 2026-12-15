



























import sqlite3
import tkinter
from pathlib import Path

from arayuz import tema
from arayuz import bilesenler
from arayuz import musteri_ortak
from arayuz.musteri_hesap import biletleri_oku
from arayuz.musteri_biletler import BuyukBilet, MiniBilet
from otel import tarih_araclari
from otel.hatalar import OtelHatasi
from otel.modeller import DURUM_AKTIF, DURUM_IPTAL


SORGU_GENISLIGI = 300

LISTE_BOS_ACIKLAMASI = ("Hesabınıza giriş yapmışken oluşturduğunuz rezervasyonlar "
                        "burada bilet olarak görünür.")
YETKI_MESAJI = "Bilet numarasını ve misafir kodunu kontrol edin veya hesabınıza girin."


class SorguBolumu(tkinter.Frame):





    def __init__(self, ust, panel):
        self.panel = panel
        self.t = panel.t
        self.otel = panel.uygulama.otel
        t = self.t
        tkinter.Frame.__init__(self, ust, bg=t["zemin"])


        self.gosterilen = None

        musteri_ortak.bolum_basligi(
            self, t, "04", "Rezervasyonlarım",
            "Biletlerinizi görün, ayrıntısını açın; gerekirse iptal edin.")

        govde = tkinter.Frame(self, bg=t["zemin"])
        govde.pack(fill="both", expand=True)
        self._sorgu_sutununu_kur(govde)
        self._sonuc_sutununu_kur(govde)

        self.sorgu_metni = tkinter.StringVar(master=self)
        self.numara.giris.configure(textvariable=self.sorgu_metni)
        self.sorgu_metni.trace_add("write", self._numara_degisti)
        self._detayi_bosalt()





    def _sorgu_sutununu_kur(self, govde):

        t = self.t
        sol = tkinter.Frame(govde, bg=t["zemin"], width=SORGU_GENISLIGI)
        sol.pack(side="left", fill="y")
        sol.pack_propagate(False)


        kart1 = bilesenler.Kart(sol, baslik="Numarayla Sorgula", tema=t)
        kart1.pack(fill="x")
        self.sorgu_aciklamasi = tkinter.Label(
            kart1.govde, text="", justify="left", anchor="w", bg=t["yuzey"],
            fg=t["metin_soluk"], wraplength=255, font=tema.yazi(10))
        self.sorgu_aciklamasi.pack(fill="x", pady=(0, 10))
        self.numara = bilesenler.EtiketliGiris(
            kart1.govde, "Numara (ör. BEK-2026-0001)", tema=t)
        self.numara.pack(fill="x")
        self.kod = bilesenler.EtiketliGiris(kart1.govde, "Misafir kodu", tema=t)
        self.kod.pack(fill="x")
        self.sorgu_dugmesi = bilesenler.YuvarlakButon(kart1.govde, "Biletimi Göster", tema=t,
                                                      command=self.sorgula)
        self.sorgu_dugmesi.pack(fill="x")


        self.hesap_karti = bilesenler.Kart(sol, baslik="Üye misiniz?", tema=t)
        self.hesap_karti.pack(fill="x", pady=(14, 0))
        self.hesap_aciklamasi = tkinter.Label(
            self.hesap_karti.govde, text="", justify="left", anchor="w", bg=t["yuzey"],
            fg=t["metin_soluk"], wraplength=255, font=tema.yazi(10))
        self.hesap_aciklamasi.pack(fill="x", pady=(0, 10))
        self.hesap_dugmesi = bilesenler.YuvarlakButon(
            self.hesap_karti.govde, "Üye Girişi", tur="ikincil", tema=t,
            command=self.panel.hesap_penceresini_ac)
        self.hesap_dugmesi.pack(fill="x")

        musteri_ortak.hata_genisligi_ayarla([self.numara, self.kod],
                                            SORGU_GENISLIGI - 40)

        musteri_ortak.enter_bagla([self.numara, self.kod], self.sorgula)

    def _sonuc_sutununu_kur(self, govde):



        t = self.t
        sag = tkinter.Frame(govde, bg=t["zemin"])
        sag.pack(side="left", fill="both", expand=True, padx=(18, 0))
        self.sag = sag
        sag.columnconfigure(0, weight=1)


        self.karsilama = tkinter.Frame(sag, bg=tema.DERIN_MOR)
        self.afis = tkinter.Canvas(self.karsilama, height=1, width=1,
                                   highlightthickness=0, bg=tema.DERIN_MOR)
        self.afis.pack(side="bottom", expand=True, fill="both")
        self.resim = None
        self.resim_no = 4
        self.afis.bind("<Configure>", self._resmi_yerlestir)
        self.baslik = tkinter.Label(self.karsilama, text="Biletiniz yanınızda mı?",
            bg=tema.DERIN_MOR, fg=tema.ALTIN, font=("Georgia", 22, "italic"))
        self.baslik.pack(anchor="w", padx=25, pady=(18, 5))
        self.ipucu = tkinter.Label(self.karsilama,
            text="Üye olmadan yaptığınız rezervasyonu numarası ve biletteki misafir koduyla açın. "
                 "Üyeyseniz hesabınıza girin; bütün rezervasyonlarınız burada listelenir.",
            bg=tema.DERIN_MOR, fg=tema.KREM, font=tema.yazi(11), justify="left", wraplength=590)
        self.ipucu.pack(anchor="w", padx=25, pady=(0, 18))


        self.liste_alani = tkinter.Frame(sag, bg=t["zemin"])
        liste_ust = tkinter.Frame(self.liste_alani, bg=t["zemin"])
        liste_ust.pack(fill="x", pady=(0, 8))
        tkinter.Label(liste_ust, text="Hesabımdaki rezervasyonlar", bg=t["zemin"],
                      fg=tema.DERIN_MOR, font=("Georgia", 20)).pack(side="left")
        self.liste_sayaci = tkinter.Label(liste_ust, text="", bg=t["zemin"],
                                          fg=t["metin_soluk"], font=tema.yazi(10))
        self.liste_sayaci.pack(side="right", pady=(8, 0))
        self.kaydirma = bilesenler.KaydirmaliCerceve(self.liste_alani, tema=t,
                                                     zemin=t["zemin"])
        self.kaydirma.pack(fill="both", expand=True)
        self.mini_biletler = []

        self.bos_kart = tkinter.Frame(self.liste_alani, bg=t["yuzey"],
                                      highlightthickness=1,
                                      highlightbackground=t["kenar"])
        tkinter.Label(self.bos_kart, text="Henüz rezervasyonunuz yok",
                      bg=t["yuzey"], fg=tema.DERIN_MOR,
                      font=("Georgia", 18)).pack(anchor="w", padx=24, pady=(22, 6))
        tkinter.Label(self.bos_kart, text=LISTE_BOS_ACIKLAMASI, bg=t["yuzey"],
                      fg=t["metin_soluk"], font=tema.yazi(10), justify="left",
                      wraplength=520).pack(anchor="w", padx=24)
        bilesenler.YuvarlakButon(
            self.bos_kart, "Uygun Odaları Göster", tema=t, genislik=210,
            command=lambda: self.panel.bolum_goster("arama")).pack(
                anchor="w", padx=24, pady=(14, 22))


        self.detay_alani = tkinter.Frame(sag, bg=t["zemin"])
        self.listeye_don = tkinter.Label(
            self.detay_alani, text="‹ Bütün rezervasyonlarım", bg=t["zemin"],
            fg=t["vurgu"], cursor="hand2", font=tema.yazi(10, kalin=True))
        self.listeye_don.bind("<Button-1>", lambda olay: self.listeye_geri_don())
        self.buyuk_bilet = BuyukBilet(self.detay_alani, t["zemin"])
        self.buyuk_bilet.pack(fill="x")


        fis = tkinter.Frame(self.detay_alani, bg=t["yuzey"], highlightthickness=1,
                            highlightbackground=t["kenar"])
        fis.pack(fill="x", pady=(12, 0))
        tkinter.Label(fis, text="Fiyat dökümü", bg=t["yuzey"], fg=t["metin_soluk"],
                      font=tema.yazi(9, kalin=True)).pack(anchor="w", padx=18,
                                                         pady=(12, 2))
        fis_satiri = tkinter.Frame(fis, bg=t["yuzey"])
        fis_satiri.pack(fill="x", padx=18, pady=(0, 12))
        self.dokum = tkinter.Label(fis_satiri, bg=t["yuzey"], fg=t["metin"],
                                   font=tema.yazi(10), anchor="w", justify="left")
        self.dokum.pack(side="left", fill="x")
        self.ucret_etiketi = tkinter.Label(fis_satiri, text="", bg=t["yuzey"],
                                           fg=tema.DERIN_MOR,
                                           font=tema.yazi(18, kalin=True))
        self.ucret_etiketi.pack(side="right", anchor="s")
        tkinter.Label(fis_satiri, text="Toplam ücret", bg=t["yuzey"],
                      fg=t["metin_soluk"], font=tema.yazi(9, kalin=True)).pack(
                          side="right", anchor="s", padx=(0, 12), pady=(0, 5))


        alt = tkinter.Frame(self.detay_alani, bg=t["zemin"])
        alt.pack(fill="x", pady=(12, 0))
        self.iptal_butonu = bilesenler.YuvarlakButon(
            alt, "Rezervasyonu İptal Et", tur="tehlike", tema=t,
            command=self.iptal_et)
        self.iptal_butonu.pack(side="right")
        self.not_etiketi = tkinter.Label(alt, text="", bg=t["zemin"],
                                         fg=t["metin_soluk"], anchor="w",
                                         justify="left", font=tema.yazi(10))
        self.not_etiketi.pack(side="left", fill="x")
        self._yerlesim()

    def _resmi_yerlestir(self, olay=None):


        if self.resim is None:
            try:

                yol = Path(__file__).resolve().parents[1] / "web" / "img" / f"konaklama-{self.resim_no}.png"
                self.resim = tkinter.PhotoImage(file=str(yol), format="png")
            except tkinter.TclError:
                self.afis.create_text(self.afis.winfo_width() // 2, self.afis.winfo_height() // 2,
                                      text="Beka Otel", fill=tema.ALTIN, font=("Georgia", 32, "italic"))
                return
        self.afis.delete("all")
        self.afis.create_image(self.afis.winfo_width() // 2, self.afis.winfo_height() // 2, image=self.resim)

    def _yerlesim(self):





        bilet = self.gosterilen is not None
        uye = self.panel.uygulama.uye is not None
        for alan in (self.detay_alani, self.liste_alani, self.karsilama):
            alan.grid_remove()
        self.sag.rowconfigure(0, weight=1)
        if bilet:
            self.listeye_don.pack_forget()
            if uye:
                self.listeye_don.pack(anchor="w", pady=(0, 8),
                                      before=self.buyuk_bilet)
            self.detay_alani.grid(row=0, column=0, sticky="new")
        elif uye:
            self.liste_alani.grid(row=0, column=0, sticky="nsew")
        else:
            self.karsilama.grid(row=0, column=0, sticky="nsew")





    def _numara_degisti(self, *olay):

        if self.gosterilen is not None:
            self._detayi_bosalt()
            self.panel.uygulama.bildirim.gizle()

    def _fiyat_metni(self, kayit):

        fiyat = kayit.fiyat_dokumu
        if not fiyat or fiyat.get("gecelik_fiyat") is None:
            return "Bu eski kayıtta yalnızca toplam ücret saklanmış."
        para = bilesenler.para_yaz
        satirlar = [str(kayit.gece_sayisi()) + " gece × " + para(fiyat["gecelik_fiyat"])]
        if fiyat.get("hafta_sonu_farki"):
            satirlar.append("Hafta sonu farkı  +" + para(fiyat["hafta_sonu_farki"]))
        if fiyat.get("indirim_tutari"):
            satirlar.append("İndirim (uzun konaklama)  −" + para(fiyat["indirim_tutari"]))
        return "\n".join(satirlar)

    def _detayi_bosalt(self):

        self.gosterilen = None
        self.dokum.configure(text="")
        self.ucret_etiketi.configure(text="")
        self.not_etiketi.configure(text="")
        self.iptal_butonu.durum_ayarla(False)
        self._yerlesim()

    def _detayi_goster(self, rezervasyon):

        self.gosterilen = rezervasyon

        durum = rezervasyon.gorunen_durum(self.otel.bugun())
        oda = self.otel.odalar.get(rezervasyon.oda_no)
        self.buyuk_bilet.goster(rezervasyon, oda, durum)
        self.dokum.configure(text=self._fiyat_metni(rezervasyon))
        self.ucret_etiketi.configure(
            text=bilesenler.para_yaz(rezervasyon.toplam_ucret))

        if durum == DURUM_IPTAL:
            notlar = "Bu rezervasyon iptal edilmiştir"
            if rezervasyon.iptal_zamani is not None:
                notlar += " (" + rezervasyon.iptal_zamani + ")"
            notlar += ". Oda bu tarihler için yeniden rezerve edilebilir."
        elif durum == DURUM_AKTIF:
            notlar = ""
        else:
            notlar = "Bu konaklama tamamlanmıştır; iptal edilemez."
        self.not_etiketi.configure(text=notlar)

        self.iptal_butonu.durum_ayarla(durum == DURUM_AKTIF)
        if durum == DURUM_AKTIF:
            self.iptal_butonu.pack(side="right")
        else:
            self.iptal_butonu.pack_forget()
        self._yerlesim()

    def listeye_geri_don(self):

        self.numara.ayarla("")
        self.numara.hata_temizle()
        self._detayi_bosalt()
        self._listeyi_tazele()





    def sorgula(self):






        self.numara.hata_temizle()
        self.kod.hata_temizle()
        uygulama = self.panel.uygulama
        numara = self.numara.deger().upper().replace(" ", "")
        try:
            rezervasyon = self.otel.rezervasyon_bul(numara)
            numara = rezervasyon.rezervasyon_no
            if numara not in uygulama.acik_biletler and not uygulama.hesaplar.bilet_acilabilir_mi(
                    numara, uygulama.uye, self.kod.deger()):
                raise OtelHatasi(YETKI_MESAJI)
        except OtelHatasi as hata:
            mesaj = hata.mesaj

            if "bulunamadı" in mesaj:
                mesaj = YETKI_MESAJI
            self._hatayi_goster(mesaj)
            return False
        except sqlite3.Error:
            self._hatayi_goster("Hesap bilgileri okunamadı. Programı yeniden açıp deneyin.")
            return False

        uygulama.acik_biletler.add(numara)

        self.numara.ayarla(numara)
        self._detayi_goster(rezervasyon)
        uygulama.bildirim_goster(numara + " numaralı rezervasyon açıldı.", "basari")
        return True

    def _hatayi_goster(self, mesaj):
        self._detayi_bosalt()


        kod_mu = (mesaj == YETKI_MESAJI and self.numara.deger() != ""
                  and self.panel.uygulama.uye is None)
        alan = self.kod if kod_mu else self.numara
        alan.hata_goster(mesaj)
        alan.odaklan()
        self.panel.uygulama.bildirim_goster(mesaj, "hata")

    def rezervasyonu_ac(self, rezervasyon_no):

        self.numara.ayarla(rezervasyon_no)
        self.kod.ayarla("")
        self.sorgula()

    def iptal_et(self):






        if self.gosterilen is None:
            bilesenler.uyari_goster(
                "Rezervasyon Seçilmedi",
                "Lütfen önce iptal etmek istediğiniz rezervasyonu açın.")
            return

        rezervasyon = self.gosterilen
        soru = (rezervasyon.rezervasyon_no + " numaralı rezervasyon iptal "
                "edilecek.\n\n"
                "Oda: " + str(rezervasyon.oda_no) + "\n"
                "Tarihler: "
                + tarih_araclari.tarih_yaz(rezervasyon.giris_tarihi) + " – "
                + tarih_araclari.tarih_yaz(rezervasyon.cikis_tarihi) + "\n\n"
                "Bu işlem geri alınamaz. Devam edilsin mi?")
        if not bilesenler.onay_sor("Rezervasyonu İptal Et", soru):
            return

        try:
            rezervasyon = self.otel.rezervasyon_iptal(rezervasyon.rezervasyon_no)
        except OtelHatasi as hata:

            bilesenler.hata_goster("İptal Edilemedi", hata.mesaj)
            self._gosterileni_tazele()
            return


        self._detayi_goster(rezervasyon)
        self._listeyi_tazele()
        self.panel.uygulama.bildirim_goster(
            rezervasyon.rezervasyon_no + " numaralı rezervasyon iptal edildi.",
            "basari")

    def _listeyi_doldur(self, kayitlar):

        for bilet in self.mini_biletler:
            bilet.destroy()
        self.mini_biletler = []
        bugun = self.otel.bugun()
        aktif = 0
        for rezervasyon in kayitlar:
            durum = rezervasyon.gorunen_durum(bugun)
            aktif += durum == DURUM_AKTIF
            bilet = MiniBilet(
                self.kaydirma.icerik, rezervasyon,
                self.otel.odalar.get(rezervasyon.oda_no), durum,
                lambda no=rezervasyon.rezervasyon_no: self.listeden_ac(no),
                self.t["zemin"])
            bilet.pack(fill="x", pady=(0, 12))
            self.mini_biletler.append(bilet)
        if kayitlar:
            self.liste_sayaci.configure(
                text=str(len(kayitlar)) + " rezervasyon  ·  " + str(aktif) + " aktif")
            self.bos_kart.pack_forget()
            self.kaydirma.pack(fill="both", expand=True)
        else:
            self.liste_sayaci.configure(text="")
            self.kaydirma.pack_forget()
            self.bos_kart.pack(fill="x")
        self.kaydirma.basa_don()

    def _listeyi_tazele(self):

        uygulama = self.panel.uygulama
        if not uygulama.uye:
            self._listeyi_doldur([])
            return
        try:
            numaralar = uygulama.hesaplar.biletler(uygulama.uye)
        except sqlite3.Error:
            numaralar = []
        self._listeyi_doldur(biletleri_oku(self.otel, numaralar))

    def _gosterileni_tazele(self):

        if self.gosterilen is None:
            return
        try:
            rezervasyon = self.otel.rezervasyon_bul(self.gosterilen.rezervasyon_no)
        except OtelHatasi:
            self._detayi_bosalt()
            return
        self._detayi_goster(rezervasyon)

    def listeden_ac(self, rezervasyon_no):





        try:
            rezervasyon = self.otel.rezervasyon_bul(rezervasyon_no)
        except OtelHatasi as hata:
            bilesenler.hata_goster("Rezervasyon Bulunamadı", hata.mesaj)
            return
        self.numara.hata_temizle()
        self.kod.hata_temizle()
        self.numara.ayarla(rezervasyon.rezervasyon_no)
        self._detayi_goster(rezervasyon)

    def uye_degisti(self):

        uygulama = self.panel.uygulama
        uye = uygulama.uye
        if uye:
            self.sorgu_aciklamasi.configure(
                text="Hesabınızdaki biletler sağda listelenir. Başka bir bileti numarasıyla da açabilirsiniz.")
            self.kod.pack_forget()
            self.hesap_karti.baslik_ayarla("Hesabım")
            self.hesap_aciklamasi.configure(text=uye)
            self.hesap_dugmesi.metin_ayarla("Hesabımı Aç")
        else:
            self.sorgu_aciklamasi.configure(
                text="Biletinizdeki BEK ile başlayan numarayı ve misafir kodunu girin.")
            self.kod.pack(fill="x", before=self.sorgu_dugmesi)
            self.hesap_karti.baslik_ayarla("Üye misiniz?")
            self.hesap_aciklamasi.configure(
                text="Giriş yaparsanız bütün rezervasyonlarınız burada listelenir.")
            self.hesap_dugmesi.metin_ayarla("Üye Girişi")
        self.numara.ayarla("")
        self.kod.ayarla("")
        self.numara.hata_temizle()
        self.kod.hata_temizle()
        self._detayi_bosalt()
        self._listeyi_tazele()





    def sifirla(self):






        self.uye_degisti()

    def bolum_acildi(self):





        self._gosterileni_tazele()
        self._listeyi_tazele()
        self.numara.odaklan()
