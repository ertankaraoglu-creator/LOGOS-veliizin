# LOGOS Veli İzin 1.0 yol haritası

Kapsam Ertan'ın (03.11.2026), sıra Claude'un; gerekçeler "Sıra" bölümünde.

## 0.1.0 iskelet (03.11.2026, bulutta yazıldı) - bitti
- Şifreli kasa, geliştiriciden kurtarma, yerel ayarlar, iş günü (Disiplin'den).
- e-Okul Genel Öğrenci Listesi ve Kimlik Bilgili Liste okuma (pdfplumber), fotoğraf isteğe bağlı, birleştirme.
- Dilekçe: öğrenci arama, veli adayları ("Diğer" kişi), takvim (okul günleri, yarım gün), neden, devamsızlık, canlı önizleme, uyarılar,
  kayıt no, PDF, yazdırma; Kayıtlar; öğrenci belgesi (e-Okul düzeni, eksik alanlar); İstatistik ve CSV; Ayarlar; yeni yıl; kilit.
- Sınamalar: kasa, e-Okul, izin, Api, arayüz dumanı.

## 0.1.1 (03.11.2026 akşam) - bitti
- Devamsızlık durumu dilekçede ayrı bölüm ("devamsızlık mektubu gibi"): dilekçe tarihi itibarıyla, bu izinle birlikte toplam, sınırlar ve kalan
  süre, velinin "öğrendim" cümlesi; son dilekçedeki sayılar önerilir.
- Okul logosu Ayarlar'da önizlemeli; dilekçenin sol üstünde.

## 0.1.1 paket (03.11.2026, 20:39 Ertan: "yayınlayalım, yanımdaki PC ile deneyeceğim")
- `paket/` ve GitHub derlemesi (Disiplin'in kalıbı); Linux'ta deneme derlemesi duman sınamasından geçti (D4). Windows paketi `yayin` dalıyla.
- Windows: v0.1.1 yayınlandı (GitHub Releases; ikinci derlemede bütün sınamalar geçti, D5). Ertan'ın PC'sinde deneme sırada.

## 1.0.0 (03.11.2026, Ertan 21:11: "sürümü 1.0.0 yaparak yayınlayalım")
- Ertan 0.1.1'i yanındaki PC'de inceledi ("güzel görünüyor"). İki düzeltme: açılış görselinde "LOGOS Disiplin" yazıyordu (yeni görsel,
  `acilis_uret.py`); fareyle üstüne gelince kutucuklar öne çıkıp maviye döner. Sürüm 1.0.0; aşağıdaki sıra 1.x'e kalır.

## 1.1.0 (09.12.2026, Ertan 14:05-14:14: "Disiplin'de yaptığımızın aynısını veli izin için de")
- Aynı harfli şubeler (AMP 9/A ve sınavlı ATP 9/A) ayrı: 1.0.x ikisini tek şubeye karıştırıp birinin öğrencilerini "ayrıldı" yapıyordu (D9).
- Fotoğraflar her aktarmada alınır, seçenek yok (Ertan 14:09). Devamsızlık bölümü hep açık (Ertan 14:14).
- Görünüm Ders Dağıtım / Disiplin kart diline geçti; görsel taramadaki dört kusur düzeldi (D10).

## 1.2.0 ve 1.2.1 (15.12.2026, Ertan 20:27-20:43: "sol tarafta bir devamsızlık mektubu sekmesi"; 21:01 "görselleri de ekleyelim sitemize..yayına alalım")
- Yayın: v1.2.0 (21:04, `54b3301`) ve v1.2.1 (21:10, `9dc42a0`: mektupta yalnız telefon yazılınca boş kimlik no alanına "-" basılıyordu; D12). Site
  /veli-izin'de "Devamsızlık mektubu" bölümü, üç görsel, kağıt örneği, sorular (LOGOS `e2a4c61`); IndexNow, Search Console'da dizine ekleme istendi.
- e-Okul "Öğrenci Devamsızlık Toplamları" (OOK08001R010, Tümü) PDF'i okunur (`uygulama/devamsizlik.py`; gerçek raporda 42 sayfa, 26 şube, 651
  öğrenci, 17 başarısız: hepsi okundu, uyarı yok; D11). Kullanılan sayı "başarı durumunu etkileyen (karne)" sütunu (Ertan: "karne durumunu
  etkileyen kısım önemli"); sisteme kayıtlı farklıysa mektupta not.
- Devamsızlık mektubu: tek A4 (Ertan 20:32 "tek A4'te işi bitirmeliyiz"; uzun mektupta yazı küçülür, `belge._sigdir`), resmî ama özenli
  (20:31), müdür yardımcısı imzası, veli adı / yakınlık / isteğe bağlı T.C., telefon, adres; "okudum, anladım"; imzalandığı tarih (20:27).
  Siyah beyaz yazıcıda yazılar koyu (20:43; sınama `devamsizlik_sina` yazı renklerinin parlaklığını ölçer).
- Yönetmelik metni mevzuat.gov.tr'deki güncel hâlden (md. 35, 36; 15.12.2026'da okundu): sınırlar md. 36/5-a ve özel durumlar 36/5-b.
- Liste (sınırı aşan / yaklaşan), toplu mektup, Kayıtlar'da mektuplar; dilekçede e-Okul sayıları kendiliğinden (Ertan 20:29 "bu bilgi izin
  dilekçesi hazırlanırken de kullanılabilir").

## Sıra
1. **Okulda deneme (Ertan)**: gerçek PDF'lerle aktarma, bir günün dilekçeleri, yazıcıya doğrudan gönderme (Windows'ta `startfile(... 'print')`
   okulun PDF okuyucusuna bağlı; olmazsa "önce PDF açılsın" ayarı). Bulguları `raporlar/DENEYLER.md`'ye.
   Gerekçe: dilekçe akışı günde 20 kez işleyecek; yazdırma yolu ve gerçek PDF düzeni ancak okulda görülür.
