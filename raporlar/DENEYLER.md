# Deneyler

Tarih, komut, süre, sonuç, öğrenilen. Gerçek veriyle yapılanlar yalnız sayılarla yazılır (ad yok).

## D1 - 03.11.2026 - e-Okul Genel Öğrenci Listesi'nin düzeni (bulut, iki gerçek PDF)
- Komut: pdfplumber ile kelimeler ve dikdörtgenler; Node'da pdf.js denemesi (canvas çizimi `CanvasFillRule` hatasıyla düştü, bırakıldı).
- Sonuç: sayfada 4 blok, her blok çerçeveli (genişlik > 400 pt, yükseklik ~155 pt), blok "Baba Adı" satırıyla başlar; solda fotoğraf
  (x 30,8-127,5 pt; üstten blok + 3,5 pt; 124,8 pt yüksek), altında ad soyad (uzun ad kelime ortasından bölünebiliyor) ve okul no; sağda iki
  sütun "Etiket : değer" (':' bazen değere yapışık). Başlık: "AMP - 9. Sınıf / A Şubesi SAĞLIK HİZMETLERİ ALANI 2026-2027 I. Dönem".
- İki gerçek PDF: 50 + 24 öğrenci, hepsi okundu, uyarı yok; fotoğraflar kırpıldı (JPEG ~10 KB, en uzun kenar 300 px). Bazı fotoğraflar
  e-Okul'da yatık: öğrenci penceresine "Döndür" kondu (`foto_donus`).
- Öğrenilen: "Veli Adı Soyadı" kayıtlı velinin adı; 74 öğrencinin 14'ünde veli soyadı öğrencininkinden farklı → veli çipleri kayıtlı veliyi
  önce gösterir, "anne + öğrenci soyadı" türetmesi yalnız kayıtlı veli o yakınlık değilse.

## D2 - 03.11.2026 - Uydurma PDF üretici (sinama/eokul_ornek.py)
- Komut: `python -m sinama.eokul_ornek /tmp/lv_ornek` (ReportLab; 9A 10, 10B 8, 11C 6 öğrenci, kimlik listesi 20).
- Sonuç: `eokul.oku` üçünü de 'genel', kimlik listesini 'kimlik' tanıdı; bütün alanlar beklenenle aynı; boş bırakılan fotoğraf None.
- Öğrenilen: gerçek düzeni taklit için çerçeve dikdörtgeni şart (`_bloklar` önce dikdörtgenlere bakıyor).

## D12 - 15.12.2026 - İkinci yayin itişi ilk sürümü yakalayamadı
- `yayin`'e 54b3301 itildi (21:04); site görsellerini üretirken mektupta "T.C. kimlik no -" görüldü (telefon yazılmış, kimlik no boş), düzeltme
  `yayin`'e yeniden itildi. İş akışında `cancel-in-progress` var, ama ilk koşu sürümü itişten 7 saniye önce açmıştı (18:04:27 / 18:04:34 UTC):
  v1.2.0 düzeltmesiz yayınlandı, ikinci koşu "v1.2.0 zaten yayınlandı" diye durdu. Çözüm: 1.2.1 (21:10, iki paket).
- Öğrenilen: `yayin`'e düzeltme itmeden önce `gh api …/releases` bakılır; sürüm açıldıysa numara artar. Sürümü bu oturum değiştiremez / silemez.
- Search Console (15.12): /veli-izin "Taranan, şu anda dizine eklenmiş değil" (son tarama 7 Kasım); dizine ekleme yeniden istendi.

## D11 - 15.12.2026 - e-Okul "Öğrenci Devamsızlık Toplamları" (OOK08001R010) ve devamsızlık mektubu
- Komut: pdfplumber ile kelimeler (x_tolerance 1.5), satırlar 3 pt tölerans; gerçek PDF yalnız bulutta, depo dışında (`/home/claude/gizli_dev`), sonuçlar
  yalnız sayıyla. `uygulama/devamsizlik.py` (`dosya_oku`) 42 sayfayı 1,2 sn'de okudu.
