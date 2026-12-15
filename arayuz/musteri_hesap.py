


















import sqlite3
import tkinter

from arayuz import tema
from arayuz import bilesenler
from arayuz import musteri_ortak
from otel import tarih_araclari
from otel.hatalar import OtelHatasi

PENCERE_GENISLIGI = 460
PROFIL_GENISLIGI = 820
GOSTERILEN_BILET = 5


class HesapPenceresi(tkinter.Toplevel):





    def __init__(self, panel):
        tkinter.Toplevel.__init__(self, panel)
        self.panel = panel
        self.uygulama = panel.uygulama
        self.t = panel.t
        self.title("Beka Otel — Üyelik")
        self.configure(bg=self.t["zemin"])
        self.resizable(False, False)
        self.transient(panel.winfo_toplevel())
        self.bind("<Escape>", lambda olay: self.destroy())
        self.icerik = None
        self.goster("profil" if self.uygulama.uye else "uye_giris")

        self.grab_set()



    def goster(self, mod):

        t = self.t
        self.mod = mod
        if self.icerik is not None:
            self.icerik.destroy()
        self.icerik = tkinter.Frame(self, bg=t["zemin"])
        self.icerik.pack(fill="both", expand=True, padx=26, pady=(20, 22))
        profil = mod == "profil"
        giris = mod == "uye_giris"
        baslik = "Hesabım" if profil else "Üye girişi" if giris else "Üye olun"
        tkinter.Label(self.icerik, text=baslik, bg=t["zemin"], fg=t["ana"],
                      font=("Georgia", 24, "italic")).pack(anchor="w")
        if profil:
            alt = self.uygulama.uye
        elif giris:
            alt = "Rezervasyonlarınızı görüntüleyin ve yönetin."
        else:
            alt = "Bilgilerinizi kaydedin, sonraki rezervasyonlarınızı daha hızlı tamamlayın."
        tkinter.Label(self.icerik, text=alt, bg=t["zemin"], fg=t["metin_soluk"],
                      font=tema.yazi(10), justify="left", anchor="w",
                      wraplength=PENCERE_GENISLIGI - 52).pack(fill="x", pady=(2, 12))
        if profil:
            self._profili_kur()
        else:
            self._giris_formunu_kur(giris)
        self._ortala()

    def _alan(self, ust, etiket, gizli=False):
        alan = bilesenler.EtiketliGiris(ust, etiket, tema=self.t, gizli=gizli,
                                        zemin=self.t["zemin"])
        alan.pack(fill="x")
        return alan

    def _durum_etiketi(self, ust):
        etiket = tkinter.Label(ust, text="", bg=self.t["zemin"], fg=self.t["hata"],
                               font=tema.yazi(10, kalin=True), justify="left",
                               anchor="w", wraplength=PENCERE_GENISLIGI - 52)
        etiket.pack(fill="x", pady=(2, 6))
        return etiket

    def _giris_formunu_kur(self, giris):
        t = self.t
        self.posta = self._alan(self.icerik, "E-posta")
        if not giris:
            iki = tkinter.Frame(self.icerik, bg=t["zemin"])
            iki.pack(fill="x")
            iki.columnconfigure((0, 1), weight=1, uniform="ad")
            self.ad = bilesenler.EtiketliGiris(iki, "Ad", tema=t, zemin=t["zemin"], genislik=12)
            self.ad.grid(row=0, column=0, sticky="ew", padx=(0, 8))
            self.soyad = bilesenler.EtiketliGiris(iki, "Soyad", tema=t, zemin=t["zemin"], genislik=12)
            self.soyad.grid(row=0, column=1, sticky="ew")
            self.telefon = self._alan(self.icerik, "Telefon (ör. 0532 111 22 33)")
        self.parola = self._alan(self.icerik, "Şifre (en az 10 karakter)", gizli=True)
        self.durum = self._durum_etiketi(self.icerik)
        bilesenler.YuvarlakButon(self.icerik, "Giriş Yap" if giris else "Hesap Oluştur",
                                 tema=t, zemin=t["zemin"], command=self.gonder).pack(fill="x")
        bilesenler.YuvarlakButon(
            self.icerik, "Hesabınız yok mu? Üye olun" if giris else "Zaten üye misiniz? Giriş yapın",
            tur="hayalet", tema=t, zemin=t["zemin"],
            command=lambda: self.goster("uye_kayit" if giris else "uye_giris")).pack(fill="x", pady=(8, 0))
        alanlar = [self.posta, self.parola] + ([] if giris else [self.ad, self.soyad, self.telefon])
        musteri_ortak.enter_bagla(alanlar, self.gonder)
        self.posta.odaklan()

    def _profili_kur(self):
        t = self.t
        hesaplar = self.uygulama.hesaplar
        posta = self.uygulama.uye
        try:
            profil = hesaplar.profil(posta)
            numaralar = hesaplar.biletler(posta)
        except (OtelHatasi, sqlite3.Error):
            self.uygulama.uye_ayarla(None)
            self.goster("uye_giris")
            return



        sutunlar = tkinter.Frame(self.icerik, bg=t["zemin"])
        sutunlar.pack(fill="both", expand=True)
        sutunlar.columnconfigure((0, 1), weight=1, uniform="sutun")
        sol = tkinter.Frame(sutunlar, bg=t["zemin"])
        sol.grid(row=0, column=0, sticky="nsew", padx=(0, 22))
        sag = tkinter.Frame(sutunlar, bg=t["zemin"])
        sag.grid(row=0, column=1, sticky="nsew")


        tkinter.Label(sol, text="Rezervasyonlarım", bg=t["zemin"], fg=t["metin"],
                      font=tema.yazi(11, kalin=True)).pack(anchor="w")
        liste = tkinter.Frame(sol, bg=t["zemin"])
        liste.pack(fill="x", pady=(4, 10))
        kayitlar = biletleri_oku(self.uygulama.otel, numaralar)
        if not kayitlar:
            tkinter.Label(liste, text="Henüz rezervasyonunuz yok.", bg=t["zemin"],
                          fg=t["metin_soluk"], font=tema.yazi(10)).pack(anchor="w")
        for rezervasyon in kayitlar[:GOSTERILEN_BILET]:
            bilet_satiri(liste, t, self.uygulama.otel, rezervasyon,
                         lambda no=rezervasyon.rezervasyon_no: self._bileti_ac(no))
        if len(kayitlar) > GOSTERILEN_BILET:
            bilesenler.YuvarlakButon(liste, "Bütün rezervasyonlarımı göster (" + str(len(kayitlar)) + ")",
                                     tur="hayalet", tema=t, zemin=t["zemin"],
                                     command=self._listeye_git).pack(fill="x", pady=(4, 0))


        tkinter.Label(sag, text="İletişim bilgilerim", bg=t["zemin"], fg=t["metin"],
                      font=tema.yazi(11, kalin=True)).pack(anchor="w")
        iki = tkinter.Frame(sag, bg=t["zemin"])
        iki.pack(fill="x")
        iki.columnconfigure((0, 1), weight=1, uniform="ad")
        self.ad = bilesenler.EtiketliGiris(iki, "Ad", tema=t, zemin=t["zemin"], genislik=12)
        self.ad.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.soyad = bilesenler.EtiketliGiris(iki, "Soyad", tema=t, zemin=t["zemin"], genislik=12)
        self.soyad.grid(row=0, column=1, sticky="ew")
        self.telefon = self._alan(sag, "Telefon")
        self.ad.ayarla(profil["ad"])
        self.soyad.ayarla(profil["soyad"])
        self.telefon.ayarla(profil["telefon"])
        self.durum = self._durum_etiketi(sag)
        bilesenler.YuvarlakButon(sag, "Bilgileri Kaydet", tema=t, zemin=t["zemin"],
                                 command=self.profili_kaydet).pack(fill="x")


        self.sifre_dugmesi = bilesenler.YuvarlakButon(
            sag, "Şifremi Değiştir  ▼", tur="hayalet", tema=t, zemin=t["zemin"],
            command=self._sifre_bolumunu_ac)
        self.sifre_dugmesi.pack(fill="x", pady=(10, 0))
        self.sifre_bolumu = tkinter.Frame(sag, bg=t["zemin"])
        self.eski_parola = self._alan(self.sifre_bolumu, "Mevcut şifre", gizli=True)
        self.yeni_parola = self._alan(self.sifre_bolumu, "Yeni şifre (en az 10 karakter)", gizli=True)
        self.tekrar = self._alan(self.sifre_bolumu, "Yeni şifre (tekrar)", gizli=True)
        self.sifre_durumu = self._durum_etiketi(self.sifre_bolumu)
        bilesenler.YuvarlakButon(self.sifre_bolumu, "Şifreyi Değiştir", tema=t, zemin=t["zemin"],
                                 command=self.parolayi_degistir).pack(fill="x")
        musteri_ortak.enter_bagla([self.eski_parola, self.yeni_parola, self.tekrar],
                                  self.parolayi_degistir)
        musteri_ortak.enter_bagla([self.ad, self.soyad, self.telefon], self.profili_kaydet)

        self.cikis_dugmesi = bilesenler.YuvarlakButon(
            sol, "Çıkış Yap", tur="ikincil", tema=t, zemin=t["zemin"],
            command=self.cikis_yap)
        self.cikis_dugmesi.pack(fill="x", side="bottom")



    def gonder(self):

        hesaplar = self.uygulama.hesaplar
        try:
            if self.mod == "uye_giris":
                posta = hesaplar.giris(self.posta.deger(), self.parola.giris.get())
            else:
                posta = hesaplar.kayit(self.posta.deger(), self.parola.giris.get(),
                                       self.ad.deger(), self.soyad.deger(), self.telefon.deger())
        except OtelHatasi as hata:
            self._mesaj(self.durum, hata.mesaj)
            return
        except sqlite3.Error:
            self._mesaj(self.durum, "Hesap bilgileri okunamadı. Programı yeniden açıp deneyin.")
            return
        self.uygulama.uye_ayarla(posta)
        self.uygulama.bildirim_goster(
            "Hesabınıza giriş yapıldı." if self.mod == "uye_giris" else "Üyeliğiniz oluşturuldu.",
            "basari")
        self.destroy()

    def profili_kaydet(self):
        try:
            self.uygulama.hesaplar.profil_guncelle(
                self.uygulama.uye, self.ad.deger(), self.soyad.deger(), self.telefon.deger())
        except OtelHatasi as hata:
            self._mesaj(self.durum, hata.mesaj)
            return
        self._mesaj(self.durum, "Bilgileriniz güncellendi.", basarili=True)
        self.panel.uye_degisti()

    def _sifre_bolumunu_ac(self):
        if self.sifre_bolumu.winfo_ismapped():
            self.sifre_bolumu.pack_forget()
            self.sifre_dugmesi.metin_ayarla("Şifremi Değiştir  ▼")
        else:
            self.sifre_bolumu.pack(fill="x", pady=(6, 0))
            self.sifre_dugmesi.metin_ayarla("Şifremi Değiştir  ▲")
            self.eski_parola.odaklan()
        self._ortala()

    def parolayi_degistir(self):
        yeni = self.yeni_parola.giris.get()
        if yeni != self.tekrar.giris.get():
            self._mesaj(self.sifre_durumu, "Yeni şifreler birbiriyle aynı değil.")
            return
        try:
            self.uygulama.hesaplar.parola_degistir(
                self.uygulama.uye, self.eski_parola.giris.get(), yeni)
        except OtelHatasi as hata:
            self._mesaj(self.sifre_durumu, hata.mesaj)
            return
        for alan in (self.eski_parola, self.yeni_parola, self.tekrar):
            alan.ayarla("")
        self._mesaj(self.sifre_durumu, "Şifreniz değiştirildi.", basarili=True)

    def cikis_yap(self):
        self.uygulama.uye_ayarla(None)
        self.uygulama.bildirim_goster("Hesabınızdan çıkış yapıldı.", "bilgi")
        self.destroy()

    def _bileti_ac(self, numara):
        self.destroy()
        self.panel.rezervasyonu_goster(numara)

    def _listeye_git(self):
        self.destroy()
        self.panel.bolum_goster("sorgu")



    def _mesaj(self, etiket, metin, basarili=False):
        etiket.configure(text=metin, fg=self.t["basari"] if basarili else self.t["hata"])

    def _ortala(self):
        self.update_idletasks()
        ana = self.panel.winfo_toplevel()
        en_az = PROFIL_GENISLIGI if self.mod == "profil" else PENCERE_GENISLIGI
        genislik = max(en_az, self.winfo_reqwidth())
        yukseklik = self.winfo_reqheight()
        x = max(0, ana.winfo_rootx() + (ana.winfo_width() - genislik) // 2)
        y = max(0, ana.winfo_rooty() + (ana.winfo_height() - yukseklik) // 2)
        self.geometry(str(genislik) + "x" + str(yukseklik) + "+" + str(x) + "+" + str(y))


def biletleri_oku(otel, numaralar):

    kayitlar = []
    for numara in numaralar:
        try:
            kayitlar.append(otel.rezervasyon_bul(numara))
        except OtelHatasi:
            pass
    return kayitlar


def bilet_satiri(ust, t, otel, rezervasyon, komut):

    durum = rezervasyon.gorunen_durum(otel.bugun())
    oda = otel.odalar.get(rezervasyon.oda_no)
    oda_metni = "Oda " + str(rezervasyon.oda_no) + (" · " + oda.oda_tipi if oda else "")
    satir = tkinter.Frame(ust, bg=t["yuzey"], highlightthickness=1,
                          highlightbackground=t["kenar"], cursor="hand2", takefocus=1)
    satir.pack(fill="x", pady=(0, 5))
    sol = tkinter.Frame(satir, bg=t["yuzey"])
    sol.pack(side="left", fill="x", expand=True, padx=10, pady=6)
    tkinter.Label(sol, text=rezervasyon.rezervasyon_no, bg=t["yuzey"], fg=t["ana"],
                  font=tema.yazi(11, kalin=True), anchor="w").pack(fill="x")
    tkinter.Label(sol, text=oda_metni + " · " + tarih_araclari.tarih_yaz(rezervasyon.giris_tarihi)
                  + " – " + tarih_araclari.tarih_yaz(rezervasyon.cikis_tarihi),
                  bg=t["yuzey"], fg=t["metin_soluk"], font=tema.yazi(9), anchor="w").pack(fill="x")
    rozet = tkinter.Label(satir, text=durum, bg=musteri_ortak.durum_rengi(t, durum),
                          fg=tema.BEYAZ, font=tema.yazi(9, kalin=True), padx=8, pady=2)
    rozet.pack(side="right", padx=10)
    for parca in (satir, sol, rozet) + tuple(sol.winfo_children()):
        parca.bind("<Button-1>", lambda olay: komut())
    satir.bind("<Return>", lambda olay: komut())
    satir.bind("<FocusIn>", lambda olay: satir.configure(highlightbackground=t["vurgu"]))
    satir.bind("<FocusOut>", lambda olay: satir.configure(highlightbackground=t["kenar"]))
    return satir
