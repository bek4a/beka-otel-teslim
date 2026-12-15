
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from datetime import date
from otel.depo import VeriDeposu
from otel.otel_servisi import Otel
from prova import prova_klasoru


class ProvaTestleri(TestCase):
    def test_ayni_bilet(self):
        with TemporaryDirectory() as d:
            kok = Path(d)
            yol = prova_klasoru(kok)
            bugun = lambda: date(2027, 2, 1)
            ilk = Otel(VeriDeposu(str(yol)), bugun)
            kayit = ilk.rezervasyon_olustur("Deniz", "Örnek", "05000000000", 202,
                                            "08.02.2027", "15.02.2027", 2)
            ikinci = Otel(VeriDeposu(str(prova_klasoru(kok, yol.name))), bugun)
            self.assertEqual(ikinci.rezervasyon_bul(kayit.rezervasyon_no).toplam_ucret, 19053)
            self.assertNotEqual(yol, prova_klasoru(kok))

    def test_yanlis_klasor(self):
        with TemporaryDirectory() as d:
            for ad in ("otel-yok", "../veri", "otel-a/../otel-b"):
                with self.assertRaises(ValueError):
                    prova_klasoru(Path(d), ad)
