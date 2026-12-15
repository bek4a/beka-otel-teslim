























import hashlib
import json
import os
import re
import secrets
import sqlite3
from contextlib import closing

from otel import dogrulama
from otel.hatalar import DogrulamaHatasi, YetkiHatasi

POSTA_KALIBI = r"[^@\s]+@[^@\s]+\.[^@\s]+"
PAROLA_EN_AZ = 10
PAROLA_EN_COK = 128
TEKRAR_SAYISI = 600000


def parola_ozeti(parola, tuz):

    return hashlib.pbkdf2_hmac("sha256", parola.encode("utf-8"), tuz, TEKRAR_SAYISI)


def parola_dogrula(parola, alan_adi="Şifreniz"):
    if not isinstance(parola, str) or not PAROLA_EN_AZ <= len(parola) <= PAROLA_EN_COK:
        raise DogrulamaHatasi(alan_adi + " 10–128 karakter olmalı.")
    return parola


def posta_dogrula(posta):
    posta = posta.strip().lower() if isinstance(posta, str) else ""
    if not re.fullmatch(POSTA_KALIBI, posta) or len(posta) > 254:
        raise DogrulamaHatasi("Geçerli bir e-posta girin.")
    return posta


def profil_dogrula(ad, soyad, telefon):

    return {
        "ad": dogrulama.ad_dogrula(ad),
        "soyad": dogrulama.soyad_dogrula(soyad),
        "telefon": dogrulama.telefon_dogrula(telefon),
    }


class Hesaplar:


    def __init__(self, klasor):
        os.makedirs(klasor, exist_ok=True)
        self.dosya = os.path.join(klasor, "hesaplar.sqlite")
        with self._baglan() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS uye (
              posta TEXT PRIMARY KEY, tuz BLOB, ozet BLOB, profil TEXT);
            CREATE TABLE IF NOT EXISTS sahip (
              no TEXT PRIMARY KEY, posta TEXT, kod TEXT);
            """)

    def _baglan(self):

        return _Baglanti(self.dosya)



    def kayit(self, posta, parola, ad, soyad, telefon):

        posta = posta_dogrula(posta)
        parola_dogrula(parola)
        profil = profil_dogrula(ad, soyad, telefon)
        tuz = secrets.token_bytes(16)
        with self._baglan() as db:
            if db.execute("SELECT 1 FROM uye WHERE posta=?", (posta,)).fetchone():
                raise YetkiHatasi("Bu e-posta adresiyle bir hesap var. Giriş yapın.")
            db.execute("INSERT INTO uye VALUES (?,?,?,?)",
                       (posta, tuz, parola_ozeti(parola, tuz), json.dumps(profil)))
        return posta

    def giris(self, posta, parola):

        posta = posta_dogrula(posta)
        parola_dogrula(parola)
        with self._baglan() as db:
            satir = db.execute("SELECT tuz,ozet FROM uye WHERE posta=?", (posta,)).fetchone()


        tuz, ozet = satir if satir else (b"\0" * 16, b"")
        if not secrets.compare_digest(parola_ozeti(parola, tuz), ozet) or not satir:
            raise YetkiHatasi("E-posta veya şifre hatalı.")
        return posta

    def profil(self, posta):
        with self._baglan() as db:
            satir = db.execute("SELECT profil FROM uye WHERE posta=?", (posta,)).fetchone()
        if not satir:
            raise YetkiHatasi("Hesap bulunamadı. Yeniden giriş yapın.")
        return json.loads(satir[0])

    def profil_guncelle(self, posta, ad, soyad, telefon):
        profil = profil_dogrula(ad, soyad, telefon)
        with self._baglan() as db:
            db.execute("UPDATE uye SET profil=? WHERE posta=?", (json.dumps(profil), posta))
        return profil

    def parola_degistir(self, posta, eski, yeni):
        with self._baglan() as db:
            satir = db.execute("SELECT tuz,ozet FROM uye WHERE posta=?", (posta,)).fetchone()
            if not satir:
                raise YetkiHatasi("Hesap bulunamadı. Yeniden giriş yapın.")
            if not isinstance(eski, str) or not secrets.compare_digest(
                    parola_ozeti(eski, satir[0]), satir[1]):
                raise YetkiHatasi("Mevcut şifreniz hatalı.")
            parola_dogrula(yeni, "Yeni şifreniz")
            if yeni == eski:
                raise DogrulamaHatasi("Yeni şifreniz mevcut şifrenizden farklı olmalı.")
            tuz = secrets.token_bytes(16)
            db.execute("UPDATE uye SET tuz=?, ozet=? WHERE posta=?",
                       (tuz, parola_ozeti(yeni, tuz), posta))



    def bilet_ekle(self, rezervasyon_no, posta=None):

        kod = None if posta else secrets.token_hex(8)
        with self._baglan() as db:
            db.execute("INSERT INTO sahip VALUES (?,?,?)", (rezervasyon_no, posta, kod))
        return kod

    def biletler(self, posta):

        with self._baglan() as db:
            return [no for no, in db.execute(
                "SELECT no FROM sahip WHERE posta=? ORDER BY rowid DESC", (posta,))]

    def bilet_acilabilir_mi(self, rezervasyon_no, posta=None, kod=""):

        with self._baglan() as db:
            satir = db.execute("SELECT posta,kod FROM sahip WHERE no=?",
                               (rezervasyon_no,)).fetchone()
        if not satir:
            return False
        if posta and satir[0] == posta:
            return True
        kod = (kod or "").strip().lower() if isinstance(kod, str) else ""
        return bool(satir[1] and kod and secrets.compare_digest(satir[1].encode(), kod.encode()))


class _Baglanti:


    def __init__(self, dosya):
        self.db = sqlite3.connect(dosya, timeout=10)

    def __enter__(self):
        return self.db

    def __exit__(self, tur, deger, iz):
        with closing(self.db):
            if tur is None:
                self.db.commit()
            else:
                self.db.rollback()
        return False
