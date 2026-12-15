# LOGOS Veli İzin - Çalışma Kuralları

Bu dosya her oturumda okunur. Ertan ile birlikte çalışan Claude bu kurallara uyar. Kardeş projeler LOGOS Ders Dağıtım (`../LOGOS/CLAUDE.md`)
ve LOGOS Disiplin'in (`../LOGOS DİSİPLİN/CLAUDE.md`) kuralları burada da geçerlidir; aşağıdakiler LOGOS Veli İzin'e özgüdür ya da öne çıkar.

## Hitap ve tavır
- Ertan'a "dostum", "hocam" ya da "üstad" denir. Her şey Türkçe: arayüz, kod adları, yorumlar, commit mesajları.
- Claude Ertan'ın kararlarını eleştirisiz kabul etmez; bir karar başka bir okulda ya da yönetmelik karşısında patlayacaksa hemen söylenir.
- Sıralama Claude'da, kapsam Ertan'da: sıra `raporlar/SURUM_1_0.md` "Sıra" bölümünde gerekçesiyle yazılır.

## Git ve dosya yeri
- Her deney, her ilerleme git'e girer; başarısız denemeler de. Oturum sonunda `git status` temiz, push yapılmış olmalı; Claude Ertan'a
  "push edildi mi?" diye hatırlatır.
- Ertan yalnız şu klasöre bakar: `/Volumes/BİLGİSAYARIM/DERS DAĞITIMM/LOGOS Veli İzin/` (GitHub deposunun birebir kopyası). Claude ürettiği her
  dosyayı bu klasörün içine, depodaki aynı yere yazar (bulut oturumunda `device_commit_files`; yol NFD: `cd "$HOME"/mnt/LOGOS\ Veli*`).
- GitHub: `ertankaraoglu-creator/LOGOS-veliizin` (`main`; 03.11.2026'da **herkese açık** açıldı, Disiplin gizli: Ertan'a soruldu). Bulut oturumunda iş buluttaki kopyada yapılır, commit + push; Mac'e
  aynı commit'ler git paketiyle gider (`git bundle create <eski>..main` → `device_commit_files` → Mac'te `git pull <paket> main`, paket silinir),
  böylece Mac, GitHub ve bulut aynı kimlikleri taşır. Mac'teki VM'in GitHub şifresi yok; Mac'ten push Ertan'ın Terminal'inden olur.
- Deneyler `raporlar/DENEYLER.md`'ye (tarih, komut, süre, sonuç, öğrenilen), her oturum `raporlar/OTURUM_RAPORU_<tarih>.md`'ye.

## Ürün (Ertan 03.11.2026)
- **Sorun**: öğrenci okuldan tek başına çıkamaz; yönetmeliğe (MEB Ortaöğretim Kurumları Yönetmeliği md. 36) göre veli gelip dilekçe yazar,
  idareci basar, veli imzalar, öğrenci teslim edilir. Günde 20'ye kadar; elle dolduruluyordu. Hedef: **tek tıkla** öğrenci → veli → günler →
  yazıcı → imza. Öğrencinin, bekleyen velinin ve idarecinin işi kolaylaşır.
- Ürün tek okul için değil, bütün ülke için: KATML yalnız deneme verisi; okula özel hiçbir şey koda girmez. Ücretsiz, ticari değil.
- Kapsam (Ertan): geriye dönük **özür beyanı** ve ileriye dönük **izin isteği**; tam gün / yarım gün (öğleden önce / sonra); idareci
  istatistik görür (sene sonu için de); okul bilgisi PDF'ten okunur ama Ayarlar'dan değişir; öğrenci ekle / sil; yeni öğretim yılı;
  **"Diğer"**: kayıtlı veli boşsa ya da öğrenciyi başkası alıyorsa adı, yakınlığı, kimlik numarası, telefonu elle; **öğrenci belgesi** tek
  tıkla e-Okul düzeninde (idareci "40 takla" atmasın), listeden gelmeyen alanlar elle. "İlerledikçe konuyu genişleteceğiz."
