

window.BekaOtel = window.BekaOtel || {};

BekaOtel.uygulama = {

    baslat: function () {
        var a = BekaOtel.araclar;
        var bu = this;

        BekaOtel.musteri.kur();
        this.hizliAramayiKur();
        BekaOtel.yonetici.kur();

        a.bul("#yukleme-yeniden").addEventListener("click", function () { bu.cekirdegiYukle(); });
        a.hepsiniBul("[data-demo-sifirla]").forEach(function (dugme) {
            dugme.addEventListener("click", function () { bu.demoyuSifirla(); });
        });
        window.addEventListener("hashchange", function () { bu.adresiUygula(); });

        var repo = BekaOtel.sabitler.REPO_ADRESI;
        a.hepsiniBul("[data-repo-baglantisi]").forEach(function (baglanti) {
            if (repo && repo !== "#") {
                baglanti.href = repo;
                baglanti.hidden = false;
            }
        });

        this.cekirdegiYukle();
    },

    cekirdegiYukle: async function () {
        var a = BekaOtel.araclar;
        var ekran = a.bul("#yukleme");
        ekran.hidden = false;
        ekran.classList.remove("hatali");
        a.bul("#yukleme-hata").hidden = true;

        try {
            await BekaOtel.cekirdek.yukle(function (adimNo, metin) {
                a.bul("#yukleme-durum").textContent = metin;

                a.hepsiniBul("#yukleme [data-adim]").forEach(function (madde) {
                    var no = Number(madde.dataset.adim);
                    madde.classList.toggle("bitti", no < adimNo);
                    madde.classList.toggle("suruyor", no === adimNo);
                });
            });
        } catch (hata) {
            ekran.classList.add("hatali");
            a.bul("#yukleme-hata-metin").textContent = "Uygulama yüklenemedi. " + hata.message;
            a.bul("#yukleme-hata").hidden = false;
            return;
        }

        this.ortakAlanlariDoldur();
        this.adresiUygula();
        ekran.hidden = true;

        if (!BekaOtel.cekirdek.saklamaCalisiyor) {
            a.bildirim("Tarayıcınız kalıcı saklamaya izin vermiyor; kayıtlar sayfa kapanınca silinecek.", "hata");
        }
    },

    ortakAlanlariDoldur: function () {
        var a = BekaOtel.araclar;
        var bilgi = BekaOtel.cekirdek.genelBilgi;

        var secenekler = '<option value="">Tümü</option>';
        for (var i = 0; i < bilgi.oda_tipleri.length; i++) {
            secenekler += "<option>" + a.kacis(bilgi.oda_tipleri[i]) + "</option>";
        }
        a.hepsiniBul("[data-oda-tipleri]").forEach(function (liste) {
            liste.innerHTML = secenekler;
        });

        this.otelOzetiniGoster();
    },

    otelOzetiniGoster: function () {
        var hizli = document.querySelector("#hizli-ara");
        hizli.elements.giris.min = BekaOtel.cekirdek.genelBilgi.bugun_iso;
        if (!hizli.elements.giris.value) {
            hizli.elements.giris.value = hizli.elements.giris.min;
            hizli.elements.cikis.value = BekaOtel.araclar.gunEkle(hizli.elements.giris.min, 2);
        }
        hizli.dispatchEvent(new Event("input"));
        var a = BekaOtel.araclar;
        var odalar = a.cagir("odalari_listele", {});
        if (odalar === null) { return; }
        var tipler = new Set();
        for (var i = 0; i < odalar.length; i++) {
            tipler.add(odalar[i].oda_tipi);
        }
        a.bul("#otel-ozeti").textContent = odalar.length + " oda  ·  " + tipler.size + " oda tipi";
    },

    hizliAramayiKur: function () {
        var form = document.querySelector("#hizli-ara");
        var giris = form.elements.giris, cikis = form.elements.cikis;
        var kisi = form.elements.kisi_sayisi;

        var afis = document.querySelector(".karsilama__sol");
        var tipler = ["", "Tek Kişilik", "Çift Kişilik", "Aile Odası", "Suit"];
        tipler.forEach(function (tip, i) {
            var kutu = document.createElement("label");
            var secenek = document.createElement("input");
            secenek.type = "radio";
            secenek.name = "tercih";
            secenek.value = tip;
            secenek.checked = i === 0;
            var resim = document.createElement("span");
            resim.className = "resim-" + (i ? i - 1 : 4);
            kutu.append(secenek, resim, tip || "Tümü");
            form.querySelector(".oda-secimi div").append(kutu);
            secenek.addEventListener("change", function () {
                afis.className = i ? "karsilama__sol " + resim.className : "karsilama__sol";
                afis.querySelector(".manzara").hidden = !i;
                afis.querySelector("strong").textContent = tip || "Havuz terası";
                afis.querySelector("span").textContent = "BEKA OTEL  /  0" + (i + 1);
            });
        });
        function guncelle() {
            var gun = giris.value;
            cikis.min = gun ? BekaOtel.araclar.gunEkle(gun, 1) : "";

            if (document.activeElement === giris && gun && cikis.value <= gun) {
                cikis.value = cikis.min;
            }
            var gece = (cikis.valueAsNumber - giris.valueAsNumber) / 86400000;
            form.querySelector('[data-fark="-1"]').disabled = kisi.valueAsNumber <= 1;
            form.querySelector('[data-fark="1"]').disabled = kisi.valueAsNumber >= 10;
            form.querySelector("output").textContent = form.matches(":valid") && gece > 0
                ? gece + " gece  ·  " + kisi.value + " kişi" : "";
        }
        form.addEventListener("input", guncelle);
        form.querySelectorAll("[data-fark]").forEach(function (dugme) {
            dugme.addEventListener("click", function () {
                if (dugme.dataset.fark === "1") { kisi.stepUp(); } else { kisi.stepDown(); }
                guncelle();
            });
        });
        form.addEventListener("submit", function (olay) {
            olay.preventDefault();

            var detay = document.querySelector("#form-ara");
            detay.reset();
            detay.elements.oda_tipi.value = form.elements.tercih.value;
            detay.dispatchEvent(new Event("input"));
            detay.elements.giris.value = giris.value;
            detay.elements.cikis.value = cikis.value;
            detay.elements.kisi_sayisi.value = kisi.value;
            BekaOtel.musteri.adimGoster("ara");

            BekaOtel.uygulama.hizliAramaBekliyor = true;
            location.hash = "#musteri";
        });
    },

    adresiUygula: function () {
        if (!BekaOtel.cekirdek.hazir) { return; }
        var ad = location.hash.replace("#", "");

        if (ad !== "yonetici") {
            BekaOtel.yonetici.oturumuKapat();
        }
        if (["musteri", "odalar", "sorgu"].includes(ad)) {
            this.gorunumGoster("musteri");
            if (ad !== "musteri") { BekaOtel.musteri.sekmeGoster(ad); }
            if (ad === "musteri" && this.hizliAramaBekliyor) {
                this.hizliAramaBekliyor = false;
                BekaOtel.musteri.odaAra();
                var sonuc = document.querySelector("#ara-sonuc");
                if (sonuc.textContent && window.matchMedia("(max-width: 800px)").matches) {
                    sonuc.tabIndex = -1;
                    sonuc.focus({preventScroll: true});
                    sonuc.scrollIntoView({block: "start", behavior: "instant"});
                }
            }
        } else if (ad === "yonetici") {

            this.gorunumGoster(BekaOtel.yonetici.girisYapildi ? "yonetici" : "yonetici-giris");
        } else {
            this.gorunumGoster("karsilama");
        }
    },

    gorunumGoster: function (ad) {
        var a = BekaOtel.araclar;
        a.hepsiniBul("[data-gorunum]").forEach(function (gorunum) {
            gorunum.hidden = gorunum.dataset.gorunum !== ad;
        });
        var koyuMu = (ad === "yonetici" || ad === "yonetici-giris");
        document.body.classList.toggle("tema-koyu", koyuMu);
        document.body.classList.toggle("tema-acik", !koyuMu);
        a.pencereKapat();

        if (ad === "karsilama") { this.otelOzetiniGoster(); }
        if (ad === "musteri") { BekaOtel.musteri.ac(); }
        if (ad === "yonetici") { BekaOtel.yonetici.ac(); }
        if (ad === "yonetici-giris") {
            a.hataGoster(a.bul("#giris-hata"), "");
            a.bul("#form-giris").elements.kullanici_adi.focus();
        }
        BekaOtel.araclar.basaDon();
    },

    demoyuSifirla: async function () {
        var a = BekaOtel.araclar;
        var onay = await a.onayIste("Demo verisi sıfırlansın mı?",
            "Bu tarayıcıdaki bütün odalar ve rezervasyonlar silinir; 12 örnek oda ve demo rezervasyonları yeniden oluşturulur.",
            "Verileri Sıfırla");
        if (!onay) { return; }
        var cevap = BekaOtel.cekirdek.demoyuSifirla();
        if (!cevap.tamam) {
            a.bildirim(cevap.hata, "hata");
            return;
        }
        BekaOtel.yonetici.girisYapildi = false;
        this.ortakAlanlariDoldur();
        BekaOtel.musteri.sifirla();
        a.bildirim("Demo verisi yeniden oluşturuldu.");
        if (location.hash === "#karsilama" || location.hash === "") {
            this.gorunumGoster("karsilama");
        } else {
            location.hash = "#karsilama";
        }
    }
};

document.addEventListener("DOMContentLoaded", function () {
    BekaOtel.uygulama.baslat();
});
