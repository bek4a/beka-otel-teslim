





























import tkinter

from arayuz import bilesenler
from arayuz.yonetici_ortak import YoneticiBolumu, oda_satiri
from otel.hatalar import OtelHatasi
from otel.modeller import ODA_TIPLERI


class OdalarBolumu(YoneticiBolumu):


    def __init__(self, ust, panel):
        YoneticiBolumu.__init__(
            self, ust, panel, "Odalar",
            "Odaları görüntüleyin, yeni oda ekleyin, güncelleyin ya da silin")
        t = self.t




        self.secili_oda_no = None




        form_karti = bilesenler.Kart(self.govde, baslik="Oda Bilgileri", tema=t,
                                     dolgu=14)
        form_karti.pack(side="right", fill="y", padx=(14, 0))
        form = form_karti.govde
        zemin = t["yuzey"]

        self.oda_no = bilesenler.EtiketliGiris(form, "Oda Numarası", tema=t,
                                               genislik=26, zemin=zemin)
        self.oda_no.pack(fill="x")
        self.oda_tipi = bilesenler.EtiketliSecim(form, "Oda Tipi", ODA_TIPLERI,
                                                 tema=t, genislik=24,
                                                 zemin=zemin)
        self.oda_tipi.pack(fill="x")
        self.kapasite = bilesenler.EtiketliGiris(form, "Kapasite (kişi)",
                                                 tema=t, genislik=26,
                                                 zemin=zemin)
        self.kapasite.pack(fill="x")
        self.fiyat = bilesenler.EtiketliGiris(form, "Gecelik Fiyat (₺)", tema=t,
                                              genislik=26, zemin=zemin)
        self.fiyat.pack(fill="x")
        self.aciklama = bilesenler.EtiketliGiris(form, "Açıklama (isteğe bağlı)",
                                                 tema=t, genislik=26,
                                                 zemin=zemin)
        self.aciklama.pack(fill="x")


        butonlar = tkinter.Frame(form, bg=zemin)
        butonlar.pack(fill="x", pady=(4, 0))
        butonlar.columnconfigure(0, weight=1)
        butonlar.columnconfigure(1, weight=1)
        bilesenler.YuvarlakButon(butonlar, "Yeni Oda Ekle", tema=t,
                                 yukseklik=38, zemin=zemin,
                                 command=self.oda_ekle).grid(
                                     row=0, column=0, sticky="ew", padx=(0, 3))
        bilesenler.YuvarlakButon(butonlar, "Güncelle", tur="ikincil", tema=t,
                                 yukseklik=38, zemin=zemin,
                                 command=self.oda_guncelle).grid(
                                     row=0, column=1, sticky="ew", padx=(3, 0))
        bilesenler.YuvarlakButon(butonlar, "Odayı Sil", tur="tehlike", tema=t,
                                 yukseklik=38, zemin=zemin,
                                 command=self.oda_sil).grid(
                                     row=1, column=0, sticky="ew", padx=(0, 3),
                                     pady=(6, 0))
        bilesenler.YuvarlakButon(butonlar, "Formu Temizle", tur="hayalet",
                                 tema=t, yukseklik=38, zemin=zemin,
                                 command=self.formu_temizle).grid(
                                     row=1, column=1, sticky="ew", padx=(3, 0),
                                     pady=(6, 0))


        self.tablo_karti = bilesenler.Kart(
            self.govde, baslik="Otelin Odaları", tema=t,
            alt_baslik="Satıra tıklayınca bilgiler forma aktarılır", dolgu=14)
        self.tablo_karti.pack(side="left", fill="both", expand=True)






        sutunlar = [
            {"ad": "oda_no", "baslik": "Oda No", "genislik": 60, "hiza": "center"},
            {"ad": "tip", "baslik": "Oda Tipi", "genislik": 100},
            {"ad": "kapasite", "baslik": "Kapasite", "genislik": 72,
             "hiza": "center"},
            {"ad": "fiyat", "baslik": "Gecelik Fiyat", "genislik": 100,
             "hiza": "e"},
            {"ad": "aciklama", "baslik": "Açıklama", "genislik": 150},
        ]
        self.tablo = bilesenler.Tablo(
            self.tablo_karti.govde, sutunlar, tema=t, yukseklik=10,
            secim_geri_cagri=self.satir_secildi,
            bos_mesaj="Otelde kayıtlı oda yok. Sağdaki formla oda ekleyin.")
        self.tablo.pack(fill="both", expand=True)




        for sutun_adi in ["oda_no", "tip", "kapasite", "fiyat"]:
            self.tablo.agac.column(sutun_adi, stretch=False)





    def yenile(self):

        satirlar = []
        for oda in self.otel.odalari_listele():
            satirlar.append(oda_satiri(oda))
        self.tablo.doldur(satirlar)
        self.tablo_karti.baslik_ayarla(
            "Otelin Odaları", str(len(satirlar)) + " oda  ·  satıra tıklayınca "
            "bilgiler forma aktarılır")

    def satir_secildi(self, satir):







        try:
            oda = self.otel.oda_getir(satir[0])
        except OtelHatasi:
            return
        self.secili_oda_no = oda.oda_no
        self.oda_no.ayarla(oda.oda_no)
        self.oda_tipi.ayarla(oda.oda_tipi)
        self.kapasite.ayarla(oda.kapasite)

        if oda.gecelik_fiyat == int(oda.gecelik_fiyat):
            self.fiyat.ayarla(int(oda.gecelik_fiyat))
        else:
            self.fiyat.ayarla(oda.gecelik_fiyat)
        self.aciklama.ayarla(oda.aciklama)

    def formu_temizle(self):

        self.secili_oda_no = None
        self.oda_no.ayarla("")
        self.oda_tipi.ayarla(ODA_TIPLERI[0])
        self.kapasite.ayarla("")
        self.fiyat.ayarla("")
        self.aciklama.ayarla("")
        self.tablo.secimi_kaldir()





    def oda_ekle(self):





        try:
            oda = self.otel.oda_ekle(
                self.oda_no.deger(), self.oda_tipi.deger(),
                self.kapasite.deger(), self.fiyat.deger(),
                self.aciklama.deger())
        except OtelHatasi as hata:
            self.hata_bildir("Oda Eklenemedi", hata)
            return
        self.yenile()
        self.formu_temizle()
        self.basari_bildir(str(oda.oda_no) + " numaralı oda eklendi.")

    def _secim_uyumlu_mu(self):





        if self.secili_oda_no is None or self.oda_no.deger() == str(self.secili_oda_no):
            return True
        bilesenler.uyari_goster(
            "Oda numarası değişti",
            "Tabloda " + str(self.secili_oda_no) + " numaralı oda seçili. "
            "İşlem yapmak istediğiniz odayı tablodan seçin.")
        return False

    def oda_guncelle(self):









        if self.oda_no.deger() == "":
            bilesenler.uyari_goster(
                "Oda Seçilmedi",
                "Güncellemek için tablodan bir oda seçin ya da oda numarasını "
                "yazın.")
            return
        if not self._secim_uyumlu_mu():
            return
        try:
            oda = self.otel.oda_guncelle(
                self.oda_no.deger(), self.oda_tipi.deger(),
                self.kapasite.deger(), self.fiyat.deger(),
                self.aciklama.deger())
        except OtelHatasi as hata:
            self.hata_bildir("Oda Güncellenemedi", hata)
            return
        self.yenile()
        self.basari_bildir(str(oda.oda_no) + " numaralı oda güncellendi.")

    def oda_sil(self):







        if self.oda_no.deger() == "":
            bilesenler.uyari_goster(
                "Oda Seçilmedi",
                "Silmek için tablodan bir oda seçin ya da oda numarasını yazın.")
            return



        if not self._secim_uyumlu_mu():
            return
        try:
            oda = self.otel.oda_getir(self.oda_no.deger())
        except OtelHatasi as hata:
            self.hata_bildir("Oda Silinemedi", hata)
            return


        onay = bilesenler.onay_sor(
            "Oda Silinsin mi?",
            str(oda.oda_no) + " numaralı oda (" + oda.oda_tipi
            + ") silinecek.\nBu işlem geri alınamaz. Emin misiniz?")
        if not onay:
            return

        try:
            self.otel.oda_sil(oda.oda_no)
        except OtelHatasi as hata:
            bilesenler.uyari_goster("Oda Silinemedi", hata.mesaj)
            return
        self.yenile()
        self.formu_temizle()
        self.basari_bildir(str(oda.oda_no) + " numaralı oda silindi.")
