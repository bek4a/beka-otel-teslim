

window.BekaOtel = window.BekaOtel || {};

BekaOtel.grafikler = {

    cubuk: function (etiketler, degerler, vurgu) {
        var genislik = 720, yukseklik = 260;
        var sol = 8, ust = 28, alt = 30;
        var alanYuksekligi = yukseklik - ust - alt;
        var adim = (genislik - sol * 2) / degerler.length;
        var cubukGenisligi = adim * 0.62;

        var enBuyuk = Math.max.apply(null, degerler);
        if (enBuyuk <= 0) { enBuyuk = 1; }

        var parcalar = [];

        parcalar.push('<line x1="0" y1="' + (ust + alanYuksekligi) + '" x2="' + genislik +
            '" y2="' + (ust + alanYuksekligi) + '" stroke="currentColor" stroke-opacity="0.45"/>');

        for (var i = 0; i < degerler.length; i++) {
            var boy = Math.round(alanYuksekligi * degerler[i] / enBuyuk);
            var x = sol + i * adim + (adim - cubukGenisligi) / 2;
            var y = ust + alanYuksekligi - boy;
            var renk = (i === vurgu) ? "var(--turuncu)" : "var(--altin)";

            if (boy < 2) { boy = 2; y = ust + alanYuksekligi - 2; renk = "currentColor"; }

            parcalar.push('<rect x="' + x.toFixed(1) + '" y="' + y + '" width="' +
                cubukGenisligi.toFixed(1) + '" height="' + boy + '" fill="' + renk + '"' +
                (boy === 2 ? ' fill-opacity="0.35"' : '') + '/>');

            if (degerler[i] > 0) {
                parcalar.push('<text x="' + (x + cubukGenisligi / 2).toFixed(1) + '" y="' + (y - 7) +
                    '" text-anchor="middle" class="grafik-deger">' + this.kisaTutar(degerler[i]) + '</text>');
            }

            parcalar.push('<text x="' + (x + cubukGenisligi / 2).toFixed(1) + '" y="' + (yukseklik - 8) +
                '" text-anchor="middle" class="grafik-etiket">' + etiketler[i] + '</text>');
        }

        return '<svg viewBox="0 0 ' + genislik + ' ' + yukseklik + '" role="img" ' +
            'aria-label="Aylık gelir çubuk grafiği" class="grafik">' + parcalar.join("") + '</svg>';
    },

    kisaTutar: function (sayi) {
        if (sayi >= 1000000) {
            return (sayi / 1000000).toFixed(1).replace(".", ",") + "M";
        }
        if (sayi >= 1000) {
            return Math.round(sayi / 1000) + "B";
        }
        return String(Math.round(sayi));
    },

    halka: function (oran) {
        var r = 54;
        var cevre = 2 * Math.PI * r;
        var dolu = cevre * oran / 100;
        return '<svg viewBox="0 0 140 140" role="img" class="halka" aria-label="Doluluk oranı yüzde ' + oran + '">' +
            '<circle cx="70" cy="70" r="' + r + '" fill="none" stroke="currentColor" stroke-opacity="0.18" stroke-width="14"/>' +

            '<circle cx="70" cy="70" r="' + r + '" fill="none" stroke="var(--altin)" stroke-width="14" ' +
            'stroke-dasharray="' + dolu.toFixed(1) + ' ' + cevre.toFixed(1) + '" transform="rotate(-90 70 70)"/>' +
            '<text x="70" y="68" text-anchor="middle" class="halka-sayi">%' +
            String(oran).replace(".", ",") + '</text>' +
            '<text x="70" y="88" text-anchor="middle" class="grafik-etiket">DOLULUK</text>' +
            '</svg>';
    },

    cizgi: function (seri) {
        var genislik = 720, yukseklik = 220;
        var sol = 34, sag = 12, ust = 14, alt = 30;
        var alanG = genislik - sol - sag;
        var alanY = yukseklik - ust - alt;
        var parcalar = [];

        var kilavuzlar = [0, 50, 100];
        for (var k = 0; k < kilavuzlar.length; k++) {
            var ky = ust + alanY - alanY * kilavuzlar[k] / 100;
            parcalar.push('<line x1="' + sol + '" y1="' + ky + '" x2="' + (genislik - sag) + '" y2="' + ky +
                '" stroke="currentColor" stroke-opacity="0.2" stroke-dasharray="3 5"/>');
            parcalar.push('<text x="' + (sol - 6) + '" y="' + (ky + 4) + '" text-anchor="end" class="grafik-etiket">' +
                kilavuzlar[k] + '</text>');
        }

        var yol = "";
        var noktalar = "";
        for (var i = 0; i < seri.length; i++) {
            var x = sol + (seri.length > 1 ? alanG * i / (seri.length - 1) : 0);
            var y = ust + alanY - alanY * seri[i].oran / 100;
            yol += (i === 0 ? "M" : "L") + x.toFixed(1) + " " + y.toFixed(1) + " ";

            noktalar += '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="4" fill="var(--turuncu)">' +
                '<title>' + seri[i].tarih + ': %' + String(seri[i].oran).replace(".", ",") + '</title></circle>';

            if (i % 2 === 0) {
                parcalar.push('<text x="' + x.toFixed(1) + '" y="' + (yukseklik - 8) +
                    '" text-anchor="middle" class="grafik-etiket">' + seri[i].tarih.slice(0, 5) + '</text>');
            }
        }
        parcalar.push('<path d="' + yol + '" fill="none" stroke="var(--altin)" stroke-width="2.5"/>');
        parcalar.push(noktalar);

        return '<svg viewBox="0 0 ' + genislik + ' ' + yukseklik + '" role="img" ' +
            'aria-label="Önümüzdeki günlerin doluluk oranı" class="grafik">' + parcalar.join("") + '</svg>';
    },

    yatay: function (sozluk, bicimle) {
        var adlar = Object.keys(sozluk);
        var enBuyuk = 0;
        for (var i = 0; i < adlar.length; i++) {
            if (sozluk[adlar[i]] > enBuyuk) { enBuyuk = sozluk[adlar[i]]; }
        }
        if (enBuyuk <= 0) { enBuyuk = 1; }

        var html = '<ul class="oran-listesi">';
        for (var j = 0; j < adlar.length; j++) {
            var deger = sozluk[adlar[j]];
            var yuzde = Math.round(deger / enBuyuk * 100);
            html += '<li><div class="oran-listesi__ust"><span>' + BekaOtel.araclar.kacis(adlar[j]) +
                '</span><span class="rakam">' + bicimle(deger) + '</span></div>' +
                '<div class="oran-listesi__ray"><div class="oran-listesi__dolgu" style="width:' + yuzde + '%"></div></div></li>';
        }
        return html + '</ul>';
    }
};