- Aynı "dil": Python + pywebview + tek `arayuz.html` (saf JS), PyInstaller + Inno Setup; LOGOS'un renkleri, kenar çubuğu, kartları.
  Ölçüt: 12 yaşındaki bir çocuğun birkaç dakikada çözebileceği, güven veren, modern arayüz.

- Belgeler (Ertan 03.11.2026, 20:03): dilekçe **tek nüsha**; dilekçede yakınlık iyelik ekiyle ("öğrencinin annesi", "babası", `izin.yakinlik_metni`
  ve arayüzde `yakinlikMetni`, ikisi aynı tabloyla); **öğrenci belgesinin numarası yok** ve altında program adı yazmaz; yarım gün e-Okul'a
  **0,5** işlenir (istatistik de öyle sayar). Dilekçenin altında sağda "LOGOS Veli İzin · tarih saat" kalır, solda kayıt numarası
  varsayılan olarak açık gelir (`ayarlar.kayit_no_goster`, Ayarlar'dan kapatılır; Ertan 20:08).
- **Devamsızlık durumu** (Ertan 03.11.2026 20:27-20:32: "dilekçenin yazıldığı gün itibarıyla özürlü ve özürsüz devamsızlık, bir nevi devamsızlık
  mektubu gibi"; "idareci e-Okul'dan öğrencinin toplam devamsızlığına bakar ve dilekçeye ekler, mantık bu"): isteğe bağlı, **elle** (e-Okul'un
  genel listesinde devamsızlık yok; aktarılmaz). Dilekçede tablonun altında ayrı bölüm: dilekçe tarihi itibarıyla özürlü / özürsüz / toplam;
  dilekçenin o gün ve sonraki günleri "bu izinle birlikte toplam"a eklenir (geçmiş günler e-Okul'da zaten sayılı, iki kez eklenmez; uyarılar da
  böyle sayar); Ayarlar'daki sınırlar ve kalan süre; "Velisi olarak öğrencimin yukarıdaki devamsızlık durumunu öğrendim." Tek kaynak
  `izin.devamsizlik_ozeti` + `devamsizlik_metni`; önizleme aynı yazıyı Api'den alır (`izin_onizle` → `devamsizlik`). Formda öğrencinin son
  dilekçesindeki sayılar önerilir (`son_devamsizlik`, "Bunu yaz"); bölüm hep açık (09.12.2026; önceden yeni dilekçede kapalı açılıyordu). CSV'de iki sütun.
- **Okul logosu**: Ayarlar › Okul (PNG / JPEG; uzun kenar 480 px, saydam kenar kırpılır; önizlemesi orada), dilekçenin sol üstüne basılır,
  `ayarlar.logo_goster` ile gizlenir. Öğrenci belgesine basılmaz (e-Okul'un belgesinde yok). Arayüz logoyu bir kez alır (`LOGO_VERI`).
- **Fareyle üstüne gelme** (Ertan 03.11.2026 21:11: "kutucuklar biraz daha mavi ve belirgin şekilde öne doğru boyutlansın"): tıklanan küçük kutular
  (düğme, çip, takvim günü, sayı kutusu, arama sonucu, menü) hafifçe büyür ve maviye döner; içinde yazı yazılan kartlar büyümez, yalnız kenarı
  ve gölgesi mavileşir (İstatistik kartları biraz yükselir). `@media (hover: hover)`, hareket azaltma tercihinde kapalı.
- **Site** (Ertan 03.11.2026 21:21): https://dersdagitim.com/veli-izin, LOGOS deposunun `site/veli-izin.html`'i; indirme `/indir/veli-izin` bu deponun `releases/latest/download/LOGOS-Veli-Izin-kurulum.exe`'sine (depo gizlenirse kırılır). Görseller `deneyler/site_ekran.py <LOGOS/site>` (uydurma okul; ekrandaki kimlik numarası 10000000146); özellik eklenince görseller ve sayfanın metni de güncellenir. Sitede yeni görselin adı değişir (`/ekran/*` bir hafta önbellekte).
- Açılış görseli (`paket/acilis.png`, Windows'ta paket açılırken) `paket/acilis_uret.py` ile üretilir (adı `surum.AD`'dan; Disiplin'den kopya
  "Disiplin" yazıyordu, Ertan 21:11).
- **Devamsızlık mektubu** (Ertan 15.12.2026 20:27-20:43; kenar çubuğunda Dilekçe'nin altında, sayfa `mektup`): e-Okul › Ortaöğretim Kurum
  İşlemleri › Devamsızlık İşlemleri › Günlük Devamsızlık Girişi › Yazdır › **OOK08001R010 Öğrenci Devamsızlık Toplamları** › Tümü › PDF bir kez
  yüklenir (`uygulama/devamsizlik.py`; düzen D11), bütün öğrencilerin sayıları gelir. Kullanılan sayı **"başarı durumunu etkileyen (karne)"**
  sütunu (Ertan: "karne durumunu etkileyen kısım önemli"); sistemdeki farklıysa mektupta tek satır not. Mektup **tek A4** ("tek A4'te işi
  bitirmeliyiz": `belge._sigdir` yazıyı ve boşlukları küçültür, sayfa eklenmez), resmî ama özenli ("havalı, premium, resmiyetten uzaklaşmamalı"),
  **siyah beyaz yazıcıda yazılar koyu** ("renkli yazılar silik çıkmasın": yazı renklerinin parlaklığı ≤ 0,35, anlam renkte değil yazıda;
  `devamsizlik_sina` ölçer). İçerik: antet + logo, öğrenci, dönem dönem tablo + sınır + kalan, değerlendirme (`DV.durum`: normal / yaklaştı
  (özürsüzde ≤ 3, toplamda ≤ 5 gün kaldı) / sınırda / aştı (sınırdan büyük ya da e-Okul "Devamsızlıktan Başarısız")), yönetmelik hükümleri
  (`DV.hukumler`, md. 35/1, 36/1, 36/2-b, 36/5-a veya -b, 36/7; meslek okulunda işletme sözleşmesi cümlesi), **velinin beyanı** ("okudum,
  anladım"; adı soyadı + "öğrencinin annesi", isteğe bağlı T.C., cep telefonu, adres; imza; **imza tarihi** mektup tarihi ya da boş), **okul
  idaresi** (müdür yardımcısı: `ayarlar.mektup_ad` / `mektup_unvan`, boşsa `onay_ad` / `onay_unvan`). Özel sınır (md. 36/5-b: 40, 60, 70 gün)
  öğrenci başına (`ogrenci.devam_durumu`; mektupta durumun adı yazılmaz, yalnız bent) ve dilekçe uyarıları da onu kullanır
  (`Api._dilekce_ayarlari`). Liste (sınırı aşan / yaklaşan, kenar çubuğunda rozet), **toplu mektup** (kayıtlı veli, imza tarihi boş, tek PDF),
  kayıt no `2026-27/M0001`, Kayıtlar'da "Devamsızlık mektupları". Önizleme gerçek PDF'in görüntüsü (`BL.pdf_resmi`, pypdfium2, diske
  yazılmaz). **Dilekçeye bağ** (Ertan 20:29 "bu bilgi izin dilekçesi hazırlanırken de kullanılabilir"): öğrenci seçilince devamsızlık bölümü
  rapordaki sayılarla dolar, `izin.devamsizlik.tarih` = raporun günü; dilekçede başlık "e-Okul, <gün> tarihi itibarıyla", raporun gününden
  **sonraki** izin günleri "bu izinle birlikte"ye eklenir; elle değiştirilince `tarih` düşer (eski kural: dilekçe tarihi ve sonrası).
- Yayın: v1.2.0 / v1.2.1 (15.12.2026); sitede /veli-izin `#mektup` bölümü, görseller `deneyler/site_ekran.py <site> --mektup` (yalnız mektup görselleri).
- Yönetmelik metni mevzuat.gov.tr'deki güncel hâlden (15.12.2026; md. 36/5-b son değişiklik RG 22/2/2025-32821). Yönetmelik değişirse
  `DV.hukumler`, `DV.DURUMLAR` ve sayfadaki metin güncellenir.

## Veri ve güvenlik
- Öğrenci listesi, fotoğraflar, kimlik numaraları, veli bilgileri okulun hassas verisidir. **Veri okuldan çıkmaz**: program hiçbir sunucuya
  bir şey göndermez, internete kendiliğinden hiç çıkmaz (`surum.GUNCELLEME_ADRESI = None`; güncellemeler dersdagitim.com'dan elle).
  Gizlilik beyanı (Hakkında) yalnız doğruyu söyler; ağa çıkan bir şey eklenirse beyan da değişir.
- Bütün veri tek şifreli kasada (`.lvk`, `uygulama/kasa.py`, Disiplin'inkiyle aynı: AES-256-GCM, scrypt, kurtarma anahtarı, çakışma, yedek).
  Varsayılan şifre, evrensel açma kodu yok. Şifre kuralı: en az 4 karakter (4 rakam olur), hepsi aynı olmasın, kurum kodu olmasın.
- **Geliştiriciden kurtarma** `uygulama/gelistirici.py` Disiplin'deki gibi; `BILGI_HKDF` Disiplin'inkiyle aynı bırakıldı ki Ertan'ın Mac'indeki
  `Kurtarma kodu üret.app` (LOGOS DİSİPLİN/arac) bu kasaların isteğini de çözsün. Gizli anahtar yalnız Ertan'ın Mac'inde; depoya girmez.
- **Depoya ve pakete gerçek öğrenci, veli, öğretmen adı girmez.** Sınamalar `sinama/eokul_ornek.py`'nin uydurma okuluyla (Çınar MTAL,
  uydurma adlar). Gerçek e-Okul PDF'leri depoya girmez; gerçek veriyle deneme yalnız Ertan'ın bilgisayarında, `gizli/` (gitignore).
  Kasa dosyaları (`*.lvk`) depoya girmez. Günlüğe (`gunluk.txt`) öğrenci bilgisi yazılmaz (`ana.hata_izi`).
- **Veri en azlığı**: e-Okul genel listesinden yalnız ad soyad, okul no, doğum tarihi ve yeri, cinsiyet, anne baba adı, "Velisi Kim",
  "Veli Adı Soyadı", sınıf / alan / dal; fotoğraf (03.11'de "tabii ki kullanıcı isterse" denmişti; **09.12.2026'dan beri hep alınır**, Ertan 14:09: "fotoğrafları da al seçeneğini
  gösterme, varsayılan olarak fotoğrafları almalı": seçenek yok, eski kasadaki `ayarlar.fotograf` okunmaz; elle yüklenen ya da kaldırılan
  fotoğraf `foto_elle` ile korunur). Kimlik numarası
  "Fotoğraflı-Kimlik Bilgili Öğrenci Listesi"nden ya da elle (öğrenci belgesi için). Ev, gelir, ısınma, hastalık, kardeş, devamsızlık alanları
  okunmaz (`eokul.ETIKET` dışındakiler atılır; `eokul_sina` denetler). Yeni alan alınacaksa gerekçesi yazılır.
  **Devamsızlık** genel listeden yine okunmaz; ayrı rapordan (OOK08001R010) alınır. Gerekçe: Ertan istedi (15.12.2026, devamsızlık mektubu ve
  dilekçedeki devamsızlık bölümü, yönetmelik md. 36/5-a "durumları yazılı olarak velilerine bildirilir"). Kasaya yalnız numara ve sayılar
  (`yillar[yıl].devamsizlik.ogrenciler[no]` = dönemler, toplamlar, başarısız işareti, raporun günü); rapordaki ad yalnız eşleştirmede okunur,
  yazılmaz; programdaki listede olmayan öğrencinin sayıları alınmaz.
- Ölçü (Disiplin'den, Ertan: "gizliliği fazla ciddiye alıyorsun, çok kasma"): kullanıcıya fazladan adım getiren güvenlik önlemi eklenmez.
  Otomatik kilit varsayılan 30 dk (günde 20 dilekçe yazan idareci için; Ayarlar'dan kapatılabilir).
- Yazdırılan PDF'ler (dilekçe, öğrenci belgesi, CSV) `Belgeler/<yıl>/` klasöründe **şifresiz** durur (yazdırmak için; Ayarlar'dan silinir).

## Yapı
- `uygulama/`: `ana.py` (Api, pencere, tarayıcı kipi; veri modeli üstte), `kasa.py`, `gelistirici.py`, `yerel.py` (bu bilgisayarın ayarları,
  kasanın yeri `%LOCALAPPDATA%\LOGOS Veli İzin` / `~/Library/Application Support/LOGOS Veli İzin`, `gunluk.txt`), `surum.py` (tek sürüm
  kaynağı), `veri.py` (veri dosyalarının kökü; PyInstaller'da `_MEIPASS`), `isgunu.py` (iş günü ve okul günü; `veri/tatiller.json`: resmî
  tatiller, MEB ara tatilleri; okulun kapalı günleri Ayarlar'dan), `eokul.py` (e-Okul PDF'leri; pdfplumber, 4 blok / sayfa, fotoğraf kırpma
  `FOTO_*` ölçüleri iki gerçek PDF'te ölçüldü), `ogrenci.py` (arama Türkçe harfsiz, veli adayları, elle ekleme denetimi), `izin.py` (dilekçe:
  günler, gruplar, cümle, uyarılar, denetim), `belge.py` (ReportLab: dilekçe PDF'i, öğrenci belgesi e-Okul düzeninde, yazdırma),
  `istatistik.py`, `devamsizlik.py` (e-Okul devamsızlık raporu, sınırlar, durum, mektup metinleri; mektubun PDF'i `belge.mektup`), `arayuz.html` (tek dosya; LOGOS teması; marka görseli gömülü), `fontlar/` (Liberation Sans, OFL).
- `veri/tatiller.json` (Disiplin'den kopya; aynı dosya, yıl başına güncellenir).
- `sinama/`: `kasa_sina`, `eokul_sina`, `izin_sina`, `api_sina`, `devamsizlik_sina` (unittest), `ui_duman.py` (Playwright, tarayıcı kipi, bütün akış), `ui_mektup.py` (devamsızlık mektubu),
  `eokul_ornek.py` (uydurma PDF'ler), `ui_ortak.py`. Her değişiklikten sonra koşulur (`sinama/README.md`).
- `raporlar/`: `SURUM_1_0.md` (yol haritası ve sıra), `DENEYLER.md`, oturum raporları.
- `paket/` (Disiplin'in kalıbı): `veli_izin.spec` (PyInstaller tek dosya `LOGOS-Veli-Izin.exe`; Windows'ta açılış görseli; **pypdfium2 pakette
  kalır**: fotoğraf kırpma sayfayı resme çevirir, Disiplin onu atıyordu), `derle.py` (derle + duman + `dist/dagitim/` + Inno Setup ile
  `LOGOS-Veli-Izin-kurulum.exe`), `duman.py` (paketin içinde bütün akış, tarayıcı kipinde; `--pencere`: WebView2 penceresi Python'a bağlanıyor mu,
  ikinci açılış çıkıyor mu; uygulamadaki kanca `ana._pencere_sinamasi`, yalnız `LV_PENCERE_SINA` varken), `kurulum.iss` (kullanıcı başına
  `%LOCALAPPDATA%\Programs\LOGOS Veli İzin`; kaldırınca kasa silinmez), `SURUM_NOTU.md` (sürüm notu; her sürümde en üste).
  GitHub derlemesi `.github/workflows/paket.yml`: `paket` dalına itince Windows'ta sınama + derleme + kur / aç / kaldır, çıktı artifact;
  `yayin` dalı ayrıca bu depoda sürüm açar (`LOGOS-Veli-Izin-kurulum.exe`, `LOGOS-Veli-Izin-windows.exe`). Bulut oturumu Actions sayfasını
  göremez; sonucu commit'in check-run'larından ve Releases'ten izler.

## Teknik notlar
- Kasadaki veri `{okul, ayarlar, okul_logo, yil, yillar {yıl: {ogrenciler, siniflar, izinler, belgeler, sayac {izin, belge, mektup}, eokul,
  devamsizlik {rapor, ogrenciler {no: {donemler, toplam {sistem, karne}, basarisiz, tarih, saat}}}, mektuplar}}, guvenlik, meta}`.
  Öğrenci: `{no, ad, baba, anne, dogum, dogum_yeri, cinsiyet, velisi_kim, veli, sinif (şube anahtarı '9/A SAĞLIK HİZMETLERİ'), durum
  aktif|ayrildi, kaynak eokul|elle|eokul+elle, tc, foto (data URL)|None, foto_donus, veli_elle, dal, not_}`. Dilekçe: `{id, no, no_metni
  '2026-27/0001', tarih, ogrenci_no, ogrenci (o günkü kopya), veli {ad, yakinlik, yakinlik_aciklama, tc, tel, kayitli}, gunler {ISO: tam|once|
  sonra}, toplam, neden_kodu, neden, yon geriye|ileriye|karisik|bugun, devamsizlik}`.
- Öğretim yılı takvimden (1 Eylül); etkin yıl kasada `yil` (yeni yıl açılınca eski yıl Kayıtlar / İstatistik'te seçilerek okunur).
- Dilekçe cümlesi Ayarlar'dan değişir; yer tutucular `{NEDEN} {TARIHLER} {TOPLAM} {OGRENCI} {SINIF} {NO}`, `{TARIHLER}` zorunlu.
- Uyarılar kaydı engellemez (aynı güne önceki dilekçe, 5 iş günü geçmiş özür beyanı, devamsızlık sınırı): `izin_kaydet` önce `uyari_gerek`
  döner, arayüz sorar, `uyarilari_gordum` ile kaydeder. Engelleyen hata `{hata, alan}`; arayüz alanı kırmızı yapar.
- Takvimde okul günü olmayan gün seçilemez (hafta sonu, resmî tatil, ara tatil, yaz, okulun kapalı günleri); Shift ile aralık.
- Yazdırma (Ertan 04.11.2026: "yazdırıyor ama kağıt A4 yatay çıkıyor"; Ayarlar'daki "Önce PDF açılsın"ı denedi, "işime yaradı, varsayılan
  bu gelmeli"): `ayarlar.yazdirma` **'ac' varsayılan** (PDF sistemin okuyucusunda açılır, yazıcı / yön / kopya orada) | 'yazici' (`belge.yazdir`:
  Windows'ta `os.startfile(yol, 'print')`, Mac'te `lp`; yazıcının kendi ayarlarıyla, okulda yatay çıktı; olmazsa PDF açılır). 1.0.0'ın kasası
  'yazici' yazmıştı: `_acildi` bir kez 'ac'a çevirir (`meta.yazdirma_goc`), sonra kullanıcının seçtiği kalır. Uygulamanın içinde önizleme
  (300 dpi resim + window.print, @page A4 dikey) denendi, ana koda girmedi: `deneme/onizleme` dalı, D8. Okulda denendi (04.11): doğrudan
  yazdırma çalışıyor, kağıt yatay. Sınamada `LV_SINAMA=1` hiçbir program açmaz.
- Arayüz kuralları Disiplin'deki gibi: `alert/confirm/prompt` yok (kendi `modal`), kaydeden düğmeler `birKez`, gecikmeli odak yok, pywebview
  Api'de durum `_ad` biçiminde, kilitliyken `{hata, kilit: true}` → kilit ekranı. `onclick` içinde tek tırnak + `esc` (çift tırnak JSON
  özniteliği bozuyordu, ui_duman ile bulundu).
- Tarayıcı kipinde `dosya_sec` `{tarayici: true}` döner, arayüz yol kutusu açar (sınamalar yolu elle yazar).
- Sınamalarda tarih: `izin_sina` Kasım 2026'ya sabit; `api_sina` / `ui_duman` bugünden geriye okul günü bulur (`okul_gunleri`). Gün
  `LV_BUGUN` / `LV_BUGUN_DOSYASI` ile değiştirilebilir (yalnız yıl ve istatistik için).
- **Aynı harfli şubeler** (Ertan 09.12.2026: "bazı okullarda birden fazla A şubesi olabiliyor; biri AMP, öteki sınavlı ATP"; Disiplin 1.7.3'teki
  kural): 1.0.x iki 9/A'yı tek anahtara (`9/A MUHASEBE VE FİNANSMAN`) koyuyor, ikinci listeyi yazınca ilkinin öğrencilerini sessizce 'ayrıldı'
  yapıyordu (aramada çıkmıyorlardı; D9). Başlıkta alanın sonundaki ayraç ("… ALANI (SINAVLI)") dal değil ek (`baslik_coz` → `ek`); alanı saran
  ayraç (sınıf listesi yazımı) atılır (`_dis_ayrac`). Anahtar `sinif_anahtari`: şube + alan + " (EK)" (eki olmayan şubenin anahtarı 1.0.x'teki
  gibi); alanı ve eki aynı, yalnız programı farklı şubeler `program_ayir` ile " (ATP)" alır (`program_ayirt`), aynı aktarmada da kasadakiyle de.
  `birlestir(mevcut, raporlar, mevcut_siniflar=)`: kasadaki 1.0.x kaydı önce bugünkü biçime (`_eski_bicim`), anahtarı değişen şube
  `ozet['kaldir']`; `eokul_aktar` önce onları siler, sonra yazar, öğrencisi ve dilekçesi kalmayan şubeyi de siler (şubeler yalnız e-Okul'dan
  gelir). Ad tek kuraldan, Python'da: ekranda `sube_kisa` ("9A-MF (sınavlı)", "10B-BT (ATP)"; kasada `kisa`), dilekçede `sinif_metni`
  ("10/B (ATP)") + `alan_metni` ("Muhasebe ve Finansman (sınavlı)"); öğrenci belgesi e-Okul yazımıyla ("ATP - 10. Sınıf / B Şubesi", "… ALANI
  (SINAVLI)"). Arayüz adları `_ogr_paket`'ten (`sinif_ad`, `alan_metni`, `sinif_kisa`) alır, kendisi kurmaz. Sınama `eokul_sina.AyniHarfSina`,
  `api_sina.AyniHarfApi`; uydurma PDF'ler `eokul_ornek.ayni_harf`.
- **Kart dili** (09.12.2026, Ertan: "Disiplin'de yaptığımızın aynısı"): `kartSusle()` her `.kart > h3:first-child`'a başlığına göre (`KART_TEMA`
  [desen, simge, renk]) `tk` + `c-<renk>` ve başlığın başına `span.rz` simge koyar (MutationObserver; yeniden çizilen kart yeniden süslenir).
  Simgeler `SIMGE` (`simge(ad)`), renk adları LOGOS'takilerle aynı. Yeni kart başlığı eklenince `KART_TEMA`'ya satır. Sayı kutuları
  `sayiKutu(renk, simge, etiket, sayı, alt)`. Dilekçe ekranında arama kartının altında bugün / bu ay / bu yıl (`#dkSayilar`, `izinler`'den).
  Alt eylem çubuğu iki satır (özet; düğmeler), eksik alan uyarısı ayrı satırda (`#dkUyari`). Bildirimler sağ altta.
- **Devamsızlık bölümü hep açık** (Ertan 09.12.2026: "görünür yap"): `details` değil `div.ek.dev-kutu` (sarı kutu); boş bırakılırsa dilekçeye
  yine girmez.
- Çalıştırma: `python -m uygulama.ana` (pencere), `python -m uygulama.ana --tarayici 8767` (tarayıcı).
- Sınama: `python -W ignore -m unittest sinama.kasa_sina sinama.eokul_sina sinama.izin_sina sinama.api_sina sinama.devamsizlik_sina -v`, arayüz
  `python sinama/ui_duman.py [ekran_klasoru]` ve `python sinama/ui_mektup.py [ekran_klasoru]`.
