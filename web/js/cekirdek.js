

window.BekaOtel = window.BekaOtel || {};

BekaOtel.cekirdek = {
    pyodide: null,
    kopru: null,
    hazir: false,
    genelBilgi: null,
    saklamaCalisiyor: true,

    pyodideBetiginiEkle: function () {
        return new Promise(function (basarili, basarisiz) {

            if (window.loadPyodide) {
                basarili();
                return;
            }
            var betik = document.createElement("script");
            betik.src = BekaOtel.sabitler.PYODIDE_ADRESI + "pyodide.js";
            betik.onload = function () { basarili(); };
            betik.onerror = function () {

                betik.remove();
                basarisiz(new Error("Python yorumlayıcısı indirilemedi. " +
                    "İnternet bağlantınızı kontrol edin."));
            };
            document.head.appendChild(betik);
        });
    },

    dosyaIndir: async function (adres) {
        var cevap;
        try {
            cevap = await fetch(adres, { cache: "no-cache" });
        } catch (hata) {
            throw new Error(adres + " dosyası indirilemedi. " +
                "Bağlantınızı kontrol edip yeniden deneyin.");
        }
        if (!cevap.ok) {
            throw new Error(adres + " dosyası bulunamadı (" + cevap.status + ").");
        }
        return await cevap.text();
    },

    pyodideBaslat: async function () {
        var s = BekaOtel.sabitler;
        var zamanlayici;
        var sureDoldu = new Promise(function (basarili, basarisiz) {
            zamanlayici = setTimeout(function () {
                basarisiz(new Error("zaman aşımı"));
            }, s.PYODIDE_BEKLEME_SANIYE * 1000);
        });
        try {
            return await Promise.race([
                window.loadPyodide({ indexURL: s.PYODIDE_ADRESI }),
                sureDoldu
            ]);
        } catch (hata) {
            throw new Error("Python yorumlayıcısı indirilemedi. " +
                "İnternet bağlantınızı kontrol edip yeniden deneyin.");
        } finally {

            clearTimeout(zamanlayici);
        }
    },

    yukle: async function (adimBildir, oteliBaslat) {
        var s = BekaOtel.sabitler;
        if (!adimBildir) {
            adimBildir = function () {};
        }

        if (location.protocol === "file:") {
            throw new Error("Bu sayfa dosyaya çift tıklanarak açılamaz. " +
                "Proje klasöründe \"py -m http.server 8000\" komutunu çalıştırıp " +
                "tarayıcıda http://localhost:8000 adresini açın.");
        }

        adimBildir(1, "Python yorumlayıcısı indiriliyor");
        await this.pyodideBetiginiEkle();
        this.pyodide = await this.pyodideBaslat();
        var FS = this.pyodide.FS;

        adimBildir(2, "otel/ çekirdek dosyaları yükleniyor");
        var bu = this;
        var indirmeler = s.OTEL_DOSYALARI.map(function (ad) {
            return bu.dosyaIndir("./otel/" + ad);
        });
        indirmeler.push(this.dosyaIndir(s.KOPRU_DOSYASI));
        var metinler = await Promise.all(indirmeler);

        FS.mkdirTree("/proje/otel");
        for (var i = 0; i < s.OTEL_DOSYALARI.length; i++) {
            FS.writeFile("/proje/otel/" + s.OTEL_DOSYALARI[i], metinler[i]);
        }

        FS.writeFile("/proje/kopru.py", metinler[metinler.length - 1]);

        this.pyodide.runPython("import sys\nsys.path.insert(0, '/proje')");
        this.kopru = this.pyodide.pyimport("kopru");

        if (oteliBaslat !== false) {
            adimBildir(3, "Kayıt defteri açılıyor");
            var ilkZiyaret = !this.kayitlariGeriYukle();
            var cevap = this.cagir("baslat", { demo: ilkZiyaret });
            if (!cevap.tamam) {
                throw new Error(cevap.hata);
            }
            this.genelBilgi = cevap.veri;
        }
        this.hazir = true;
    },

    cagir: function (islemAdi, parametreler) {
        if (!this.kopru) {
            return { tamam: false, hata: "Python çekirdeği henüz hazır değil.", tur: "OtelHatasi" };
        }
        var cevap;
        try {
            var metin = this.kopru.cagir(islemAdi, JSON.stringify(parametreler || {}));
            cevap = JSON.parse(metin);
        } catch (hata) {
            return { tamam: false, hata: "Çekirdek çağrısı başarısız oldu: " + hata.message, tur: "Error" };
        }

        if (cevap.tamam && cevap.degisti) {
            this.kayitlariSakla();
        }
        return cevap;
    },

    kayitlariSakla: function () {
        var s = BekaOtel.sabitler;
        try {
            for (var i = 0; i < s.VERI_DOSYALARI.length; i++) {
                var ad = s.VERI_DOSYALARI[i];
                var yol = s.VERI_KLASORU + "/" + ad;

                if (this.pyodide.FS.analyzePath(yol).exists) {
                    var icerik = this.pyodide.FS.readFile(yol, { encoding: "utf8" });
                    localStorage.setItem(s.SAKLAMA_ON_EKI + ad, icerik);
                }
            }
        } catch (hata) {

            this.saklamaCalisiyor = false;
        }
    },

    kayitlariGeriYukle: function () {
        var s = BekaOtel.sabitler;
        var bulundu = false;
        try {
            this.pyodide.FS.mkdirTree(s.VERI_KLASORU);
            for (var i = 0; i < s.VERI_DOSYALARI.length; i++) {
                var ad = s.VERI_DOSYALARI[i];
                var icerik = localStorage.getItem(s.SAKLAMA_ON_EKI + ad);
                if (icerik !== null) {
                    this.pyodide.FS.writeFile(s.VERI_KLASORU + "/" + ad, icerik);
                    bulundu = true;
                }
            }
        } catch (hata) {
            this.saklamaCalisiyor = false;
        }
        return bulundu;
    },

    demoyuSifirla: function () {
        var s = BekaOtel.sabitler;
        try {
            for (var i = 0; i < s.VERI_DOSYALARI.length; i++) {
                localStorage.removeItem(s.SAKLAMA_ON_EKI + s.VERI_DOSYALARI[i]);
            }
        } catch (hata) {
            this.saklamaCalisiyor = false;
        }
        var cevap = this.cagir("sifirla", {});
        if (cevap.tamam) {
            this.genelBilgi = cevap.veri;
        }
        return cevap;
    }
};
