

window.BekaOtel = window.BekaOtel || {};

BekaOtel.yonetici = {
    girisYapildi: false,
    bolum: "ozet",
    gelirYili: null,
    takvimYil: null,
    takvimAy: null,

    kur: function () {
        var a = BekaOtel.araclar;
        var bu = this;

        a.bul("#form-giris").addEventListener("submit", function (olay) {
            olay.preventDefault();
            bu.girisYap();
        });
        a.bul("#y-cikis").addEventListener("click", function () { bu.cikisYap(); });

        a.hepsiniBul("[data-y-bolum]").forEach(function (dugme) {
            dugme.addEventListener("click", function () {
                bu.bolumGoster(dugme.dataset.yBolum);
            });
        });

        a.bul("#ozet-tarih").addEventListener("change", function () { bu.ozetCiz(); });
        a.bul("#gunluk-tarih").addEventListener("change", function () { bu.gunlukCiz(); });

        a.bul("#oda-yeni").addEventListener("click", function () { bu.odaFormuAc(null); });
        a.bul("#odalar-tablo").addEventListener("click", function (olay) {
            var dugme = olay.target.closest("button[data-islem]");
            if (!dugme) { return; }
            if (dugme.dataset.islem === "duzenle") { bu.odaFormuAc(Number(dugme.dataset.oda)); }
            if (dugme.dataset.islem === "sil") { bu.odaSil(Number(dugme.dataset.oda)); }
        });

        a.bul("#rez-yeni").addEventListener("click", function () { bu.rezervasyonFormuAc(null); });
        var rezArama = a.bul("#form-rez-ara");
        rezArama.addEventListener("input", function () { bu.rezervasyonlarCiz(); });
        rezArama.addEventListener("submit", function (olay) { olay.preventDefault(); });
        a.bul("#rez-tablo").addEventListener("click", function (olay) {
            var dugme = olay.target.closest("button[data-islem]");
            if (!dugme) { return; }
            var no = dugme.dataset.no;
            if (dugme.dataset.islem === "detay") { bu.rezervasyonDetayi(no); }
            if (dugme.dataset.islem === "duzenle") { bu.rezervasyonFormuAc(no); }
            if (dugme.dataset.islem === "iptal") { bu.rezervasyonIptal(no); }
        });

        var musteriArama = a.bul("#form-musteri-ara");
        musteriArama.addEventListener("input", function () { bu.musterilerCiz(); });
        musteriArama.addEventListener("submit", function (olay) { olay.preventDefault(); });
        a.bul("#musteri-tablo").addEventListener("click", function (olay) {
            var dugme = olay.target.closest("button[data-islem]");
            if (!dugme) { return; }
            if (dugme.dataset.islem === "gecmis") { bu.musteriGecmisi(dugme.dataset.telefon, dugme.dataset.ad); }
            if (dugme.dataset.islem === "detay") { bu.rezervasyonDetayi(dugme.dataset.no); }
        });

        a.bul("#yil-onceki").addEventListener("click", function () { bu.gelirYili -= 1; bu.gelirCiz(); });
        a.bul("#yil-sonraki").addEventListener("click", function () { bu.gelirYili += 1; bu.gelirCiz(); });
        a.bul("#csv-indir").addEventListener("click", function () { bu.csvIndir("gelir_raporu_csv", "Gelir raporu"); });
        a.bul("#csv-rezervasyon").addEventListener("click", function () { bu.csvIndir("rezervasyon_listesi_csv", "Rezervasyon listesi"); });

        a.bul("#ay-onceki").addEventListener("click", function () { bu.ayDegistir(-1); });
        a.bul("#ay-sonraki").addEventListener("click", function () { bu.ayDegistir(1); });
        a.bul("#takvim-tablo").addEventListener("click", function (olay) {
            var dugme = olay.target.closest("button[data-no]");
            if (dugme) { bu.rezervasyonDetayi(dugme.dataset.no); }
        });

        a.bul("#form-fiyat").addEventListener("submit", function (olay) {
            olay.preventDefault();
            bu.fiyatAyarlariniKaydet();
        });
        a.bul("#form-y-sifre").addEventListener("submit", function (olay) {
            olay.preventDefault();
            bu.sifreDegistir();
        });
    },

    girisYap: function () {
        var a = BekaOtel.araclar;
        var form = a.bul("#form-giris");
        var sonuc = a.cagir("yonetici_girisi", a.formVerisi(form), a.bul("#giris-hata"));

        form.elements.sifre.value = "";
        if (sonuc === null) {
            form.elements.sifre.focus();
            return;
        }
        this.girisYapildi = true;
        form.reset();
        BekaOtel.uygulama.gorunumGoster("yonetici");
    },

    cikisYap: function () {
        this.oturumuKapat();

        location.hash = "#karsilama";
    },

    oturumuKapat: function () {
        if (!this.girisYapildi) { return; }
        BekaOtel.araclar.cagir("yonetici_cikisi", {});
        this.girisYapildi = false;
    },

    ac: function () {
        var a = BekaOtel.araclar;
        var bilgi = BekaOtel.cekirdek.genelBilgi;
        a.bul("#ozet-tarih").value = bilgi.bugun_iso;
        a.bul("#gunluk-tarih").value = bilgi.bugun_iso;
        this.gelirYili = Number(bilgi.bugun_iso.slice(0, 4));
        this.takvimYil = this.gelirYili;
        this.takvimAy = Number(bilgi.bugun_iso.slice(5, 7));
        this.bolumGoster("ozet");
    },

    bolumGoster: function (ad) {
        var a = BekaOtel.araclar;
        this.bolum = ad;
        a.hepsiniBul("[data-y-panel]").forEach(function (panel) {
            panel.hidden = panel.dataset.yPanel !== ad;
        });
        a.hepsiniBul("[data-y-bolum]").forEach(function (dugme) {
            if (dugme.dataset.yBolum === ad) {
                dugme.setAttribute("aria-current", "page");

                dugme.scrollIntoView({ inline: "center", block: "nearest" });
            } else {
                dugme.removeAttribute("aria-current");
            }
        });
        this.yenile();
        BekaOtel.araclar.basaDon();
    },

    yenile: function () {
        if (this.bolum === "ozet") { this.ozetCiz(); }
        if (this.bolum === "gunluk") { this.gunlukCiz(); }
        if (this.bolum === "odalar") { this.odalarCiz(); }
        if (this.bolum === "rezervasyonlar") { this.rezervasyonlarCiz(); }
        if (this.bolum === "musteriler") { this.musterilerCiz(); }
        if (this.bolum === "gelir") { this.gelirCiz(); }
        if (this.bolum === "takvim") { this.takvimCiz(); }
        if (this.bolum === "ayarlar") { this.ayarlarCiz(); }
    },

    sayiHucre: function (etiket, deger, sinif) {
        return '<div class="sayi-hucre ' + (sinif || "") + '"><span class="etiket">' + etiket +
            "</span><strong>" + deger + "</strong></div>";
    },

    tablo: function (basliklar, satirlarHtml, sagdakiler, islemli) {
        var html = '<div class="tablo-sarici"><table class="tablo' + (islemli ? " tablo--islemli" : "") + '"><thead><tr>';
        for (var i = 0; i < basliklar.length; i++) {
            var sag = sagdakiler && sagdakiler.indexOf(i) !== -1;
            html += "<th" + (sag ? ' class="sag"' : "") + ' scope="col">' + basliklar[i] + "</th>";
        }
        return html + "</tr></thead><tbody>" + satirlarHtml + "</tbody></table></div>";
    },

    bosDurum: function (baslik, aciklama) {
        return '<div class="bos-durum"><strong>' + baslik + "</strong>" + (aciklama || "") + "</div>";
    },

    kisaListe: function (rezervasyonlar, bosMetin) {
        var a = BekaOtel.araclar;
        if (rezervasyonlar.length === 0) {
            return '<p class="y-aciklama">' + bosMetin + "</p>";
        }
        var html = '<ul class="liste-sade">';
        for (var i = 0; i < rezervasyonlar.length; i++) {
            var r = rezervasyonlar[i];
            html += '<li><span><span class="plaka plaka--kucuk">' + r.oda_no + "</span> &nbsp;" +
                a.kacis(r.musteri_tam_ad) + "</span><small>" + r.gece_sayisi + " gece · " +
                r.kisi_sayisi + " kişi</small></li>";
        }
        return html + "</ul>";
    },

    ozetCiz: function () {
        var a = BekaOtel.araclar;
        var tarih = a.bul("#ozet-tarih").value;
        var ozet = a.cagir("ozet", { tarih: tarih });
        var gun = a.cagir("gunluk_durum", { tarih: tarih });
        if (ozet === null || gun === null) { return; }

        a.bul("#ozet-kartlar").innerHTML =
            this.sayiHucre("Toplam gelir", a.para(ozet.toplam_gelir), "sayi-hucre--vurgu sayi-hucre--genis") +
            this.sayiHucre("Toplam oda", ozet.toplam_oda) +
            this.sayiHucre("Dolu oda", ozet.dolu_oda) +
            this.sayiHucre("Boş oda", ozet.bos_oda) +
            this.sayiHucre("Aktif rezervasyon", ozet.aktif_rezervasyon) +
            this.sayiHucre("Toplam müşteri", ozet.toplam_musteri) +
            this.sayiHucre("Toplam rezervasyon", ozet.toplam_rezervasyon) +
            this.sayiHucre("Tamamlanan", ozet.tamamlanan_rezervasyon) +
            this.sayiHucre("İptal edilen", ozet.iptal_rezervasyon);
        a.bul("#ozet-halka").innerHTML = BekaOtel.grafikler.halka(ozet.doluluk_orani) +
            '<p class="etiket ozet-halka__not">' + gun.tarih + " · " + ozet.dolu_oda + " / " + ozet.toplam_oda + " oda dolu</p>";
        a.bul("#ozet-girisler").innerHTML = this.kisaListe(gun.girisler, "Bu tarihte giriş yapacak müşteri yok.");
        a.bul("#ozet-cikislar").innerHTML = this.kisaListe(gun.cikislar, "Bu tarihte çıkış yapacak müşteri yok.");
    },

    gunlukCiz: function () {
        var a = BekaOtel.araclar;
        var gun = a.cagir("gunluk_durum", { tarih: a.bul("#gunluk-tarih").value });
        if (gun === null) { return; }

        var toplam = gun.dolu.length + gun.bos.length;
        a.bul("#gunluk-gun").textContent = gun.tarih + " " + gun.gun_adi;
        a.bul("#gunluk-ozet").innerHTML = "<strong>" + toplam + "</strong> odanın <strong>" + gun.dolu.length +
            "</strong> tanesi dolu, <strong>" + gun.bos.length + "</strong> tanesi boş. Doluluk oranı <strong>%" +
            String(gun.doluluk_orani).replace(".", ",") + "</strong> (dolu oda ÷ toplam oda × 100).";

        var hucreler = [];
        for (var i = 0; i < gun.dolu.length; i++) {
            hucreler.push({ oda: gun.dolu[i].oda, rezervasyon: gun.dolu[i].rezervasyon });
        }
        for (var j = 0; j < gun.bos.length; j++) {
            hucreler.push({ oda: gun.bos[j], rezervasyon: null });
        }
        hucreler.sort(function (x, y) { return x.oda.oda_no - y.oda.oda_no; });

        var html = "";
        for (var k = 0; k < hucreler.length; k++) {
            var oda = hucreler[k].oda;
            var r = hucreler[k].rezervasyon;
            if (r) {
                html += '<div class="durum-hucre durum-hucre--dolu">' +
                    '<div class="durum-hucre__ust"><span class="plaka plaka--kucuk">' + oda.oda_no + "</span><span class=\"etiket\">Dolu</span></div>" +
                    "<strong>" + a.kacis(r.musteri_tam_ad) + "</strong>" +
                    "<small>" + a.kacis(oda.oda_tipi) + " · " + r.kisi_sayisi + " kişi</small>" +
                    "<small>Çıkış: " + r.cikis_tarihi + "</small></div>";
            } else {
                html += '<div class="durum-hucre">' +
                    '<div class="durum-hucre__ust"><span class="plaka plaka--kucuk">' + oda.oda_no + "</span><span class=\"etiket\">Boş</span></div>" +
                    "<strong>" + a.kacis(oda.oda_tipi) + "</strong>" +
                    "<small>" + oda.kapasite + " kişilik · " + a.para(oda.gecelik_fiyat) + "</small></div>";
            }
        }
        a.bul("#gunluk-izgara").innerHTML = html || this.bosDurum("Kayıtlı oda yok.");

        if (gun.dolu.length === 0) {
            a.bul("#gunluk-musteriler").innerHTML = '<p class="y-aciklama">Bu tarihte otelde konaklayan müşteri yok.</p>';
            return;
        }
        var satirlar = "";
        for (var m = 0; m < gun.dolu.length; m++) {
            var rez = gun.dolu[m].rezervasyon;
            satirlar += '<tr><td><span class="plaka plaka--kucuk">' + rez.oda_no + "</span></td>" +
                "<td>" + a.kacis(rez.musteri_tam_ad) + "</td>" +
                '<td class="rakam">' + a.kacis(rez.musteri.telefon) + "</td>" +
                "<td>" + rez.giris_tarihi + "</td><td>" + rez.cikis_tarihi + "</td>" +
                "<td>" + rez.kisi_sayisi + "</td>" +
                '<td class="rakam">' + a.kacis(rez.rezervasyon_no) + "</td></tr>";
        }
        a.bul("#gunluk-musteriler").innerHTML = this.tablo(
            ["Oda", "Müşteri", "Telefon", "Giriş", "Çıkış", "Kişi", "Rezervasyon no"], satirlar);
    },

    odalarCiz: function () {
        var a = BekaOtel.araclar;
        var odalar = a.cagir("odalari_listele", {});
        if (odalar === null) { return; }

        this.odalar = odalar;
        a.bul("#odalar-sayi").textContent = odalar.length + " oda kayıtlı";

        var satirlar = "";
        for (var i = 0; i < odalar.length; i++) {
            var oda = odalar[i];
            satirlar += '<tr><td><span class="plaka plaka--kucuk">' + oda.oda_no + "</span></td>" +
                "<td>" + a.kacis(oda.oda_tipi) + "</td>" +
                "<td>" + oda.kapasite + " kişi</td>" +
                '<td class="sag rakam">' + a.para(oda.gecelik_fiyat) + "</td>" +
                '<td class="aciklama-hucre">' + a.kacis(oda.aciklama) + "</td>" +
                '<td><div class="islemler">' +
                '<button type="button" class="dugme dugme--cizgi dugme--kucuk" data-islem="duzenle" data-oda="' + oda.oda_no + '">Düzenle</button>' +
                '<button type="button" class="dugme dugme--tehlike dugme--kucuk" data-islem="sil" data-oda="' + oda.oda_no + '">Sil</button>' +
                "</div></td></tr>";
        }
        a.bul("#odalar-tablo").innerHTML = odalar.length
            ? this.tablo(["Oda no", "Oda tipi", "Kapasite", "Gecelik fiyat", "Açıklama", '<span class="gorunmez">İşlemler</span>'], satirlar, [3], true)
            : this.bosDurum("Henüz oda yok.", "Sağ üstteki butonla ilk odayı ekleyin.");
    },

    tipSecenekleri: function (secili) {
        var tipler = BekaOtel.cekirdek.genelBilgi.oda_tipleri;
        var html = "";
        for (var i = 0; i < tipler.length; i++) {
            html += "<option" + (tipler[i] === secili ? " selected" : "") + ">" + tipler[i] + "</option>";
        }
        return html;
    },

    odaFormuAc: function (odaNo) {
        var a = BekaOtel.araclar;
        var bu = this;
        var oda = null;
        if (odaNo !== null) {
            for (var i = 0; i < this.odalar.length; i++) {
                if (this.odalar[i].oda_no === odaNo) { oda = this.odalar[i]; }
            }
        }
        var yeniMi = oda === null;

        var pencere = a.pencereAc(
            '<p class="etiket">Oda yönetimi</p>' +
            '<h3 id="pencere-baslik">' + (yeniMi ? "Yeni oda ekle" : oda.oda_no + " numaralı odayı güncelle") + "</h3>" +
            '<form id="form-oda" class="pencere-form" novalidate>' +
            '<label class="alan"><span>Oda numarası</span><input type="text" name="oda_no" inputmode="numeric" value="' +
            (yeniMi ? "" : oda.oda_no) + '"' + (yeniMi ? "" : " readonly") + "></label>" +
            '<label class="alan"><span>Oda tipi</span><select name="oda_tipi">' + this.tipSecenekleri(yeniMi ? "" : oda.oda_tipi) + "</select></label>" +
            '<label class="alan"><span>Kapasite (kişi)</span><input type="text" name="kapasite" inputmode="numeric" value="' + (yeniMi ? "" : oda.kapasite) + '"></label>' +
            '<label class="alan"><span>Gecelik fiyat (TL)</span><input type="text" name="gecelik_fiyat" inputmode="decimal" value="' + (yeniMi ? "" : oda.gecelik_fiyat) + '"></label>' +
            '<label class="alan tam"><span>Açıklama (isteğe bağlı)</span><input type="text" name="aciklama" value="' + (yeniMi ? "" : a.kacis(oda.aciklama)) + '"></label>' +
            '<div class="ileti tam" id="oda-hata" role="alert" hidden></div>' +
            '<div class="pencere__dugmeler tam">' +
            '<button type="button" class="dugme dugme--cizgi" data-pencere-kapat>Vazgeç</button>' +
            '<button type="submit" class="dugme dugme--altin">' + (yeniMi ? "Odayı Ekle" : "Değişiklikleri Kaydet") + "</button>" +
            "</div></form>");

        a.bul("#form-oda", pencere).addEventListener("submit", function (olay) {
            olay.preventDefault();

            var sonuc = a.cagir(yeniMi ? "oda_ekle" : "oda_guncelle", a.formVerisi(olay.target), a.bul("#oda-hata", pencere));
            if (sonuc === null) { return; }
            a.pencereKapat();
            a.bildirim(sonuc.oda_no + " numaralı oda " + (yeniMi ? "eklendi." : "güncellendi."));
            bu.yenile();
        });
    },

    odaSil: async function (odaNo) {
        var a = BekaOtel.araclar;
        var onay = await a.onayIste("Oda silinsin mi?",
            odaNo + " numaralı oda kalıcı olarak silinecek.", "Odayı Sil");
        if (!onay) { return; }
        var sonuc = a.cagir("oda_sil", { oda_no: odaNo });
        if (sonuc === null) { return; }
        a.bildirim(odaNo + " numaralı oda silindi.");
        this.yenile();
    },

    rezervasyonlarCiz: function () {
        var a = BekaOtel.araclar;
        var filtre = a.formVerisi(a.bul("#form-rez-ara"));
        var liste = a.cagir("rezervasyonlari_listele", filtre);
        if (liste === null) { return; }
        a.bul("#rez-sayi").textContent = liste.length + " kayıt listeleniyor";

        if (liste.length === 0) {
            a.bul("#rez-tablo").innerHTML = this.bosDurum("Eşleşen rezervasyon yok.", "Arama metnini veya durum filtresini değiştirin.");
            return;
        }
        var satirlar = "";
        for (var i = 0; i < liste.length; i++) {
            var r = liste[i];
            var aktif = r.gorunen_durum === "Aktif";
            var no = a.kacis(r.rezervasyon_no);
            satirlar += '<tr><td class="rakam">' + no + "</td>" +
                "<td>" + a.kacis(r.musteri_tam_ad) + "</td>" +
                '<td><span class="plaka plaka--kucuk">' + r.oda_no + "</span></td>" +
                "<td>" + r.giris_tarihi + "</td><td>" + r.cikis_tarihi + "</td>" +
                "<td>" + r.kisi_sayisi + "</td>" +
                '<td class="sag rakam">' + a.para(r.toplam_ucret) + "</td>" +
                "<td>" + a.durumRozeti(r.gorunen_durum) + "</td>" +
                '<td><div class="islemler">' +
                '<button type="button" class="dugme dugme--cizgi dugme--kucuk" data-islem="detay" data-no="' + no + '">Detay</button>' +

                (aktif ? '<button type="button" class="dugme dugme--cizgi dugme--kucuk" data-islem="duzenle" data-no="' + no + '">Güncelle</button>' +
                    '<button type="button" class="dugme dugme--tehlike dugme--kucuk" data-islem="iptal" data-no="' + no + '">İptal Et</button>' : "") +
                "</div></td></tr>";
        }
        a.bul("#rez-tablo").innerHTML = this.tablo(
            ["Rezervasyon no", "Müşteri", "Oda", "Giriş", "Çıkış", "Kişi", "Toplam ücret", "Durum", '<span class="gorunmez">İşlemler</span>'],
            satirlar, [6], true);
    },

    rezervasyonDetayi: function (rezervasyonNo) {
        var a = BekaOtel.araclar;
        var r = a.cagir("rezervasyon_bul", { rezervasyon_no: rezervasyonNo });
        if (r === null) { return; }
        var oda = r.oda ? r.oda.oda_tipi + " · " + r.oda.kapasite + " kişilik" : "Oda silinmiş";

        var html = '<p class="etiket">Rezervasyon ayrıntısı</p>' +
            '<h3 id="pencere-baslik" class="rakam">' + a.kacis(r.rezervasyon_no) + "</h3>" +
            a.durumRozeti(r.gorunen_durum) +
            '<dl class="ayrinti">' +
            "<dt>Müşteri</dt><dd>" + a.kacis(r.musteri_tam_ad) + "</dd>" +
            "<dt>Telefon</dt><dd class=\"rakam\">" + a.kacis(r.musteri.telefon) + "</dd>" +
            "<dt>Oda</dt><dd>" + r.oda_no + " · " + a.kacis(oda) + "</dd>" +
            "<dt>Giriş</dt><dd>" + r.giris_tarihi + "</dd>" +
            "<dt>Çıkış</dt><dd>" + r.cikis_tarihi + "</dd>" +
            "<dt>Toplam gece</dt><dd>" + r.gece_sayisi + "</dd>" +
            "<dt>Kişi sayısı</dt><dd>" + r.kisi_sayisi + "</dd>" +
            "<dt>Toplam ücret</dt><dd><strong>" + a.para(r.toplam_ucret) + "</strong></dd>" +
            (r.olusturma_zamani ? "<dt>Kayıt zamanı</dt><dd>" + a.kacis(r.olusturma_zamani) + "</dd>" : "") +
            (r.iptal_zamani ? "<dt>İptal zamanı</dt><dd>" + a.kacis(r.iptal_zamani) + "</dd>" : "") +
            "</dl>";
        if (r.fiyat_dokumu) {
            html += "<h4>Fiyat dökümü</h4><div class=\"fis fis--pencere\"><dl>" + a.fiyatSatirlari(r.fiyat_dokumu) +
                '<div class="fis__toplam"><dt>Toplam</dt><dd>' + a.para(r.toplam_ucret) + "</dd></div></dl></div>";
        }
        html += '<div class="pencere__dugmeler"><button type="button" class="dugme dugme--cizgi" data-pencere-kapat>Kapat</button></div>';
        a.pencereAc(html);
    },

    rezervasyonFormuAc: function (rezervasyonNo) {
        var a = BekaOtel.araclar;
        var bu = this;
        var yeniMi = rezervasyonNo === null;
        var bugun = BekaOtel.cekirdek.genelBilgi.bugun_iso;
        var r = yeniMi
            ? { rezervasyon_no: "", oda_no: null, giris_iso: bugun, cikis_iso: a.gunEkle(bugun, 1),
                kisi_sayisi: 1, musteri: { ad: "", soyad: "", telefon: "" } }
            : a.cagir("rezervasyon_bul", { rezervasyon_no: rezervasyonNo });
        var odalar = a.cagir("odalari_listele", {});
        if (r === null || odalar === null) { return; }

        var odaSecenekleri = "";
        for (var i = 0; i < odalar.length; i++) {
            var oda = odalar[i];
            odaSecenekleri += '<option value="' + oda.oda_no + '"' + (oda.oda_no === r.oda_no ? " selected" : "") + ">" +
                oda.oda_no + " · " + a.kacis(oda.oda_tipi) + " · " + oda.kapasite + " kişilik</option>";
        }

        var pencere = a.pencereAc(
            '<p class="etiket">' + (yeniMi ? "Müşteri adına" : "Rezervasyon güncelle") + "</p>" +
            (yeniMi ? '<h3 id="pencere-baslik">Yeni rezervasyon</h3>'
                    : '<h3 id="pencere-baslik" class="rakam">' + a.kacis(r.rezervasyon_no) + "</h3>") +
            '<form id="form-rez" class="pencere-form" novalidate>' +
            '<label class="alan tam"><span>Oda</span><select name="oda_no">' + odaSecenekleri + "</select></label>" +
            '<label class="alan"><span>Giriş tarihi</span><input type="date" name="giris" value="' + r.giris_iso + '"' + (yeniMi ? ' min="' + bugun + '"' : "") + "></label>" +
            '<label class="alan"><span>Çıkış tarihi</span><input type="date" name="cikis" value="' + r.cikis_iso + '"' + (yeniMi ? ' min="' + a.gunEkle(bugun, 1) + '"' : "") + "></label>" +
            '<label class="alan"><span>Kişi sayısı</span><input type="text" name="kisi_sayisi" inputmode="numeric" value="' + r.kisi_sayisi + '"></label>' +
            '<label class="alan"><span>Telefon</span><input type="tel" name="telefon" value="' + a.kacis(r.musteri.telefon) + '"></label>' +
            '<label class="alan"><span>Ad</span><input type="text" name="ad" value="' + a.kacis(r.musteri.ad) + '"></label>' +
            '<label class="alan"><span>Soyad</span><input type="text" name="soyad" value="' + a.kacis(r.musteri.soyad) + '"></label>' +
            '<div class="ileti tam" id="rez-hata" role="alert" hidden></div>' +
            '<div class="pencere__dugmeler tam">' +
            '<button type="button" class="dugme dugme--cizgi" data-pencere-kapat>Vazgeç</button>' +
            '<button type="submit" class="dugme dugme--altin">' + (yeniMi ? "Rezervasyonu Oluştur" : "Değişiklikleri Kaydet") + "</button>" +
            "</div></form>");

        a.bul("#form-rez", pencere).addEventListener("submit", function (olay) {
            olay.preventDefault();
            var istek = a.formVerisi(olay.target);
            if (yeniMi) {
                var yeni = a.cagir("yonetici_rezervasyon_olustur", istek, a.bul("#rez-hata", pencere));
                if (yeni === null) { return; }
                bu.yenile();
                bu.yeniRezervasyonGoster(yeni);
                return;
            }
            istek.rezervasyon_no = r.rezervasyon_no;
            var sonuc = a.cagir("rezervasyon_guncelle", istek, a.bul("#rez-hata", pencere));
            if (sonuc === null) { return; }
            a.pencereKapat();
            a.bildirim(sonuc.rezervasyon_no + " güncellendi. Yeni tutar: " + a.para(sonuc.toplam_ucret));
            bu.yenile();
        });
    },

    yeniRezervasyonGoster: function (r) {
        var a = BekaOtel.araclar;
        a.pencereAc(
            '<p class="etiket">Rezervasyon oluşturuldu</p>' +
            '<h3 id="pencere-baslik" class="rakam">' + a.kacis(r.rezervasyon_no) + "</h3>" +
            "<p>" + a.kacis(r.musteri_tam_ad) + " · Oda " + r.oda_no + " · " + r.giris_tarihi + " – " + r.cikis_tarihi +
            " · " + a.para(r.toplam_ucret) + "</p>" +
            (r.kod ? '<p class="kod-not">Misafir kodu <strong>' + a.kacis(r.kod) + "</strong><br>" +
                "Bilet numarasını ve bu kodu müşteriye iletin; rezervasyonunu bu ikisiyle açar.</p>" : "") +
            '<div class="pencere__dugmeler"><button type="button" class="dugme" data-pencere-kapat>Tamam</button></div>');
        a.bildirim(r.rezervasyon_no + " numaralı rezervasyon oluşturuldu.");
    },

    rezervasyonIptal: async function (rezervasyonNo) {
        var a = BekaOtel.araclar;
        var onay = await a.onayIste("Rezervasyon iptal edilsin mi?",
            rezervasyonNo + " iptal edilecek; oda bu tarihler için yeniden müsait olacak ve tutar gelirden düşecek.",
            "Rezervasyonu İptal Et");
        if (!onay) { return; }
        var sonuc = a.cagir("rezervasyon_iptal", { rezervasyon_no: rezervasyonNo });
        if (sonuc === null) { return; }
        a.bildirim(rezervasyonNo + " iptal edildi.");
        this.yenile();
    },

    musterilerCiz: function () {
        var a = BekaOtel.araclar;
        var liste = a.cagir("musterileri_listele", a.formVerisi(a.bul("#form-musteri-ara")));
        var ozet = a.cagir("ozet", {});
        if (liste === null || ozet === null) { return; }
        a.bul("#musteri-sayi").textContent = liste.length + " kayıt · " + ozet.toplam_musteri + " farklı müşteri";

        if (liste.length === 0) {
            a.bul("#musteri-tablo").innerHTML = this.bosDurum("Eşleşen müşteri yok.", "Arama metnini değiştirin.");
            return;
        }
        var satirlar = "";
        for (var i = 0; i < liste.length; i++) {
            var m = liste[i];
            satirlar += "<tr><td>" + a.kacis(m.ad) + "</td><td>" + a.kacis(m.soyad) + "</td>" +
                '<td class="rakam">' + a.kacis(m.telefon) + "</td>" +
                '<td class="rakam">' + a.kacis(m.rezervasyon_no) + "</td>" +
                '<td><span class="plaka plaka--kucuk">' + m.oda_no + "</span></td>" +
                "<td>" + m.giris + "</td><td>" + m.cikis + "</td>" +
                "<td>" + a.durumRozeti(m.durum) + "</td>" +
                '<td><div class="islemler">' +
                '<button type="button" class="dugme dugme--cizgi dugme--kucuk" data-islem="gecmis" data-telefon="' +
                a.kacis(m.telefon) + '" data-ad="' + a.kacis(m.ad + " " + m.soyad) + '">Geçmiş</button>' +
                "</div></td></tr>";
        }
        a.bul("#musteri-tablo").innerHTML = this.tablo(
            ["Ad", "Soyad", "Telefon", "Rezervasyon no", "Oda", "Giriş", "Çıkış", "Durum", '<span class="gorunmez">İşlemler</span>'],
            satirlar, [], true);
    },

    musteriGecmisi: function (telefon, adSoyad) {
        var a = BekaOtel.araclar;
        var liste = a.cagir("musteri_gecmisi", { telefon: telefon });
        if (liste === null) { return; }
        var satirlar = "";
        var harcama = 0;
        for (var i = 0; i < liste.length; i++) {
            var r = liste[i];

            if (r.gorunen_durum !== "İptal") { harcama += r.toplam_ucret; }
            satirlar += '<tr><td class="rakam">' + a.kacis(r.rezervasyon_no) + "</td><td>" + r.oda_no + "</td>" +
                "<td>" + r.giris_tarihi + "</td><td>" + r.cikis_tarihi + "</td>" +
                '<td class="sag rakam">' + a.para(r.toplam_ucret) + "</td><td>" + a.durumRozeti(r.gorunen_durum) + "</td></tr>";
        }
        a.pencereAc('<p class="etiket">Müşteri geçmişi</p>' +
            '<h3 id="pencere-baslik">' + a.kacis(adSoyad) + "</h3>" +
            '<p class="y-aciklama"><span class="rakam">' + a.kacis(telefon) + "</span> · " + liste.length +
            " rezervasyon · iptaller hariç " + a.para(harcama) + "</p>" +
            this.tablo(["No", "Oda", "Giriş", "Çıkış", "Ücret", "Durum"], satirlar, [4]) +
            '<div class="pencere__dugmeler"><button type="button" class="dugme dugme--cizgi" data-pencere-kapat>Kapat</button></div>');
    },

    gelirCiz: function () {
        var a = BekaOtel.araclar;
        var g = BekaOtel.grafikler;
        var veri = a.cagir("istatistikler", { yil: this.gelirYili });
        if (veri === null) { return; }
        var ozet = veri.ozet;

        a.bul("#gelir-kartlar").innerHTML =
            this.sayiHucre("Toplam gelir", a.para(ozet.toplam_gelir), "sayi-hucre--vurgu sayi-hucre--genis") +
            this.sayiHucre("Toplam rezervasyon", ozet.toplam_rezervasyon) +
            this.sayiHucre("Aktif", ozet.aktif_rezervasyon) +
            this.sayiHucre("Tamamlanan", ozet.tamamlanan_rezervasyon) +
            this.sayiHucre("İptal edilen", ozet.iptal_rezervasyon) +
            this.sayiHucre("En çok tercih edilen tip", veri.en_cok_tip === null ? "—" : a.kacis(veri.en_cok_tip), "sayi-hucre--metin sayi-hucre--genis") +
            this.sayiHucre("Ortalama konaklama", String(veri.ortalama_konaklama).replace(".", ",") + " gece", "sayi-hucre--genis") +
            this.sayiHucre("En çok rezerve edilen oda", veri.en_cok_oda === null ? "—" : veri.en_cok_oda) +
            this.sayiHucre("Toplam müşteri", ozet.toplam_musteri);

        var etiketler = [];
        var ayAdlari = BekaOtel.cekirdek.genelBilgi.ay_adlari;
        for (var i = 0; i < ayAdlari.length; i++) { etiketler.push(ayAdlari[i].slice(0, 3)); }

        var bugun = BekaOtel.cekirdek.genelBilgi.bugun_iso;
        var vurgu = (Number(bugun.slice(0, 4)) === veri.yil) ? Number(bugun.slice(5, 7)) - 1 : -1;
        var yilToplami = 0;
        for (var j = 0; j < veri.aylik_gelir.length; j++) { yilToplami += veri.aylik_gelir[j]; }

        a.bul("#gelir-yil").textContent = veri.yil;
        a.bul("#grafik-aylik").innerHTML = g.cubuk(etiketler, veri.aylik_gelir, vurgu) +
            '<p class="y-aciklama grafik-not">' + veri.yil + " yılı toplamı: <strong>" + a.para(Math.round(yilToplami * 100) / 100) +
            "</strong>. Bir konaklamanın geliri gecelere eşit bölünür ve her gece kendi ayına yazılır.</p>";
        a.bul("#grafik-tip-gelir").innerHTML = g.yatay(veri.tip_gelir, function (d) { return a.para(d); });
        a.bul("#grafik-tip-adet").innerHTML = g.yatay(veri.tip_adet, function (d) { return d + " adet"; });
        a.bul("#grafik-doluluk").innerHTML = g.cizgi(veri.doluluk_serisi);
    },

    csvIndir: function (islem, ad) {
        var a = BekaOtel.araclar;
        var rapor = a.cagir(islem, {});
        if (rapor === null) { return; }
        a.dosyaIndir(rapor.dosya_adi, "﻿" + rapor.icerik, "text/csv;charset=utf-8");
        a.bildirim(ad + " indirildi: " + rapor.dosya_adi);
    },

    ayDegistir: function (fark) {
        this.takvimAy += fark;

        if (this.takvimAy > 12) { this.takvimAy = 1; this.takvimYil += 1; }
        if (this.takvimAy < 1) { this.takvimAy = 12; this.takvimYil -= 1; }
        this.takvimCiz();
    },

    takvimCiz: function () {
        var a = BekaOtel.araclar;
        var veri = a.cagir("oda_takvimi", { yil: this.takvimYil, ay: this.takvimAy });
        if (veri === null) { return; }
        a.bul("#takvim-ay").textContent = veri.ay_adi + " " + veri.yil;

        var bugun = BekaOtel.cekirdek.genelBilgi.bugun_iso;
        var bugunGun = -1;
        if (Number(bugun.slice(0, 4)) === veri.yil && Number(bugun.slice(5, 7)) === veri.ay) {
            bugunGun = Number(bugun.slice(8, 10));
        }

        var html = '<div class="tablo-sarici"><table class="takvim"><thead><tr><th scope="col">Oda</th>';
        for (var gun = 1; gun <= veri.gun_sayisi; gun++) {
            var haftaGunu = new Date(veri.yil, veri.ay - 1, gun).getDay();
            var sinif = "";
            if (haftaGunu === 5 || haftaGunu === 6) { sinif = "hafta-sonu"; }
            if (gun === bugunGun) { sinif += " bugun"; }
            html += '<th scope="col" class="' + sinif + '">' + gun + "</th>";
        }
        html += "</tr></thead><tbody>";

        for (var i = 0; i < veri.satirlar.length; i++) {
            var satir = veri.satirlar[i];
            html += '<tr><th scope="row" title="' + a.kacis(satir.oda_tipi) + '">' + satir.oda_no + "</th>";
            for (var g = 0; g < satir.gunler.length; g++) {
                var no = satir.gunler[g];
                if (no === null) {
                    html += "<td></td>";
                } else {

                    var ilk = (g === 0 || satir.gunler[g - 1] !== no);
                    html += '<td class="dolu' + (ilk ? " ilk" : "") + '"><button type="button" data-no="' + a.kacis(no) +
                        '" title="' + a.kacis(no) + '" aria-label="Oda ' + satir.oda_no + ", " + (g + 1) + " " + veri.ay_adi +
                        ": " + a.kacis(no) + '"></button></td>';
                }
            }
            html += "</tr>";
        }
        a.bul("#takvim-tablo").innerHTML = html + "</tbody></table></div>";
    },

    ayarlarCiz: function () {
        var a = BekaOtel.araclar;
        var ayar = a.cagir("fiyat_ayarlari", {});
        if (ayar === null) { return; }
        var form = a.bul("#form-fiyat");

        form.elements.hafta_sonu_zam_orani.value = this.yuzdeYaz(ayar.hafta_sonu_zam_orani);
        form.elements.uzun_konaklama_gece.value = ayar.uzun_konaklama_gece;
        form.elements.uzun_konaklama_indirim_orani.value = this.yuzdeYaz(ayar.uzun_konaklama_indirim_orani);

        var zam = ayar.hafta_sonu_zam_orani, indirim = ayar.uzun_konaklama_indirim_orani;
        a.bul("#kural-ozeti").textContent =
            (zam > 0 ? "Cuma ve Cumartesi geceleri %" + this.yuzdeYaz(zam) + " fark uygulanıyor."
                     : "Hafta sonu farkı kapalı.") + "\n" +
            (indirim > 0 ? ayar.uzun_konaklama_gece + " gece ve üzeri konaklamalarda %" +
                           this.yuzdeYaz(indirim) + " indirim uygulanıyor."
                         : "Uzun konaklama indirimi kapalı.");
        a.hataGoster(a.bul("#fiyat-hata"), "");
    },

    yuzdeYaz: function (oran) {
        return String(Math.round(oran * 10000) / 100).replace(".", ",");
    },

    yuzdeOku: function (metin) {
        var sayi = Number(String(metin).replace("%", "").replace(",", ".").trim());
        if (String(metin).trim() === "" || isNaN(sayi) || sayi < 0 || sayi > 100) {
            return metin;
        }
        return String(sayi / 100);
    },

    fiyatAyarlariniKaydet: function () {
        var a = BekaOtel.araclar;
        var form = a.formVerisi(a.bul("#form-fiyat"));
        var sonuc = a.cagir("fiyat_ayarlarini_guncelle", {
            hafta_sonu_zam_orani: this.yuzdeOku(form.hafta_sonu_zam_orani),
            uzun_konaklama_gece: form.uzun_konaklama_gece,
            uzun_konaklama_indirim_orani: this.yuzdeOku(form.uzun_konaklama_indirim_orani)
        }, a.bul("#fiyat-hata"));
        if (sonuc === null) { return; }
        a.bildirim("Fiyatlandırma kuralları kaydedildi.");
        this.ayarlarCiz();
    },

    sifreDegistir: function () {
        var a = BekaOtel.araclar;
        var form = a.bul("#form-y-sifre");
        var hataAlani = a.bul("#y-sifre-hata");

        var eski = form.elements.eski_sifre.value;
        var yeni = form.elements.yeni_sifre.value;
        if (yeni !== form.elements.tekrar.value) {
            a.hataGoster(hataAlani, "Yeni şifre ile tekrarı aynı değil. İkisini de aynı yazın.");
            return;
        }
        var sonuc = a.cagir("yonetici_sifre_degistir", { eski_sifre: eski, yeni_sifre: yeni }, hataAlani);
        if (sonuc === null) { return; }
        form.reset();
        a.hataGoster(hataAlani, "");
        a.bildirim("Yönetici şifresi değiştirildi.");
    }
};
