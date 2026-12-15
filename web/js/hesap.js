

(function () {
    if (location.origin !== "http://127.0.0.1:8797") return;
    const bul = s => document.querySelector(s);
    const cekirdek = BekaOtel.cekirdek;

    function api(ad, veri = {}) {
        const istek = new XMLHttpRequest();
        istek.open("POST", "/api", false);
        istek.setRequestHeader("Content-Type", "application/json");
        try {
            istek.send(JSON.stringify({ad, veri}));
            return JSON.parse(istek.responseText);
        } catch {
            return {tamam:false, hata:"Yerel sunucuya ulaşılamadı."};
        }
    }
    cekirdek.cagir = api;
    cekirdek.kayitlariSakla = () => true;
    cekirdek.saklamaCalisiyor = true;
    cekirdek.yukle = async function () {
        const yanit = api("baslat");
        if (!yanit.tamam) throw Error(yanit.hata);
        this.genelBilgi = yanit.veri;
        this.hazir = true;
    };
    document.querySelectorAll("[data-demo-sifirla]").forEach(b => b.hidden = true);

    document.querySelectorAll("[data-demo-karti]").forEach(k => k.hidden = true);
    bul(".karsilama__alt p").textContent = "Ortak demo · Örnek bilgiler kullanın.";
    bul(".bilet-ara .m-baslik p").textContent = "Üyeyseniz hesabınıza giriş yapın. Üye olmadan rezervasyon yaptıysanız bilet numaranızı ve misafir kodunuzu girin.";
    bul("#form-sorgu button").insertAdjacentHTML("beforebegin",
        '<label class="alan misafir-kodu">Misafir kodu<input name="kod" autocomplete="off" spellcheck="false" placeholder="Biletteki 16 karakterlik kod"></label>');
    const panel = document.createElement("dialog");
    panel.className = "uye";
    panel.setAttribute("aria-labelledby", "uye-baslik");
    bul(".bilet-yardim").insertAdjacentHTML("afterbegin",
        "<details><summary>Misafir kodu ne zaman gerekir?</summary><p>Üye olmadan rezervasyon yaptıysanız başka bir tarayıcıda veya oturumunuz sona erdiğinde bu kod gerekir. Kod, rezervasyonunuz onaylandığında biletin üzerinde gösterilir.</p></details>");
    bul("#form-sorgu [name=kod]").addEventListener("input", () => {
        bul("#sorgu-sonuc").replaceChildren();
        bul("#sorgu-hata").hidden = true;
    });
    document.body.append(panel);
    bul(".sorgu-karsilama__yazi p").textContent = "Üye olmadan yaptığınız rezervasyonu numarası ve biletteki misafir koduyla açın. Üyeyseniz hesabınıza girin; bütün rezervasyonlarınız burada listelenir.";
    let hesap = api("hesap").veri;
    BekaOtel.uyeMi = () => Boolean(hesap);

    if (hesap) {
        bul(".misafir-kodu").hidden = true;
        bul(".bilet-ara .m-baslik p").textContent = "Hesabınıza bağlı bütün rezervasyonlarınız burada. Ayrıntısını görmek için bir bilete tıklayın ya da numarasıyla açın.";
    }

    const sayfaListesi = document.createElement("div");
    sayfaListesi.className = "uye-biletleri";
    sayfaListesi.hidden = true;
    bul("#sorgu-sonuc").before(sayfaListesi);
    BekaOtel.biletleriCiz = function () {
        if (!hesap) return;
        const guncel = api("hesap");
        if (!guncel.tamam || guncel.veri?.posta !== hesap.posta) return location.reload();
        hesap = guncel.veri;
        sayfaListesi.hidden = false;
        sayfaListesi.replaceChildren();
        if (!hesap.biletler.length) {
            sayfaListesi.innerHTML = `<div class="uye-biletleri__bos"><h3>Henüz rezervasyonunuz yok</h3>
              <p>Hesabınıza giriş yapmışken oluşturduğunuz rezervasyonlar burada bilet olarak görünür.</p>
              <button type="button" class="dugme">Uygun Odaları Göster</button></div>`;
            sayfaListesi.querySelector("button").onclick = () => BekaOtel.musteri.sekmeGoster("ara");
            return;
        }
        const aktif = hesap.biletler.filter(r => r.gorunen_durum === "Aktif").length;
        const baslik = document.createElement("div");
        baslik.className = "uye-biletleri__baslik";
        baslik.innerHTML = "<h2>Hesabımdaki rezervasyonlar</h2><p></p>";
        baslik.querySelector("p").textContent = hesap.biletler.length + " rezervasyon · " + aktif + " aktif";
        const izgara = document.createElement("div");
        izgara.className = "uye-biletleri__izgara";
        for (const r of hesap.biletler) izgara.append(miniBilet(r, () => bileteGit(r.rezervasyon_no)));
        sayfaListesi.append(baslik, izgara);
    };
    function miniBilet(r, tikla) {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "mini-bilet" + (r.gorunen_durum === "İptal" ? " mini-bilet--iptal"
            : r.gorunen_durum === "Tamamlandı" ? " mini-bilet--bitti" : "");
        b.innerHTML = `<span class="mini-bilet__govde">
            <span class="mini-bilet__ust"><small>Rezervasyon numarası</small><span class="mini-bilet__durum"></span></span>
            <span class="mini-bilet__no"></span>
            <span class="mini-bilet__bilgi">
              <span><small>Giriş</small><span data-alan="giris"></span></span>
              <span><small>Çıkış</small><span data-alan="cikis"></span></span>
              <span><small>Gece</small><span data-alan="gece"></span></span>
              <span><small>Oda tipi</small><span data-alan="tip"></span></span>
            </span></span>
          <span class="mini-bilet__kocan"><small>Oda</small><span class="mini-bilet__plaka"></span><strong></strong></span>`;
        const yaz = (secici, metin) => { b.querySelector(secici).textContent = metin; };
        yaz(".mini-bilet__durum", r.gorunen_durum);
        yaz(".mini-bilet__no", r.rezervasyon_no);
        yaz("[data-alan=giris]", r.giris_tarihi);
        yaz("[data-alan=cikis]", r.cikis_tarihi);
        yaz("[data-alan=gece]", r.gece_sayisi);
        yaz("[data-alan=tip]", r.oda ? r.oda.oda_tipi : "Silinmiş oda");
        yaz(".mini-bilet__plaka", r.oda_no);
        yaz(".mini-bilet__kocan strong", BekaOtel.araclar.para(r.toplam_ucret));
        b.setAttribute("aria-label", r.rezervasyon_no + ", oda " + r.oda_no + ", " + r.giris_tarihi + " – " + r.cikis_tarihi + ", " + r.gorunen_durum + ". Bileti aç");
        b.onclick = tikla;
        return b;
    }
    function biletButonu(r, tikla) {
        const b = document.createElement("button");
        b.type = "button";
        const bilgi = document.createElement("span");
        const oda = r.oda ? "Oda " + r.oda_no + " · " + r.oda.oda_tipi : "Oda " + r.oda_no;
        bilgi.innerHTML = "<b></b><small></small>";
        bilgi.firstChild.textContent = r.rezervasyon_no;
        bilgi.lastChild.textContent = oda + " · " + r.giris_tarihi + " – " + r.cikis_tarihi;
        const durum = document.createElement("strong");
        durum.textContent = r.gorunen_durum;
        durum.dataset.durum = r.gorunen_durum;
        b.dataset.durum = r.gorunen_durum;
        b.append(bilgi, durum);
        b.onclick = tikla;
        return b;
    }
    function bileteGit(no) {

        const ac = () => {
            BekaOtel.musteri.sekmeGoster("sorgu");
            bul("#form-sorgu").elements.rezervasyon_no.value = no;
            BekaOtel.musteri.sorgula();
        };
        if (location.hash === "#sorgu") ac();
        else {
            window.addEventListener("hashchange", ac, {once:true});
            location.hash = "#sorgu";
        }
    }
    BekaOtel.profilDoldur = function () {

        if (hesap) {
            const guncel = api("hesap");
            if (guncel.tamam && guncel.veri?.posta === hesap.posta) {
                hesap = guncel.veri;
                doldur(bul("#form-musteri"));
            } else if (guncel.tamam) location.reload();
        }
    };

    const degisim = "beka-oturum-degisimi";
    window.addEventListener("storage", e => {
        if (e.key === degisim) location.reload();
    });
    function yenile() {
        try { localStorage.setItem(degisim, String(Date.now())); }
        finally { location.reload(); }
    }
    function doldur(form) {
        for (const [ad, deger] of Object.entries(hesap.profil)) form.elements[ad].value = deger;
    }
    for (const yer of [".karsilama__nav", ".konuk-islemleri"]) {
        const ac = document.createElement("button");
        ac.className = "uye-ac";
        ac.textContent = hesap ? "Hesabım" : "Üye Girişi";
        ac.setAttribute("aria-haspopup", "dialog");
        ac.onclick = () => {
            hesap = api("hesap").veri;
            goster(hesap ? "profil" : "uye_giris");
            panel.showModal();
        };
        const alan = bul(yer);
        alan.insertBefore(ac, alan.lastElementChild);
    }

    function goster(mod) {
        const profil = mod === "profil", giris = mod === "uye_giris";
        panel.dataset.mod = mod;
        panel.innerHTML = `<div class="uye-afis" aria-hidden="true">Beka<small>OTEL</small></div>
          <section class="uye-icerik"><button class="kapat" aria-label="Kapat">×</button>
          <h2 id="uye-baslik">${profil ? "Hesabım" : giris ? "Üye girişi" : "Üye olun"}</h2>
          <p class="adres">${giris ? "Rezervasyonlarınızı görüntüleyin ve yönetin." : "Bilgilerinizi kaydedin, sonraki rezervasyonlarınızı daha hızlı tamamlayın."}</p><div class="liste"></div>
          <form>
          ${profil ? "" : '<label>E-posta<input name="posta" type="email" autocomplete="email" required></label>'}
          ${giris ? "" : '<div class="ad-soyad"><label>Ad<input name="ad" autocomplete="given-name" required></label><label>Soyad<input name="soyad" autocomplete="family-name" required></label></div><label>Telefon<input name="telefon" type="tel" autocomplete="tel" required></label>'}
          ${profil ? "" : '<label>Şifre <small>(en az 10 karakter)</small><input type="password" name="parola" minlength="10" required autocomplete="' + (giris ? "current-password" : "new-password") + '"></label>'}
          <output role="status"></output>
          <button class="dugme">${profil ? "Bilgileri Kaydet" : giris ? "Giriş Yap" : "Hesap Oluştur"}</button>
          </form><button class="degistir">${profil ? "Çıkış Yap" : giris ? "Hesabınız yok mu? Üye olun" : "Zaten üye misiniz? Giriş yapın"}</button></section>`;
        const form = panel.querySelector("form");
        panel.querySelector(".kapat").onclick = () => panel.close();
        panel.querySelector(".degistir").onclick = () => {
            if (!profil) return goster(giris ? "uye_kayit" : "uye_giris");
            if (api("uye_cikis").tamam) yenile();
        };
        if (profil) {
            doldur(form);
            panel.querySelector(".adres").textContent = hesap.posta;
            form.insertAdjacentHTML("beforebegin","<h3>İletişim bilgilerim</h3>");
            const liste = panel.querySelector(".liste");
            liste.textContent = hesap.biletler.length ? "Rezervasyonlarım" : "Henüz rezervasyonunuz yok.";
            for (const r of hesap.biletler) {
                liste.append(biletButonu(r, () => {
                    panel.close();
                    bileteGit(r.rezervasyon_no);
                }));
            }
            form.insertAdjacentHTML("afterend", `<details class="sifre"><summary>Şifremi değiştir</summary>
              <form><label>Mevcut şifre<input type="password" name="eski_parola" autocomplete="current-password" required></label>
              <label>Yeni şifre <small>(en az 10 karakter)</small><input type="password" name="yeni_parola" minlength="10" maxlength="128" autocomplete="new-password" required></label>
              <label>Yeni şifre (tekrar)<input type="password" name="tekrar" minlength="10" maxlength="128" autocomplete="new-password" required></label>
              <output role="status"></output><button class="dugme">Şifreyi Değiştir</button></form></details>`);
            const sifre = panel.querySelector(".sifre form");
            sifre.onsubmit = e => {
                e.preventDefault();
                const durum = sifre.querySelector("output");
                const alanlar = Object.fromEntries(new FormData(sifre));
                durum.classList.remove("basarili");
                if (alanlar.yeni_parola !== alanlar.tekrar) {
                    durum.textContent = "Yeni şifreler birbiriyle aynı değil.";
                    return;
                }
                const yanit = api("parola_degistir", {eski_parola: alanlar.eski_parola, yeni_parola: alanlar.yeni_parola});
                if (!yanit.tamam) {
                    durum.textContent = yanit.hata;
                    return;
                }
                sifre.reset();
                durum.classList.add("basarili");
                durum.textContent = "Şifreniz değiştirildi. Diğer tarayıcılardaki oturumlarınız kapatıldı.";
            };
        }

        panel.scrollTop = 0;
        if (!profil) form.elements.posta.focus();
        form.onsubmit = e => {
            e.preventDefault();
            const yanit = api(mod, Object.fromEntries(new FormData(form)));
            form.querySelector("output").classList.remove("basarili");
            if (!yanit.tamam) form.querySelector("output").textContent = yanit.hata;
            else if (profil) {
                hesap = api("hesap").veri;
                form.querySelector("output").classList.add("basarili");
                form.querySelector("output").textContent = "Bilgileriniz güncellendi.";
            } else yenile();
        };
    }
})();
