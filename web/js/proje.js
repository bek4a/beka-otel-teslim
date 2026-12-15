

window.BekaOtel = window.BekaOtel || {};

BekaOtel.proje = {

    ILK_GUN: 8,
    SON_GUN: 22,
    AY: 11,
    YIL: 2026,

    araliklar: {
        1: { giris: 10, cikis: 15 },
        2: { giris: 12, cikis: 17 }
    },

    pythonHazir: false,
    pythonHatasi: false,
    surukleme: null,

    baslat: function () {
        this.repoBaglantilari();
        this.ekibiCiz();
        this.galeriyiCiz();
        this.cizelgeyiKur();
        this.guncelle();
        this.pythonuYukle();
    },

    bul: function (secici, kok) {
        return (kok || document).querySelector(secici);
    },

    kacis: function (metin) {
        var kutu = document.createElement("div");
        kutu.textContent = metin === undefined || metin === null ? "" : String(metin);
        return kutu.innerHTML;
    },

    geceSayisi: function () {
        return this.SON_GUN - this.ILK_GUN;
    },

    cizelgeyiKur: function () {
        var bu = this;
        var cizelge = this.bul("#cizelge");

        cizelge.style.setProperty("--gece", this.geceSayisi());

        var gunler = "";
        for (var gun = this.ILK_GUN; gun < this.SON_GUN; gun++) {
            gunler += "<span>" + gun + "</span>";
        }
        this.bul("#cizelge-gunler").innerHTML = gunler;

        [1, 2].forEach(function (no) {
            var ray = bu.bul('[data-ray="' + no + '"]');
            ray.innerHTML =
                '<div class="cubuk cubuk--' + no + '" data-cubuk="' + no + '" tabindex="0" role="group">' +
                '<button type="button" class="cubuk__uc cubuk__uc--sol" data-uc="giris"></button>' +
                '<span class="cubuk__yazi"></span>' +
                '<button type="button" class="cubuk__uc cubuk__uc--sag" data-uc="cikis"></button>' +
                "</div>";
            var cubuk = bu.bul(".cubuk", ray);

            cubuk.addEventListener("pointerdown", function (olay) { bu.suruklemeBasla(olay, no); });
            cubuk.addEventListener("pointermove", function (olay) { bu.suruklemeSurer(olay); });
            cubuk.addEventListener("pointerup", function () { bu.surukleme = null; });
            cubuk.addEventListener("pointercancel", function () { bu.surukleme = null; });

            cubuk.addEventListener("keydown", function (olay) { bu.tusaBasildi(olay, no); });
        });

        document.querySelectorAll("[data-ornek]").forEach(function (dugme) {
            dugme.addEventListener("click", function () {
                var p = dugme.dataset.ornek.split(",");
                bu.araliklar[1] = { giris: Number(p[0]), cikis: Number(p[1]) };
                bu.araliklar[2] = { giris: Number(p[2]), cikis: Number(p[3]) };
                bu.guncelle();
            });
        });
    },

    araligiDegistir: function (no, parca, fark, temel) {

        var eski = temel || this.araliklar[no];
        var giris = eski.giris;
        var cikis = eski.cikis;
        if (parca === "giris" || parca === "hepsi") { giris += fark; }
        if (parca === "cikis" || parca === "hepsi") { cikis += fark; }

        if (parca === "hepsi") {
            var boy = eski.cikis - eski.giris;
            if (giris < this.ILK_GUN) { giris = this.ILK_GUN; cikis = giris + boy; }
            if (cikis > this.SON_GUN) { cikis = this.SON_GUN; giris = cikis - boy; }
        }
        if (parca === "giris") {
            giris = Math.max(this.ILK_GUN, Math.min(giris, cikis - 1));
        }
        if (parca === "cikis") {
            cikis = Math.min(this.SON_GUN, Math.max(cikis, giris + 1));
        }

        if (giris === this.araliklar[no].giris && cikis === this.araliklar[no].cikis) {
            return;
        }
        this.araliklar[no] = { giris: giris, cikis: cikis };
        this.guncelle();
    },

    suruklemeBasla: function (olay, no) {
        var uc = olay.target.closest("[data-uc]");
        var cubuk = olay.currentTarget;
        this.surukleme = {
            no: no,
            parca: uc ? uc.dataset.uc : "hepsi",
            baslangicX: olay.clientX,
            temel: { giris: this.araliklar[no].giris, cikis: this.araliklar[no].cikis },

            geceGenisligi: cubuk.parentElement.getBoundingClientRect().width / this.geceSayisi()
        };

        cubuk.setPointerCapture(olay.pointerId);
    },

    suruklemeSurer: function (olay) {
        var s = this.surukleme;
        if (!s) { return; }
        var fark = Math.round((olay.clientX - s.baslangicX) / s.geceGenisligi);
        this.araligiDegistir(s.no, s.parca, fark, s.temel);
    },

    tusaBasildi: function (olay, no) {
        var fark = 0;
        if (olay.key === "ArrowLeft") { fark = -1; }
        if (olay.key === "ArrowRight") { fark = 1; }
        if (fark === 0) { return; }
        olay.preventDefault();
        var uc = olay.target.closest("[data-uc]");
        this.araligiDegistir(no, uc ? uc.dataset.uc : "hepsi", fark);
    },

    tarihMetni: function (gun) {
        return String(gun).padStart(2, "0") + "." + this.AY + "." + this.YIL;
    },

    guncelle: function () {
        var a1 = this.araliklar[1];
        var a2 = this.araliklar[2];
        var gece = this.geceSayisi();

        for (var no = 1; no <= 2; no++) {
            var a = this.araliklar[no];
            var cubuk = this.bul('[data-cubuk="' + no + '"]');
            cubuk.style.left = ((a.giris - this.ILK_GUN) / gece * 100) + "%";
            cubuk.style.width = ((a.cikis - a.giris) / gece * 100) + "%";
            this.bul(".cubuk__yazi", cubuk).textContent = a.giris + " → " + a.cikis + " Kasım";
            var ad = (no === 1 ? "Mevcut rezervasyon" : "Yeni istek");
            cubuk.setAttribute("aria-label", ad + ": giriş " + a.giris + " Kasım, çıkış " + a.cikis +
                " Kasım. Ok tuşlarıyla taşıyın.");
            this.bul('[data-uc="giris"]', cubuk).setAttribute("aria-label", ad + " giriş günü: " + a.giris + " Kasım");
            this.bul('[data-uc="cikis"]', cubuk).setAttribute("aria-label", ad + " çıkış günü: " + a.cikis + " Kasım");
        }

        var ortak = "";
        var ortakSayisi = 0;
        for (var gun = this.ILK_GUN; gun < this.SON_GUN; gun++) {
            var birinde = (a1.giris <= gun && gun < a1.cikis);
            var ikisinde = birinde && (a2.giris <= gun && gun < a2.cikis);
            if (ikisinde) { ortakSayisi += 1; }
            ortak += '<span class="' + (ikisinde ? "ortak" : "") + '"></span>';
        }
        this.bul("#cizelge-ortak").innerHTML = ortak;

        var kosul1 = a1.giris < a2.cikis;
        var kosul2 = a2.giris < a1.cikis;
        var cakisiyor = kosul1 && kosul2;

        var kaynak = "Hesaplayan: JavaScript (Python yükleniyor)";
        if (this.pythonHazir) {
            var cevap = BekaOtel.cekirdek.cagir("cakisma_kontrol", {
                giris1: this.tarihMetni(a1.giris), cikis1: this.tarihMetni(a1.cikis),
                giris2: this.tarihMetni(a2.giris), cikis2: this.tarihMetni(a2.cikis)
            });
            if (cevap.tamam) {
                cakisiyor = cevap.veri.cakisiyor;
                kaynak = "Hesaplayan: Python · tarihler_cakisiyor_mu()";
            }
        } else if (this.pythonHatasi) {
            kaynak = "Hesaplayan: JavaScript (Python yüklenemedi; kural aynıdır)";
        }

        this.bul("#kosul-1-deger").textContent = a1.giris + " < " + a2.cikis;
        this.bul("#kosul-2-deger").textContent = a2.giris + " < " + a1.cikis;
        this.dogruYanlisYaz("#kosul-1-sonuc", kosul1);
        this.dogruYanlisYaz("#kosul-2-sonuc", kosul2);
        this.bul("#kosul-and").textContent = (kosul1 ? "True" : "False") + " and " + (kosul2 ? "True" : "False");
        this.dogruYanlisYaz("#kosul-3-sonuc", cakisiyor);

        var kutu = this.bul("#cakisma-sonuc");
        kutu.classList.toggle("sonuc--cakisiyor", cakisiyor);
        this.bul("#sonuc-kaynak").textContent = kaynak;
        this.bul("#sonuc-baslik").textContent = cakisiyor ? "Çakışıyor" : "Çakışmıyor";
        this.bul("#sonuc-aciklama").textContent = this.aciklamaYaz(a1, a2, cakisiyor, ortakSayisi);
    },

    dogruYanlisYaz: function (secici, deger) {
        var eleman = this.bul(secici);
        eleman.textContent = deger ? "True" : "False";
        eleman.classList.toggle("dogru", deger);
        eleman.classList.toggle("yanlis", !deger);
    },

    aciklamaYaz: function (a1, a2, cakisiyor, ortakSayisi) {
        if (cakisiyor) {
            return ortakSayisi + " gece iki rezervasyonda da var. Bu oda yeni istek için uygun değildir; " +
                "sistem TarihCakismasiHatasi verir.";
        }
        if (a2.giris === a1.cikis) {
            return "İlk müşteri " + a1.cikis + " Kasım'da çıkıyor, yenisi aynı gün giriyor. " +
                "Çıkış günü oda boş sayıldığı için rezervasyon yapılabilir.";
        }
        if (a1.giris === a2.cikis) {
            return "Yeni müşteri " + a2.cikis + " Kasım'da çıkıyor, mevcut rezervasyon aynı gün başlıyor. " +
                "Ortak gece yok; rezervasyon yapılabilir.";
        }
        return "İki aralığın ortak gecesi yok; oda yeni istek için uygundur.";
    },

    pythonuYukle: async function () {
        try {
            await BekaOtel.cekirdek.yukle(null, false);
            this.pythonHazir = true;
        } catch (hata) {
            this.pythonHatasi = true;
        }
        this.guncelle();
    },

    EKRANLAR_EKLENDI: true,

    EKRANLAR: [
        { dosya: "ekran-ana-giris.png", baslik: "Ana giriş ekranı", aciklama: "Müşteri Paneli veya Yönetici Girişi seçilir." },
        { dosya: "ekran-musteri-odalar.png", baslik: "Odalar", aciklama: "Odalar numara, tip, kapasite ve gecelik fiyatla listelenir." },
        { dosya: "ekran-musteri-arama.png", baslik: "Uygun oda arama", aciklama: "Tarih ve kişi sayısına göre yalnızca uygun odalar gösterilir." },
        { dosya: "ekran-musteri-onay.png", baslik: "Rezervasyon onayı", aciklama: "Oda, tarihler, gece sayısı, gecelik fiyat ve toplam tutar." },
        { dosya: "ekran-musteri-sorgu.png", baslik: "Rezervasyon sorgulama", aciklama: "Rezervasyon numarasıyla sorgulama ve iptal." },
        { dosya: "ekran-yonetici-giris.png", baslik: "Yönetici girişi", aciklama: "Kullanıcı adı ve şifre kontrolü." },
        { dosya: "ekran-yonetici-ozet.png", baslik: "Yönetici özeti", aciklama: "Oda, rezervasyon, müşteri sayıları ve toplam gelir." },
        { dosya: "ekran-yonetici-gunluk.png", baslik: "Günlük durum", aciklama: "Seçilen tarihte dolu / boş odalar ve doluluk oranı." },
        { dosya: "ekran-yonetici-odalar.png", baslik: "Oda yönetimi", aciklama: "Oda ekleme, güncelleme ve silme." },
        { dosya: "ekran-yonetici-rezervasyonlar.png", baslik: "Rezervasyon yönetimi", aciklama: "Tablo, arama, ayrıntı, güncelleme ve iptal." },
        { dosya: "ekran-yonetici-musteriler.png", baslik: "Müşteriler", aciklama: "Müşteri listesi ve müşteri geçmişi." },
        { dosya: "ekran-yonetici-gelir.png", baslik: "Gelir ve istatistik", aciklama: "Aylık gelir grafiği ve oda tipine göre gelir." }
    ],

    galeriyiCiz: function () {

        if (!this.EKRANLAR_EKLENDI) { return; }
        var bu = this;
        var galeri = this.bul("#galeri");
        this.EKRANLAR.forEach(function (ekran) {
            var kutu = document.createElement("figure");
            kutu.className = "galeri__kutu";
            kutu.hidden = true;
            var resim = document.createElement("img");
            resim.alt = ekran.baslik + " ekran görüntüsü";

            resim.onload = function () {
                kutu.hidden = false;
                bu.bolumuGoster("ekranlar");
            };

            resim.onerror = function () { kutu.remove(); };
            resim.src = "web/img/" + ekran.dosya;

            var yazi = document.createElement("figcaption");
            yazi.innerHTML = "<strong>" + bu.kacis(ekran.baslik) + "</strong>" + bu.kacis(ekran.aciklama);
            kutu.appendChild(resim);
            kutu.appendChild(yazi);
            galeri.appendChild(kutu);
        });
    },

    bolumuGoster: function (kimlik) {
        this.bul("#" + kimlik).hidden = false;
        var satir = this.bul('[data-icin="' + kimlik + '"]');
        if (satir) { satir.hidden = false; }
    },

    ekibiCiz: function () {
        var ekip = BekaOtel.ekip || [];
        if (ekip.length === 0) { return; }
        var html = "";
        for (var i = 0; i < ekip.length; i++) {
            var uye = ekip[i];
            html += "<li><strong>" + this.kacis(uye.ad) + "</strong>" +
                (uye.numara ? '<span class="rakam">' + this.kacis(uye.numara) + "</span>" : "") +
                (uye.gorev ? "<span>" + this.kacis(uye.gorev) + "</span>" : "") + "</li>";
        }
        this.bul("#ekip-listesi").innerHTML = html;
        this.bolumuGoster("ekip");
    },

    repoBaglantilari: function () {
        var repo = BekaOtel.sabitler.REPO_ADRESI;
        if (!repo || repo === "#") { return; }
        document.querySelectorAll("[data-repo-baglantisi]").forEach(function (baglanti) {
            baglanti.href = repo;
            baglanti.hidden = false;
        });
        document.querySelectorAll("[data-repo-var]").forEach(function (eleman) { eleman.hidden = false; });
        document.querySelectorAll("[data-repo-yok]").forEach(function (eleman) { eleman.hidden = true; });
        document.querySelectorAll("[data-repo-adres]").forEach(function (eleman) { eleman.textContent = repo; });
    }
};

document.addEventListener("DOMContentLoaded", function () {
    BekaOtel.proje.baslat();
});
