
import tempfile
import unittest

from otel.hatalar import DogrulamaHatasi, OtelHatasi, YetkiHatasi
from otel.hesaplar import Hesaplar

PAROLA = "deneme-uzun-parola"


class HesaplarTest(unittest.TestCase):
    def setUp(self):
        klasor = tempfile.TemporaryDirectory()
        self.addCleanup(klasor.cleanup)
        self.h = Hesaplar(klasor.name)

    def uye(self, posta="a@example.test"):
        return self.h.kayit(posta, PAROLA, "Deniz", "Örnek", "0500 000 00 00")

    def test_kayit_ve_giris(self):
        self.assertEqual(self.uye(" A@Example.TEST "), "a@example.test")
        self.assertEqual(self.h.giris("a@example.test", PAROLA), "a@example.test")
        self.assertEqual(self.h.profil("a@example.test"),
                         {"ad": "Deniz", "soyad": "Örnek", "telefon": "05000000000"})
        with self.assertRaises(YetkiHatasi):
            self.uye("a@example.test")
        with self.assertRaises(YetkiHatasi):
            self.h.giris("a@example.test", "yanlis-parola-1")
        with self.assertRaises(YetkiHatasi):
            self.h.giris("yok@example.test", PAROLA)

    def test_hatali_bilgiler(self):
        for posta, parola, telefon in (("adres", PAROLA, "05000000000"),
                                       ("b@example.test", "kisa", "05000000000"),
                                       ("b@example.test", PAROLA, "123"),
                                       (None, None, None)):
            with self.assertRaises(OtelHatasi):
                self.h.kayit(posta, parola, "Deniz", "Örnek", telefon)
        with self.assertRaises(DogrulamaHatasi):
            self.h.kayit("b@example.test", PAROLA, "", "Örnek", "05000000000")

    def test_profil_ve_parola(self):
        self.uye()
        self.h.profil_guncelle("a@example.test", "Ece", "Deneme", "05000000001")
        self.assertEqual(self.h.profil("a@example.test")["ad"], "Ece")
        with self.assertRaises(YetkiHatasi):
            self.h.parola_degistir("a@example.test", "yanlis-parola-1", "yepyeni-parola-1")
        with self.assertRaises(DogrulamaHatasi):
            self.h.parola_degistir("a@example.test", PAROLA, PAROLA)
        with self.assertRaises(DogrulamaHatasi):
            self.h.parola_degistir("a@example.test", PAROLA, "kisa")
        self.h.parola_degistir("a@example.test", PAROLA, "yepyeni-parola-1")
        with self.assertRaises(YetkiHatasi):
            self.h.giris("a@example.test", PAROLA)
        self.h.giris("a@example.test", "yepyeni-parola-1")

    def test_bilet_sahipligi(self):
        self.uye()
        self.uye("b@example.test")
        self.assertIsNone(self.h.bilet_ekle("BEK-2026-0001", "a@example.test"))
        self.assertIsNone(self.h.bilet_ekle("BEK-2026-0002", "a@example.test"))
        kod = self.h.bilet_ekle("BEK-2026-0003")
        self.assertEqual(len(kod), 16)

        self.assertEqual(self.h.biletler("a@example.test"), ["BEK-2026-0002", "BEK-2026-0001"])
        self.assertEqual(self.h.biletler("b@example.test"), [])
        self.assertTrue(self.h.bilet_acilabilir_mi("BEK-2026-0001", "a@example.test"))
        self.assertFalse(self.h.bilet_acilabilir_mi("BEK-2026-0001", "b@example.test"))
        self.assertFalse(self.h.bilet_acilabilir_mi("BEK-2026-0001"))
        self.assertTrue(self.h.bilet_acilabilir_mi("BEK-2026-0003", None, " " + kod.upper() + " "))
        for yanlis in ("", None, "yanlış", kod[:-1], 42):
            self.assertFalse(self.h.bilet_acilabilir_mi("BEK-2026-0003", None, yanlis))
        self.assertFalse(self.h.bilet_acilabilir_mi("BEK-2026-9999", "a@example.test"))


if __name__ == "__main__":
    unittest.main()
