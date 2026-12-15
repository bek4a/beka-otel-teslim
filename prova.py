
import argparse
from pathlib import Path
from tempfile import mkdtemp

from arayuz.uygulama import Uygulama
from otel.depo import VeriDeposu


def prova_klasoru(kok, devam=None):

    if devam is None:
        kok.mkdir(parents=True, exist_ok=True)
        return Path(mkdtemp(dir=kok, prefix="otel-"))


    if not devam.startswith("otel-") or Path(devam).name != devam:
        raise ValueError("Yalnızca otel- ile başlayan prova klasörü adını girin.")
    klasor = (kok / devam).resolve()
    if klasor.parent != kok.resolve() or not (klasor / "ayarlar.json").is_file():
        raise ValueError("Bu prova bulunamadı. Önceki terminal çıktısını kontrol edin.")
    return klasor


def prova_baslat():
    secenekler = argparse.ArgumentParser(description=__doc__)
    secenekler.add_argument("--devam", help="Önceki prova klasörünün adı")
    secenekler.add_argument("--ortak", action="store_true", help="Site ve Tkinter aynı provayı kullansın")
    secim = secenekler.parse_args()
    kok = Path(__file__).resolve().parent / "veri" / "provalar"
    try:
        klasor = prova_klasoru(kok, secim.devam)
    except ValueError as hata:
        secenekler.error(str(hata))
    print("Prova klasörü", klasor, flush=True)
    print("Aynı provayı yeniden açmak için", flush=True)
    komut = "py prova.py --ortak" if secim.ortak else "py prova.py"
    print(komut, "--devam", klasor.name, flush=True)
    if secim.ortak:
        from birlikte import main
        main(prova=klasor)
        return
    Uygulama(depo=VeriDeposu(str(klasor))).mainloop()


if __name__ == "__main__":
    prova_baslat()
