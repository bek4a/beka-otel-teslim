

window.BekaOtel = window.BekaOtel || {};

BekaOtel.musteri = {

    arama: null,
    secim: null,
    onizleme: null,
    kisi: null,
    sonRezervasyonNo: "",
    sonKod: "",

    kur: function () {
        var a = BekaOtel.araclar;
        var bu = this;

        var galeri = document.getElementById("buyuk-fotograf");
        document.addEventListener("click", function (olay) {
            var tus = olay.target.closest("[data-resim]");
            if (!tus) return;
            var resim = galeri.querySelector("img");
            resim.src = "web/img/konaklama-" + tus.dataset.resim + ".png";
            resim.alt = tus.dataset.tip;
            galeri.querySelector("#fotograf-adi").textContent = tus.dataset.tip + " · Temsili oda fotoğrafı";
            galeri.showModal();
        });
        galeri.addEventListener("click", function (olay) {
            if (olay.target === galeri) galeri.close();
        });

        a.hepsiniBul("[data-m-sekme]").forEach(function (dugme) {
            dugme.addEventListener("click", function () {
                bu.sekmeGoster(dugme.dataset.mSekme);
            });
        });

        a.hepsiniBul("[data-m-git]").forEach(function (dugme) {
            dugme.addEventListener("click", function () {
                bu.adimGoster(dugme.dataset.mGit);
            });
        });

        a.bul("#oda-izgara").addEventListener("click", function (olay) {
            var secim = olay.target.closest("[data-gece]");
            if (!secim || secim.disabled) { return; }
            var form = a.bul("#form-ara");
            form.reset();
            form.elements.giris.value = secim.dataset.gece;
            form.elements.cikis.value = a.gunEkle(secim.dataset.gece, 1);
            form.elements.kisi_sayisi.value = "1";
            bu.sekmeGoster("ara");
            bu.adimGoster("ara");

            a.bul("#ara-sonuc").innerHTML = "";
            bu.arama = a.formVerisi(form);
            bu.odaSec(secim.dataset.oda);
        });

        var aramaFormu = a.bul("#form-ara");
        aramaFormu.addEventListener("input", function () {
            bu.arama = null;
            a.bul("#ara-sonuc").innerHTML = '<p class="arama-notu">Yeni tarihler ve filtreler için “Uygun Oda Ara” düğmesine basın.</p>';
            a.hataGoster(a.bul("#ara-hata"), "");
        });

        aramaFormu.addEventListener("change", function () {
            if (aramaFormu.checkValidity()) { bu.odaAra(); }
        });
        a.hepsiniBul("[data-sure]").forEach(function (dugme) {
            dugme.addEventListener("click", function () {
                var giris = aramaFormu.elements.giris;
                if (!giris.value || !giris.validity.valid) {
                    giris.reportValidity();
                    return;
                }
                aramaFormu.elements.cikis.value = a.gunEkle(giris.value, Number(dugme.dataset.sure));
                bu.odaAra();
            });
        });

        a.bul("#form-ara").addEventListener("submit", function (olay) {

            olay.preventDefault();
            bu.odaAra();
        });

        a.bul("#ara-sonuc").addEventListener("click", function (olay) {
            var dugme = olay.target.closest("[data-oda-sec]");
            if (dugme) { bu.odaSec(dugme.dataset.odaSec); }
        });
        a.bul("#form-musteri").addEventListener("submit", function (olay) {
            olay.preventDefault();
            bu.bilgileriAl();
        });
        a.bul("#onayla").addEventListener("click", function () { bu.rezervasyonuOnayla(); });
        a.bul("#yeni-arama").addEventListener("click", function () { bu.yeniArama(); });
        a.bul("#bileti-sorgula").addEventListener("click", function () {
            a.bul("#form-sorgu").elements.rezervasyon_no.value = bu.sonRezervasyonNo;
            bu.sekmeGoster("sorgu");
            bu.sorgula();
        });

        a.bul("#form-oda-filtre").addEventListener("submit", function (olay) {
            olay.preventDefault();
            bu.odalariCiz();
        });

        a.bul("#form-sorgu").elements.rezervasyon_no.addEventListener("input", function () {
            a.bul("#sorgu-sonuc").replaceChildren();
            a.hataGoster(a.bul("#sorgu-hata"), "");
        });

        a.bul("#son-bilet").addEventListener("click", function () {
            a.bul("#form-sorgu").elements.rezervasyon_no.value = bu.sonRezervasyonNo;
            bu.sorgula();
        });
        a.bul("#form-sorgu").addEventListener("submit", function (olay) {
            olay.preventDefault();
            bu.sorgula();
        });
        a.bul("#sorgu-sonuc").addEventListener("click", function (olay) {
            var dugme = olay.target.closest("[data-iptal]");
            if (dugme) { bu.iptalEt(dugme.dataset.iptal); }
            if (olay.target.closest("[data-listeye-don]")) {
                a.bul("#sorgu-sonuc").replaceChildren();
                a.bul("#form-sorgu").elements.rezervasyon_no.value = "";
                if (BekaOtel.biletleriCiz) { BekaOtel.biletleriCiz(); }
                BekaOtel.araclar.basaDon();
            }
        });
    },

    ac: function () {
        var a = BekaOtel.araclar;
        var form = a.bul("#form-ara");
        var bugun = BekaOtel.cekirdek.genelBilgi.bugun_iso;
        if (!form.elements.giris.value) {
            form.elements.giris.value = bugun;
            form.elements.cikis.value = a.gunEkle(bugun, 2);
        }

        form.elements.giris.min = bugun;
        form.elements.cikis.min = a.gunEkle(bugun, 1);
        this.sekmeGoster("ara");
        if (!this.arama) { this.odaAra(); }
    },

    sifirla: function () {
        var a = BekaOtel.araclar;
        this.arama = null;
        this.secim = null;
        this.onizleme = null;
        this.kisi = null;
        this.sonRezervasyonNo = "";
        this.sonKod = "";
        a.bul("#son-bilet").hidden = true;

        ["#form-ara", "#form-musteri", "#form-sorgu", "#form-oda-filtre"].forEach(function (secici) {
            a.bul(secici).reset();
        });

        ["#ara-sonuc", "#sorgu-sonuc", "#bilet-alani"].forEach(function (secici) {
            a.bul(secici).innerHTML = "";
        });
        ["#ara-hata", "#musteri-hata", "#onay-hata", "#sorgu-hata", "#oda-filtre-hata"].forEach(function (secici) {
            a.hataGoster(a.bul(secici), "");
        });
        this.adimGoster("ara");
    },

    sekmeGoster: function (ad) {
        var a = BekaOtel.araclar;
        a.hepsiniBul("[data-m-panel]").forEach(function (bolum) {
            bolum.hidden = bolum.dataset.mPanel !== ad;
        });
        a.hepsiniBul("[data-m-sekme]").forEach(function (dugme) {
            if (dugme.dataset.mSekme === ad) {
                dugme.setAttribute("aria-current", "page");
            } else {
                dugme.removeAttribute("aria-current");
            }
        });
        if (ad === "odalar") { this.odalariCiz(); }

        if (ad === "sorgu" && BekaOtel.biletleriCiz) { BekaOtel.biletleriCiz(); }
        BekaOtel.araclar.basaDon();
    },

    adimGoster: function (ad) {
        var a = BekaOtel.araclar;
        var sira = ["ara", "bilgi", "onay", "bilet"];
        var konum = sira.indexOf(ad);
        a.hepsiniBul("[data-m-adim]").forEach(function (bolum) {
            bolum.hidden = bolum.dataset.mAdim !== ad;
        });
        a.hepsiniBul("#m-adimlar li").forEach(function (madde, i) {

            madde.classList.toggle("gecildi", i < konum);
            if (i === konum) {
                madde.setAttribute("aria-current", "step");
            } else {
                madde.removeAttribute("aria-current");
            }
        });
        BekaOtel.araclar.basaDon();
    },

    haftaHtml: function (oda) {
        var html = '<div class="geceler">';
        oda.hafta.forEach(function (gece) {
            var tarih = BekaOtel.araclar.tarihTr(gece.gun);
            var etiket = oda.oda_no + " numaralı oda, " + tarih +
                (gece.musait ? ", bir kişi bir gece seç" : ", dolu");
            html += '<button type="button" data-oda="' + oda.oda_no +
                '" data-gece="' + gece.gun + '" aria-label="' + etiket +
                '" title="' + etiket + '"' + (gece.musait ? "" : " disabled") + ">" +
                gece.ad + "<br>" + tarih.slice(0, 2) + (gece.musait ? "" : "×") + "</button>";
        });
        return html + "</div>";
    },

    odaResmi: function (tip) {
        var no = ["Tek Kişilik", "Çift Kişilik", "Aile Odası", "Suit"].indexOf(tip);
        var ad = BekaOtel.araclar.kacis(tip);
        return '<button type="button" data-resim="' + no + '" data-tip="' + ad +
            '" class="oda-resmi resim-' + no + '" aria-label="' + ad + ' fotoğrafını büyüt">' +
            '<span aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6"/></svg></span></button>';
    },

    odalariCiz: function () {
        var a = BekaOtel.araclar;
        var filtre = a.formVerisi(a.bul("#form-oda-filtre"));
        filtre.hafta = true;
        var odalar = a.cagir("odalari_listele", filtre, a.bul("#oda-filtre-hata"));
        var alan = a.bul("#oda-izgara");
        if (odalar === null) { return; }
        if (odalar.length === 0) {
            alan.innerHTML = '<div class="bos-durum"><strong>Bu filtreye uyan oda yok.</strong>' +
                "Fiyat aralığını genişletmeyi veya başka bir oda tipi seçmeyi deneyin.</div>";
            return;
        }
        var html = "";

        var tipler = new Set(odalar.map(function (oda) { return oda.oda_tipi; }));
        for (var tip of tipler) {
            var grup = odalar.filter(function (oda) { return oda.oda_tipi === tip; });
            html += '<article class="oda-kutu">' + this.odaResmi(tip) +
                '<h3>' + a.kacis(tip) + '</h3>';
            for (var oda of grup) {
                html += '<div class="takvimli"><div class="oda-kutu__ust"><strong>Oda ' +
                    oda.oda_no + '</strong><span>' + a.para(oda.gecelik_fiyat) + ' / gece</span></div>' +
                    '<p>' + this.katMetni(oda.oda_no) + ' · ' + oda.kapasite + ' kişi · ' +
                    a.kacis(oda.aciklama) + '</p>' + this.haftaHtml(oda) + '</div>';
            }
            html += '</article>';
        }
        alan.innerHTML = html;
    },

    katMetni: function (odaNo) {
        var kat = Math.floor(odaNo / 100);
        if (kat === 0) { return "Zemin kat"; }
        return kat + ". kat";
    },

    odaAra: function () {
        var a = BekaOtel.araclar;
        var arama = a.formVerisi(a.bul("#form-ara"));
        var alan = a.bul("#ara-sonuc");
        var sonuclar = a.cagir("uygun_odalari_bul", arama, a.bul("#ara-hata"));
        if (sonuclar === null) {
            alan.innerHTML = "";
            return;
        }

        this.arama = arama;

        if (sonuclar.length === 0) {
            alan.innerHTML = '<div class="bos-durum"><strong>Bu tarihlerde uygun oda bulunamadı.</strong>' +
                "Odalarımız dolu olabilir ya da kişi sayısı oda kapasitelerini aşıyor olabilir. " +
                "Tarihleri veya filtreleri değiştirip yeniden deneyin.</div>";
            return;
        }

        sonuclar.sort(function (x, y) { return x.fiyat.toplam - y.fiyat.toplam; });
        var gece = sonuclar[0].fiyat.gece_sayisi;
        var html = '<div class="sonuc-baslik"><h2>' + sonuclar.length + " Uygun Oda</h2>" +
            '<span class="etiket">' + a.tarihTr(arama.giris) + " → " + a.tarihTr(arama.cikis) +
            " · " + gece + " gece · " + a.kacis(arama.kisi_sayisi) + " kişi</span></div>";

        var gruplar = new Map();
        sonuclar.forEach(function (satir) {
            var tip = satir.oda.oda_tipi;
            if (!gruplar.has(tip)) { gruplar.set(tip, []); }
            gruplar.get(tip).push(satir);
        });
        for (var [tip, liste] of gruplar) {
            html += '<article class="oda-grubu">' + this.odaResmi(tip) +
                '<div class="oda-detay"><h3>' + a.kacis(tip) + '<small>' + gece + ' gecelik toplam</small></h3>';
            liste.forEach(function (satir) {
                var oda = satir.oda, fiyat = satir.fiyat;
                var indirim = fiyat.indirim_tutari > 0 ?
                    '<small class="indirim">' + a.yuzde(fiyat.indirim_orani) + ' indirim</small>' : '';
                html += '<div class="oda-tercihi"><div><strong>Oda ' + oda.oda_no +
                    '</strong> · ' + oda.kapasite + ' kişi<p>' + a.kacis(oda.aciklama) +
                    '</p></div><div class="tutar"><strong>' + a.para(fiyat.toplam) +
                    '</strong><small>' + a.para(oda.gecelik_fiyat) + ' / gece</small>' + indirim +
                    '</div><button class="dugme" type="button" data-oda-sec="' + oda.oda_no +
                    '" aria-label="Oda ' + oda.oda_no + ' seç">Seç</button></div>';
            });
            html += '</div></article>';
        }
        alan.innerHTML = html;
    },

    odaSec: function (odaNo) {
        var a = BekaOtel.araclar;
        this.secim = {
            oda_no: odaNo,
            giris: this.arama.giris,
            cikis: this.arama.cikis,
            kisi_sayisi: this.arama.kisi_sayisi
        };
        var onizleme = a.cagir("rezervasyon_onizle", this.secim, a.bul("#ara-hata"));
        if (onizleme === null) { return; }
        this.onizleme = onizleme;
        a.bul("#bilgi-ozet").innerHTML = this.fisHtml(onizleme);
        a.hataGoster(a.bul("#musteri-hata"), "");
        this.adimGoster("bilgi");
        if (BekaOtel.profilDoldur) BekaOtel.profilDoldur();
        a.bul("#form-musteri").elements.ad.focus();
    },

    fisHtml: function (onizleme) {
        var a = BekaOtel.araclar;
        var oda = onizleme.oda;
        var fiyat = onizleme.fiyat;
        return '<div class="fis__ust">' + this.odaResmi(oda.oda_tipi) +
            "<div><h3>Oda " + oda.oda_no + " · " + a.kacis(oda.oda_tipi) + "</h3><p>" + a.kacis(oda.aciklama) + "</p></div></div>" +
            "<dl>" +
            "<div><dt>Giriş</dt><dd>" + onizleme.giris + " " + onizleme.giris_gun + "</dd></div>" +
            "<div><dt>Çıkış</dt><dd>" + onizleme.cikis + " " + onizleme.cikis_gun + "</dd></div>" +
            "<div><dt>Toplam gece</dt><dd>" + fiyat.gece_sayisi + "</dd></div>" +
            "<div><dt>Kişi sayısı</dt><dd>" + onizleme.kisi_sayisi + "</dd></div>" +
            a.fiyatSatirlari(fiyat) +
            '<div class="fis__toplam"><dt>Toplam tutar</dt><dd>' + a.para(fiyat.toplam) + "</dd></div>" +
            "</dl>";
    },

    bilgileriAl: function () {
        var a = BekaOtel.araclar;
        var form = a.bul("#form-musteri");
        var kisi = a.cagir("musteri_dogrula", a.formVerisi(form), a.bul("#musteri-hata"));
        if (kisi === null) { return; }
        this.kisi = kisi;

        a.bul("#onay-musteri").innerHTML =
            "<dt>Ad soyad</dt><dd>" + a.kacis(kisi.ad + " " + kisi.soyad) + "</dd>" +
            "<dt>Telefon</dt><dd class=\"rakam\">" + a.kacis(kisi.telefon) + "</dd>" +
            "<dt>Oda</dt><dd>" + this.onizleme.oda.oda_no + " · " + a.kacis(this.onizleme.oda.oda_tipi) + "</dd>" +
            "<dt>Konaklama</dt><dd>" + this.onizleme.giris + " → " + this.onizleme.cikis +
            " (" + this.onizleme.fiyat.gece_sayisi + " gece)</dd>";
        a.bul("#onay-ozet").innerHTML = this.fisHtml(this.onizleme);
        a.hataGoster(a.bul("#onay-hata"), "");
        this.adimGoster("onay");
    },

    rezervasyonuOnayla: function () {
        var a = BekaOtel.araclar;
        var istek = {
            ad: this.kisi.ad,
            soyad: this.kisi.soyad,
            telefon: this.kisi.telefon,
            oda_no: this.secim.oda_no,
            giris: this.secim.giris,
            cikis: this.secim.cikis,
            kisi_sayisi: this.secim.kisi_sayisi
        };

        istek.onay_fiyati = this.onizleme.fiyat;
        istek.onay_posta = this.onizleme.onay_posta;
        var rezervasyon = a.cagir("rezervasyon_olustur", istek, a.bul("#onay-hata"));
        if (rezervasyon === null) { return; }
        this.sonRezervasyonNo = rezervasyon.rezervasyon_no;
        this.sonKod = rezervasyon.kod || "";
        a.bul("#son-bilet").hidden = false;
        a.bul("#bilet-alani").innerHTML = this.biletHtml(rezervasyon);

        a.bul("#bilet-aciklama").textContent = rezervasyon.kod === null
            ? "Rezervasyonunuz hesabınıza kaydedildi. Rezervasyonlarım bölümünden istediğiniz zaman açabilirsiniz."
            : rezervasyon.kod
                ? "Bilet numaranızı ve misafir kodunuzu saklayın; sorgulama ve iptal için ikisi de gerekecek."
                : "Rezervasyon numaranızı not edin; sorgulama ve iptal için gerekecek.";
        if (rezervasyon.kod) {
            a.bul("#bilet-alani").insertAdjacentHTML("afterbegin", '<p class="kod-not">Misafir kodunuz <strong>' + a.kacis(rezervasyon.kod) + '</strong><br>Bilet numaranızı ve bu kodu saklayın. Başka bir oturumda ikisi de gerekecek.</p>');
        }
        this.adimGoster("bilet");
        a.bildirim("Rezervasyonunuz oluşturuldu: " + rezervasyon.rezervasyon_no);
    },

    yeniArama: function () {
        var a = BekaOtel.araclar;
        a.bul("#ara-sonuc").innerHTML = "";
        a.bul("#form-musteri").reset();
        this.adimGoster("ara");
        this.odaAra();
    },

    biletHtml: function (r) {
        var a = BekaOtel.araclar;
        var iptalMi = r.gorunen_durum === "İptal";
        var odaTipi = r.oda ? r.oda.oda_tipi : "Silinmiş oda";
        return '<div class="bilet' + (iptalMi ? " bilet--iptal" : "") + '">' +
            '<div class="bilet__govde">' +
            '<p class="etiket">Rezervasyon numarası</p>' +
            '<p class="bilet__no">' + a.kacis(r.rezervasyon_no) + "</p>" +
            (r.kod ? '<p class="bilet__kod">Misafir kodu <strong>' + a.kacis(r.kod) + "</strong></p>" : "") +
            '<dl class="bilet__bilgi">' +
            "<div><dt>Misafir</dt><dd>" + a.kacis(r.musteri_tam_ad) + "</dd></div>" +
            "<div><dt>Telefon</dt><dd>" + a.kacis(r.musteri.telefon) + "</dd></div>" +
            "<div><dt>Giriş</dt><dd>" + r.giris_tarihi + "</dd></div>" +
            "<div><dt>Çıkış</dt><dd>" + r.cikis_tarihi + "</dd></div>" +
            "<div><dt>Gece</dt><dd>" + r.gece_sayisi + "</dd></div>" +
            "<div><dt>Kişi</dt><dd>" + r.kisi_sayisi + "</dd></div>" +
            "<div><dt>Oda</dt><dd>" + a.kacis(odaTipi) + "</dd></div>" +
            "<div><dt>Durum</dt><dd>" + a.kacis(r.gorunen_durum) + "</dd></div>" +
            "</dl></div>" +
            '<div class="bilet__kocan"><span class="plaka">' + r.oda_no + "</span>" +
            '<div><p class="etiket">Toplam ücret</p><strong>' + a.para(r.toplam_ucret) + "</strong></div></div>" +
            "</div>";
    },

    sorgula: function () {
        var a = BekaOtel.araclar;
        var alan = a.bul("#sorgu-sonuc");
        var r = a.cagir("rezervasyon_bul", a.formVerisi(a.bul("#form-sorgu")), a.bul("#sorgu-hata"));
        if (r === null) {
            alan.innerHTML = "";
            return;
        }
        this.sorguSonucunuCiz(r);
    },

    sorguSonucunuCiz: function (r) {
        var a = BekaOtel.araclar;

        if (!r.kod && this.sonKod && r.rezervasyon_no === this.sonRezervasyonNo) { r.kod = this.sonKod; }
        var html = this.biletHtml(r);

        if (BekaOtel.uyeMi && BekaOtel.uyeMi()) {
            html = '<button type="button" class="listeye-don" data-listeye-don>‹ Bütün rezervasyonlarım</button>' + html;
        }

        if (r.fiyat_dokumu) {
            html += '<div class="fis fis--dar"><dl>' + a.fiyatSatirlari(r.fiyat_dokumu) +
                '<div class="fis__toplam"><dt>Toplam ücret</dt><dd>' + a.para(r.toplam_ucret) + "</dd></div></dl></div>";
        }

        if (r.gorunen_durum === "Aktif") {
            html += '<div class="dugme-sirasi"><button type="button" class="dugme dugme--tehlike" data-iptal="' +
                a.kacis(r.rezervasyon_no) + '">Rezervasyonu İptal Et</button></div>';
        } else if (r.gorunen_durum === "İptal") {
            html += '<p class="ileti ileti--bilgi">Bu rezervasyon iptal edilmiştir' +
                (r.iptal_zamani ? " (" + a.kacis(r.iptal_zamani) + ")" : "") +
                ". Oda bu tarihler için yeniden rezerve edilebilir.</p>";
        } else {
            html += '<p class="ileti ileti--bilgi">Bu konaklama tamamlanmıştır; iptal edilemez.</p>';
        }
        var sonuc = a.bul("#sorgu-sonuc");
        sonuc.innerHTML = html;
        if (window.matchMedia("(max-width: 800px)").matches) {
            sonuc.focus({preventScroll: true});
            sonuc.scrollIntoView({block: "start"});
        }
    },

    iptalEt: async function (rezervasyonNo) {
        var a = BekaOtel.araclar;
        var onay = await a.onayIste(
            "Rezervasyon iptal edilsin mi?",
            rezervasyonNo + " numaralı rezervasyon iptal edilecek. Bu işlem geri alınamaz.",
            "Rezervasyonu İptal Et");
        if (!onay) { return; }
        var r = a.cagir("rezervasyon_iptal", { rezervasyon_no: rezervasyonNo }, a.bul("#sorgu-hata"));
        if (r === null) { return; }
        this.sorguSonucunuCiz(r);
        if (BekaOtel.biletleriCiz) { BekaOtel.biletleriCiz(); }
        a.bildirim("Rezervasyon iptal edildi.");
    }
};
