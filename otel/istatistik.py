


























from datetime import timedelta

from otel import dogrulama
from otel import tarih_araclari
from otel.modeller import (ODA_TIPLERI, DURUM_AKTIF, DURUM_IPTAL,
                           DURUM_TAMAMLANDI)


SILINMIS_ODA_TIPI = "Silinmiş Oda"


EN_KUCUK_YIL = 1900
EN_BUYUK_YIL = 2200
EN_FAZLA_SERI_GUNU = 366


class Raporlar:


    def __init__(self, otel):





        self.otel = otel



    def _gecerli_rezervasyonlar(self):





        sonuc = []
        for rezervasyon in self.otel.rezervasyonlar:
            if rezervasyon.aktif_mi():
                sonuc.append(rezervasyon)
        return sonuc

    def _oda_tipi(self, rezervasyon):




        if rezervasyon.oda_no in self.otel.odalar:
            return self.otel.odalar[rezervasyon.oda_no].oda_tipi
        return SILINMIS_ODA_TIPI

    def _odadaki_rezervasyon(self, oda_no, tarih):





        for rezervasyon in self.otel.rezervasyonlar:
            if (rezervasyon.oda_no == oda_no and rezervasyon.aktif_mi()
                    and rezervasyon.tarihi_kapsiyor_mu(tarih)):
                return rezervasyon
        return None

    def _oran_hesapla(self, dolu, toplam):





        if toplam == 0:
            return 0.0
        return round(dolu / toplam * 100, 1)

    def _en_buyuk_anahtar(self, sayilar):





        en_iyi_anahtar = None
        en_buyuk = 0
        for anahtar in sayilar:
            if sayilar[anahtar] > en_buyuk:
                en_buyuk = sayilar[anahtar]
                en_iyi_anahtar = anahtar
        return en_iyi_anahtar



    def gunluk_durum(self, tarih):















        tarih = tarih_araclari.tarih_coz(tarih)


        dolu = []
        bos = []
        for oda_no in sorted(self.otel.odalar):
            oda = self.otel.odalar[oda_no]
            rezervasyon = self._odadaki_rezervasyon(oda_no, tarih)
            if rezervasyon is not None:
                dolu.append({"oda": oda, "rezervasyon": rezervasyon})
            else:
                bos.append(oda)


        girisler = []
        cikislar = []
        for rezervasyon in self._gecerli_rezervasyonlar():
            if rezervasyon.giris_tarihi == tarih:
                girisler.append(rezervasyon)
            if rezervasyon.cikis_tarihi == tarih:
                cikislar.append(rezervasyon)

        return {
            "tarih": tarih,
            "dolu": dolu,
            "bos": bos,
            "doluluk_orani": self._oran_hesapla(len(dolu), len(self.otel.odalar)),
            "girisler": girisler,
            "cikislar": cikislar,
        }

    def doluluk_serisi(self, baslangic, gun_sayisi):






        baslangic = tarih_araclari.tarih_coz(baslangic)
        gun_sayisi = dogrulama.tam_sayi_dogrula(
            gun_sayisi, "Gün sayısı", 0, EN_FAZLA_SERI_GUNU)
        seri = []
        for i in range(gun_sayisi):
            gun = baslangic + timedelta(days=i)
            durum = self.gunluk_durum(gun)
            seri.append({"tarih": gun, "oran": durum["doluluk_orani"]})
        return seri

    def oda_takvimi(self, yil, ay):








        yil = dogrulama.tam_sayi_dogrula(yil, "Yıl", EN_KUCUK_YIL, EN_BUYUK_YIL)
        ay = dogrulama.tam_sayi_dogrula(ay, "Ay", 1, 12)
        gun_sayisi = tarih_araclari.ayin_gun_sayisi(yil, ay)
        ilk_gun = tarih_araclari.tarih_coz("1." + str(ay) + "." + str(yil))

        takvim = {}
        for oda_no in sorted(self.otel.odalar):
            gunler = []
            for i in range(gun_sayisi):
                rezervasyon = self._odadaki_rezervasyon(
                    oda_no, ilk_gun + timedelta(days=i))
                if rezervasyon is None:
                    gunler.append(None)
                else:
                    gunler.append(rezervasyon.rezervasyon_no)
            takvim[oda_no] = gunler
        return takvim



    def ozet(self, tarih=None):













        if tarih is None:
            tarih = self.otel.bugun()
        durum = self.gunluk_durum(tarih)


        bugun = self.otel.bugun()
        aktif = 0
        iptal = 0
        tamamlanan = 0
        toplam_gelir = 0
        for rezervasyon in self.otel.rezervasyonlar:
            gorunen = rezervasyon.gorunen_durum(bugun)
            if gorunen == DURUM_AKTIF:
                aktif = aktif + 1
            elif gorunen == DURUM_IPTAL:
                iptal = iptal + 1
            elif gorunen == DURUM_TAMAMLANDI:
                tamamlanan = tamamlanan + 1

            if gorunen != DURUM_IPTAL:
                toplam_gelir = toplam_gelir + rezervasyon.toplam_ucret

        return {
            "toplam_oda": len(self.otel.odalar),
            "dolu_oda": len(durum["dolu"]),
            "bos_oda": len(durum["bos"]),
            "doluluk_orani": durum["doluluk_orani"],
            "toplam_rezervasyon": len(self.otel.rezervasyonlar),
            "aktif_rezervasyon": aktif,
            "iptal_rezervasyon": iptal,
            "tamamlanan_rezervasyon": tamamlanan,
            "toplam_musteri": self.otel.benzersiz_musteri_sayisi(),
            "toplam_gelir": round(toplam_gelir, 2),
            "bugun_giris": len(durum["girisler"]),
            "bugun_cikis": len(durum["cikislar"]),
        }



    def oda_tipine_gore_gelir(self):





        gelirler = {}
        for tip in ODA_TIPLERI:
            gelirler[tip] = 0
        for rezervasyon in self._gecerli_rezervasyonlar():
            tip = self._oda_tipi(rezervasyon)

            if tip not in gelirler:
                gelirler[tip] = 0
            gelirler[tip] = gelirler[tip] + rezervasyon.toplam_ucret
        for tip in gelirler:
            gelirler[tip] = round(gelirler[tip], 2)
        return gelirler

    def oda_tipine_gore_rezervasyon(self):




        adetler = {}
        for tip in ODA_TIPLERI:
            adetler[tip] = 0
        for rezervasyon in self._gecerli_rezervasyonlar():
            tip = self._oda_tipi(rezervasyon)
            if tip not in adetler:
                adetler[tip] = 0
            adetler[tip] = adetler[tip] + 1
        return adetler

    def aylik_gelir(self, yil):















        yil = dogrulama.tam_sayi_dogrula(yil, "Yıl", EN_KUCUK_YIL, EN_BUYUK_YIL)
        aylar = [0.0] * 12
        for rezervasyon in self._gecerli_rezervasyonlar():
            geceler = tarih_araclari.geceleri_listele(
                rezervasyon.giris_tarihi, rezervasyon.cikis_tarihi)
            if len(geceler) == 0:
                continue
            gece_basina = rezervasyon.toplam_ucret / len(geceler)
            for gece in geceler:


                if gece.year == yil:
                    aylar[gece.month - 1] = aylar[gece.month - 1] + gece_basina
        for i in range(12):
            aylar[i] = round(aylar[i], 2)
        return aylar

    def en_cok_tercih_edilen_oda_tipi(self):




        return self._en_buyuk_anahtar(self.oda_tipine_gore_rezervasyon())

    def en_cok_rezerve_edilen_oda(self):






        adetler = {}
        for rezervasyon in self._gecerli_rezervasyonlar():
            if rezervasyon.oda_no not in adetler:
                adetler[rezervasyon.oda_no] = 0
            adetler[rezervasyon.oda_no] = adetler[rezervasyon.oda_no] + 1
        return self._en_buyuk_anahtar(adetler)

    def ortalama_konaklama_suresi(self):





        gecerliler = self._gecerli_rezervasyonlar()
        if len(gecerliler) == 0:
            return 0.0
        toplam_gece = 0
        for rezervasyon in gecerliler:
            toplam_gece = toplam_gece + rezervasyon.gece_sayisi()
        return round(toplam_gece / len(gecerliler), 1)



    def gelir_raporu_satirlari(self):












        basliklar = ["Rezervasyon No", "Müşteri", "Telefon", "Oda No",
                     "Oda Tipi", "Giriş", "Çıkış", "Gece", "Kişi",
                     "Tutar (TL)", "Durum", "Gelire Dahil"]
        bugun = self.otel.bugun()
        satirlar = []
        toplam_gelir = 0
        for rezervasyon in self.otel.rezervasyonlar:
            if rezervasyon.aktif_mi():
                dahil = "Evet"
                toplam_gelir = toplam_gelir + rezervasyon.toplam_ucret
            else:
                dahil = "Hayır"
            satirlar.append([
                rezervasyon.rezervasyon_no,
                rezervasyon.musteri.tam_ad(),
                rezervasyon.musteri.telefon,
                rezervasyon.oda_no,
                self._oda_tipi(rezervasyon),
                tarih_araclari.tarih_yaz(rezervasyon.giris_tarihi),
                tarih_araclari.tarih_yaz(rezervasyon.cikis_tarihi),
                rezervasyon.gece_sayisi(),
                rezervasyon.kisi_sayisi,
                rezervasyon.toplam_ucret,
                rezervasyon.gorunen_durum(bugun),
                dahil,
            ])

        satirlar.append(["TOPLAM GELİR", "", "", "", "", "", "", "", "",
                         round(toplam_gelir, 2), "", ""])
        return basliklar, satirlar

    def rezervasyon_listesi_satirlari(self):






        basliklar = ["Rezervasyon No", "Ad", "Soyad", "Telefon", "Oda No",
                     "Giriş", "Çıkış", "Gece", "Kişi Sayısı",
                     "Toplam Ücret (TL)", "Durum"]
        bugun = self.otel.bugun()
        satirlar = []
        for r in self.otel.rezervasyonlari_listele():
            satirlar.append([
                r.rezervasyon_no, r.musteri.ad, r.musteri.soyad,
                r.musteri.telefon, r.oda_no,
                tarih_araclari.tarih_yaz(r.giris_tarihi),
                tarih_araclari.tarih_yaz(r.cikis_tarihi),
                r.gece_sayisi(), r.kisi_sayisi, r.toplam_ucret,
                r.gorunen_durum(bugun)])
        return basliklar, satirlar
