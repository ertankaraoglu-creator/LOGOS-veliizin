"""Devamsızlık raporu ve mektubu (Ertan 15.12.2026): python -W ignore -m unittest sinama.devamsizlik_sina -v
Uydurma "Öğrenci Devamsızlık Toplamları" PDF'i (sinama/eokul_ornek.py; konumlar gerçek rapordan) okunur, kasaya yazılır, mektup tek A4'e sığar,
yazı renkleri siyah beyaz yazıcıda koyu kalır; Api akışı ve dilekçeyle bağı. Gerçek e-Okul PDF'i depoya girmez."""
import io, os, shutil, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SIFRE = '2468'


def pdf_metni(yol):
    import pdfplumber
    with pdfplumber.open(yol) as p: return '\n'.join((s.extract_text(x_tolerance=1.5) or '') for s in p.pages)


def sayfa_sayisi(yol):
    import pdfplumber
    with pdfplumber.open(yol) as p: return len(p.pages)


class Okuma(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix='lv-dev-')
        from sinama import eokul_ornek as EO
        cls.yol = os.path.join(cls.d, 'dev.pdf')
        cls.B = EO.devamsizlik_raporu(cls.yol, ('9A', '10B'), n=10, sayfa_alti=330)       # küçük sayfa: öğrenciler sayfa sonunda bölünür

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def test_rapor(self):
        from uygulama import devamsizlik as D
        r = D.dosya_oku(self.yol)
        self.assertEqual((r['yil'], r['tarih'], r['saat']), ('2026-2027', '2026-12-15', '20:20'))
        self.assertEqual(r['okul'], {'ilce': 'Konak', 'ad': 'Çınar Mesleki Ve Teknik Anadolu Lisesi', 'il': 'İzmir'})
        self.assertEqual(list(r['siniflar']), ['9/A SAĞLIK HİZMETLERİ', '10/B HASTA VE YAŞLI HİZMETLERİ'])     # genel listeyle aynı şube anahtarı
        self.assertGreater(r['sayfa'], 2); self.assertEqual(r['uyarilar'], [])
        self.assertEqual(len(r['ogrenciler']), len(self.B))
        for o in r['ogrenciler']:
            b = self.B[o['no']]; s, k = o['toplam']['sistem'], o['toplam']['karne']
            self.assertEqual(o['ad'], b['ad'], o['no'])                                            # sarılan ad (905) birleşir
            self.assertEqual([s['ozursuz'], s['ozurlu'], s['toplam']], b['sistem'], o['no'])
            self.assertEqual([k['ozursuz'], k['ozurlu'], k['toplam']], b['karne'], o['no'])
            self.assertEqual(o['basarisiz'], b['basarisiz'], o['no']); self.assertEqual(len(o['donemler']), b['donem'], o['no'])
        self.assertTrue(any(len(o['donemler']) == 2 for o in r['ogrenciler']))                  # II. dönem
        self.assertTrue(any(o['toplam']['sistem'] != o['toplam']['karne'] for o in r['ogrenciler']))

    def test_baska_rapor(self):
        from uygulama import devamsizlik as D, eokul as E
        from sinama import eokul_ornek as EO
        y = os.path.join(self.d, 'genel.pdf'); EO.genel_liste(y, '9A', 4, False)
        with self.assertRaises(D.Hata) as h: D.dosya_oku(y)
        self.assertIn('Genel öğrenci listesi', str(h.exception)); self.assertIn('OOK08001R010', str(h.exception))
        r = E.oku(self.yol)                                                                      # Öğrenciler sayfası raporu tanır
        self.assertEqual(r['tur'], 'devamsizlik'); self.assertFalse(r['kullanilir']); self.assertIn('Devamsızlık mektubu', r['neden'])

    def test_durum_ve_sinir(self):
        from uygulama import devamsizlik as D
        S = D.sinirlar({'sinir_ozursuz': 10, 'sinir_toplam': 30}); self.assertEqual((S['ozursuz'], S['toplam'], S['bent']), (10, 30, 'a'))
        self.assertEqual(D.sinirlar({}, 'yakin')['toplam'], 40); self.assertEqual(D.sinirlar({}, 'tedavi')['toplam'], 60)
        self.assertEqual((D.sinirlar({}, 'ozel')['ozursuz'], D.sinirlar({}, 'ozel')['toplam']), (20, 70))
        def k(oz, ozl, bas=False): return {'toplam': {'karne': {'ozursuz': oz, 'ozurlu': ozl, 'toplam': oz + ozl}}, 'basarisiz': bas}
        self.assertEqual(D.durum(k(10, 20), S)['kod'], 'sinirda')                               # "aşan" sınırdan büyüktür (md. 36/5-a)
        self.assertEqual(D.durum(k(10.5, 0), S)['kod'], 'asti'); self.assertEqual(D.durum(k(1, 25.5), S)['kod'], 'yaklasti')
        self.assertEqual(D.durum(k(7.5, 0), S)['kod'], 'yaklasti'); self.assertEqual(D.durum(k(2, 3), S)['kod'], 'normal')
        self.assertEqual(D.durum(k(2, 3, True), S)['kod'], 'asti')                              # e-Okul "Devamsızlıktan Başarısız" dediyse
        self.assertEqual(D.durum(k(10.5, 0), D.sinirlar({}, 'ozel'))['kod'], 'normal')
        self.assertIn('başarısız sayılır', D.durum_cumlesi(D.durum(k(12, 0), S), S))
        self.assertIn('MESLEK', D.meslek_okulu('Çınar Mesleki ve Teknik Anadolu Lisesi') and 'MESLEK')
        self.assertIn('sigorta', D.hukumler(S, True)[-1][1]); self.assertNotIn('sigorta', D.hukumler(S, False)[-1][1])
        self.assertIn('(b) bendi', D.hukumler(D.sinirlar({}, 'yakin'))[2][1])


