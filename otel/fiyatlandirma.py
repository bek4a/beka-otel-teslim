

























from otel import tarih_araclari


VARSAYILAN_FIYAT_AYARLARI = {
    "hafta_sonu_zam_orani": 0.15,
    "uzun_konaklama_gece": 7,
    "uzun_konaklama_indirim_orani": 0.10,
}


class FiyatHesaplayici:


    def __init__(self, ayarlar):








        if ayarlar is None:
            ayarlar = {}
        if "fiyatlandirma" in ayarlar:
            ayarlar = ayarlar["fiyatlandirma"]
        self.ayarlar = ayarlar

    def _ayar(self, anahtar):

        return self.ayarlar.get(anahtar, VARSAYILAN_FIYAT_AYARLARI[anahtar])

    def hesapla(self, oda, giris, cikis):



















        giris = tarih_araclari.tarih_coz(giris, "Giriş tarihi")
        cikis = tarih_araclari.tarih_coz(cikis, "Çıkış tarihi")

        zam_orani = self._ayar("hafta_sonu_zam_orani")
        indirim_gecesi = self._ayar("uzun_konaklama_gece")
        indirim_orani_ayari = self._ayar("uzun_konaklama_indirim_orani")


        hafta_ici_gece = 0
        hafta_sonu_gece = 0
        for gece in tarih_araclari.geceleri_listele(giris, cikis):
            if tarih_araclari.hafta_sonu_mu(gece):
                hafta_sonu_gece = hafta_sonu_gece + 1
            else:
                hafta_ici_gece = hafta_ici_gece + 1
        toplam_gece = hafta_ici_gece + hafta_sonu_gece



        temel_tutar = toplam_gece * oda.gecelik_fiyat
        hafta_sonu_farki = hafta_sonu_gece * oda.gecelik_fiyat * zam_orani
        ara_toplam = temel_tutar + hafta_sonu_farki



        indirim_orani = 0
        if indirim_orani_ayari > 0 and toplam_gece >= indirim_gecesi:
            indirim_orani = indirim_orani_ayari








        ara_toplam = round(ara_toplam, 2)
        indirim_tutari = round(ara_toplam * indirim_orani, 2)
        toplam = round(ara_toplam - indirim_tutari, 2)

        return {
            "gece_sayisi": toplam_gece,
            "gecelik_fiyat": oda.gecelik_fiyat,
            "hafta_ici_gece": hafta_ici_gece,
            "hafta_sonu_gece": hafta_sonu_gece,
            "hafta_sonu_farki": round(hafta_sonu_farki, 2),
            "ara_toplam": ara_toplam,
            "indirim_orani": indirim_orani,
            "indirim_tutari": indirim_tutari,
            "toplam": toplam,
        }
