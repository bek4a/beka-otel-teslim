















































import hashlib
import os
from datetime import timedelta

from otel import dogrulama
from otel import ornek_veri
from otel import tarih_araclari
from otel.depo import VeriDeposu, ODALAR_DOSYASI, REZERVASYONLAR_DOSYASI
from otel.fiyatlandirma import FiyatHesaplayici, VARSAYILAN_FIYAT_AYARLARI
from otel.hatalar import (OtelHatasi, DogrulamaHatasi, OdaBulunamadiHatasi,
                          RezervasyonBulunamadiHatasi, TarihCakismasiHatasi,
                          KapasiteHatasi, YetkiHatasi, VeriHatasi)
from otel.modeller import (Oda, Musteri, Rezervasyon, ODA_TIPLERI,
                           DURUM_AKTIF, DURUM_IPTAL, DURUM_TAMAMLANDI)


EN_FAZLA_GECE = 30
EN_FAZLA_KAPASITE = 10
EN_BUYUK_ODA_NO = 9999
EN_FAZLA_ZAM_ORANI = 1.0
EN_FAZLA_INDIRIM_ORANI = 0.9
VARSAYILAN_KULLANICI_ADI = "admin"
VARSAYILAN_SIFRE = "beka2026"
EN_KISA_SIFRE = 6

HEPSI_SECENEKLERI = ["tümü", "hepsi"]


def sifre_ozeti_hesapla(sifre, tuz):











    birlesik = tuz + sifre
    return hashlib.sha256(birlesik.encode("utf-8")).hexdigest()