- Düzen: başlıkta "2026-2027 Öğretim Yılı AMP - 9. Sınıf / B Şubesi (HASTA VE YAŞLI HİZMETLERİ ALANI)" (yıl başta, alan ayraç içinde: genel
  listeden farklı; `baslik_coz`'a çevrilip aynı şube anahtarı kurulur). Sütun başlıkları: NUMARASI x49, ADI x93, DÖNEMİ x284; "Sisteme Kayıt
  Edilen" ÖZÜRSÜZ / ÖZÜRLÜ / TOPLAM (sağ kenar 341 / 379 / 412) ve "*Başarı Durumunu Etkileyen (Karne)" (475 / 513 / 555); sayılar sağa yaslı,
  sağ kenarı başlığınkinden en çok 5 pt uzakta. I. dönem satırında virgüllü ("57,5"), Toplamlar satırında noktalı ("57.5") sayı. Sınırı
  aşanda Toplamlar satırının solunda "* Devamsızlıktan Başarısız". Altbilgi "15/12/2026 20:20:58 4" (raporun alındığı an). Öğrenci satırları
  sayfa sonunda bölünebiliyor (bir öğrencinin I. dönemi bir sayfada, Toplamlar'ı ötekinde).
- Sonuç: 651 öğrenci, 26 şube, hepsinde I. dönem; 17 "başarısız" işaretli (işaret ile karne toplamı > 30 ya da özürsüz > 10 bire bir tutuyor);
  339 öğrencide karnedeki özürlü sistemdekinden az (özürsüz hep aynı). Dönemlerin toplamı Toplamlar satırını tutuyor; okunamayan satır yok.
- Mektup: KeepInFrame'in küçültmesi sabit genişlikli tabloları yazıdan dar bırakıyordu (tablo %87, yazı %100). Çözüm: yazı ve boşluklar bir
  katsayıyla (k) kurulur, sayfaya sığana kadar k 0,03 adımla küçülür (`_sigdir`, en çok %22); KeepInFrame yalnız son çare. En uzun mektup
  (iki dönem, T.C., telefon, adres, sistem notu) k = 0,97'de sığdı. Siyah beyaz: yazı renklerinin parlaklığı ≤ 0,35 (`devamsizlik_sina` ölçer).
- mevzuat.gov.tr'ye bulutun ağından ulaşılamadı (zaman aşımı); metin Ertan'ın Mac'indeki bağlantıyla indirildi (md. 35, 36; 705 KB HTML).
- Öğrenilen: önizleme gerçek PDF'in pypdfium2 görüntüsü (bellekte, diske yazılmaz; ~0,05 sn): kağıttaki ile ekrandaki birebir aynı.

## D9 - 09.12.2026 - Aynı harfli şubeler karışıyordu (uydurma okul; Ertan: "biri AMP, öteki sınavlı ATP")
- Bulgu: Ertan'ın arkadaşı Veli İzin'in bu okulun PDF'lerini okuduğunu söylemişti (LOGOS Disiplin 1.7.2 aynı okulun sınıf listesini hiç
  okuyamıyordu, Disiplin D40). Okuma doğru, birleştirme yanlış: `python3 - <<…eokul_ornek + E.birlestir…` (1 sn) iki 9/A (AMP "MUHASEBE VE
  FİNANSMAN ALANI", ATP "… ALANI (SINAVLI)") tek anahtara (`9/A MUHASEBE VE FİNANSMAN`) düştü; ikinci listenin yazılması ilkinin 8 öğrencisini
  'ayrıldı' yaptı (16 öğrenciden 8'i aktif). Uyarı çıkmadı (onay eşiği 10 ayrılan), ve arama 'ayrıldı' öğrencileri göstermediği için o şubenin
  öğrencileri dilekçe ekranında bulunamıyordu. "(SINAVLI)" dal sanılıyordu (`dal: '(SINAVLI)'`); alan ayraç içinde yazılırsa alan
  "(MUHASEBE VE FİNANSMAN" oluyordu.
- Düzeltme: alanın eki ayrı (`ek`), anahtara girer; yalnız programı farklı şubeler programla ayrılır (aynı aktarmada ve ayrı günlerdeki
  aktarmalarda); 1.0.x'in yazdığı karışık kayıt yeniden aktarmada bugünkü biçime geçer. Sınama: `eokul_sina.AyniHarfSina` (6),
  `api_sina.AyniHarfApi` (kasaya yazma, eski şubenin silinmesi, elle fotoğraf, dilekçede "10/B (ATP)").
- Öğrenilen: okumanın doğru çıkması yetmez; her rapor kendi başına doğruyken iki raporun birleşmesi bozulabiliyor. Sınama birleştirmeyi de
  kapsamalı (eskisi yalnız farklı harfli şubelerle sınıyordu).

## D10 - 09.12.2026 - Görsel tarama (ui_duman ekran görüntüleri, 1360 × 860)
- Bulunanlar: bildirimler ekranın ortasında üst üste yığılıp alt çubuktaki "Kaydet ve yazdır"ı örtüyordu; yan yana kartların ikincisi ve
  üçüncüsü 12 px aşağıdaydı (`.kart + .kart { margin-top }` ızgarada da işliyordu); "ayrılanları da göster" kutusu yazısından ~90 px uzaktı
  (`.araclar input { min-width:160px }` onay kutusuna da uyuyordu); alt çubukta "Gün seçilmedi · Takvimden en az bir izin günü seçin." dar
  sütunda beş satıra kırılıyordu.
- Düzeltme: bildirimler sağ altta; ızgaradaki kartlara üst boşluk yok; onay kutusu 18 px; alt çubuk iki satır (özet; düğmeler), eksik bilgi
  uyarısı kendi satırında. Kart dili Disiplin'den (renk şeridi, simge), sayı kutuları simgeli, dilekçe ekranında bugün / bu ay / bu yıl.
- Öğrenilen: Playwright'ın hızı bildirimleri biriktiriyor; gerçek kullanımda da art arda üç işlemde aynı yığılma oluyor, ortada durmamalı.

## D8 - 04.11.2026 - Yazdırma: kağıt yatay çıkıyor (Ertan'ın okulu)
- Bulgu (Ertan 09:53): "Kaydet ve yazdır" dilekçeyi ve öğrenci belgesini doğrudan yazıcıya gönderiyor, kağıt **A4 yatay** çıkıyor. PDF A4 dikey
  (ReportLab `pagesize=A4`); `os.startfile(yol, 'print')` PDF'i okuyucunun "Yazdır" eylemine veriyor, okuyucu yazıcının varsayılan ayarıyla
  basıyor: yön ve yazıcı seçimi görünmüyor.
- Denenen (`deneme/onizleme` dalı, ana koda girmedi): uygulamanın içinde önizleme. Sayfalar pypdfium2 ile 300 dpi PNG (~0,1 sn, ~500 KB),
  "Yazdır" `window.print()` ile sistemin yazıcı penceresi, `@page { size: A4 portrait; margin: 0 }`; Chromium'da yazdırma görünümü tek sayfa
  A4 dikey. WebView2'de `window.print()`in yazıcı penceresini açtığı denenmedi.
- Karar (Ertan 10:01): Ayarlar'daki "Önce PDF açılsın" işine yaradı; **varsayılan o**. Okuyucunun Yazdır penceresinde yazıcı, yön, kopya görünüyor.
- Öğrenilen: doğrudan yazdırma okulun yazıcısına ve PDF okuyucusuna bağlı; varsayılan, kullanıcının yazıcı penceresini gördüğü yol olmalı.
- 1.0.1'in ilk derlemesi (3ac2e4b) paketin duman sınamasında durdu, sürüm açılmadı: `paket/duman.py` yazdırmanın 'sinama' (yazıcı yolu)
  dönmesini bekliyordu. Artık varsayılanın 'acildi' olduğunu ve doğrudan yazdırma seçeneğini ayrı ayrı sınıyor. Kaynaktan da koşulabiliyor:
  `python paket/duman.py <python -m uygulama.ana'yı açan betik>` (TAMAM, 04.11). Ders: varsayılan değişince paketin sınamasına da bakılır.

## D7 - 03.11.2026 - Site görselleri ve iki arayüz hatası (deneyler/site_ekran.py)
- Komut: `python3 -W ignore deneyler/site_ekran.py ../logos/site` (uydurma okul, 33 dilekçe, 5 belge; ~1,5 dk).
- Görseller iki gerçek hatayı gösterdi: (1) ilk açılışta boş kâğıdın anteti "T.C. / Müdürlüğüne" (kâğıt kilit ekranının arkasında okul
  bilgisi gelmeden çiziliyordu); (2) logo gelene kadar kırık resim simgesi, boş kâğıtta logo hiç gelmiyordu. Düzeltildi.
- İkinci düzeltmenin ilk hâli kilitliyken de logo istiyordu: cevap `{kilit: true}` kilit ekranını yeniden çizip yanlış şifre iletisini
  siliyordu. `ui_duman` yakaladı (yanlış şifre adımı 30 sn'de düştü); logo artık kilitliyken istenmez, hatalı cevap boş diye saklanmaz.
- Öğrenilen: `ui_duman`'a yeniden yükleme adımı eklendi (kilitle, yenile, aç, başlık okulun adıyla mı); yalnız oturumdaki önceki çizim yüzünden
  ilk denetim hatayı görmüyordu. Düzeltmesiz koşuda yeni adım düşüyor. Chromium'un tarih kutusu `--lang=tr-TR` olmadan ABD düzeninde.
  Görüntüdeki kimlik numarası gerçek bir kişiyle çakışabilir (uydurma numaraların denetim hanesi doğru): görsellerde 10000000146.

## D6 - 03.11.2026 - Bir kez çıkan sınama başarısızlığı
- Birim sınamaları 1.0.0 değişikliklerinden hemen sonra bir kez "FAILED (failures=1)" verdi (çıktı kaydedilmemişti); ardından 9 koşuda hep geçti.
- Hangisi olduğu bilinmiyor. Aday: `kasa_sina.test_sure` (açma süresi < 5 sn, yük altında). Bir daha çıkarsa çıktı `/tmp/birim_*.txt`'ye alınır.

## D5 - 03.11.2026 - İlk Windows derlemesi (GitHub, windows-latest)
- Sonuç: derleme ve paketin duman sınaması (pencere dahil) geçti: `LOGOS-Veli-Izin.exe` 27,8 MB, kurulum 29,4 MB (ikisi de sohbete
  gönderilebilir, sınır 30 MiB). "Kurulum paketini sına" adımı düştü; Actions günlüğü buluttan okunamıyor, yalnız "exit code 1".
- Tahmin: duman sınaması paketi `kill()` ile kapatıyordu; Windows'ta tek dosyalı exe alt süreç açar, alttaki exe'yi tutar, kaldırıcı
  silemez. Düzeltme: `taskkill /F /T` (süreç ağacı); adım üçe bölündü, her hata `::error` açıklaması olarak görünür; kurulum klasörü yolu
  (Türkçe İ) betikte yazılmaz, kaldırma kaydından (`InstallLocation`) okunur.

## D4 - 03.11.2026 - Linux deneme paketi (bulut)
- Komut: `python3 paket/derle.py --kurulum-yok` (PyInstaller 6, Python 3.13; ~1,5 dk).
- Sonuç: `LOGOS-Veli-Izin-linux` 36,6 MB; duman sınamasının 29 denetimi geçti (fotoğraf kırpma pakette, logo PDF'te, kasada açık veri yok).
- Öğrenilen: Disiplin'in spec'i pypdfium2'yi atıyordu; burada fotoğraf için gerekli, kaldı (Windows exe'si Disiplin'inkinden ~5 MB büyük olabilir).

## D3 - 03.11.2026 - Arayüz dumanı (Playwright, tarayıcı kipi)
- Komut: `python sinama/ui_duman.py /tmp/lv_ekran` (~25 sn).
- Bulunan hatalar: `onclick="f(${JSON.stringify(no)})"` çift tırnak özniteliği bozuyordu (satır tıklaması çalışmıyordu) → tek tırnak + esc;
  `text=Kasaya yaz` seçicisi "Kasaya yazılacak" metnine de uyuyordu → `button:has-text`; veli çipi seçilince takvim yeniden çizilip tıklama
  kayboluyordu → veli ve neden kendi parçasını çizer (`veliCiz`, `nedenCiz`); sayfa kayınca önizleme görünmüyordu → kağıt yapışkan (sticky)
  ve yüksekliğe göre ölçekli; kayıt araması "teyzesi"ni bulmuyordu → yakınlık da aranır; dilekçe cümlesinde `{TARIHLER}` zorunlu kılındı.
- Öğrenilen: headless Chromium'da toast zamanlayıcıları gecikebiliyor → toast ömrü CSS animasyonuyla, en çok 3 toast.
