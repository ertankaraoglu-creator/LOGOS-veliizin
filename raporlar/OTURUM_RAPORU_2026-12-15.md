# Oturum raporu - 15.12.2026 (akşam, bulut)

## İstek (Ertan 20:27-20:43)
"Sol tarafta bir devamsızlık mektubu sekmesi": e-Okul'un OOK08001R010 Öğrenci Devamsızlık Toplamları raporu (Tümü, PDF) programa verilir,
bütün öğrencilerin devamsızlığı gelir; karneyi etkileyen kısım önemli. Mektupta özürlü / özürsüz / toplam devamsızlık, yönetmeliğe uygun
bilgilendirme, velinin "okudum, anladım" imzası ve imzalandığı tarih. Ek istekler: bu bilgi dilekçede de kullanılsın (20:29); çıktı havalı
ama resmî, müdür yardımcısı bilgisi, veli adı, gerekirse T.C., telefon, adres, yakınlık (20:31); tek A4 (20:32); siyah beyaz yazıcıda
renkli yazılar silik çıkmasın (20:43).

## Yapılanlar
- `uygulama/devamsizlik.py`: rapor okuyucu (gerçek raporda 651 öğrenci / 26 şube, hepsi okundu; D11), eşleştirme (numara + ad), sınırlar
  (md. 36/5-a, özel durumlar 36/5-b), durum, mektup metinleri. `eokul.tur_bul` raporu tanır (Öğrenciler sayfası "Devamsızlık mektubu
  sayfasından aktarılır" der).
- `belge.mektup`: tek A4, katsayıyla sığdırma, siyah beyaza uygun renkler; `belge.pdf_resmi` önizleme (pypdfium2).
- Api: `devamsizlik_oku` / `_aktar` / `_listesi`, `mektup_onizle` / `_kaydet` / `_toplu` / `mektuplar` / `mektup` / `mektup_yazdir` / `mektup_sil`;
  öğrenci paketinde `eokul_devamsizlik`, `devam_durumu`; dilekçe uyarıları öğrencinin sınırıyla.
- Arayüz: kenar çubuğunda "Devamsızlık mektubu" (sınırdaki öğrenci sayısı rozeti), rapor kartı, liste + toplu mektup, veli ve mektup
  kartları, canlı önizleme; Kayıtlar'da mektuplar; dilekçede e-Okul sayıları kendiliğinden ("Bunu yaz").
- Sınamalar: `devamsizlik_sina` (5; okuma, sınırlar, tek sayfa ve koyu yazı, Api akışı), `ui_mektup` (yeni), `paket/duman.py`'ye mektup
  adımları. Bütün takım geçti: birim 49, ui_duman, ui_mektup, kaynaktan duman.
- Sürüm 1.2.0 (15.12.2026) ve sürüm notu hazır; yayın Ertan'ın "yayınla"sını bekliyor.

## Açık
- Yayın (Ertan'ın onayı) ve /veli-izin sayfasına devamsızlık mektubu bölümü (görsel + metin) yayınla birlikte.
- Gerçek raporla okulda deneme; II. dönem satırları rapora girince yeniden bakılacak.