class Otel:


    def __init__(self, depo=None, bugun_fonksiyonu=None):





        if depo is None:
            depo = VeriDeposu()
        if bugun_fonksiyonu is None:
            bugun_fonksiyonu = tarih_araclari.bugun
        self.depo = depo
        self._bugun_fonksiyonu = bugun_fonksiyonu

        self.odalar = {}
        self.rezervasyonlar = []
        self.ayarlar = {}
        self._yukle()



        self.fiyat_hesaplayici = FiyatHesaplayici(self.ayarlar)

    def bugun(self):

        return self._bugun_fonksiyonu()





    def _yukle(self):


        self.ayarlar = self.depo.ayarlari_oku()
        ayarlar_degisti = self._ayarlari_tamamla()





        for veri in self.depo.odalari_oku():
            try:
                oda = Oda.sozlukten_olustur(veri)
                gecerli = self._oda_kaydi_gecerli_mi(oda)
            except (KeyError, ValueError, TypeError, AttributeError,
                    OverflowError):
                gecerli = False
            if gecerli:
                self.odalar[oda.oda_no] = oda
            else:
                self.depo.gunluge_yaz("Bozuk oda kaydı atlandı.")




        if not self.depo.dosya_var_mi(ODALAR_DOSYASI):
            for oda in ornek_veri.ornek_odalari_olustur():
                self.odalar[oda.oda_no] = oda
            self._odalari_kaydet()
            self.depo.gunluge_yaz("İlk açılış: örnek odalar oluşturuldu.")


        for veri in self.depo.rezervasyonlari_oku():
            try:
                rezervasyon = Rezervasyon.sozlukten_olustur(veri)
                gecerli = self._rezervasyon_kaydi_gecerli_mi(rezervasyon)
            except (KeyError, ValueError, TypeError, AttributeError,
                    OverflowError, OtelHatasi):
                gecerli = False
            if gecerli:
                self.rezervasyonlar.append(rezervasyon)
            else:
                self.depo.gunluge_yaz("Bozuk rezervasyon kaydı atlandı.")
        if not self.depo.dosya_var_mi(REZERVASYONLAR_DOSYASI):
            self._rezervasyonlari_kaydet()






        en_buyuk_sira = 0
        for rezervasyon in self.rezervasyonlar:
            try:
                sira = int(rezervasyon.rezervasyon_no.split("-")[-1])
            except (ValueError, AttributeError):
                sira = 0
            if sira > en_buyuk_sira:
                en_buyuk_sira = sira
        if self.ayarlar["rezervasyon_sayaci"] < en_buyuk_sira:
            self.ayarlar["rezervasyon_sayaci"] = en_buyuk_sira
            ayarlar_degisti = True

        if ayarlar_degisti:
            self._ayarlari_kaydet()

    def _oda_kaydi_gecerli_mi(self, oda):







        if oda.oda_no < 1:
            return False
        if oda.oda_tipi not in ODA_TIPLERI:
            return False
        if oda.kapasite < 1:
            return False
        if not oda.gecelik_fiyat > 0:
            return False
        if not isinstance(oda.aciklama, str):
            return False
        return True

    def _rezervasyon_kaydi_gecerli_mi(self, rezervasyon):













        musteri = rezervasyon.musteri
        metinler = [rezervasyon.rezervasyon_no, musteri.ad, musteri.soyad,
                    musteri.telefon]
        for metin in metinler:
            if not isinstance(metin, str) or metin.strip() == "":
                return False
        for zaman in [rezervasyon.olusturma_zamani, rezervasyon.iptal_zamani]:
            if zaman is not None and not isinstance(zaman, str):
                return False
        if rezervasyon.cikis_tarihi <= rezervasyon.giris_tarihi:
            return False
        if rezervasyon.kisi_sayisi < 1:
            return False
        if not rezervasyon.toplam_ucret >= 0:
            return False
        if rezervasyon.durum not in [DURUM_AKTIF, DURUM_IPTAL]:
            return False
        if not isinstance(rezervasyon.fiyat_dokumu, dict):
            rezervasyon.fiyat_dokumu = None
        return True

    def _fiyat_ayari_gecerli_mi(self, anahtar, deger):










        if isinstance(deger, bool):
            return False
        if anahtar == "uzun_konaklama_gece":
            return isinstance(deger, int) and 1 <= deger <= EN_FAZLA_GECE
        if not (isinstance(deger, int) or isinstance(deger, float)):
            return False
        if anahtar == "hafta_sonu_zam_orani":
            return 0 <= deger <= EN_FAZLA_ZAM_ORANI
        return 0 <= deger <= EN_FAZLA_INDIRIM_ORANI

    def _ayarlari_tamamla(self):








        degisti = False

        if not isinstance(self.ayarlar.get("otel_adi"), str) or self.ayarlar.get("otel_adi") == "Otel Erguvan":
            self.ayarlar["otel_adi"] = "Beka Otel"
            degisti = True





        yonetici = self.ayarlar.get("yonetici")
        yonetici_saglam = isinstance(yonetici, dict)
        if yonetici_saglam:
            for anahtar in ["kullanici_adi", "tuz", "sifre_ozeti"]:
                if not isinstance(yonetici.get(anahtar), str):
                    yonetici_saglam = False
        if not yonetici_saglam:
            tuz = self._yeni_tuz()
            self.ayarlar["yonetici"] = {
                "kullanici_adi": VARSAYILAN_KULLANICI_ADI,
                "tuz": tuz,
                "sifre_ozeti": sifre_ozeti_hesapla(VARSAYILAN_SIFRE, tuz),
            }
            degisti = True



        fiyat_ayarlari = self.ayarlar.get("fiyatlandirma")
        if not isinstance(fiyat_ayarlari, dict):
            fiyat_ayarlari = {}
            self.ayarlar["fiyatlandirma"] = fiyat_ayarlari
            degisti = True
        for anahtar in VARSAYILAN_FIYAT_AYARLARI:
            if not self._fiyat_ayari_gecerli_mi(anahtar, fiyat_ayarlari.get(anahtar)):
                fiyat_ayarlari[anahtar] = VARSAYILAN_FIYAT_AYARLARI[anahtar]
                degisti = True


        sayac = self.ayarlar.get("rezervasyon_sayaci")
        if not isinstance(sayac, int) or isinstance(sayac, bool) or sayac < 0:
            self.ayarlar["rezervasyon_sayaci"] = 0
            degisti = True

        return degisti

    def _yeni_tuz(self):


        return os.urandom(8).hex()

    def _odalari_kaydet(self):

        liste = []
        for oda_no in sorted(self.odalar):
            liste.append(self.odalar[oda_no].sozluge_cevir())
        self.depo.odalari_yaz(liste)

    def _rezervasyonlari_kaydet(self):

        liste = []
        for rezervasyon in self.rezervasyonlar:
            liste.append(rezervasyon.sozluge_cevir())
        self.depo.rezervasyonlari_yaz(liste)

    def _ayarlari_kaydet(self):

        self.depo.ayarlari_yaz(self.ayarlar)





    def _tip_filtresini_coz(self, oda_tipi):





        if dogrulama.bos_mu(oda_tipi):
            return None
        if dogrulama.turkce_kucult(str(oda_tipi).strip()) in HEPSI_SECENEKLERI:
            return None
        return dogrulama.oda_tipi_dogrula(oda_tipi)

    def _fiyat_araligini_coz(self, min_fiyat, max_fiyat):





        en_az = None
        en_cok = None
        if not dogrulama.bos_mu(min_fiyat):
            en_az = dogrulama.fiyat_dogrula(min_fiyat, "En düşük fiyat", True)
        if not dogrulama.bos_mu(max_fiyat):
            en_cok = dogrulama.fiyat_dogrula(max_fiyat, "En yüksek fiyat", True)
        if en_az is not None and en_cok is not None and en_az > en_cok:
            raise DogrulamaHatasi(
                "En düşük fiyat en yüksek fiyattan büyük olamaz.")
        return en_az, en_cok

    def _oda_filtreye_uyuyor_mu(self, oda, oda_tipi, en_az, en_cok):

        if oda_tipi is not None and oda.oda_tipi != oda_tipi:
            return False
        if en_az is not None and oda.gecelik_fiyat < en_az:
            return False
        if en_cok is not None and oda.gecelik_fiyat > en_cok:
            return False
        return True

    def _tarih_araligini_dogrula(self, giris, cikis, gecmis_kontrolu=True):











        giris = tarih_araclari.tarih_coz(giris, "Giriş tarihi")
        cikis = tarih_araclari.tarih_coz(cikis, "Çıkış tarihi")

        if cikis <= giris:
            raise DogrulamaHatasi(
                "Çıkış tarihi giriş tarihinden sonra olmalıdır.")
        if tarih_araclari.gece_sayisi(giris, cikis) > EN_FAZLA_GECE:
            raise DogrulamaHatasi(
                "Bir rezervasyon en fazla " + str(EN_FAZLA_GECE) + " gece olabilir.")
        if gecmis_kontrolu and giris < self.bugun():
            raise DogrulamaHatasi(
                "Giriş tarihi bugünden önce olamaz (bugün: "
                + tarih_araclari.tarih_yaz(self.bugun()) + ").")
        return giris, cikis





    def oda_getir(self, oda_no):




        oda_no = dogrulama.tam_sayi_dogrula(oda_no, "Oda numarası")
        if oda_no not in self.odalar:
            raise OdaBulunamadiHatasi(
                str(oda_no) + " numaralı oda bulunamadı.")
        return self.odalar[oda_no]

    def odalari_listele(self, oda_tipi=None, min_fiyat=None, max_fiyat=None):





        oda_tipi = self._tip_filtresini_coz(oda_tipi)
        en_az, en_cok = self._fiyat_araligini_coz(min_fiyat, max_fiyat)

        sonuc = []

        for oda_no in sorted(self.odalar):
            oda = self.odalar[oda_no]
            if self._oda_filtreye_uyuyor_mu(oda, oda_tipi, en_az, en_cok):
                sonuc.append(oda)
        return sonuc

    def _oda_bilgilerini_dogrula(self, oda_tipi, kapasite, gecelik_fiyat, aciklama):




        oda_tipi = dogrulama.oda_tipi_dogrula(oda_tipi)
        kapasite = dogrulama.tam_sayi_dogrula(
            kapasite, "Kapasite", 1, EN_FAZLA_KAPASITE)
        gecelik_fiyat = dogrulama.fiyat_dogrula(gecelik_fiyat, "Gecelik fiyat")
        if aciklama is None:
            aciklama = ""
        aciklama = str(aciklama).strip()
        if len(aciklama) > 200:
            raise DogrulamaHatasi("Açıklama en fazla 200 karakter olabilir.")
        return oda_tipi, kapasite, gecelik_fiyat, aciklama

    def oda_ekle(self, oda_no, oda_tipi, kapasite, gecelik_fiyat, aciklama=""):





        oda_no = dogrulama.tam_sayi_dogrula(
            oda_no, "Oda numarası", 1, EN_BUYUK_ODA_NO)
        if oda_no in self.odalar:
            raise DogrulamaHatasi(
                str(oda_no) + " numaralı oda zaten var. Farklı bir numara girin.")
        oda_tipi, kapasite, gecelik_fiyat, aciklama = self._oda_bilgilerini_dogrula(
            oda_tipi, kapasite, gecelik_fiyat, aciklama)

        oda = Oda(oda_no, oda_tipi, kapasite, gecelik_fiyat, aciklama)
        self.odalar[oda_no] = oda
        try:
            self._odalari_kaydet()
        except VeriHatasi:

            del self.odalar[oda_no]
            raise
        self.depo.gunluge_yaz("Oda eklendi: " + str(oda_no))
        return oda

    def oda_guncelle(self, oda_no, oda_tipi, kapasite, gecelik_fiyat, aciklama=""):











        oda = self.oda_getir(oda_no)
        oda_tipi, kapasite, gecelik_fiyat, aciklama = self._oda_bilgilerini_dogrula(
            oda_tipi, kapasite, gecelik_fiyat, aciklama)

        bugun = self.bugun()
        for rezervasyon in self.rezervasyonlar:
            if (rezervasyon.oda_no == oda.oda_no and rezervasyon.aktif_mi()
                    and rezervasyon.cikis_tarihi > bugun
                    and rezervasyon.kisi_sayisi > kapasite):
                raise KapasiteHatasi(
                    "Kapasite " + str(kapasite) + " yapılamaz: "
                    + rezervasyon.rezervasyon_no + " numaralı rezervasyonda "
                    + str(rezervasyon.kisi_sayisi) + " kişi kalacak.")


        eski = (oda.oda_tipi, oda.kapasite, oda.gecelik_fiyat, oda.aciklama)
        oda.oda_tipi = oda_tipi
        oda.kapasite = kapasite
        oda.gecelik_fiyat = gecelik_fiyat
        oda.aciklama = aciklama
        try:
            self._odalari_kaydet()
        except VeriHatasi:
            oda.oda_tipi, oda.kapasite, oda.gecelik_fiyat, oda.aciklama = eski
            raise
        self.depo.gunluge_yaz("Oda güncellendi: " + str(oda.oda_no))
        return oda

    def oda_sil(self, oda_no):













        oda = self.oda_getir(oda_no)
        bugun = self.bugun()

        engel_sayisi = 0
        for rezervasyon in self.rezervasyonlar:
            if (rezervasyon.oda_no == oda.oda_no
                    and rezervasyon.gorunen_durum(bugun) == DURUM_AKTIF):
                engel_sayisi = engel_sayisi + 1
        if engel_sayisi > 0:
            raise OtelHatasi(
                str(oda.oda_no) + " numaralı odanın " + str(engel_sayisi)
                + " aktif rezervasyonu var. Önce bu rezervasyonları iptal edin "
                "veya başka odaya taşıyın.")

        del self.odalar[oda.oda_no]
        try:
            self._odalari_kaydet()
        except VeriHatasi:

            self.odalar[oda.oda_no] = oda
            raise
        self.depo.gunluge_yaz("Oda silindi: " + str(oda.oda_no))
        return oda





    def _cakisan_rezervasyonu_bul(self, oda_no, giris, cikis, haric_rezervasyon_no=None):
















        for rezervasyon in self.rezervasyonlar:
            if rezervasyon.oda_no != oda_no:
                continue
            if not rezervasyon.aktif_mi():
                continue
            if rezervasyon.rezervasyon_no == haric_rezervasyon_no:
                continue
            if tarih_araclari.tarihler_cakisiyor_mu(
                    giris, cikis,
                    rezervasyon.giris_tarihi, rezervasyon.cikis_tarihi):
                return rezervasyon
        return None

    def oda_uygun_mu(self, oda_no, giris, cikis, haric_rezervasyon_no=None):








        oda = self.oda_getir(oda_no)
        giris = tarih_araclari.tarih_coz(giris, "Giriş tarihi")
        cikis = tarih_araclari.tarih_coz(cikis, "Çıkış tarihi")
        if cikis <= giris:
            raise DogrulamaHatasi(
                "Çıkış tarihi giriş tarihinden sonra olmalıdır.")
        if haric_rezervasyon_no is not None:
            haric_rezervasyon_no = self._rezervasyon_no_duzelt(haric_rezervasyon_no)
        cakisan = self._cakisan_rezervasyonu_bul(
            oda.oda_no, giris, cikis, haric_rezervasyon_no)
        return cakisan is None

    def haftalik_musaitlik(self, oda_no):

        oda = self.oda_getir(oda_no)
        bugun = self.bugun()
        kisaltmalar = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
        geceler = []
        for i in range(7):
            gun = bugun + timedelta(days=i)
            cikis = gun + timedelta(days=1)
            geceler.append({
                "gun": gun,
                "ad": kisaltmalar[gun.weekday()],
                "musait": self.oda_uygun_mu(oda.oda_no, gun, cikis)
            })
        return geceler

    def uygun_odalari_bul(self, giris, cikis, kisi_sayisi, oda_tipi=None,
                          min_fiyat=None, max_fiyat=None):















        giris, cikis = self._tarih_araligini_dogrula(giris, cikis)
        kisi_sayisi = dogrulama.tam_sayi_dogrula(
            kisi_sayisi, "Kişi sayısı", 1, EN_FAZLA_KAPASITE)
        oda_tipi = self._tip_filtresini_coz(oda_tipi)
        en_az, en_cok = self._fiyat_araligini_coz(min_fiyat, max_fiyat)

        sonuc = []
        for oda_no in sorted(self.odalar):
            oda = self.odalar[oda_no]
            if not self._oda_filtreye_uyuyor_mu(oda, oda_tipi, en_az, en_cok):
                continue
            if oda.kapasite < kisi_sayisi:
                continue
            if self._cakisan_rezervasyonu_bul(oda_no, giris, cikis) is not None:
                continue


            fiyat = self.fiyat_hesaplayici.hesapla(oda, giris, cikis)
            sonuc.append({"oda": oda, "fiyat": fiyat})



        sonuc.sort(key=lambda satir: satir["fiyat"]["toplam"])
        return sonuc





    def _rezervasyon_kontrolleri(self, oda_no, giris, cikis, kisi_sayisi,
                                 gecmis_kontrolu=True, haric_rezervasyon_no=None):

















        oda = self.oda_getir(oda_no)
        giris, cikis = self._tarih_araligini_dogrula(giris, cikis, gecmis_kontrolu)
        kisi_sayisi = dogrulama.tam_sayi_dogrula(kisi_sayisi, "Kişi sayısı", 1)

        if kisi_sayisi > oda.kapasite:
            raise KapasiteHatasi(
                str(oda.oda_no) + " numaralı odanın kapasitesi "
                + str(oda.kapasite) + " kişidir; " + str(kisi_sayisi)
                + " kişi için uygun değil.")

        cakisan = self._cakisan_rezervasyonu_bul(
            oda.oda_no, giris, cikis, haric_rezervasyon_no)
        if cakisan is not None:
            raise TarihCakismasiHatasi(
                str(oda.oda_no) + " numaralı oda "
                + tarih_araclari.tarih_yaz(cakisan.giris_tarihi) + " - "
                + tarih_araclari.tarih_yaz(cakisan.cikis_tarihi)
                + " tarihleri arasında dolu. Lütfen başka bir tarih veya "
                "oda seçin.")

        fiyat = self.fiyat_hesaplayici.hesapla(oda, giris, cikis)
        return {"oda": oda, "giris": giris, "cikis": cikis,
                "kisi_sayisi": kisi_sayisi, "fiyat": fiyat}

    def rezervasyon_onizle(self, oda_no, giris, cikis, kisi_sayisi):









        return self._rezervasyon_kontrolleri(oda_no, giris, cikis, kisi_sayisi)

    def _yeni_rezervasyon_no(self):







        mevcut_numaralar = []
        for rezervasyon in self.rezervasyonlar:
            mevcut_numaralar.append(rezervasyon.rezervasyon_no)

        yil = self.bugun().year


        while True:
            self.ayarlar["rezervasyon_sayaci"] = self.ayarlar["rezervasyon_sayaci"] + 1

            sira = str(self.ayarlar["rezervasyon_sayaci"]).zfill(4)
            numara = "BEK-" + str(yil) + "-" + sira
            if numara not in mevcut_numaralar:
                return numara

    def _rezervasyonu_kaydet(self, musteri, onizleme, olusturma_zamani=None,
                             durum=DURUM_AKTIF, iptal_zamani=None):










        if olusturma_zamani is None:
            olusturma_zamani = tarih_araclari.simdi_metni()
        eski_sayac = self.ayarlar["rezervasyon_sayaci"]
        rezervasyon = Rezervasyon(
            self._yeni_rezervasyon_no(),
            musteri,
            onizleme["oda"].oda_no,
            onizleme["giris"],
            onizleme["cikis"],
            onizleme["kisi_sayisi"],
            onizleme["fiyat"]["toplam"],
            durum,
            olusturma_zamani,
            onizleme["fiyat"],
            iptal_zamani,
        )
        self.rezervasyonlar.append(rezervasyon)



        try:
            self._ayarlari_kaydet()
            self._rezervasyonlari_kaydet()
        except VeriHatasi:
            self.rezervasyonlar.remove(rezervasyon)
            self.ayarlar["rezervasyon_sayaci"] = eski_sayac
            raise
        return rezervasyon

    def rezervasyon_olustur(self, ad, soyad, telefon, oda_no, giris, cikis, kisi_sayisi):






        musteri = Musteri(
            dogrulama.ad_dogrula(ad),
            dogrulama.soyad_dogrula(soyad),
            dogrulama.telefon_dogrula(telefon),
        )
        onizleme = self._rezervasyon_kontrolleri(oda_no, giris, cikis, kisi_sayisi)
        rezervasyon = self._rezervasyonu_kaydet(musteri, onizleme)
        self.depo.gunluge_yaz(
            "Rezervasyon oluşturuldu: " + rezervasyon.rezervasyon_no
            + " (oda " + str(rezervasyon.oda_no) + ")")
        return rezervasyon

    def gecmis_kayit_ekle(self, ad, soyad, telefon, oda_no, giris, cikis,
                          kisi_sayisi, iptal_edildi=False):


















        musteri = Musteri(
            dogrulama.ad_dogrula(ad),
            dogrulama.soyad_dogrula(soyad),
            dogrulama.telefon_dogrula(telefon),
        )
        onizleme = self._rezervasyon_kontrolleri(
            oda_no, giris, cikis, kisi_sayisi, False)




        dun = self.bugun() - timedelta(days=1)
        kayit_gunu = min(onizleme["giris"] - timedelta(days=5), dun)
        olusturma_zamani = tarih_araclari.tarih_yaz(kayit_gunu) + " 10:00"
        durum = DURUM_AKTIF
        iptal_zamani = None
        if iptal_edildi:
            iptal_gunu = min(onizleme["giris"] - timedelta(days=2), dun)
            durum = DURUM_IPTAL
            iptal_zamani = tarih_araclari.tarih_yaz(iptal_gunu) + " 14:30"

        return self._rezervasyonu_kaydet(
            musteri, onizleme, olusturma_zamani, durum, iptal_zamani)

    def _rezervasyon_no_duzelt(self, rezervasyon_no):







        if dogrulama.bos_mu(rezervasyon_no):
            raise DogrulamaHatasi("Rezervasyon numarası boş bırakılamaz.")


        return "".join(str(rezervasyon_no).split()).upper()

    def rezervasyon_bul(self, rezervasyon_no):




        aranan = self._rezervasyon_no_duzelt(rezervasyon_no)
        for rezervasyon in self.rezervasyonlar:
            if rezervasyon.rezervasyon_no == aranan:
                return rezervasyon
        raise RezervasyonBulunamadiHatasi(
            aranan + " numaralı bir rezervasyon bulunamadı. Numarayı kontrol edin.")

    def rezervasyon_iptal(self, rezervasyon_no):









        rezervasyon = self.rezervasyon_bul(rezervasyon_no)
        durum = rezervasyon.gorunen_durum(self.bugun())
        if durum == DURUM_IPTAL:
            raise OtelHatasi(
                rezervasyon.rezervasyon_no + " numaralı rezervasyon zaten iptal edilmiş.")
        if durum == DURUM_TAMAMLANDI:
            raise OtelHatasi(
                rezervasyon.rezervasyon_no + " numaralı rezervasyonun konaklaması "
                "tamamlanmış; iptal edilemez.")

        eski_iptal_zamani = rezervasyon.iptal_zamani
        rezervasyon.durum = DURUM_IPTAL
        rezervasyon.iptal_zamani = tarih_araclari.simdi_metni()
        try:
            self._rezervasyonlari_kaydet()
        except VeriHatasi:

            rezervasyon.durum = DURUM_AKTIF
            rezervasyon.iptal_zamani = eski_iptal_zamani
            raise
        self.depo.gunluge_yaz("Rezervasyon iptal edildi: " + rezervasyon.rezervasyon_no)
        return rezervasyon

    def rezervasyon_guncelle(self, rezervasyon_no, oda_no, giris, cikis, kisi_sayisi,
                             ad=None, soyad=None, telefon=None):


















        rezervasyon = self.rezervasyon_bul(rezervasyon_no)
        durum = rezervasyon.gorunen_durum(self.bugun())
        if durum != DURUM_AKTIF:
            raise OtelHatasi(
                "Yalnızca aktif rezervasyonlar güncellenebilir. Bu rezervasyonun "
                "durumu: " + durum + ".")



        yeni_giris = tarih_araclari.tarih_coz(giris, "Giriş tarihi")
        giris_degisti = yeni_giris != rezervasyon.giris_tarihi

        onizleme = self._rezervasyon_kontrolleri(
            oda_no, giris, cikis, kisi_sayisi,
            giris_degisti, rezervasyon.rezervasyon_no)
        if onizleme["cikis"] < self.bugun():
            raise DogrulamaHatasi(
                "Çıkış tarihi bugünden önce olamaz (bugün: "
                + tarih_araclari.tarih_yaz(self.bugun()) + ").")




        yeni_ad = rezervasyon.musteri.ad
        yeni_soyad = rezervasyon.musteri.soyad
        yeni_telefon = rezervasyon.musteri.telefon
        if ad is not None:
            yeni_ad = dogrulama.ad_dogrula(ad)
        if soyad is not None:
            yeni_soyad = dogrulama.soyad_dogrula(soyad)
        if telefon is not None:
            yeni_telefon = dogrulama.telefon_dogrula(telefon)



        eski_degerler = [
            rezervasyon.musteri.ad, rezervasyon.musteri.soyad,
            rezervasyon.musteri.telefon, rezervasyon.oda_no,
            rezervasyon.giris_tarihi, rezervasyon.cikis_tarihi,
            rezervasyon.kisi_sayisi, rezervasyon.fiyat_dokumu,
            rezervasyon.toplam_ucret]
        yeni_degerler = [
            yeni_ad, yeni_soyad, yeni_telefon, onizleme["oda"].oda_no,
            onizleme["giris"], onizleme["cikis"], onizleme["kisi_sayisi"],
            onizleme["fiyat"], onizleme["fiyat"]["toplam"]]

        self._rezervasyon_alanlarini_ata(rezervasyon, yeni_degerler)
        try:
            self._rezervasyonlari_kaydet()
        except VeriHatasi:
            self._rezervasyon_alanlarini_ata(rezervasyon, eski_degerler)
            raise
        self.depo.gunluge_yaz("Rezervasyon güncellendi: " + rezervasyon.rezervasyon_no)
        return rezervasyon

    def _rezervasyon_alanlarini_ata(self, rezervasyon, degerler):








        rezervasyon.musteri.ad = degerler[0]
        rezervasyon.musteri.soyad = degerler[1]
        rezervasyon.musteri.telefon = degerler[2]
        rezervasyon.oda_no = degerler[3]
        rezervasyon.giris_tarihi = degerler[4]
        rezervasyon.cikis_tarihi = degerler[5]
        rezervasyon.kisi_sayisi = degerler[6]
        rezervasyon.fiyat_dokumu = degerler[7]
        rezervasyon.toplam_ucret = degerler[8]

    def _arama_uyuyor_mu(self, rezervasyon, aranan):





        alanlar = [
            rezervasyon.rezervasyon_no,
            rezervasyon.musteri.tam_ad(),
            rezervasyon.musteri.telefon,
            str(rezervasyon.oda_no),
        ]
        for alan in alanlar:
            if aranan in dogrulama.turkce_kucult(alan):
                return True




        bosluksuz = aranan
        for isaret in [" ", "-", "(", ")"]:
            bosluksuz = bosluksuz.replace(isaret, "")
        if bosluksuz.startswith("+90"):
            bosluksuz = "0" + bosluksuz[3:]
        elif bosluksuz.startswith("0090"):
            bosluksuz = "0" + bosluksuz[4:]
        if (dogrulama.sadece_rakam_mi(bosluksuz)
                and bosluksuz in rezervasyon.musteri.telefon):
            return True
        return False

    def rezervasyonlari_listele(self, arama="", durum=None):







        aranan = ""
        if not dogrulama.bos_mu(arama):
            aranan = dogrulama.turkce_kucult(str(arama).strip())
        durum_filtresi = None
        if not dogrulama.bos_mu(durum):
            durum_filtresi = dogrulama.turkce_kucult(str(durum).strip())
            if durum_filtresi in HEPSI_SECENEKLERI:
                durum_filtresi = None

        bugun = self.bugun()
        sonuc = []
        for rezervasyon in self.rezervasyonlar:
            if aranan != "" and not self._arama_uyuyor_mu(rezervasyon, aranan):
                continue
            if durum_filtresi is not None:
                gorunen = dogrulama.turkce_kucult(rezervasyon.gorunen_durum(bugun))
                if gorunen != durum_filtresi:
                    continue
            sonuc.append(rezervasyon)


        sonuc.reverse()
        return sonuc

    def musteri_gecmisi(self, telefon):


        telefon = dogrulama.telefon_dogrula(telefon)
        sonuc = []
        for rezervasyon in self.rezervasyonlar:
            if rezervasyon.musteri.telefon == telefon:
                sonuc.append(rezervasyon)
        sonuc.reverse()
        return sonuc





    def musterileri_listele(self, arama=""):








        bugun = self.bugun()
        satirlar = []
        for rezervasyon in self.rezervasyonlari_listele(arama):
            satirlar.append({
                "ad": rezervasyon.musteri.ad,
                "soyad": rezervasyon.musteri.soyad,
                "telefon": rezervasyon.musteri.telefon,
                "rezervasyon_no": rezervasyon.rezervasyon_no,
                "oda_no": rezervasyon.oda_no,
                "giris": tarih_araclari.tarih_yaz(rezervasyon.giris_tarihi),
                "cikis": tarih_araclari.tarih_yaz(rezervasyon.cikis_tarihi),
                "durum": rezervasyon.gorunen_durum(bugun),
            })
        return satirlar

    def benzersiz_musteri_sayisi(self):





        telefonlar = []
        for rezervasyon in self.rezervasyonlar:
            if rezervasyon.musteri.telefon not in telefonlar:
                telefonlar.append(rezervasyon.musteri.telefon)
        return len(telefonlar)





    def yonetici_girisi(self, kullanici_adi, sifre):






        if dogrulama.bos_mu(kullanici_adi) or dogrulama.bos_mu(sifre):
            raise YetkiHatasi("Kullanıcı adı ve şifre boş bırakılamaz.")

        yonetici = self.ayarlar["yonetici"]


        ozet = sifre_ozeti_hesapla(str(sifre), yonetici["tuz"])
        ad_dogru = str(kullanici_adi).strip() == yonetici["kullanici_adi"]
        sifre_dogru = ozet == yonetici["sifre_ozeti"]
        if not (ad_dogru and sifre_dogru):
            self.depo.gunluge_yaz("Başarısız yönetici girişi denemesi.")
            raise YetkiHatasi("Kullanıcı adı veya şifre hatalı.")
        return True

    def yonetici_sifre_degistir(self, eski, yeni):






        if dogrulama.bos_mu(eski):
            raise YetkiHatasi("Mevcut şifre boş bırakılamaz.")
        yonetici = self.ayarlar["yonetici"]
        if sifre_ozeti_hesapla(str(eski), yonetici["tuz"]) != yonetici["sifre_ozeti"]:
            raise YetkiHatasi("Mevcut şifre hatalı.")

        if dogrulama.bos_mu(yeni):
            raise DogrulamaHatasi("Yeni şifre boş bırakılamaz.")
        yeni = str(yeni)
        if len(yeni) < EN_KISA_SIFRE:
            raise DogrulamaHatasi(
                "Yeni şifre en az " + str(EN_KISA_SIFRE) + " karakter olmalıdır.")
        if yeni == str(eski):
            raise DogrulamaHatasi("Yeni şifre eskisinden farklı olmalıdır.")

        eski_tuz = yonetici["tuz"]
        eski_ozet = yonetici["sifre_ozeti"]
        tuz = self._yeni_tuz()
        yonetici["tuz"] = tuz
        yonetici["sifre_ozeti"] = sifre_ozeti_hesapla(yeni, tuz)
        try:
            self._ayarlari_kaydet()
        except VeriHatasi:

            yonetici["tuz"] = eski_tuz
            yonetici["sifre_ozeti"] = eski_ozet
            raise
        self.depo.gunluge_yaz("Yönetici şifresi değiştirildi.")
        return True

    def fiyat_ayarlarini_guncelle(self, hafta_sonu_zam_orani, uzun_konaklama_gece,
                                  uzun_konaklama_indirim_orani):










        zam = dogrulama.oran_dogrula(
            hafta_sonu_zam_orani, "Hafta sonu zam oranı", EN_FAZLA_ZAM_ORANI)
        gece = dogrulama.tam_sayi_dogrula(
            uzun_konaklama_gece, "Uzun konaklama gece sayısı", 1, EN_FAZLA_GECE)
        indirim = dogrulama.oran_dogrula(
            uzun_konaklama_indirim_orani, "Uzun konaklama indirim oranı",
            EN_FAZLA_INDIRIM_ORANI)



        fiyat_ayarlari = self.ayarlar["fiyatlandirma"]


        eski_ayarlar = dict(fiyat_ayarlari)
        fiyat_ayarlari["hafta_sonu_zam_orani"] = zam
        fiyat_ayarlari["uzun_konaklama_gece"] = gece
        fiyat_ayarlari["uzun_konaklama_indirim_orani"] = indirim
        try:
            self._ayarlari_kaydet()
        except VeriHatasi:
            for anahtar in eski_ayarlar:
                fiyat_ayarlari[anahtar] = eski_ayarlar[anahtar]
            raise
        self.depo.gunluge_yaz("Fiyat ayarları güncellendi.")
        return fiyat_ayarlari
