



















import tkinter
import tkinter.font
from datetime import timedelta

from arayuz import tema
from arayuz import bilesenler
from otel.modeller import DURUM_AKTIF, DURUM_IPTAL


def bolum_basligi(ust, t, numara, baslik, aciklama):











    satir = tkinter.Frame(ust, bg=t["zemin"])
    satir.pack(fill="x", pady=(0, 12))
    tkinter.Label(satir, text=numara, bg=t["zemin"], fg=t["eylem"],
                  font=("Georgia", 21)).pack(side="left")
    tkinter.Label(satir, text=baslik, bg=t["zemin"], fg=t["metin"],
                  font=("Georgia", 21)).pack(side="left", padx=(10, 0))


    tkinter.Label(satir, text=aciklama, bg=t["zemin"], fg=t["metin_soluk"],
                  font=tema.yazi(10)).pack(side="left", padx=(16, 0), pady=(9, 0))
    return satir


def bilgi_satiri(ust, t, etiket, kalin=True):






    zemin = ust["bg"]
    satir = tkinter.Frame(ust, bg=zemin)
    satir.pack(fill="x", pady=3)
    tkinter.Label(satir, text=etiket, bg=zemin, fg=t["metin_soluk"],
                  font=tema.yazi(10), anchor="w").pack(side="left")


    deger = tkinter.Label(satir, text="—", bg=zemin, fg=t["metin"],
                          font=tema.yazi(10, kalin=kalin), anchor="e",
                          justify="right", wraplength=215)
    deger.pack(side="right")
    return deger


def tek_satira_sigdir(etiket, metin, son_ek=""):
















    olcer = tkinter.font.Font(font=etiket["font"])
    genislik = etiket.winfo_pixels(str(etiket["wraplength"]))
    if olcer.measure(metin + son_ek) <= genislik:
        return metin + son_ek

    while len(metin) > 1 and olcer.measure(metin + "…" + son_ek) > genislik:
        metin = metin[:-1]
    return metin.rstrip() + "…" + son_ek


def hata_genisligi_ayarla(alanlar, genislik):








    for alan in alanlar:
        alan.hata_etiketi.configure(wraplength=genislik)


def hatalari_temizle(alanlar):

    for alan in alanlar:
        alan.hata_temizle()


def enter_bagla(alanlar, fonksiyon):






    for alan in alanlar:
        alan.giris.bind("<Return>", lambda olay: fonksiyon())


def cikis_takvimini_ayarla(giris_alani, cikis_alani, bugun):













    giris = giris_alani.tarih()
    if giris is None or giris < bugun:
        cikis_alani.en_erken_ayarla(bugun + timedelta(days=1))
    else:
        cikis_alani.en_erken_ayarla(giris + timedelta(days=1))


def cikisi_girise_uydur(giris_alani, cikis_alani, bugun):








    cikis_takvimini_ayarla(giris_alani, cikis_alani, bugun)
    giris = giris_alani.tarih()
    if giris is None:
        return
    cikis = cikis_alani.tarih()
    if cikis is None or cikis <= giris:
        cikis_alani.ayarla(giris + timedelta(days=1))


def hatayi_alanda_goster(hata, eslesmeler):












    for baslangic, alan in eslesmeler:
        if hata.mesaj.startswith(baslangic):
            alan.hata_goster(hata.mesaj)
            alan.odaklan()
            return True
    return False


def hata_bildir(uygulama, hata, eslesmeler):









    if hatayi_alanda_goster(hata, eslesmeler):
        uygulama.bildirim_goster(hata.mesaj, "hata")
    else:
        bilesenler.hata_goster("İşlem Yapılamadı", hata.mesaj)


def durum_rengi(t, durum):




    if durum == DURUM_AKTIF:
        return t["basari"]
    if durum == DURUM_IPTAL:
        return t["hata"]
    return t["vurgu"]


def gecmis_satir_etiketi(durum):











    if durum == DURUM_AKTIF:
        return "basari"
    if durum == DURUM_IPTAL:
        return "soluk"
    return None
