





























import tkinter

from arayuz import tema
from arayuz import bilesenler
from arayuz.yonetici_ortak import YoneticiBolumu
from otel import dogrulama
from otel import ornek_veri
from otel.hatalar import OtelHatasi, DogrulamaHatasi


def yuzde_metni(oran):






    yuzde = round(oran * 100, 2)
    if yuzde == int(yuzde):
        return str(int(yuzde))
    return str(yuzde).replace(".", ",")


class AyarlarBolumu(YoneticiBolumu):


    def __init__(self, ust, panel):
        YoneticiBolumu.__init__(
            self, ust, panel, "Ayarlar",
            "Fiyatlandırma kuralları, yönetici şifresi ve demo verisi")
        t = self.t

        self.kaydirma = bilesenler.KaydirmaliCerceve(self.govde, tema=t)
        self.kaydirma.pack(fill="both", expand=True)
        alan = self.kaydirma.icerik


        ust_satir = tkinter.Frame(alan, bg=t["zemin"])
        ust_satir.pack(fill="x")
        ust_satir.columnconfigure(0, weight=1, uniform="ayar")
        ust_satir.columnconfigure(1, weight=1, uniform="ayar")

        self._fiyat_kartini_kur(ust_satir)
        self._sifre_kartini_kur(ust_satir)
        self._demo_kartini_kur(alan)





    def _fiyat_kartini_kur(self, ust):

        t = self.t
        zemin = t["yuzey"]
        kart = bilesenler.Kart(ust, baslik="Fiyatlandırma Kuralları", tema=t)
        kart.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        govde = kart.govde

        self.zam = bilesenler.EtiketliGiris(
            govde, "Hafta Sonu Farkı (%)  —  Cuma ve Cumartesi geceleri",
            tema=t, zemin=zemin)
        self.zam.pack(fill="x")
        self.indirim_gecesi = bilesenler.EtiketliGiris(
            govde, "Uzun Konaklama Eşiği (gece)  —  indirim kaç geceden başlar",
            tema=t, zemin=zemin)
        self.indirim_gecesi.pack(fill="x")
        self.indirim = bilesenler.EtiketliGiris(
            govde, "Uzun Konaklama İndirimi (%)", tema=t, zemin=zemin)
        self.indirim.pack(fill="x")


        self.kural_ozeti = tkinter.Label(
            govde, text="", bg=t["giris_zemin"], fg=t["altin"],
            font=tema.yazi(10), anchor="w", justify="left", wraplength=330,
            padx=12, pady=10)
        self.kural_ozeti.pack(fill="x", pady=(2, 8))
        tkinter.Label(govde, text="Oran 0 yazılırsa o kural kapanır. Mevcut "
                      "rezervasyonların ücreti değişmez.", bg=zemin,
                      fg=t["metin_soluk"], font=tema.yazi(9), anchor="w",
                      justify="left", wraplength=330).pack(fill="x",
                                                          pady=(0, 12))

        bilesenler.YuvarlakButon(govde, "Kuralları Kaydet", tema=t, zemin=zemin,
                                 command=self.fiyat_kurallarini_kaydet).pack(
                                     anchor="w")

    def _sifre_kartini_kur(self, ust):

        t = self.t
        zemin = t["yuzey"]
        kart = bilesenler.Kart(ust, baslik="Yönetici Şifresi", tema=t)
        kart.grid(row=0, column=1, sticky="nsew", padx=(0, 12))
        govde = kart.govde


        self.eski_sifre = bilesenler.EtiketliGiris(
            govde, "Mevcut Şifre", tema=t, gizli=True, zemin=zemin)
        self.eski_sifre.pack(fill="x")
        self.yeni_sifre = bilesenler.EtiketliGiris(
            govde, "Yeni Şifre (en az 6 karakter)", tema=t, gizli=True,
            zemin=zemin)
        self.yeni_sifre.pack(fill="x")
        self.yeni_sifre_tekrar = bilesenler.EtiketliGiris(
            govde, "Yeni Şifre (tekrar)", tema=t, gizli=True, zemin=zemin)
        self.yeni_sifre_tekrar.pack(fill="x")

        tkinter.Label(
            govde, bg=t["giris_zemin"], fg=t["metin_soluk"], font=tema.yazi(10),
            anchor="w", justify="left", wraplength=330, padx=12, pady=10,
            text="Şifre dosyada açık yazıyla saklanmaz; yalnızca özeti "
                 "(SHA-256) tutulur.").pack(fill="x", pady=(2, 12))

        bilesenler.YuvarlakButon(govde, "Şifreyi Değiştir", tur="ikincil",
                                 tema=t, zemin=zemin,
                                 command=self.sifre_degistir).pack(anchor="w")

    def _demo_kartini_kur(self, alan):

        t = self.t
        zemin = t["yuzey"]
        kart = bilesenler.Kart(alan, baslik="Demo Verisi", tema=t)
        kart.pack(fill="x", padx=(0, 12), pady=(12, 6))
        govde = kart.govde

        bilesenler.YuvarlakButon(govde, "Demo Verisi Yükle", tur="hayalet",
                                 tema=t, zemin=zemin,
                                 command=self.demo_verisi_yukle).pack(
                                     side="right", padx=(16, 0))
        tkinter.Label(
            govde, bg=zemin, fg=t["metin_soluk"], font=tema.yazi(10),
            anchor="w", justify="left", wraplength=520,
            text="Geçmiş, bugün ve ileri tarihli örnek rezervasyonlar ekler; "
                 "böylece özet, grafikler ve takvim dolu görünür. Mevcut "
                 "kayıtlar silinmez; dolu tarihlere denk gelen ya da daha önce "
                 "eklenmiş örnekler atlanır.").pack(side="left", fill="x",
                                                   expand=True)





    def yenile(self):

        ayarlar = self.otel.ayarlar["fiyatlandirma"]
        zam = ayarlar["hafta_sonu_zam_orani"]
        gece = ayarlar["uzun_konaklama_gece"]
        indirim = ayarlar["uzun_konaklama_indirim_orani"]

        self.zam.ayarla(yuzde_metni(zam))
        self.indirim_gecesi.ayarla(gece)
        self.indirim.ayarla(yuzde_metni(indirim))


        if zam > 0:
            zam_cumlesi = ("Cuma ve Cumartesi geceleri %" + yuzde_metni(zam)
                           + " fark uygulanıyor.")
        else:
            zam_cumlesi = "Hafta sonu farkı kapalı."
        if indirim > 0:
            indirim_cumlesi = (str(gece) + " gece ve üzeri konaklamalarda %"
                               + yuzde_metni(indirim) + " indirim uygulanıyor.")
        else:
            indirim_cumlesi = "Uzun konaklama indirimi kapalı."
        self.kural_ozeti.configure(text=zam_cumlesi + "\n" + indirim_cumlesi)

        self._sifre_kutularini_bosalt()

    def _sifre_kutularini_bosalt(self):

        self.eski_sifre.ayarla("")
        self.yeni_sifre.ayarla("")
        self.yeni_sifre_tekrar.ayarla("")





    def fiyat_kurallarini_kaydet(self):






        try:
            self.otel.fiyat_ayarlarini_guncelle(
                self._orana_cevir(self.zam.deger(), "Hafta sonu zam oranı"),
                self.indirim_gecesi.deger(),
                self._orana_cevir(self.indirim.deger(),
                                  "Uzun konaklama indirim oranı"))
        except OtelHatasi as hata:
            self.hata_bildir("Kurallar Kaydedilemedi", hata)
            return
        self.yenile()
        self.basari_bildir("Fiyatlandırma kuralları kaydedildi.")

    def _orana_cevir(self, metin, alan_adi):

















        if metin == "":
            return metin

        yuzde = dogrulama.ondalik_sayiya_cevir(metin, alan_adi)


        sade = metin.replace("%", "").replace(" ", "").replace(",", ".")
        if "." in sade and len(sade.split(".")[-1]) > 2:
            raise DogrulamaHatasi(
                alan_adi + " en fazla iki ondalık basamak içerebilir "
                "(ör. 12,5 ya da 7,25).")
        if yuzde > 100:
            raise DogrulamaHatasi(alan_adi + " %100'den büyük olamaz.")
        return yuzde / 100

    def sifre_degistir(self):








        eski = self.eski_sifre.giris.get()
        yeni = self.yeni_sifre.giris.get()
        tekrar = self.yeni_sifre_tekrar.giris.get()

        if yeni != tekrar:
            bilesenler.hata_goster(
                "Şifre Değiştirilemedi",
                "Yeni şifre ile tekrarı aynı değil. İkisini de aynı yazın.")
            return
        try:
            self.otel.yonetici_sifre_degistir(eski, yeni)
        except OtelHatasi as hata:
            self.hata_bildir("Şifre Değiştirilemedi", hata)
            return
        self._sifre_kutularini_bosalt()
        self.basari_bildir("Yönetici şifresi değiştirildi.")

    def demo_verisi_yukle(self):

        onay = bilesenler.onay_sor(
            "Demo Verisi Yüklensin mi?",
            "Otele örnek rezervasyonlar eklenecek. Mevcut kayıtlar silinmez.\n"
            "Devam edilsin mi?")
        if not onay:
            return
        try:
            eklenenler = ornek_veri.demo_rezervasyonlari_olustur(self.otel)
        except OtelHatasi as hata:
            self.hata_bildir("Demo Verisi Yüklenemedi", hata)
            return

        if len(eklenenler) == 0:
            bilesenler.bilgi_goster(
                "Demo Verisi",
                "Eklenecek yeni örnek kayıt bulunamadı. Örnekler daha önce "
                "yüklenmiş ya da odalar o tarihlerde dolu olabilir.")
        else:
            self.basari_bildir(str(len(eklenenler))
                               + " örnek rezervasyon eklendi.")
