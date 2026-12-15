
import argparse
import ortak
import json
from http.cookies import SimpleCookie
from otel.hatalar import OtelHatasi
import os
import subprocess
import webbrowser
from urllib.request import urlopen
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, unquote

KOK = Path(__file__).resolve().parent
ADRES = "http://127.0.0.1:8797/"


class Demo(SimpleHTTPRequestHandler):

    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript"}

    def do_POST(self):

        if (self.path != "/api" or self.headers.get("Origin") != ADRES.rstrip("/")
                or self.headers.get("Host") != "127.0.0.1:8797"
                or self.headers.get_content_type() != "application/json"):
            self.send_error(403)
            return
        kimlik = None
        try:
            boy = int(self.headers["Content-Length"])
            if not 0 < boy <= 32768:
                raise ValueError()
            istek = json.loads(self.rfile.read(boy))
            cerez = SimpleCookie(self.headers.get("Cookie", ""))
            eski = cerez["beka"].value if "beka" in cerez else None

            isle = getattr(self.server, "isle", ortak.istek)
            kimlik, sonuc = isle(eski, istek["ad"], istek["veri"])
        except OtelHatasi as hata:
            sonuc = ortak.hata(str(hata))
        except (KeyError, TypeError, ValueError, AttributeError):
            sonuc = ortak.hata("Girilen bilgileri kontrol edin.")
        icerik = json.dumps(sonuc).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        if kimlik:
            self.send_header("Set-Cookie", f"beka={kimlik}; HttpOnly; SameSite=Strict; Path=/")
        self.send_header("Content-Length", str(len(icerik)))
        self.end_headers()
        self.wfile.write(icerik)

    def send_head(self):
        ad = unquote(urlsplit(self.path).path).lstrip("/") or "index.html"
        yol = (KOK / ad).resolve()
        izin = (yol in (KOK / "index.html", KOK / "proje.html")
                or yol.is_relative_to(KOK / "web") and yol.suffix in
                (".css", ".js", ".py", ".png", ".jpg", ".webp", ".svg")
                or yol.parent == KOK / "otel" and yol.suffix == ".py")
        if not izin or not yol.is_file():
            self.send_error(404)
            return None
        self.path = "/" + yol.relative_to(KOK).as_posix()
        return super().send_head()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(KOK), **kwargs)


def pencere_ac():

    for dizin in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        for exe in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe"):
            yol = Path(os.environ.get(dizin, "")) / exe
            if yol.is_file() and yol.is_absolute():
                subprocess.Popen([str(yol), "--app=" + ADRES])
                return
    webbrowser.open(ADRES)


if __name__ == "__main__":
    sec = argparse.ArgumentParser()
    sec.add_argument("--pencere", action="store_true")
    sec.add_argument("--sunucu", action="store_true")
    args = sec.parse_args()

    ThreadingHTTPServer.allow_reuse_address = False
    ThreadingHTTPServer.allow_reuse_port = False
    try:
        sunucu = ThreadingHTTPServer(("127.0.0.1", 8797), Demo)
    except OSError:

        if not args.sunucu:
            try:
                with urlopen(ADRES, timeout=2) as cevap:
                    ana = (KOK / "index.html").read_bytes()
                    if cevap.read(len(ana) + 1) == ana:
                        if args.pencere:
                            pencere_ac()
                        else:
                            webbrowser.open(ADRES)
                        raise SystemExit(0)
            except OSError:
                pass
        raise SystemExit("8797 kullanımda. Mevcut demoyu kontrol edin.")
    ortak.kur(KOK / 'veri' / 'ortak')
    with sunucu:
        print(ADRES, "Kapatmak için Ctrl+C", flush=True)
        if not args.sunucu:
            if args.pencere:
                pencere_ac()
            else:
                webbrowser.open(ADRES)
        try:
            sunucu.serve_forever()
        except KeyboardInterrupt:
            pass
