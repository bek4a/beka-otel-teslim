



























import tkinter
import tkinter.font
from tkinter import ttk


DERIN_MOR = "#330072"
CANLI_MOR = "#8C0DCE"
TURUNCU = "#EC5F0A"
ALTIN = "#F3B33E"


KREM = "#FBF7F2"
MUREKKEP = "#1B0B33"
ACIK_LILA = "#F1E8FA"
BEYAZ = "#FFFFFF"
GECE_MORU = "#1E0345"
ACIK_MOR_YAZI = "#CDB8EC"
LILA_VURGU = "#B463F0"
KIRMIZI = "#C4282D"
YESIL = "#1D8A57"


MUSTERI_TEMA = {
    "stil": "Acik",
    "zemin": KREM,
    "yuzey": BEYAZ,
    "yuzey_2": ACIK_LILA,
    "kenar": "#DDD0EC",
    "metin": MUREKKEP,
    "metin_soluk": "#6A5A82",
    "ana": DERIN_MOR,
    "vurgu": CANLI_MOR,
    "eylem": TURUNCU,
    "altin": ALTIN,
    "basari": YESIL,
    "hata": KIRMIZI,
    "bilgi": DERIN_MOR,
    "giris_zemin": BEYAZ,
    "zebra": "#F7F1FC",
    "tablo_baslik_zemin": DERIN_MOR,
    "tablo_baslik_metin": BEYAZ,

    "grafik_renkleri": [CANLI_MOR, TURUNCU, ALTIN, DERIN_MOR, "#B98BE0", "#9A8FAE"],
}


YONETICI_TEMA = {
    "stil": "Koyu",
    "zemin": GECE_MORU,
    "yuzey": DERIN_MOR,
    "yuzey_2": "#451590",
    "kenar": "#5B2FA3",
    "metin": "#F6EEFF",
    "metin_soluk": "#BCA7DD",
    "ana": DERIN_MOR,
    "vurgu": CANLI_MOR,
    "eylem": TURUNCU,
    "altin": ALTIN,
    "basari": "#4CC38A",
    "hata": "#FF7A7A",
    "bilgi": ALTIN,
    "giris_zemin": "#29075A",
    "zebra": "#3A0A7C",
    "tablo_baslik_zemin": "#170236",
    "tablo_baslik_metin": ALTIN,
    "grafik_renkleri": [ALTIN, TURUNCU, LILA_VURGU, "#F6EEFF", "#7C5BB8", "#F7D48B"],
}


YAZI_TIPI_ADAYLARI = ["Bahnschrift", "Segoe UI", "Helvetica"]



_secili_aile = None


def yazi_ailesi():






    global _secili_aile
    if _secili_aile is not None:
        return _secili_aile



    try:
        kurulu_aileler = tkinter.font.families()
    except (tkinter.TclError, RuntimeError):
        return YAZI_TIPI_ADAYLARI[-1]

    _secili_aile = YAZI_TIPI_ADAYLARI[-1]
    for aday in YAZI_TIPI_ADAYLARI:
        if aday in kurulu_aileler:
            _secili_aile = aday
            break
    return _secili_aile


def yazi(boyut, kalin=False, italik=False):







    bicim = "normal"
    if kalin:
        bicim = "bold"
    if italik:
        bicim = bicim + " italic"
    return (yazi_ailesi(), boyut, bicim)


def renk_karistir(renk1, renk2, oran):










    parcalar = []
    for baslangic in [1, 3, 5]:
        deger1 = int(renk1[baslangic:baslangic + 2], 16)
        deger2 = int(renk2[baslangic:baslangic + 2], 16)
        karisim = int(deger1 + (deger2 - deger1) * oran)


        parcalar.append("%02X" % karisim)
    return "#" + parcalar[0] + parcalar[1] + parcalar[2]


def stil_adi(tema_sozlugu, bilesen):





    return tema_sozlugu["stil"] + "." + bilesen


def _tema_stillerini_kur(stil, t):






    on_ek = t["stil"]




    stil.configure(on_ek + ".Treeview",
                   background=t["yuzey"], fieldbackground=t["yuzey"],
                   foreground=t["metin"], rowheight=34, borderwidth=0,
                   font=yazi(10))


    stil.layout(on_ek + ".Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

    stil.map(on_ek + ".Treeview",
             background=[("selected", CANLI_MOR)],
             foreground=[("selected", BEYAZ)])

    stil.configure(on_ek + ".Treeview.Heading",
                   background=t["tablo_baslik_zemin"],
                   foreground=t["tablo_baslik_metin"],
                   font=yazi(10, kalin=True), relief="flat",
                   borderwidth=0, padding=(10, 9))
    stil.map(on_ek + ".Treeview.Heading",
             background=[("active", CANLI_MOR)],
             foreground=[("active", BEYAZ)])


    stil.configure(on_ek + ".TCombobox",
                   fieldbackground=t["giris_zemin"], background=t["yuzey_2"],
                   foreground=t["metin"], arrowcolor=t["metin"],
                   bordercolor=t["kenar"], lightcolor=t["giris_zemin"],
                   darkcolor=t["giris_zemin"], padding=7, arrowsize=14)


    stil.map(on_ek + ".TCombobox",
             fieldbackground=[("readonly", t["giris_zemin"])],
             foreground=[("readonly", t["metin"])],
             selectbackground=[("readonly", t["giris_zemin"])],
             selectforeground=[("readonly", t["metin"])],
             bordercolor=[("focus", CANLI_MOR)])


    for yon in ["Vertical", "Horizontal"]:
        ad = on_ek + "." + yon + ".TScrollbar"
        stil.configure(ad,
                       background=t["kenar"], troughcolor=t["zemin"],
                       bordercolor=t["zemin"], lightcolor=t["kenar"],
                       darkcolor=t["kenar"], arrowcolor=t["metin_soluk"],
                       arrowsize=14, relief="flat")
        stil.map(ad, background=[("active", CANLI_MOR), ("pressed", CANLI_MOR)])


def temayi_kur(pencere):




    stil = ttk.Style(pencere)



    stil.theme_use("clam")

    _tema_stillerini_kur(stil, MUSTERI_TEMA)
    _tema_stillerini_kur(stil, YONETICI_TEMA)



    pencere.option_add("*TCombobox*Listbox.background", BEYAZ)
    pencere.option_add("*TCombobox*Listbox.foreground", MUREKKEP)
    pencere.option_add("*TCombobox*Listbox.selectBackground", CANLI_MOR)
    pencere.option_add("*TCombobox*Listbox.selectForeground", BEYAZ)
    pencere.option_add("*TCombobox*Listbox.font", yazi(10))