class Mektup(unittest.TestCase):
    """Belge: tek A4, uzun mektup da; siyah beyaz yazıcıda yazı koyu."""
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix='lv-mek-')

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def _M(self, oz, ozl, donem2=False, uzun=False, bas=False, durum='genel'):
        from uygulama import devamsizlik as D
        S = D.sinirlar({}, durum); d1 = {'ozursuz': oz, 'ozurlu': ozl, 'toplam': oz + ozl}
        don = [('I. Dönem', d1)] + ([('II. Dönem', {'ozursuz': 1, 'ozurlu': 2, 'toplam': 3})] if donem2 else [])
        top = {a: sum(x[a] for _, x in don) for a in d1}; Dd = D.durum({'toplam': {'karne': top}, 'basarisiz': bas}, S)
        veli = {'ad': 'DENEME VELİ ADI SOYADI', 'yakinlik': 'annesi'}
        if uzun: veli.update(tc='10000000146', tel='0532 123 45 67', adres='Çınar Mahallesi Uzun Ad Sokağı No: 123 Daire: 45 Bornova / İzmir')
        return {'kayit_no': '2026-27/M0007', 'tarih': '2026-12-16', 'imza_tarihi': None if bas else '2026-12-16', 'rapor_tarihi': '2026-12-15',
                'ogrenci': {'ad': 'UYDURMA ÖĞRENCİ ADI SOYADI', 'no': 1203, 'sinif': '12/A', 'alan': 'Sağlık Hizmetleri / Hemşire Yardımcılığı (sınavlı)'},
                'veli': veli, 'donemler': don, 'toplam': top, 'sistem_notu': ("e-Okul'a kayıtlı toplam devamsızlık 99 gündür (özürsüz 9 gün, özürlü 90 gün); "
                                                                            "tabloda başarı durumunu etkileyen devamsızlık gösterilmiştir.") if uzun else '',
                'sinir': S, 'durum': Dd, 'durum_ad': D.DURUM_AD[Dd['kod']], 'durum_cumlesi': D.durum_cumlesi(Dd, S),
                'hukumler': D.hukumler(S, True), 'duzenleyen': {'ad': 'Deneme Yardımcı', 'unvan': 'Müdür Yardımcısı'}}

    def test_tek_sayfa_ve_koyu_yazi(self):
        import pdfplumber
        from uygulama import belge as BL
        okul = {'ad': 'Çınar Mesleki ve Teknik Anadolu Lisesi Yanında Çok Uzun Bir Ek Ad', 'il': 'İzmir', 'ilce': 'Konak'}
        L = [self._M(2, 1), self._M(8.5, 13, True, True), self._M(57.5, 0, bas=True), self._M(6, 30, True, True, durum='tedavi')]
        yol = os.path.join(self.d, 'toplu.pdf'); BL.mektup(yol, okul, {'kayit_no_goster': True}, L)
        with pdfplumber.open(yol) as p:
            self.assertEqual(len(p.pages), len(L))                                               # her mektup tek sayfa
            for i, s in enumerate(p.pages):
                t = s.extract_text(x_tolerance=1.5)
                self.assertIn('ÖĞRENCİDEVAMSIZLIKDURUMUBİLDİRİMİ', t.replace(' ', ''))     # harf aralıklı başlık
                self.assertIn('okudum, anladım', t); self.assertIn('Kayıt no: 2026-27/M0007', t)
                self.assertIn('Deneme Yardımcı', t); self.assertIn('Müdür Yardımcısı', t)
                acik = []
                for c in s.chars:                                                                # siyah beyaz: yazı griye çevrilince koyu kalmalı
                    if c['text'].strip() in ('', '.'): continue
                    r = c.get('non_stroking_color'); r = (r if isinstance(r, (list, tuple)) else (r or 0,))
                    lum = r[0] if len(r) == 1 else (.299 * r[0] + .587 * r[1] + .114 * r[2]) if len(r) == 3 else 1 - min(1, r[3] + .3 * r[0] + .59 * r[1] + .11 * r[2])
                    if .4 < lum < .97: acik.append((c['text'], round(lum, 2)))                       # beyaz: lacivert başlık bandının yazısı
                self.assertEqual(acik, [], f'{i + 1}. sayfada siyah beyazda silik çıkacak yazı')
        t = ' '.join(pdf_metni(yol).split())
        self.assertIn('10000000146', t); self.assertIn('Bornova', t); self.assertIn('aşıldı (47,5 gün)', t); self.assertIn('.... / .... / 20....', t)
        self.assertIn('toplam 60 gün', t); self.assertIn('sigorta', t)
        b = io.BytesIO(); BL.mektup(b, okul, {}, L[1]); self.assertTrue(BL.pdf_resmi(b.getvalue()).startswith('data:image/png;base64,'))
        M = self._M(2, 1); M['veli'] = dict(M['veli'], tel='0532 123 45 67')                      # yalnız telefon: kimlik no satırı "-" basılmaz
        y2 = os.path.join(self.d, 'tel.pdf'); BL.mektup(y2, okul, {}, M); t2 = pdf_metni(y2)
        self.assertIn('Cep telefonu 0532 123 45 67', t2); self.assertNotIn('T.C. kimlik no', t2)


