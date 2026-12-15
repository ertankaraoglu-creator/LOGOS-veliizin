"""Arayüz sınaması: devamsızlık mektubu (Ertan 15.12.2026), tarayıcı kipinde.
kurulum → e-Okul öğrenci listesi → Devamsızlık mektubu sayfası (boş durum) → e-Okul devamsızlık raporu (uydurma PDF; okundu penceresi, kasaya
yaz) → liste (sınırı aşanlar, süzgeç, rozet) → tek mektup (veli çipi, hatalı kimlik no, özel sınır, önizleme resmi, kaydet ve yazdır) → toplu
mektup → raporda olmayan öğrenci → dilekçede e-Okul sayıları kendiliğinden → Kayıtlar'da mektuplar → Öğrenciler sayfası raporu tanır.

python sinama/ui_mektup.py [ekran_klasoru]
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sinama import ui_ortak as U
from playwright.sync_api import sync_playwright, expect


def main(ekran_klasoru=None):
    ekran = U.Ekran(ekran_klasoru)
    with U.Sunucu() as s, sync_playwright() as pw:
        pdf = s.ornek_pdfler(fotograf=False)
        b, sayfa = U.tarayici(pw)
        sayfa.goto(s.adres)
        U.kurulum(sayfa, ekran)
        U.eokul_aktar(sayfa, ekran, [pdf['9A'], pdf['10B'], pdf['AL']], fotograf=False)

        # ---- boş durum
        sayfa.click('aside button[data-sayfa=mektup]')
        expect(sayfa.locator('#baslik')).to_have_text('Devamsızlık mektubu')
        expect(sayfa.locator('#mkRapor')).to_contain_text('OOK08001R010 Öğrenci Devamsızlık Toplamları')
        expect(sayfa.locator('#mkListe')).to_contain_text('Önce e-Okul raporunu yükleyin')
        expect(sayfa.locator('#mkKagit .mk-bos')).to_be_visible()
        expect(sayfa.locator('#mkSay')).to_be_hidden()
        ekran.al(sayfa, 'mektup-bos')

        # ---- rapor
        sayfa.fill('#mkYol', pdf['devamsizlik']); sayfa.click('#mkRaporBtn')
        sayfa.wait_for_selector('#modal:not([hidden]) #mkAktarBtn')
        m = sayfa.locator('#modal')
        expect(m).to_contain_text('15 Aralık 2026 20:20')
        expect(m.locator('.sayi').first).to_contain_text('18')                 # eşleşen öğrenci
        expect(m).to_contain_text('3 öğrenci programdaki listede yok')          # 1009, 1010 (10B listesinde 8 öğrenci) ve 999
        ekran.al(sayfa, 'mektup-rapor-okundu')
        sayfa.click('#mkAktarBtn')
        expect(sayfa.locator('#modal')).to_be_hidden()
        expect(sayfa.locator('#mkRapor')).to_contain_text('Son rapor 15 Aralık 2026')
        expect(sayfa.locator('#mkSay')).to_have_text('2')                       # her sınıfın ilk öğrencisi sınırı aşar (özürsüz 12,5)
        satirlar = sayfa.locator('#mkListe tbody tr')
        expect(satirlar).to_have_count(2)
        expect(satirlar.first).to_contain_text('Sınırı aştı')
        ekran.al(sayfa, 'mektup-liste')
        sayfa.click('#mkListe .cip:has-text("Hepsi")')
        expect(satirlar).to_have_count(18)
        sayfa.select_option('#mkSinif', label='9A-SH')
        expect(satirlar).to_have_count(10)
        sayfa.select_option('#mkSinif', value='')

        # ---- tek mektup
        sayfa.click('#mkListe tbody tr[data-no="901"]')
        sayfa.wait_for_selector('#mkKalan:not([hidden])')
        expect(sayfa.locator('#mkOgr')).to_contain_text('Sınırı aştı')
        expect(sayfa.locator('#mkVeliCipler .cip.on')).to_have_count(1)
        assert sayfa.input_value('#mkVAd'), 'kayıtlı veli kendiliğinden gelmeli'
        sayfa.wait_for_function("document.getElementById('mkResim') && document.getElementById('mkResim').src.startsWith('data:image/png')")
        expect(sayfa.locator('#mkDurumOzet')).to_contain_text('Sınırı aştı')
        sayfa.fill('#mkVTc', '12345678901')
        expect(sayfa.locator('#mkUyari')).to_contain_text('Kimlik numarası')
        sayfa.fill('#mkVTc', '10000000146')
        expect(sayfa.locator('#mkUyari')).to_be_hidden()
        sayfa.fill('#mkVTel', '5321234567'); sayfa.locator('#mkVTel').blur()
        expect(sayfa.locator('#mkVTel')).to_have_value('0532 123 45 67')
        sayfa.fill('#mkVAdres', 'Çınar Mah. 12. Sok. No: 3 Konak / İzmir')
        sayfa.select_option('#mkDurum', 'yakin')
        expect(sayfa.locator('#mkDurumOzet')).to_contain_text('toplam 40 gün')
        sayfa.fill('#mkDAd', 'Deneme Yardımcı')
        once = sayfa.get_attribute('#mkResim', 'src')
        sayfa.wait_for_function("s => document.getElementById('mkResim').src !== s", arg=once)
        ekran.al(sayfa, 'mektup-form')
        sayfa.click('#mkYazdirBtn')
        expect(sayfa.locator('.toast').last).to_contain_text('2026-27/M0001')
        expect(sayfa.locator('#mkOzet')).to_contain_text('Kayıt 2026-27/M0001')
        expect(sayfa.locator('#mkYazdirBtn')).to_contain_text('Yeniden yazdır')

        # ---- toplu
        sayfa.click('text=Yeni mektup')
        sayfa.wait_for_selector('#mkSec:not([hidden])')
        expect(sayfa.locator('#mkListe tbody tr[data-no="901"]')).to_contain_text('1 mektup')
        expect(sayfa.locator('#mkListe tbody tr[data-no="901"]')).to_contain_text('özel sınır')
        sayfa.click('#mkListe .cip:has-text("Hepsi")')
        for no in ('902', '903'): sayfa.check(f'#mkListe input[data-no="{no}"]')
        expect(sayfa.locator('#mkTopluBtn')).to_contain_text('(2)')
        sayfa.click('#mkTopluBtn'); sayfa.click('#mdEvet')
        expect(sayfa.locator('.toast').last).to_contain_text('2 mektup hazırlandı')
        expect(sayfa.locator('#mkTopluBtn')).to_be_disabled()

        # ---- raporda olmayan öğrenci
        sayfa.fill('#mq', '1101'); sayfa.wait_for_selector('#msonuclar .snc')
        expect(sayfa.locator('#msonuclar')).to_contain_text('raporda devamsızlık kaydı yok')
        sayfa.press('#mq', 'Enter')
        expect(sayfa.locator('#mkOgr')).to_contain_text('Raporda devamsızlık kaydı yok')
        expect(sayfa.locator('#mkKalan')).to_be_hidden()
        sayfa.click('#mkOgr button:has-text("Değiştir")')

        # ---- dilekçede e-Okul sayıları
        sayfa.fill('#mq', '902'); sayfa.wait_for_selector('#msonuclar .snc'); sayfa.press('#mq', 'Enter')
        sayfa.click('#mkOgr button:has-text("Dilekçe")')
        sayfa.wait_for_selector('#dkKalan:not([hidden])')
        assert sayfa.input_value('#dOzs') == '5', sayfa.input_value('#dOzs')
        expect(sayfa.locator('.dev-eokul.kullanildi')).to_contain_text('e-Okul raporundan alındı')
        sayfa.wait_for_function("document.getElementById('kagit').textContent.includes('e-Okul, 15 Aralık 2026')")
        sayfa.fill('#dOzs', '6')
        expect(sayfa.locator('.dev-eokul:not(.kullanildi)')).to_contain_text('Bunu yaz')
        sayfa.click('.dev-eokul button'); assert sayfa.input_value('#dOzs') == '5'
        ekran.al(sayfa, 'dilekce-eokul-devamsizlik')

        # ---- Kayıtlar
        sayfa.click('aside button[data-sayfa=kayitlar]')
        expect(sayfa.locator('#kyMektuplar tbody tr')).to_have_count(3)
        expect(sayfa.locator('#kyMektuplar')).to_contain_text('toplu')
        sayfa.click('#kyMektuplar tbody tr:has-text("2026-27/M0001") button:has-text("Yazdır")')
        expect(sayfa.locator('.toast').last).to_contain_text('PDF açıldı')
        ekran.al(sayfa, 'kayitlar-mektuplar')
        sayfa.click('#kyMektuplar tbody tr:has-text("2026-27/M0001") button:has-text("Aç")')
        sayfa.wait_for_selector('#mkKalan:not([hidden])')
        expect(sayfa.locator('#mkOzet')).to_contain_text('Kayıt 2026-27/M0001')
        expect(sayfa.locator('#mkVAdres')).to_have_value('Çınar Mah. 12. Sok. No: 3 Konak / İzmir')
        expect(sayfa.locator('#mkDurum')).to_have_value('yakin')

        # ---- Öğrenciler sayfası raporu tanır, öğrenci listesi sanmaz
        sayfa.click('aside button[data-sayfa=ogrenciler]')
        sayfa.fill('#eoYolMetin', pdf['devamsizlik']); sayfa.click('#eoSec')
        sayfa.wait_for_selector('#eoSonuc table')
        expect(sayfa.locator('#eoSonuc')).to_contain_text('Devamsızlık mektubu sayfasından aktarılır')

        U.hatalari_denetle(sayfa)
        b.close()
    print('ui_mektup: bütün adımlar geçti')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
