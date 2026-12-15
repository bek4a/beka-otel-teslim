

window.BekaOtel = window.BekaOtel || {};

BekaOtel.araclar = {

    bul: function (secici, kok) {
        return (kok || document).querySelector(secici);
    },

    hepsiniBul: function (secici, kok) {
        return Array.prototype.slice.call((kok || document).querySelectorAll(secici));
    },

    kacis: function (metin) {
        if (metin === null || metin === undefined) {
            return "";
        }
        return String(metin)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#39;");
    },

    para: function (sayi) {
        var tamMi = Math.round(sayi) === sayi;
        return Number(sayi).toLocaleString("tr-TR", {
            minimumFractionDigits: tamMi ? 0 : 2,
            maximumFractionDigits: 2
        }) + " TL";
    },

    yuzde: function (oran) {
        return "%" + Number((oran * 100).toFixed(1)).toLocaleString("tr-TR");
    },

    gunEkle: function (isoTarih, gun) {
        var p = isoTarih.split("-");
        var tarih = new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2]) + gun);
        var ay = String(tarih.getMonth() + 1).padStart(2, "0");
        var gunNo = String(tarih.getDate()).padStart(2, "0");
        return tarih.getFullYear() + "-" + ay + "-" + gunNo;
    },

    tarihTr: function (isoTarih) {
        var p = String(isoTarih).split("-");
        if (p.length !== 3) { return String(isoTarih); }
        return p[2] + "." + p[1] + "." + p[0];
    },

    fiyatSatirlari: function (fiyat) {
        var html = "";
        html += "<div><dt>Gecelik fiyat</dt><dd>" + this.para(fiyat.gecelik_fiyat) + "</dd></div>";
        html += "<div><dt>" + fiyat.gece_sayisi + " gece × gecelik fiyat</dt><dd>" +
            this.para(fiyat.gece_sayisi * fiyat.gecelik_fiyat) + "</dd></div>";
        if (fiyat.hafta_sonu_farki > 0) {
            html += "<div><dt>Hafta sonu farkı (" + fiyat.hafta_sonu_gece + " gece)</dt><dd>+ " +
                this.para(fiyat.hafta_sonu_farki) + "</dd></div>";
        }
        if (fiyat.indirim_tutari > 0) {
            html += "<div><dt>Ara toplam</dt><dd>" + this.para(fiyat.ara_toplam) + "</dd></div>";
            html += '<div class="eksi"><dt>Uzun konaklama indirimi (' + this.yuzde(fiyat.indirim_orani) +
                ")</dt><dd>− " + this.para(fiyat.indirim_tutari) + "</dd></div>";
        }
        return html;
    },

    pencereAc: function (html) {
        var pencere = this.bul("#pencere");
        this.bul("#pencere-icerik").innerHTML = html;
        this.hepsiniBul("[data-pencere-kapat]", pencere).forEach(function (dugme) {
            dugme.addEventListener("click", function () { pencere.close(); });
        });
        if (!pencere.open) { pencere.showModal(); }

        var ilkKutu = this.bul("input:not([readonly]), select", pencere);
        if (ilkKutu) {
            ilkKutu.focus();
        } else {
            this.bul("#pencere-icerik").focus();
        }
        pencere.scrollTop = 0;
        return pencere;
    },

    pencereKapat: function () {
        var pencere = this.bul("#pencere");
        if (pencere.open) { pencere.close(); }
    },

    basaDon: function () {
        window.scrollTo({ top: 0, left: 0, behavior: "instant" });
    },

    formVerisi: function (form) {
        var veri = {};
        new FormData(form).forEach(function (deger, ad) {
            veri[ad] = deger;
        });
        return veri;
    },

    durumRozeti: function (durum) {
        var sinif = "rozet--aktif";
        if (durum === "İptal") { sinif = "rozet--iptal"; }
        if (durum === "Tamamlandı") { sinif = "rozet--tamamlandi"; }
        return '<span class="rozet ' + sinif + '">' + this.kacis(durum) + "</span>";
    },

    hataGoster: function (kutu, mesaj) {
        if (!kutu) { return; }
        if (!mesaj) {
            kutu.hidden = true;
            kutu.textContent = "";
            return;
        }
        kutu.textContent = mesaj;
        kutu.hidden = false;
    },

    bildirim: function (mesaj, tur) {
        var alan = this.bul("#bildirimler");
        if (!alan) { return; }
        var kutu = document.createElement("div");
        kutu.className = "bildirim" + (tur === "hata" ? " bildirim--hata" : "");
        kutu.textContent = mesaj;
        alan.appendChild(kutu);

        setTimeout(function () { kutu.remove(); }, tur === "hata" ? 7000 : 4000);
    },

    cagir: function (islemAdi, parametreler, hataKutusu) {
        if (hataKutusu) { this.hataGoster(hataKutusu, ""); }
        var cevap = BekaOtel.cekirdek.cagir(islemAdi, parametreler);
        if (cevap.tamam) {
            return cevap.veri;
        }
        if (hataKutusu) {
            this.hataGoster(hataKutusu, cevap.hata);
        } else {
            this.bildirim(cevap.hata, "hata");
        }
        return null;
    },

    onayIste: function (baslik, aciklama, onayMetni) {
        var pencere = this.bul("#onay-penceresi");
        this.bul("[data-onay-baslik]", pencere).textContent = baslik;
        this.bul("[data-onay-aciklama]", pencere).textContent = aciklama;
        var onayDugmesi = this.bul("[data-onay-evet]", pencere);
        onayDugmesi.textContent = onayMetni || "Onayla";

        return new Promise(function (sonuclandir) {

            pencere.addEventListener("close", function () {
                sonuclandir(pencere.returnValue === "evet");
            }, { once: true });
            pencere.returnValue = "";
            pencere.showModal();
        });
    },

    dosyaIndir: function (dosyaAdi, icerik, tur) {
        var blob = new Blob([icerik], { type: tur });
        var adres = URL.createObjectURL(blob);
        var baglanti = document.createElement("a");
        baglanti.href = adres;
        baglanti.download = dosyaAdi;
        document.body.appendChild(baglanti);
        baglanti.click();
        baglanti.remove();
        URL.revokeObjectURL(adres);
    }
};
