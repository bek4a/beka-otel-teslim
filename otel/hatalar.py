

























class OtelHatasi(Exception):





    def __init__(self, mesaj="Bilinmeyen bir hata oluştu."):


        Exception.__init__(self, mesaj)

        self.mesaj = mesaj

    def __str__(self):

        return self.mesaj


class DogrulamaHatasi(OtelHatasi):




    pass


class OdaBulunamadiHatasi(OtelHatasi):

    pass


class RezervasyonBulunamadiHatasi(OtelHatasi):

    pass


class TarihCakismasiHatasi(OtelHatasi):

    pass


class KapasiteHatasi(OtelHatasi):

    pass


class YetkiHatasi(OtelHatasi):

    pass


class VeriHatasi(OtelHatasi):





    pass
