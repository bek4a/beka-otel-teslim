



































import csv
import json
import os
import shutil
from datetime import datetime

from otel.hatalar import VeriHatasi


ODALAR_DOSYASI = "odalar.json"
REZERVASYONLAR_DOSYASI = "rezervasyonlar.json"
AYARLAR_DOSYASI = "ayarlar.json"
GUNLUK_DOSYASI = "islem_gunlugu.txt"


class VeriDeposu:


    def __init__(self, klasor="veri"):








        if not os.path.isabs(klasor):
            otel_klasoru = os.path.dirname(os.path.abspath(__file__))
            proje_koku = os.path.dirname(otel_klasoru)
            klasor = os.path.join(proje_koku, klasor)
        self.klasor = klasor



    def _yol(self, dosya_adi):

        return os.path.join(self.klasor, dosya_adi)

    def _klasoru_hazirla(self):

        if not os.path.exists(self.klasor):
            os.makedirs(self.klasor)

    def dosya_var_mi(self, dosya_adi):

        return os.path.exists(self._yol(dosya_adi))

    def _dosyayi_coz(self, yol, beklenen_tip):






        try:
            with open(yol, "r", encoding="utf-8") as dosya:
                veri = json.load(dosya)
        except (OSError, ValueError):


            return None

        if not isinstance(veri, beklenen_tip):
            return None
        return veri

    def _json_oku(self, dosya_adi, varsayilan, beklenen_tip):












        yol = self._yol(dosya_adi)
        yedek_yolu = yol + ".yedek"

        if os.path.exists(yol):
            veri = self._dosyayi_coz(yol, beklenen_tip)
            if veri is not None:
                return veri


            try:
                os.replace(yol, yol + ".bozuk")
            except OSError:
                pass
            self.gunluge_yaz(
                dosya_adi + " okunamadı, .bozuk adıyla kenara alındı.")
        elif os.path.exists(yedek_yolu):


            self.gunluge_yaz(dosya_adi + " bulunamadı, yedeği deneniyor.")
        else:
            return varsayilan


        if os.path.exists(yedek_yolu):
            veri = self._dosyayi_coz(yedek_yolu, beklenen_tip)
            if veri is not None:

                try:
                    self._json_yaz(dosya_adi, veri)
                except VeriHatasi:
                    pass
                self.gunluge_yaz(dosya_adi + " yedekten geri yüklendi.")
                return veri

        return varsayilan

    def _json_yaz(self, dosya_adi, veri):





        yol = self._yol(dosya_adi)
        gecici_yol = yol + ".tmp"
        yedek_yolu = yol + ".yedek"
        try:
            self._klasoru_hazirla()




            with open(gecici_yol, "w", encoding="utf-8") as dosya:
                json.dump(veri, dosya, ensure_ascii=False, indent=4)



            if os.path.exists(yol):
                shutil.copyfile(yol, yedek_yolu)

            os.replace(gecici_yol, yol)
        except OSError:

            try:
                if os.path.exists(gecici_yol):
                    os.remove(gecici_yol)
            except OSError:
                pass
            raise VeriHatasi(
                dosya_adi + " dosyasına yazılamadı. Disk dolu olabilir veya "
                "klasöre yazma izni olmayabilir.")



    def odalari_oku(self):

        return self._json_oku(ODALAR_DOSYASI, [], list)

    def odalari_yaz(self, liste):

        self._json_yaz(ODALAR_DOSYASI, liste)



    def rezervasyonlari_oku(self):

        return self._json_oku(REZERVASYONLAR_DOSYASI, [], list)

    def rezervasyonlari_yaz(self, liste):

        self._json_yaz(REZERVASYONLAR_DOSYASI, liste)



    def ayarlari_oku(self):




        return self._json_oku(AYARLAR_DOSYASI, {}, dict)

    def ayarlari_yaz(self, sozluk):

        self._json_yaz(AYARLAR_DOSYASI, sozluk)



    def _csv_hucresi(self, deger):















        if isinstance(deger, float):
            if deger == round(deger):
                return str(int(round(deger)))

            return format(deger, ".2f").replace(".", ",")
        if (isinstance(deger, str) and len(deger) > 1
                and deger.startswith("0") and deger.isdigit()):
            return '="' + deger + '"'
        return deger

    def csv_disa_aktar(self, dosya_yolu, basliklar, satirlar):












        try:
            with open(dosya_yolu, "w", encoding="utf-8-sig", newline="") as dosya:
                yazici = csv.writer(dosya, delimiter=";")
                yazici.writerow(basliklar)
                for satir in satirlar:
                    hucreler = []
                    for deger in satir:
                        hucreler.append(self._csv_hucresi(deger))
                    yazici.writerow(hucreler)
        except OSError:
            raise VeriHatasi(
                "CSV dosyası kaydedilemedi. Dosya başka bir programda açık "
                "olabilir veya klasöre yazma izni olmayabilir.")

    def gunluge_yaz(self, metin):








        try:
            self._klasoru_hazirla()
            zaman = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            with open(self._yol(GUNLUK_DOSYASI), "a", encoding="utf-8") as dosya:
                dosya.write("[" + zaman + "] " + metin + "\n")
        except OSError:
            pass
