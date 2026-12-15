















import tkinter
from datetime import date

from arayuz import tema
from arayuz import bilesenler
from arayuz.yonetici_ortak import YoneticiBolumu
from otel import tarih_araclari


TAKVIM_SOL_BOSLUK = 46
TAKVIM_UST_BOSLUK = 24
TAKVIM_SATIR_YUKSEKLIGI = 30


class TakvimBolumu(YoneticiBolumu):


    def __init__(self, ust, panel):
        YoneticiBolumu.__init__(
            self, ust, panel, "Oda Takvimi",
            "Odaların ay boyunca hangi geceler dolu olduğu")
        t = self.t

        bugun = self.otel.bugun()
        self.takvim_yili = bugun.year
        self.takvim_ayi = bugun.month


        self.son_cizim = None


        bilesenler.YuvarlakButon(self.arac_cubugu, "‹  Önceki Ay", tur="hayalet",
                                 tema=t, yukseklik=38,
                                 command=self.onceki_ay).pack(side="left",
                                                              pady=(8, 0))
        bilesenler.YuvarlakButon(self.arac_cubugu, "Bu Ay", tur="hayalet",
                                 tema=t, yukseklik=38,
                                 command=self.bu_ay).pack(side="left",
                                                          padx=(6, 0),
                                                          pady=(8, 0))
        bilesenler.YuvarlakButon(self.arac_cubugu, "Sonraki Ay  ›",
                                 tur="hayalet", tema=t, yukseklik=38,
                                 command=self.sonraki_ay).pack(side="left",
                                                               padx=(6, 0),
                                                               pady=(8, 0))

        self.kaydirma = bilesenler.KaydirmaliCerceve(self.govde, tema=t)
        self.kaydirma.pack(fill="both", expand=True)
        alan = self.kaydirma.icerik

        aciklama = tkinter.Label(
            alan, bg=t["zemin"], fg=t["metin_soluk"], font=tema.yazi(10),
            anchor="w", justify="left",
            text="Dolu geceler renkli gösterilir; renk değişimi başka bir "
                 "rezervasyonun başladığını gösterir. Bir kutuya tıklayınca o "
                 "rezervasyonun ayrıntısı açılır. Çıkış günü oda boş sayılır; "
                 "çerçeveli sütun bugündür.")
        aciklama.pack(fill="x", padx=(0, 12), pady=(0, 10))

        aciklama.bind("<Configure>", lambda olay: aciklama.configure(
            wraplength=max(olay.width - 4, 200)))

        self.takvim_karti = bilesenler.Kart(alan, baslik="Oda Takvimi", tema=t,
                                            alt_baslik="", dolgu=14)
        self.takvim_karti.pack(fill="x", padx=(0, 12), pady=(0, 6))
        self.takvim = tkinter.Canvas(self.takvim_karti.govde, bg=t["yuzey"],
                                     highlightthickness=0, height=120)
        self.takvim.pack(fill="x")

        self.takvim.bind("<Configure>", self._takvim_boyutu_degisti)
        self.takvim.bind("<Button-1>", self._takvime_tiklandi)
        self.takvim.bind("<Motion>", self._fare_gezdi)





    def yenile(self):
        self._takvimi_ciz()

    def onceki_ay(self):

        if self.takvim_ayi == 1:
            self.takvim_ayi = 12
            self.takvim_yili = self.takvim_yili - 1
        else:
            self.takvim_ayi = self.takvim_ayi - 1
        self._takvimi_ciz()

    def sonraki_ay(self):

        if self.takvim_ayi == 12:
            self.takvim_ayi = 1
            self.takvim_yili = self.takvim_yili + 1
        else:
            self.takvim_ayi = self.takvim_ayi + 1
        self._takvimi_ciz()

    def bu_ay(self):

        bugun = self.otel.bugun()
        self.takvim_yili = bugun.year
        self.takvim_ayi = bugun.month
        self._takvimi_ciz()





    def _kutudaki_rezervasyon(self, x, y):


        if self.son_cizim is None:
            return None
        hucre, odalar, takvim = self.son_cizim
        if x < TAKVIM_SOL_BOSLUK or y < TAKVIM_UST_BOSLUK:
            return None
        satir = int((y - TAKVIM_UST_BOSLUK) // TAKVIM_SATIR_YUKSEKLIGI)
        gun = int((x - TAKVIM_SOL_BOSLUK) // hucre)
        if satir >= len(odalar):
            return None
        geceler = takvim[odalar[satir]]
        if gun >= len(geceler):
            return None
        return geceler[gun]

    def _takvime_tiklandi(self, olay):
        rezervasyon_no = self._kutudaki_rezervasyon(olay.x, olay.y)
        if rezervasyon_no is not None:
            self.panel.bolumler["rezervasyonlar"].detay_ac(rezervasyon_no)

    def _fare_gezdi(self, olay):

        imlec = ""
        if self._kutudaki_rezervasyon(olay.x, olay.y) is not None:
            imlec = "hand2"
        if self.takvim["cursor"] != imlec:
            self.takvim.configure(cursor=imlec)





    def _takvim_boyutu_degisti(self, olay):
        self._takvimi_ciz()

    def _takvimi_ciz(self):










        t = self.t
        tuval = self.takvim
        tuval.delete("all")
        self.son_cizim = None

        yil = self.takvim_yili
        ay = self.takvim_ayi
        self.takvim_karti.baslik_ayarla(
            "Oda Takvimi", tarih_araclari.ay_adi(ay) + " " + str(yil))

        takvim = self.raporlar.oda_takvimi(yil, ay)
        gun_sayisi = tarih_araclari.ayin_gun_sayisi(yil, ay)

        if len(takvim) == 0:
            tuval.configure(height=60)
            tuval.create_text(10, 30, anchor="w", text="Otelde kayıtlı oda yok.",
                              fill=t["metin_soluk"],
                              font=tema.yazi(10, italik=True))
            return

        genislik = tuval.winfo_width()
        if genislik <= 1:
            genislik = 700


        hucre = (genislik - TAKVIM_SOL_BOSLUK - 2) / gun_sayisi


        bugun = self.otel.bugun()
        for gun in range(1, gun_sayisi + 1):
            renk = t["metin_soluk"]
            if tarih_araclari.hafta_sonu_mu(date(yil, ay, gun)):
                renk = t["altin"]
            x = TAKVIM_SOL_BOSLUK + (gun - 1) * hucre + hucre / 2
            tuval.create_text(x, TAKVIM_UST_BOSLUK / 2, text=str(gun),
                              fill=renk, font=tema.yazi(8, kalin=True))


        dolu_renkleri = [t["eylem"], t["altin"]]
        odalar = sorted(takvim)
        for satir, oda_no in enumerate(odalar):
            y1 = TAKVIM_UST_BOSLUK + satir * TAKVIM_SATIR_YUKSEKLIGI
            y2 = y1 + TAKVIM_SATIR_YUKSEKLIGI
            tuval.create_text(TAKVIM_SOL_BOSLUK - 10, (y1 + y2) / 2,
                              text=str(oda_no), anchor="e", fill=t["metin"],
                              font=tema.yazi(9, kalin=True))

            gunler = takvim[oda_no]
            renk_sirasi = 0
            onceki_no = None
            for i in range(gun_sayisi):
                rezervasyon_no = gunler[i]
                if rezervasyon_no is None:
                    dolgu = t["giris_zemin"]
                else:

                    if onceki_no is not None and rezervasyon_no != onceki_no:
                        renk_sirasi = 1 - renk_sirasi
                    dolgu = dolu_renkleri[renk_sirasi]
                    onceki_no = rezervasyon_no
                x1 = TAKVIM_SOL_BOSLUK + i * hucre


                tuval.create_rectangle(x1, y1, x1 + hucre, y2, fill=dolgu,
                                       outline=t["yuzey"], width=2)


        alt = TAKVIM_UST_BOSLUK + len(odalar) * TAKVIM_SATIR_YUKSEKLIGI
        if bugun.year == yil and bugun.month == ay:
            x1 = TAKVIM_SOL_BOSLUK + (bugun.day - 1) * hucre
            tuval.create_rectangle(x1, TAKVIM_UST_BOSLUK, x1 + hucre, alt,
                                   outline=t["metin"], width=2)

        self.son_cizim = (hucre, odalar, takvim)

        gereken = int(alt + 4)
        if tuval.winfo_pixels(str(tuval["height"])) != gereken:
            tuval.configure(height=gereken)
