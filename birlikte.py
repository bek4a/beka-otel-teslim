
from concurrent.futures import Future
from http.server import ThreadingHTTPServer
from queue import Queue, Empty
from threading import Thread

import sys
import webbrowser

import ortak
from arayuz.uygulama import Uygulama
from otel.depo import VeriDeposu
from web_demo import ADRES, Demo, KOK


class OrtakSunucu(ThreadingHTTPServer):

    allow_reuse_address = False
    allow_reuse_port = False


def bagla(app, sunucu):

    ortak.kopru.otel = app.otel
    ortak.kopru.raporlar = app.raporlar
    ortak.hesaplar = app.hesaplar
    ortak.oturumlar.clear()
    kuyruk = Queue()

    def gonder(*istek):
        cevap = Future()
        kuyruk.put((istek, cevap))
        return cevap.result()

    zamanlayici = None

    def kapat(olay):

        if olay.widget is app and zamanlayici is not None:
            app.after_cancel(zamanlayici)

    def isle():
        nonlocal zamanlayici

        for _ in range(8):
            try:
                istek, cevap = kuyruk.get_nowait()
            except Empty:
                break
            try:
                cevap.set_result(ortak.istek(*istek))
            except Exception as hata:
                cevap.set_exception(hata)
        zamanlayici = app.after(25, isle)

    app.bind("<Destroy>", kapat, add="+")
    sunucu.isle = gonder
    isle()


def main(prova=None):

    try:
        sunucu = OrtakSunucu(("127.0.0.1", 8797), Demo)
    except OSError as hata:
        raise SystemExit("8797 açılamadı. Açık web_demo.py varsa kapatıp tekrar deneyin.") from hata
    with sunucu:
        klasor = prova if prova is not None else KOK / "veri" / "ortak"

        if prova is None:
            ortak.kur(klasor)
        app = Uygulama(depo=VeriDeposu(str(klasor)))
        if app.otel is None:
            app.destroy()
            raise SystemExit("Otel verileri açılamadı.")
        bagla(app, sunucu)
        app.title("Beka Otel · Ortak mod" if prova is None else "Beka Otel · Prova " + klasor.name)
        isci = Thread(target=sunucu.serve_forever, daemon=True)
        isci.start()
        print("Ortak site", ADRES, flush=True)
        try:

            if "--tarayici" in sys.argv:
                app.after_idle(lambda: webbrowser.open(ADRES))
            app.mainloop()
        finally:
            sunucu.shutdown()
            isci.join()


if __name__ == "__main__":
    main()
