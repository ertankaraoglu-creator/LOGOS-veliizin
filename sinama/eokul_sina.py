"""e-Okul raporlarının okunması ve birleştirilmesi (uydurma okul: sinama/eokul_ornek.py): python -m unittest sinama.eokul_sina -v"""
import os, shutil, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from uygulama import eokul as E
from sinama import eokul_ornek as EO


class EokulSina(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix='lv-eokul-'); cls.y = EO.uret(cls.d)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def test_baslik(self):
        b = E.baslik_coz('AMP - 9. Sınıf / A Şubesi SAĞLIK HİZMETLERİ ALANI 2026-2027 I. Dönem')
        self.assertEqual((b['sinif'], b['alan'], b['dal'], b['program'], b['yil'], b['donem']), ('9/A', 'SAĞLIK HİZMETLERİ', '', 'AMP', '2026-2027', 1))
        b = E.baslik_coz('ATP - 12. Sınıf / B Şubesi HASTA VE YAŞLI HİZMETLERİ ALANI YAŞLI BAKIMI DALI 2026-2027 II. Dönem')
        self.assertEqual((b['sinif'], b['alan'], b['dal'], b['donem']), ('12/B', 'HASTA VE YAŞLI HİZMETLERİ', 'YAŞLI BAKIMI', 2))
        b = E.baslik_coz('11. Sınıf / C Şubesi 2026-2027 I. Dönem')
        self.assertEqual((b['sinif'], b['alan'], b['program']), ('11/C', '', ''))
        self.assertIsNone(E.baslik_coz('Genel Öğrenci Listesi'))
        self.assertEqual(E.sinif_kisa('9/A', 'SAĞLIK HİZMETLERİ'), '9A-SH'); self.assertEqual(E.sinif_kisa('10/B', 'HASTA VE YAŞLI HİZMETLERİ'), '10B-HYH')
        self.assertEqual(E.sinif_kisa('11/C'), '11C')
        self.assertEqual(E.okul_coz('Konak / Çınar Mesleki Ve Teknik Anadolu Lisesi Müdürlüğü'), {'ilce': 'Konak', 'ad': 'Çınar Mesleki Ve Teknik Anadolu Lisesi'})

    def test_genel_liste(self):
        r = E.oku(self.y['9A'], fotograf=True)
        self.assertEqual((r['tur'], r['kullanilir'], r['sayfa']), ('genel', True, 3))
        self.assertEqual(r['okul'], {'ilce': 'Konak', 'ad': 'Çınar Mesleki Ve Teknik Anadolu Lisesi', 'il': 'İzmir'})
        self.assertEqual(r['sinif']['sinif'], '9/A'); self.assertEqual(r['uyarilar'], [])
        L = r['ogrenciler']; self.assertEqual(len(L), 10)
        beklenen = EO.ogrenciler('9A', 10)
        for o, b in zip(L, beklenen):
            self.assertEqual(o['no'], b['no']); self.assertEqual(o['ad'], b['ad']); self.assertEqual(o['baba'], b['baba']); self.assertEqual(o['anne'], b['anne'])
            g, a, y = b['dogum'].split('/'); self.assertEqual(o['dogum'], f'{y}-{a}-{g}')
            self.assertEqual(o['cinsiyet'], 'K' if b['cinsiyet'] == 'Kız' else 'E'); self.assertEqual(o['veli'], b['veli']); self.assertEqual(o['velisi_kim'], b['velisi_kim'])
            self.assertEqual(o['dogum_yeri'], b['dogum_yeri'])
        # fotoğraf: 905'inki boş bırakıldı
        self.assertTrue(all(o['foto'] for o in L if o['no'] != 905)); self.assertIsNone(next(o['foto'] for o in L if o['no'] == 905))
        self.assertTrue(L[0]['foto'].startswith('data:image/jpeg;base64,'))
        # fotoğraf istenmezse alınmaz
        r2 = E.oku(self.y['9A'], fotograf=False); self.assertTrue(all('foto' not in o for o in r2['ogrenciler']))
        # ev, gelir, ısınma gibi alanlar kasaya girmez
        self.assertFalse({'kiminle', 'gelir', 'isinma', 'kira'} & set(L[0]))

    def test_kimlik_listesi(self):
        r = E.oku(self.y['kimlik']); self.assertEqual((r['tur'], r['kullanilir']), ('kimlik', True))
        K = r['kimlik']; self.assertEqual(len(K), 20)
        for b in EO.ogrenciler('9A', 10): self.assertEqual(K[b['no']]['tc'], b['tc']); self.assertEqual(E.tc_denetle(b['tc']), b['tc'])

    def test_tc_denetle(self):
        self.assertEqual(E.tc_denetle(''), ''); self.assertEqual(E.tc_denetle(None), '')
        self.assertIsNone(E.tc_denetle('12345678901')); self.assertIsNone(E.tc_denetle('01234567890')); self.assertIsNone(E.tc_denetle('1234'))
        self.assertEqual(E.tc_denetle('100 000 001 46'), '10000000146')

    def test_birlestir(self):
        A = E.oku(self.y['9A'], fotograf=True); B = E.oku(self.y['10B']); K = E.oku(self.y['kimlik'])
        O, S, oz = E.birlestir([], [A, B, K])
        self.assertEqual((oz['yeni'], oz['guncellenen'], oz['ayrilan'], oz['tasinan'], oz['tc'], oz['foto']), (18, 0, 0, 0, 18, 9))
        self.assertEqual(sorted(S), ['10/B HASTA VE YAŞLI HİZMETLERİ', '9/A SAĞLIK HİZMETLERİ'])
        self.assertEqual(S['9/A SAĞLIK HİZMETLERİ']['kisa'], '9A-SH'); self.assertEqual(S['9/A SAĞLIK HİZMETLERİ']['sayi'], 10)
        o = next(x for x in O if x['no'] == 901); self.assertEqual(o['kaynak'], 'eokul'); self.assertEqual(o['durum'], 'aktif'); self.assertTrue(o['tc']); self.assertTrue(o['foto'])
        # elle girilenler yeniden aktarmada kalır; listeden çıkan 'ayrıldı' olur; başka sınıftakine dokunulmaz
        o['tc'] = '10000000146'; o['foto_donus'] = 90; o['veli_elle'] = {'ad': 'AYŞE KAYA', 'yakinlik': 'teyzesi', 'tel': ''}; o['not_'] = 'servis'
        A2 = dict(A, ogrenciler=[x for x in A['ogrenciler'] if x['no'] != 910])
        O2, S2, oz2 = E.birlestir(O, [A2])
        self.assertEqual((oz2['yeni'], oz2['guncellenen'], oz2['ayrilan']), (0, 9, 1))
        o2 = next(x for x in O2 if x['no'] == 901)
        self.assertEqual((o2['tc'], o2['foto_donus'], o2['veli_elle']['ad'], o2['not_']), ('10000000146', 90, 'AYŞE KAYA', 'servis'))
        self.assertEqual(next(x for x in O2 if x['no'] == 910)['durum'], 'ayrildi')
        self.assertEqual(next(x for x in O2 if x['no'] == 1001)['durum'], 'aktif')
        # numarası başka öğrenciye verilmiş eski kayıt ayrı numaraya taşınır
        A3 = dict(A, ogrenciler=[dict(x, ad='YENİ ÖĞRENCİ') if x['no'] == 902 else x for x in A['ogrenciler']])
        O3, _, oz3 = E.birlestir(O2, [A3])
        self.assertEqual(oz3['tasinan'], 1); self.assertTrue(any(x['no'] == '902-E' and x['durum'] == 'ayrildi' for x in O3))
        self.assertEqual(next(x for x in O3 if x['no'] == 902)['ad'], 'YENİ ÖĞRENCİ')
        # kimlik listesinde adı uyuşmayan atlanır
        K2 = dict(K, kimlik={901: dict(K['kimlik'][901], adsoyad='BAŞKA BİRİ', tc='10000000146')})
        O4, _, oz4 = E.birlestir(O3, [K2]); self.assertEqual(oz4['tc'], 0); self.assertTrue(oz4['uyarilar'])

    def test_taninmayan(self):
        from reportlab.pdfgen import canvas
        y = os.path.join(self.d, 'baska.pdf'); c = canvas.Canvas(y); c.drawString(100, 700, 'Toplanti tutanagi'); c.save()
        r = E.oku(y); self.assertFalse(r['kullanilir']); self.assertIn('tanınan', r['neden'])
        with open(os.path.join(self.d, 'bozuk.pdf'), 'w') as f: f.write('bu pdf değil')
        with self.assertRaises(E.Hata): E.oku(os.path.join(self.d, 'bozuk.pdf'))
        with self.assertRaises(E.Hata): E.oku(os.path.join(self.d, 'yok.pdf'))


