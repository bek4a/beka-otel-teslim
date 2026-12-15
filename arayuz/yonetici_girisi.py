






















import tkinter

from arayuz import tema
from arayuz import bilesenler
from otel.hatalar import OtelHatasi

EN_FAZLA_DENEME = 5
BEKLEME_SURESI = 30


class YoneticiGirisi(tkinter.Frame):





    def __init__(self, ust, uygulama):
        self.t = tema.YONETICI_TEMA
        t = self.t
        tkinter.Frame.__init__(self, ust, bg=t["zemin"])
        self.uygulama = uygulama

        self.hatali_deneme = 0
        self.kilitli = False
        self.kalan_sure = 0
        self.sifre_gorunur = False



        form_blogu = tkinter.Frame(self, bg=t["zemin"])
        form_blogu.place(relx=0, rely=0, relwidth=0.58, relheight=1)
        self._formu_kur(form_blogu)

        self.tuval = tkinter.Canvas(self, bg=tema.DERIN_MOR,
                                    highlightthickness=0, bd=0)
        self.tuval.place(relx=0.58, rely=0, relwidth=0.42, relheight=1)
        self.tuval.bind("<Configure>", self._motifi_ciz)



    def _formu_kur(self, blok):

        t = self.t
        zemin = t["zemin"]


        alt = tkinter.Frame(blok, bg=zemin)
        alt.pack(side="bottom", fill="x", padx=(96, 40), pady=(0, 30))
        bilesenler.YuvarlakButon(alt, "‹  Ana sayfaya dön", tur="hayalet",
                                 tema=t, command=self.ana_sayfaya_don).pack(
                                     side="left")

        icerik = tkinter.Frame(blok, bg=zemin)
        icerik.pack(fill="both", expand=True, padx=(96, 40), pady=(84, 0))

        tkinter.Label(icerik, text="YÖNETİCİ GİRİŞİ", bg=zemin, fg=t["altin"],
                      anchor="w", font=tema.yazi(10, kalin=True)).pack(fill="x")
        tkinter.Label(icerik, text="Yönetim paneline\ngiriş yapın", bg=zemin,
                      fg=t["metin"], anchor="w", justify="left",
                      font=tema.yazi(30, kalin=True)).pack(fill="x", pady=(6, 0))
        tkinter.Label(icerik,
                      text="Bu bölüm yalnızca otel yöneticisi içindir.",
                      bg=zemin, fg=t["metin_soluk"], anchor="w",
                      font=tema.yazi(11)).pack(fill="x", pady=(10, 26))



        self.kullanici_adi = bilesenler.EtiketliGiris(
            icerik, "Kullanıcı Adı", tema=t, genislik=34)
        self.kullanici_adi.pack(anchor="w")

        self.sifre = bilesenler.EtiketliGiris(
            icerik, "Şifre", tema=t, genislik=34, gizli=True)
        self.sifre.pack(anchor="w", pady=(6, 0))


        self.kullanici_adi.giris.bind("<Return>", self.giris_yap)
        self.sifre.giris.bind("<Return>", self.giris_yap)


        self.durum_etiketi = tkinter.Label(icerik, text="", bg=zemin,
                                           fg=t["hata"], anchor="w",
                                           justify="left", wraplength=440,
                                           font=tema.yazi(10, kalin=True))
        self.durum_etiketi.pack(fill="x", pady=(2, 12))

        butonlar = tkinter.Frame(icerik, bg=zemin)
        butonlar.pack(anchor="w")
        self.giris_butonu = bilesenler.YuvarlakButon(
            butonlar, "Giriş Yap", tema=t, command=self.giris_yap,
            genislik=170, yukseklik=44, yazi_boyutu=11)
        self.giris_butonu.pack(side="left")
        self.goster_butonu = bilesenler.YuvarlakButon(
            butonlar, "Şifreyi göster", tur="hayalet", tema=t,
            command=self.sifreyi_goster_gizle, genislik=150, yukseklik=44)
        self.goster_butonu.pack(side="left", padx=(12, 0))



    def _motifi_ciz(self, olay=None):

        tuval = self.tuval
        tuval.delete("all")
        genislik = tuval.winfo_width()
        yukseklik = tuval.winfo_height()
        if genislik <= 1 or yukseklik <= 1:
            return

        orta_x = genislik // 2
        ust = yukseklik // 2 - 190


        tuval.create_oval(orta_x - 34, ust, orta_x + 34, ust + 68,
                          outline=tema.ALTIN, width=6)

        for i in range(3):
            y = ust + 72 + i * 16
            tuval.create_oval(orta_x - 6, y, orta_x + 6, y + 14,
                              outline=tema.ALTIN, width=3)


        plaka_ust = ust + 122
        plaka_alt = plaka_ust + 220
        bilesenler.yuvarlak_dikdortgen(tuval, orta_x - 78, plaka_ust,
                                       orta_x + 78, plaka_alt, 26, tema.ALTIN)
        tuval.create_oval(orta_x - 9, plaka_ust + 14, orta_x + 9,
                          plaka_ust + 32, fill=tema.DERIN_MOR,
                          outline=tema.DERIN_MOR)



        tuval.create_text(orta_x, plaka_ust + 64, text="ODA", fill=tema.DERIN_MOR,
                          font=tema.yazi(10, kalin=True))
        tuval.create_text(orta_x, plaka_ust + 116, text="00",
                          fill=tema.DERIN_MOR, font=tema.yazi(50, kalin=True))
        tuval.create_line(orta_x - 44, plaka_ust + 160, orta_x + 44,
                          plaka_ust + 160, fill=tema.DERIN_MOR, width=2)
        tuval.create_text(orta_x, plaka_ust + 184, text="YÖNETİM",
                          fill=tema.TURUNCU, font=tema.yazi(12, kalin=True))

        tuval.create_text(orta_x, plaka_alt + 44, text="BEKA OTEL",
                          fill=tema.ACIK_MOR_YAZI,
                          font=tema.yazi(10, kalin=True))



    def giris_yap(self, olay=None):






        if self.kilitli:
            return

        self.kullanici_adi.hata_temizle()
        self.sifre.hata_temizle()
        self.durum_etiketi.configure(text="")

        ad = self.kullanici_adi.deger()


        sifre = self.sifre.giris.get()



        bos_var = False
        if ad == "":
            self.kullanici_adi.hata_goster("Kullanıcı adını yazın.")
            bos_var = True
        if sifre == "":
            self.sifre.hata_goster("Şifreyi yazın.")
            bos_var = True
        if bos_var:
            return

        try:
            self.uygulama.otel.yonetici_girisi(ad, sifre)
        except OtelHatasi as hata:
            self._hatali_giris(hata.mesaj)
            return


        self.hatali_deneme = 0
        self.sifre.ayarla("")
        self.uygulama.yonetici_oturumu_acik = True
        self.uygulama.sayfa_goster("yonetici")
        self.uygulama.bildirim_goster("Yönetici girişi başarılı.", "basari")

    def _hatali_giris(self, mesaj):

        self.hatali_deneme = self.hatali_deneme + 1
        kalan_hak = EN_FAZLA_DENEME - self.hatali_deneme
        self.sifre.ayarla("")

        if kalan_hak <= 0:

            mesaj = (mesaj + "\n" + str(EN_FAZLA_DENEME) + " hatalı deneme "
                     "yapıldı. Giriş " + str(BEKLEME_SURESI)
                     + " saniyeliğine kilitlendi.")
            self._kilitle()
        else:
            mesaj = mesaj + "\nKalan deneme hakkı: " + str(kalan_hak)

            self.durum_etiketi.configure(text=mesaj)
            self.sifre.hata_goster("")
            self.sifre.odaklan()


        bilesenler.hata_goster("Giriş Başarısız", mesaj)



    def _kilitle(self):

        self.kilitli = True
        self.kalan_sure = BEKLEME_SURESI
        self.kullanici_adi.durum_ayarla(False)
        self.sifre.durum_ayarla(False)
        self.giris_butonu.durum_ayarla(False)
        self._geri_say()

    def _geri_say(self):






        if self.kalan_sure <= 0:
            self._kilidi_ac()
            return
        self.durum_etiketi.configure(
            text="Çok fazla hatalı deneme yapıldı. " + str(self.kalan_sure)
            + " saniye sonra yeniden deneyebilirsiniz.")
        self.kalan_sure = self.kalan_sure - 1
        self.geri_sayim = self.after(1000, self._geri_say)

    def destroy(self):




        if getattr(self, "geri_sayim", None) is not None:
            self.after_cancel(self.geri_sayim)
            self.geri_sayim = None
        super().destroy()

    def _kilidi_ac(self):

        self.kilitli = False
        self.hatali_deneme = 0
        self.kullanici_adi.durum_ayarla(True)
        self.sifre.durum_ayarla(True)
        self.giris_butonu.durum_ayarla(True)
        self.sifre.hata_temizle()
        self.durum_etiketi.configure(text="")



    def sifreyi_goster_gizle(self):

        self.sifre_gorunur = not self.sifre_gorunur
        if self.sifre_gorunur:

            self.sifre.giris.configure(show="")
            self.goster_butonu.metin_ayarla("Şifreyi gizle")
        else:
            self.sifre.giris.configure(show="•")
            self.goster_butonu.metin_ayarla("Şifreyi göster")

    def ana_sayfaya_don(self):
        self.uygulama.sayfa_goster("ana")



    def sayfa_acildi(self):





        self.kullanici_adi.ayarla("")
        self.sifre.ayarla("")
        self.kullanici_adi.hata_temizle()
        self.sifre.hata_temizle()
        if self.sifre_gorunur:
            self.sifreyi_goster_gizle()
        if not self.kilitli:
            self.durum_etiketi.configure(text="")
            self.kullanici_adi.odaklan()