class ApiMektup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix='lv-mapi-'); os.environ['LV_AYAR_KLASORU'] = cls.d; os.environ['LV_SINAMA'] = '1'
        from uygulama import ana
        from sinama import eokul_ornek
        cls.ana = ana; cls.pdf = eokul_ornek.uret(os.path.join(cls.d, 'ornek'), fotograf=False)
        cls.api = ana.Api(os.path.join(cls.d, 'sinama.lvk'))

    @classmethod
    def tearDownClass(cls):
        os.environ.pop('LV_AYAR_KLASORU', None); shutil.rmtree(cls.d, ignore_errors=True)

    def test_akis(self):
        A = self.api
        self.assertTrue(A.devamsizlik_listesi().get('kilit'))                                    # kasa yokken reddedilir
        A.kasa_olustur({'ad': 'Çınar Mesleki Ve Teknik Anadolu Lisesi', 'il': 'İzmir', 'ilce': 'Konak'}, SIFRE)
        self.assertIn('öğrenci listesini', A.devamsizlik_oku(self.pdf['devamsizlik'])['hata'])  # liste yokken
        A.eokul_oku([self.pdf['9A'], self.pdf['10B'], self.pdf['AL']], False); A.eokul_aktar()
        self.assertIn('hata', A.devamsizlik_aktar())                                             # okutmadan yazılmaz
        self.assertIn('Genel öğrenci listesi', A.devamsizlik_oku(self.pdf['9A'])['hata'])
        r = A.devamsizlik_oku(self.pdf['devamsizlik'])
        self.assertEqual((r['eslesen'], r['ogrenci'], r['tarih']), (18, 21, '2026-12-15'))
        self.assertEqual(sorted(x['no'] for x in r['kasada_yok']), [999, 1009, 1010]); self.assertEqual(r['durumlar']['asti'], 2)
        self.assertEqual(r['raporda_yok'], 6)                                                    # 11C raporda yok
        self.assertEqual(A.ogrenci(901)['ogrenci']['eokul_devamsizlik'], None)                   # kasaya yazılmadan önce yok
        self.assertTrue(A.devamsizlik_aktar()['ok'])
        L = A.devamsizlik_listesi()
        self.assertEqual(L['sayilar']['asti'], 2); self.assertEqual(len(L['ogrenciler']), 18); self.assertEqual(L['ogrenciler'][0]['kod'], 'asti')
        self.assertEqual(L['rapor']['tarih'], '2026-12-15')
        # veri en azlığı: kasaya rapordaki ad yazılmaz, yalnız sayılar
        D = A._Y()['devamsizlik']['ogrenciler']; self.assertNotIn('ad', D['901']); self.assertEqual(set(D['901']), {'donemler', 'toplam', 'basarisiz', 'tarih', 'saat'})
        p = A.ogrenci(901)['ogrenci']['eokul_devamsizlik']; self.assertEqual((p['ozursuz'], p['kod'], p['tarih']), (12.5, 'asti', '2026-12-15'))
        # tek mektup
        m = {'ogrenci_no': 901, 'veli': {'ad': 'DENEME VELİ', 'yakinlik': 'Anne', 'tc': '123', 'tel': '5321234567', 'adres': '  Bir   sokak '}, 'imza_tarihi_yaz': True}
        h = A.mektup_onizle(m); self.assertEqual(h.get('alan'), 'veli_tc')
        m['veli']['tc'] = '10000000146'; h = A.mektup_onizle(m)
        self.assertTrue(h['resim'].startswith('data:image/png')); self.assertEqual(h['durum']['kod'], 'asti')
        self.assertEqual(A.mektup_onizle({'ogrenci_no': 1101}).get('alan'), 'ogrenci')         # raporda olmayan öğrenci
        self.assertEqual(A.mektup_onizle(dict(m, veli=dict(m['veli'], yakinlik='Diğer'))).get('alan'), 'veli_yakinlik')
        m['durum'] = 'yakin'; m['duzenleyen'] = {'ad': 'Deneme Yardımcı', 'unvan': 'Müdür Yardımcısı'}
        r = A.mektup_kaydet(m, True)
        self.assertEqual((r['no_metni'], r['yazdirma']), ('2026-27/M0001', 'acildi')); self.assertEqual(sayfa_sayisi(r['pdf']), 1)
        t = pdf_metni(r['pdf'])
        for parca in ('POYRAZ ARSLAN', 'DENEME VELİ', '0532 123 45 67', 'Bir sokak', 'toplam 40 gün', '15 Aralık 2026', 'Deneme Yardımcı'): self.assertIn(parca, t)
        self.assertEqual(A._Y()['ogrenciler'][[o['no'] for o in A._Y()['ogrenciler']].index(901)]['devam_durumu'], 'yakin')   # sonraki mektuplar için
        self.assertEqual(A._ayarlar()['mektup_ad'], 'Deneme Yardımcı')
        r2 = A.mektup_kaydet(dict(m, id=r['id']), False); self.assertEqual(r2['no_metni'], '2026-27/M0001')                    # aynı kayıt güncellenir
        # toplu
        r = A.mektup_toplu([902, 903, 1101, 'yok'], True)
        self.assertEqual((r['n'], r['atlanan'], r['ilk'], r['son']), (2, 2, '2026-27/M0002', '2026-27/M0003')); self.assertEqual(sayfa_sayisi(r['pdf']), 2)
        self.assertIn('.... / .... / 20....', pdf_metni(r['pdf']))                              # toplu: velinin imza tarihi boş
        M = A.mektuplar()['mektuplar']; self.assertEqual([x['no_metni'] for x in M], ['2026-27/M0003', '2026-27/M0002', '2026-27/M0001'])
        self.assertTrue(M[0]['toplu']); self.assertEqual(A.devamsizlik_listesi()['mektup'], 3)
        y = A.mektup_yazdir(M[2]['id']); self.assertEqual(sayfa_sayisi(y['pdf']), 1)
        self.assertTrue(A.mektup_sil(M[1]['id'])['ok']); self.assertEqual(len(A.mektuplar()['mektuplar']), 2)
        # dilekçe: e-Okul sayıları; raporun gününden sonraki izin günleri eklenir; öğrencinin özel sınırı
        izin = {'ogrenci_no': 901, 'tarih': '2026-12-15', 'veli': {'ad': 'DENEME VELİ', 'yakinlik': 'Anne'}, 'neden_kodu': 'hastalik', 'neden': 'rahatsızlığı',
                'gunler': {'2026-12-15': 'tam', '2026-12-16': 'tam'}, 'devamsizlik': {'ozurlu': '1,5', 'ozursuz': '12,5', 'tarih': '2026-12-15'}}
        o = A.izin_onizle(izin)['devamsizlik']
        self.assertEqual(o['ozet']['eklenecek'], 1.0); self.assertIn('e-Okul, 15 Aralık 2026', o['baslik']); self.assertEqual(o['ozet']['sinir_toplam'], 40)
        izin['devamsizlik'].pop('tarih'); self.assertEqual(A.izin_onizle(izin)['devamsizlik']['ozet']['eklenecek'], 2.0)
        # yıl uyuşmazlığı
        A._kasa.veri['yil'] = '2027-2028'; A._kasa.veri['yillar'].setdefault('2027-2028', self.ana.yeni_yil_verisi())
        self.assertIn('2026-2027 öğretim yılına ait', A.devamsizlik_oku(self.pdf['devamsizlik'])['hata'])
        A._kasa.veri['yil'] = '2026-2027'
        # kilit
        A.kilitle(); self.assertTrue(A.mektup_onizle(m).get('kilit')); self.assertTrue(A.mektup_toplu([902]).get('kilit'))


if __name__ == '__main__':
    unittest.main()