2. **Site rehber sayfası** (Ertan 03.11.2026 22:14: "hatırlatırsan yaparız"; okul denemesinden sonra, Claude hatırlatır): dersdagitim.com'da
   "veli izin dilekçesi örneği" sayfası: ücretsiz boş dilekçe formu (PDF), yönetmeliğin 36. maddesinin sade anlatımı, özür beyanı ile
   izin isteğinin farkı; Disiplin'in rehber sayfalarının düzeninde (`../LOGOS/site/disiplin-kurulu-evraklari.html`). Gerekçe: okullarda
   aranan "veli izin dilekçesi örneği / PDF / Word"; arayan idareci önce o sayfaya, oradan programa gelir.
3. **Paketleme** (`paket/`): `veli_izin.spec`, `derle.py`, `duman.py`, `kurulum.iss`, GitHub derlemesi (`paket` dalı) - Disiplin'in
   kalıbıyla. Gerekçe: Ertan'ın eski PC'de ve okulda denemesi için exe gerek.
4. **Öğrenci belgesi düzeni** gerçek belgeyle yan yana karşılaştırma (Ertan'ın örneği); müdür / müdür yardımcısı imza satırları, burslu / yatılı,
   program adı; e-Okul'daki belge numarası biçimi.
5. Dilekçe ince ayar: dilekçe cümlesinin okuldan okula farkı (Ayarlar'daki kalıp yeter mi), onay kutusu metni, logo yeri.
6. İstatistik: sene sonu PDF raporu (Disiplin'deki `yil_sonu` gibi), aylık grafikler.
9. Devamsızlık mektubu gerçek raporla okulda deneme: II. dönem satırları (rapor şu an yalnız I. dönemi taşıyor), nakil gelen öğrenci.
7. Hakkında › açık kaynak listesi (Disiplin'deki `acik_kaynak.py`), sürüm notları, kurulumda `AppCopyright`.
8. Mac paketi.

## Cevaplanan sorular (Ertan 03.11.2026, 20:03)
- Öğrenci belgesinin numarası yok: belgeye numara yazılmaz (Kayıtlar'daki "Sıra" yalnız LOGOS'un kendi listesi).
- Dilekçe tek nüsha basılır.
- Yarım gün e-Okul'a 0,5 gün işlenir: istatistik ve CSV böyle sayıyor (`izin.gun_degeri`).
- Öğrenci belgesinin altında program adı yazmaz (kaldırıldı).
- Dilekçede yakınlık iyelik ekiyle: "öğrencinin annesi / babası / vasisi" (`izin.yakinlik_metni`; Diğer'de "teyze" → "teyzesi").
- Dilekçenin sağ altındaki "LOGOS Veli İzin · tarih saat" kalır; sol alttaki kayıt numarası varsayılan olarak açık, Ayarlar'dan kapatılabilir (20:08).

## Açık sorular (Ertan'a)
- Kimlik numarası olmayan okullar (kimlik listesi yüklenmezse) için öğrenci belgesinde elle doldurma yeter mi?
