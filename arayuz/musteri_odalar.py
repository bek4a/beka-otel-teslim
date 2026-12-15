




















import tkinter
from datetime import timedelta


from arayuz import tema
from arayuz import bilesenler
from arayuz import musteri_ortak
from otel.hatalar import OtelHatasi
from otel.modeller import ODA_TIPLERI


KART_GENISLIGI = 280


class OdalarBolumu(tkinter.Frame):







    def __init__(self, ust, panel):
        self.panel = panel
        self.t = panel.t
        self.otel = panel.uygulama.otel
        t = self.t
        tkinter.Frame.__init__(self, ust, bg=t["zemin"])


        self.secili_oda = None

        musteri_ortak.bolum_basligi(
            self, t, "01", "Odalarımız",
            "Bütün odalarımız; tipe ve gecelik fiyata göre süzebilirsiniz.")
        self._filtreleri_kur()
        self._govdeyi_kur()





    def _filtreleri_kur(self):

        t = self.t
        satir = tkinter.Frame(self, bg=t["zemin"])
        satir.pack(fill="x")


        self.tip = bilesenler.EtiketliSecim(
            satir, "Oda Tipi", ["Tümü"] + ODA_TIPLERI, tema=t, genislik=16,
            secim_geri_cagri=self.tip_degisti)
        self.tip.pack(side="left")
        self.en_dusuk = bilesenler.EtiketliGiris(
            satir, "En Düşük Gecelik (₺)", tema=t, genislik=13)
        self.en_dusuk.pack(side="left", padx=(14, 0))
        self.en_yuksek = bilesenler.EtiketliGiris(
            satir, "En Yüksek Gecelik (₺)", tema=t, genislik=13)
        self.en_yuksek.pack(side="left", padx=(14, 0))
        self.fiyat_alanlari = [self.en_dusuk, self.en_yuksek]
        musteri_ortak.hata_genisligi_ayarla(self.fiyat_alanlari, 300)

        musteri_ortak.enter_bagla(self.fiyat_alanlari, self.filtrele)



        bilesenler.YuvarlakButon(satir, "Filtrele", tur="ikincil", tema=t,
                                 command=self.filtrele).pack(
                                     side="left", anchor="n", padx=(14, 0),
                                     pady=(21, 0))
        bilesenler.YuvarlakButon(satir, "Temizle", tur="hayalet", tema=t,
                                 command=self.filtreyi_temizle).pack(
                                     side="left", anchor="n", padx=(8, 0),
                                     pady=(21, 0))


        self.sayi_etiketi = tkinter.Label(satir, text="", bg=t["zemin"],
                                          fg=t["metin_soluk"],
                                          font=tema.yazi(10, kalin=True))
        self.sayi_etiketi.pack(side="right", anchor="n", pady=(32, 0))

    def _govdeyi_kur(self):

        t = self.t
        govde = tkinter.Frame(self, bg=t["zemin"])
        govde.pack(fill="both", expand=True)





        self.kart = tkinter.Frame(govde, bg=t["yuzey"], width=KART_GENISLIGI,
                                  highlightthickness=1,
                                  highlightbackground=t["kenar"],
                                  highlightcolor=t["kenar"])
        self.kart.pack(side="right", fill="y", padx=(18, 0))
        self.kart.pack_propagate(False)
        self._oda_kartini_kur()


        sutunlar = [
            {"ad": "oda_no", "baslik": "Oda No", "genislik": 80, "hiza": "center"},
            {"ad": "tip", "baslik": "Oda Tipi", "genislik": 130},
            {"ad": "kapasite", "baslik": "Kapasite", "genislik": 90,
             "hiza": "center"},
            {"ad": "fiyat", "baslik": "Gecelik Fiyat", "genislik": 120,
             "hiza": "e"},
            {"ad": "aciklama", "baslik": "Açıklama", "genislik": 300},
        ]
        self.tablo = bilesenler.Tablo(
            govde, sutunlar, tema=t, yukseklik=8,
            secim_geri_cagri=self.oda_secildi,
            cift_tik_geri_cagri=self.oda_cift_tiklandi,
            bos_mesaj="Bu filtrelere uyan oda bulunamadı.")
        self.tablo.pack(side="left", fill="both", expand=True)




        self.tablo.agac.bind("<<TreeviewSelect>>", self._secim_kontrol,
                             add="+")

    def _oda_kartini_kur(self):

        t = self.t
        kart = self.kart


        self.kapi_tuvali = tkinter.Canvas(kart, height=103, bg=t["ana"],
                                          highlightthickness=0, bd=0)
        self.kapi_tuvali.pack(fill="x")



        self.rezerve_butonu = bilesenler.YuvarlakButon(
            kart, "Tarih Seç  ›", tema=t, zemin=t["yuzey"],
            command=self.secili_odayi_rezerve_et)
        self.rezerve_butonu.pack(side="bottom", fill="x", padx=16, pady=(0, 16))

        yazilar = tkinter.Frame(kart, bg=t["yuzey"])
        yazilar.pack(fill="both", expand=True, padx=18, pady=(14, 8))
        self.kart_tip = tkinter.Label(yazilar, text="", bg=t["yuzey"],
                                      fg=t["metin"], anchor="w",
                                      font=tema.yazi(15, kalin=True))
        self.kart_tip.pack(fill="x")
        self.kart_kapasite = tkinter.Label(yazilar, text="", bg=t["yuzey"],
                                           fg=t["metin_soluk"], anchor="w",
                                           font=tema.yazi(10))
        self.kart_kapasite.pack(fill="x", pady=(2, 0))
        self.kart_fiyat = tkinter.Label(yazilar, text="", bg=t["yuzey"],
                                        fg=tema.DERIN_MOR, anchor="w",
                                        font=tema.yazi(18, kalin=True))
        self.kart_fiyat.pack(fill="x", pady=(10, 0))

        self.kart_aciklama = tkinter.Label(
            yazilar, text="", bg=t["yuzey"], fg=t["metin"], anchor="nw",
            justify="left", font=tema.yazi(10),
            wraplength=KART_GENISLIGI - 40)
        self.kart_aciklama.pack(fill="x", pady=(10, 0))


        self.hafta = tkinter.Frame(yazilar, bg=t["yuzey"])
        self.hafta.pack(fill="x", pady=(12, 0))
        self.takvim_basligi = tkinter.Label(self.hafta, bg=t["yuzey"],
            fg=t["metin"], font=tema.yazi(10, kalin=True), anchor="w")
        self.takvim_basligi.pack(fill="x")
        satir = tkinter.Frame(self.hafta, bg=t["yuzey"])
        satir.pack(fill="x", pady=6)
        self.geceler = []
        for i in range(7):
            satir.columnconfigure(i, weight=1, uniform="gun")
            dugme = tkinter.Button(satir, bd=0, padx=0, pady=5,
                activebackground=tema.ALTIN, activeforeground=tema.MUREKKEP,
                font=tema.yazi(9, kalin=True), highlightthickness=1,
                highlightcolor=tema.TURUNCU, highlightbackground=t["yuzey"])
            dugme.grid(row=0, column=i, sticky="ew", padx=1)
            self.geceler.append(dugme)
        self.ipucu = tkinter.Label(self.hafta, bg=t["yuzey"], fg=t["metin_soluk"],
                                    font=tema.yazi(9), anchor="w")
        self.ipucu.pack(fill="x")
        self._karti_guncelle()

    def _kapiyi_ciz(self, numara):

        c = self.kapi_tuvali
        c.delete("all")
        c.create_text(20, 24, text="O D A", anchor="w", fill=tema.ALTIN,
                      font=tema.yazi(10, kalin=True))
        c.create_text(18, 64, text=numara, anchor="w", fill=tema.KREM,
                      font=tema.yazi(31 if len(numara) <= 5 else 18, kalin=True))
        c.create_oval(173, 38, 199, 64, outline=tema.ALTIN, width=4)
        c.create_line(199, 51, 247, 51, fill=tema.ALTIN, width=4)
        for x in (230, 242):
            c.create_line(x, 51, x, 62, fill=tema.ALTIN, width=4)
        c.create_line(0, 101, KART_GENISLIGI, 101, fill=tema.TURUNCU, width=4)

    def _haftayi_goster(self, oda):

        hafta = self.otel.haftalik_musaitlik(oda.oda_no)
        ilk = hafta[0]["gun"].strftime("%d.%m")
        son = hafta[-1]["gun"].strftime("%d.%m")
        self.takvim_basligi.configure(text=ilk + " – " + son + "   /   7 gece")
        bos = 0
        for i, dugme in enumerate(self.geceler):
            gun = hafta[i]["gun"]
            musait = hafta[i]["musait"]

            dugme.configure(text=hafta[i]["ad"] + "\n" +
                            str(gun.day) + ("" if musait else "×"),
                            bg=tema.DERIN_MOR if musait else tema.ACIK_LILA,
                            fg=tema.BEYAZ, disabledforeground=tema.MUREKKEP,
                            cursor="hand2" if musait else "",
                            state="normal" if musait else "disabled",
                            command=lambda tarih=gun: self._gece_sec(tarih))
            if musait:
                bos += 1
        self.ipucu.configure(text="1 kişi, 1 gece   ·   × Dolu" if bos else "Bu hafta dolu. Başka tarih seçin.")

    def _gece_sec(self, gun):

        if self.secili_oda is not None:
            self.panel.rezervasyon_formuna_gec(self.secili_oda.oda_no, gun,
                                                gun + timedelta(days=1), 1)

    def _karti_guncelle(self):





        oda = self.secili_oda
        if oda is None:
            self.hafta.pack_forget()
            self._kapiyi_ciz("—")
            self.kart_tip.configure(text="Bir oda seçin")
            self.kart_kapasite.configure(text="")
            self.kart_fiyat.configure(text="")
            self.kart_aciklama.configure(
                text="Ayrıntısını görmek için soldaki tablodan bir odaya "
                     "tıklayın.", fg=self.t["metin_soluk"])
            self.rezerve_butonu.durum_ayarla(False)
            return

        self.hafta.pack(fill="x", pady=(12, 0))
        self._haftayi_goster(oda)
        self._kapiyi_ciz(str(oda.oda_no))
        self.kart_tip.configure(text=oda.oda_tipi)
        self.kart_kapasite.configure(
            text="En fazla " + str(oda.kapasite) + " kişi")
        self.kart_fiyat.configure(
            text=bilesenler.para_yaz(oda.gecelik_fiyat) + " / gece")
        aciklama = oda.aciklama
        if aciklama == "":
            aciklama = "Bu oda için açıklama girilmemiş."
        self.kart_aciklama.configure(text=aciklama, fg=self.t["metin"])
        self.rezerve_butonu.durum_ayarla(True)





    def odalari_yenile(self):






        musteri_ortak.hatalari_temizle(self.fiyat_alanlari)
        try:
            odalar = self.otel.odalari_listele(
                self.tip.deger(), self.en_dusuk.deger(), self.en_yuksek.deger())
        except OtelHatasi as hata:
            musteri_ortak.hata_bildir(
                self.panel.uygulama, hata,
                [("En düşük fiyat", self.en_dusuk),
                 ("En yüksek fiyat", self.en_yuksek)])
            return False


        satirlar = []
        for oda in odalar:
            satirlar.append((oda.oda_no, oda.oda_tipi,
                             str(oda.kapasite) + " kişi",
                             bilesenler.para_yaz(oda.gecelik_fiyat),
                             oda.aciklama))
        self.tablo.doldur(satirlar)



        if odalar:
            sira = 0
            for i, oda in enumerate(odalar):
                if self.secili_oda and self.secili_oda.oda_no == oda.oda_no:
                    sira = i
                    break
            agac = self.tablo.agac
            satir = agac.get_children()[sira]
            agac.selection_set(satir)
            agac.focus(satir)
            agac.see(satir)
            self.secili_oda = odalar[sira]
        else:
            self.secili_oda = None
        self._karti_guncelle()

        toplam = len(self.otel.odalar)
        self.sayi_etiketi.configure(
            text=str(len(odalar)) + " / " + str(toplam) + " oda listeleniyor")
        return True

    def filtrele(self):

        if self.odalari_yenile():
            self.panel.uygulama.bildirim_goster(
                str(self.tablo.satir_sayisi()) + " oda listelendi.", "bilgi")

    def tip_degisti(self, secilen):

        self.odalari_yenile()

    def filtreyi_temizle(self):

        self.tip.ayarla("Tümü")
        self.en_dusuk.ayarla("")
        self.en_yuksek.ayarla("")
        self.odalari_yenile()

    def oda_secildi(self, satir):




        try:
            self.secili_oda = self.otel.oda_getir(satir[0])
        except OtelHatasi as hata:

            self.secili_oda = None
            bilesenler.hata_goster("Oda Bulunamadı", hata.mesaj)
        self._karti_guncelle()

    def _secim_kontrol(self, olay):





        if self.tablo.secili_satir() is None and self.secili_oda is not None:
            self.secili_oda = None
            self._karti_guncelle()

    def oda_cift_tiklandi(self, satir):

        self.oda_secildi(satir)
        self.secili_odayi_rezerve_et()

    def secili_odayi_rezerve_et(self):

        if self.secili_oda is None:
            bilesenler.uyari_goster("Oda Seçilmedi",
                                    "Lütfen önce tablodan bir oda seçin.")
            return
        self.panel.rezervasyon_formuna_gec(self.secili_oda.oda_no)





    def sifirla(self):

        self.filtreyi_temizle()

    def bolum_acildi(self):

        self.odalari_yenile()