if __name__ == '__main__':
    unittest.main(verbosity=2)


class AyniHarfSina(unittest.TestCase):
    """Aynı harfli şubeler (Ertan 09.12.2026: "bazı okullarda birden fazla A şubesi olabiliyor; biri AMP, öteki sınavlı ATP").
    1.0.1'de iki şube tek anahtara düşüyor, ilk şubenin öğrencileri sessizce 'ayrıldı' oluyor ve aramada çıkmıyordu."""
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix='lv-ayni-'); cls.y = EO.ayni_harf(cls.d)
        cls.r = {k: E.oku(v) for k, v in cls.y.items()}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def test_baslik(self):
        for m in ('ATP - 9. Sınıf / A Şubesi MUHASEBE VE FİNANSMAN ALANI (SINAVLI) 2026-2027 I. Dönem',
                  'ATP - 9. Sınıf / A Şubesi (MUHASEBE VE FİNANSMAN ALANI (SINAVLI)) 2026-2027 I. Dönem'):
            b = E.baslik_coz(m)
            self.assertEqual((b['sinif'], b['alan'], b['dal'], b['ek'], b['program']), ('9/A', 'MUHASEBE VE FİNANSMAN', '', 'SINAVLI', 'ATP'))
        b = E.baslik_coz('AMP - 11. Sınıf / A Şubesi (MUHASEBE VE FİNANSMAN ALANI) 2026-2027 I. Dönem')
        self.assertEqual((b['alan'], b['dal'], b['ek']), ('MUHASEBE VE FİNANSMAN', '', ''))
        b = E.baslik_coz('ATP - 12. Sınıf / B Şubesi BÜRO YÖNETİMİ ALANI (SINAVLI) - YÖNETİCİ ASİSTANLIĞI DALI 2026-2027 I. Dönem')
        self.assertEqual((b['alan'], b['dal'], b['ek']), ('BÜRO YÖNETİMİ', 'YÖNETİCİ ASİSTANLIĞI', 'SINAVLI'))
        self.assertEqual(E.sinif_anahtari(E.baslik_coz('AMP - 9. Sınıf / A Şubesi SAĞLIK HİZMETLERİ ALANI 2026-2027 I. Dönem')),
                         '9/A SAĞLIK HİZMETLERİ')                                        # eski kasaların anahtarı değişmez

    def test_okuma(self):
        self.assertEqual({k: (len(r['ogrenciler']), r['uyarilar']) for k, r in self.r.items()}, {k: (6, []) for k in self.r})

    def test_ek_ile_ayri(self):
        ogr, S, oz = E.birlestir([], [self.r['MF'], self.r['MFS']])
        self.assertEqual(sorted(c['kisa'] for c in S.values()), ['9A-MF', '9A-MF (sınavlı)'])
        self.assertEqual((oz['ayrilan'], sum(o['durum'] == 'aktif' for o in ogr)), (0, 12))
        c = S['9/A MUHASEBE VE FİNANSMAN (SINAVLI)']
        self.assertEqual((E.sinif_metni(c), E.alan_metni(c)), ('9/A', 'Muhasebe ve Finansman (sınavlı)'))

    def test_program_ile_ayri(self):
        ogr, S, oz = E.birlestir([], [self.r['BTA'], self.r['BTT']])
        self.assertEqual(sorted(S), ['10/B BİLİŞİM TEKNOLOJİLERİ (AMP)', '10/B BİLİŞİM TEKNOLOJİLERİ (ATP)'])
        self.assertEqual(sorted(c['kisa'] for c in S.values()), ['10B-BT (AMP)', '10B-BT (ATP)'])
        self.assertEqual((oz['ayrilan'], sum(o['durum'] == 'aktif' for o in ogr)), (0, 12))
        c = S['10/B BİLİŞİM TEKNOLOJİLERİ (ATP)']; self.assertEqual((E.sinif_metni(c), E.alan_metni(c)), ('10/B (ATP)', 'Bilişim Teknolojileri'))
        self.assertTrue(all(o['sinif'].endswith('(ATP)') for o in ogr if o['no'] >= 2301))

    def test_ayri_aktarmalar(self):
        """Önce AMP şubesi aktarılır, ertesi gün yalnız ATP'ninki: kasadaki şube programlı anahtara taşınır, kimse ayrılmaz."""
        ogr, S, oz = E.birlestir([], [self.r['BTA']]); self.assertEqual(list(S), ['10/B BİLİŞİM TEKNOLOJİLERİ'])
        ogr2, S2, oz2 = E.birlestir(ogr, [self.r['BTT']], mevcut_siniflar=S)
        self.assertEqual(oz2['kaldir'], ['10/B BİLİŞİM TEKNOLOJİLERİ'])
        self.assertEqual(sorted(S2), ['10/B BİLİŞİM TEKNOLOJİLERİ (AMP)', '10/B BİLİŞİM TEKNOLOJİLERİ (ATP)'])
        self.assertEqual((oz2['ayrilan'], sum(o['durum'] == 'aktif' for o in ogr2)), (0, 12))
        self.assertEqual({o['sinif'] for o in ogr2 if o['no'] < 2301}, {'10/B BİLİŞİM TEKNOLOJİLERİ (AMP)'})
        S3 = {k: v for k, v in S2.items()}                     # üçüncü gün AMP yeniden: ayrılmış anahtara gelir
        ogr3, S4, oz3 = E.birlestir(ogr2, [self.r['BTA']], mevcut_siniflar=S3)
        self.assertEqual((list(S4), oz3['kaldir'], oz3['ayrilan']), (['10/B BİLİŞİM TEKNOLOJİLERİ (AMP)'], [], 0))

    def test_eski_kayit_onarilir(self):
        """1.0.1'in kasası: iki 9/A tek anahtarda, sınavlı şubenin eki dal sanılmış, AMP öğrencileri 'ayrıldı'. Yeniden aktarınca düzelir."""
        k = '9/A MUHASEBE VE FİNANSMAN'
        eski_S = {k: {'anahtar': k, 'sinif': '9/A', 'seviye': 9, 'sube': 'A', 'alan': 'MUHASEBE VE FİNANSMAN', 'dal': '(SINAVLI)', 'program': 'ATP',
                      'program_ad': 'Anadolu Teknik Programı', 'kisa': '9A-MF', 'sayi': 6}}
        eski = [dict(o, sinif=k, durum='ayrildi' if o['no'] < 2101 else 'aktif') for o in E.birlestir([], [self.r['MF'], self.r['MFS']])[0]]
        ogr, S, oz = E.birlestir(eski, [self.r['MF'], self.r['MFS']], mevcut_siniflar=eski_S)
        self.assertEqual(oz['kaldir'], [k]); self.assertEqual(sorted(S), [k, k + ' (SINAVLI)'])
        self.assertEqual(S[k]['dal'], ''); self.assertEqual(sum(o['durum'] == 'aktif' for o in ogr), 12)
        self.assertEqual({o['sinif'] for o in ogr if o['no'] >= 2101}, {k + ' (SINAVLI)'})
        # yalnız sınavlı şube yeniden aktarılsa da eski kayıt yeni anahtara taşınır, AMP öğrencilerine dokunulmaz
        ogr, S, oz = E.birlestir(eski, [self.r['MFS']], mevcut_siniflar=eski_S)
        self.assertEqual((oz['kaldir'], list(S)), ([k], [k + ' (SINAVLI)']))
        self.assertEqual(oz['ayrilan'], 0)                      # AMP öğrencileri zaten 'ayrıldı'ydı; AMP listesi aktarılınca kendi şubelerine dönerler
        # önce yalnız AMP şubesi aktarılsa da sınavlı şubeyle karışmaz (programla ayrılmaz: eski kayıt önce sınavlı anahtara geçer)
        o2, S2, oz2 = E.birlestir(eski, [self.r['MF']], mevcut_siniflar=eski_S)
        self.assertEqual((sorted(S2), oz2['kaldir']), ([k, k + ' (SINAVLI)'], [k]))
        kasa = {x: c for x, c in eski_S.items() if x not in oz['kaldir']}; kasa.update(S)      # eokul_aktar'ın yazdığı
        ogr, S, oz = E.birlestir(ogr, [self.r['MF']], mevcut_siniflar=kasa)
        self.assertEqual(sum(o['durum'] == 'aktif' for o in ogr), 12); self.assertEqual({o['sinif'] for o in ogr if o['no'] < 2101}, {k})
