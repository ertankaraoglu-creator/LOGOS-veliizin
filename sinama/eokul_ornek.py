"""Sınamalar için uydurma e-Okul raporları (gerçek PDF depoya girmez; CLAUDE.md "Veri ve güvenlik").

Gerçek "Genel Öğrenci Listesi"nin düzenini taklit eder (uygulama/eokul.py'nin okuduğu kadarıyla): başlıkta okul ve sınıf satırı,
sayfada dört öğrenci bloğu, her blok çerçeveli, solda fotoğraf yeri, altında ad soyad ve okul no, sağda iki sütun "Etiket : değer".
Kimlik bilgili liste de üretilir (T.C. kimlik no için). Okul, öğrenci, veli adları uydurmadır.

Kullanım: python -m sinama.eokul_ornek <klasör>   → 9A, 10B ve kimlik PDF'leri yazılır.
"""
import os, random, sys

OKUL = {'il': 'İzmir', 'ilce': 'Konak', 'ad': 'Çınar Mesleki Ve Teknik Anadolu Lisesi'}
ADLAR_K = ['AYŞE', 'ELİF', 'ZEYNEP', 'DEFNE', 'NEHİR', 'ECRİN', 'AZRA', 'MİRAY', 'EYLÜL', 'DUYGU', 'İREM', 'BUSE', 'NİSA', 'SUDE', 'ÖYKÜ', 'ÇİĞDEM']
ADLAR_E = ['AHMET', 'MEHMET', 'YUSUF', 'EMİR', 'KEREM', 'ARDA', 'ÇINAR', 'EGE', 'ÖMER', 'BERAT', 'UMUT', 'KAAN', 'ŞAHİN', 'İLKER', 'POYRAZ', 'TUNA']
SOYADLAR = ['YILMAZ', 'DEMİR', 'ÇELİK', 'ŞAHİN', 'ÖZTÜRK', 'AYDIN', 'KAYA', 'YILDIRIM', 'ARSLAN', 'DOĞAN', 'KILIÇ', 'ÇETİN', 'KURT', 'KOÇ', 'ÖZDEMİR',
            'ERSOY', 'GÜNEŞ', 'ACAR', 'İNCE', 'BULUT']
BABA = ['HASAN', 'HÜSEYİN', 'ALİ', 'MUSTAFA', 'İBRAHİM', 'OSMAN', 'RAMAZAN', 'HALİL', 'MURAT', 'SERKAN']
ANNE = ['FATMA', 'AYŞE', 'EMİNE', 'HATİCE', 'ZEYNEP', 'SEVİM', 'GÜLSÜM', 'NURAY', 'FİLİZ', 'SONGÜL']
YERLER = ['İZMİR', 'MANİSA', 'AYDIN', 'DENİZLİ', 'KONYA', 'VAN', 'DİYARBAKIR']

SINIFLAR = {'9A': {'baslik': 'AMP - 9. Sınıf / A Şubesi SAĞLIK HİZMETLERİ ALANI 2026-2027 I. Dönem', 'bas_no': 901},
            '10B': {'baslik': 'AMP - 10. Sınıf / B Şubesi HASTA VE YAŞLI HİZMETLERİ ALANI 2026-2027 I. Dönem', 'bas_no': 1001},
            'AL': {'baslik': '11. Sınıf / C Şubesi 2026-2027 I. Dönem', 'bas_no': 1101},
            # aynı harfli şubeler (Ertan 09.12.2026: "biri AMP, öteki sınavlı ATP"); başlıkların biçimi gerçek e-Okul raporlarından
            'MF': {'baslik': 'AMP - 9. Sınıf / A Şubesi MUHASEBE VE FİNANSMAN ALANI 2026-2027 I. Dönem', 'bas_no': 2001},
            'MFS': {'baslik': 'ATP - 9. Sınıf / A Şubesi (MUHASEBE VE FİNANSMAN ALANI (SINAVLI)) 2026-2027 I. Dönem', 'bas_no': 2101},
            'BTA': {'baslik': 'AMP - 10. Sınıf / B Şubesi BİLİŞİM TEKNOLOJİLERİ ALANI 2026-2027 I. Dönem', 'bas_no': 2201},
            'BTT': {'baslik': 'ATP - 10. Sınıf / B Şubesi BİLİŞİM TEKNOLOJİLERİ ALANI 2026-2027 I. Dönem', 'bas_no': 2301}}


def tc_uret(r):
    """Geçerli (denetim kuralına uyan) uydurma T.C. kimlik numarası."""
    d = [r.randint(1, 9)] + [r.randint(0, 9) for _ in range(8)]
    d.append((7 * sum(d[0:9:2]) - sum(d[1:8:2])) % 10)
    d.append(sum(d[:10]) % 10)
    return ''.join(map(str, d))


def ogrenciler(sinif, n=10, tohum=1):
    """Deterministik uydurma öğrenci listesi: [{no, ad, baba, anne, dogum 'gg/aa/yyyy', dogum_yeri, cinsiyet, velisi_kim, veli, tc}]."""
    r = random.Random(f'{sinif}-{tohum}'); bas = SINIFLAR[sinif]['bas_no']; out = []
    for i in range(n):
        kiz = r.random() < 0.55; ad = r.choice(ADLAR_K if kiz else ADLAR_E); soy = r.choice(SOYADLAR)
        if r.random() < 0.25: ad += ' ' + r.choice(ADLAR_K if kiz else ADLAR_E)       # göbek adı
        baba = r.choice(BABA); anne = r.choice(ANNE)
        velisi = r.choice(['Anne', 'Baba', 'Baba', 'Anne', 'Vasi', ''])
        if velisi == 'Anne': veli = f'{anne} {r.choice([soy, r.choice(SOYADLAR)])}'         # bazen başka soyadı (boşanmış veli)
        elif velisi == 'Baba': veli = f'{baba} {soy}'
        elif velisi == 'Vasi': veli = f'{r.choice(BABA)} {r.choice(SOYADLAR)}'
        else: veli = ''
        seviye = int(''.join(c for c in sinif if c.isdigit()) or 11)           # 9A → 9; AL → 11
        yil = 2026 - (seviye + 5) - r.randint(0, 1)
        out.append({'no': bas + i, 'ad': f'{ad} {soy}', 'baba': baba, 'anne': anne, 'dogum': f'{r.randint(1, 28):02d}/{r.randint(1, 12):02d}/{yil}',
                    'dogum_yeri': r.choice(YERLER), 'cinsiyet': 'Kız' if kiz else 'Erkek', 'velisi_kim': velisi, 'veli': veli, 'tc': tc_uret(r)})
    return out


def _font():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    k = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'uygulama', 'fontlar')
    if 'LS' not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont('LS', os.path.join(k, 'LiberationSans-Regular.ttf')))
        pdfmetrics.registerFont(TTFont('LSB', os.path.join(k, 'LiberationSans-Bold.ttf')))


def _foto_resmi(r):
    """Renkli uydurma vesikalık (fotoğraf okuma sınaması için; boş fotoğraf yeri beyaz kalır)."""
    import io
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (120, 155), (r.randint(120, 220), r.randint(120, 220), r.randint(160, 240)))
    d = ImageDraw.Draw(im); d.ellipse((35, 25, 85, 80), fill=(235, 200, 170)); d.rectangle((25, 95, 95, 155), fill=(60, 80, 140))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=80); b.seek(0); return b


def genel_liste(yol, sinif, n=10, fotograf=True, tohum=1, okul=None, bos_foto=()):
    """Genel Öğrenci Listesi PDF'i (uygulama/eokul.py genel_oku'nun beklediği düzen). bos_foto: fotoğrafı boş kalacak numaralar."""
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    from uygulama import eokul as E
    _font(); okul = okul or OKUL; L = ogrenciler(sinif, n, tohum); r = random.Random(f'foto-{sinif}-{tohum}')
    c = canvas.Canvas(yol, pagesize=(595.3, 841.9)); H = 841.9
    def y(t): return H - t                                   # sayfa üstünden pt → ReportLab
    for sayfa in range(0, len(L), 4):
        c.setFont('LSB', 10); c.drawCentredString(297, y(30), 'T.C.'); c.drawCentredString(297, y(42), f"{E.buyuk(okul['il'])} VALİLİĞİ")
        c.drawCentredString(297, y(54), f"{okul['ilce']} / {okul['ad']} Müdürlüğü")
        c.setFont('LS', 9); c.drawCentredString(297, y(68), 'Genel Öğrenci Listesi'); c.drawCentredString(297, y(80), SINIFLAR[sinif]['baslik'])
        ust = 100.0
        for o in L[sayfa:sayfa + 4]:
            c.setLineWidth(.6); c.rect(25, y(ust + 155), 540, 155)
            if fotograf and o['no'] not in bos_foto:
                c.drawImage(ImageReader(_foto_resmi(r)), E.FOTO_X0, y(ust + E.FOTO_UST + E.FOTO_BOY), E.FOTO_X1 - E.FOTO_X0, E.FOTO_BOY)
            c.setFont('LSB', 8)
            parcalar = o['ad'].split(' ')                     # uzun ad iki satıra bölünür (gerçek rapor gibi)
            c.drawString(31, y(ust + 140), ' '.join(parcalar[:-1])); c.drawString(31, y(ust + 149), parcalar[-1])
            c.setFont('LS', 8); c.drawString(31, y(ust + 158 - 3), str(o['no']))
            sol = [('Baba Adı', o['baba']), ('Doğum Tarihi', o['dogum']), ('Cinsiyeti', o['cinsiyet']), ('Velisi Kim', o['velisi_kim']),
                   ('Kiminle Oturuyor', 'Ailesiyle'), ('Ev Kira mı?', 'Hayır'), ('Sürekli Hastalık', '')]
            sag = [('Anne Adı', o['anne']), ('Doğum Yeri', o['dogum_yeri']), ('Veli Adı Soyadı', o['veli']), ('Aile Gelir Durumu', 'Orta'),
                   ('Çalışıyor mu?', 'Hayır'), ('Ev Nasıl Isınıyor', 'Doğalgaz'), ('Okula Geliş', 'Yürüyerek')]
            for i, ((e1, v1), (e2, v2)) in enumerate(zip(sol, sag)):
                t = ust + 14 + i * 14
                c.drawString(140, y(t), f'{e1} : {v1}'); c.drawString(360, y(t), f'{e2} : {v2}')
            ust += 165
        c.setFont('LS', 7); c.drawString(25, y(820), '03/11/2026 09:30'); c.showPage()
    c.save(); return L


def kimlik_listesi(yol, siniflar=('9A', '10B'), n=10, tohum=1):
    """Fotoğraflı-Kimlik Bilgili Öğrenci Listesi: her öğrenci için etiket satırları (T.C. kimlik no buradan)."""
    from reportlab.pdfgen import canvas
    _font(); c = canvas.Canvas(yol, pagesize=(595.3, 841.9)); H = 841.9; t = 60; L = []
    c.setFont('LSB', 10); c.drawCentredString(297, H - 30, 'Fotoğraflı-Kimlik Bilgili Öğrenci Listesi'); c.setFont('LS', 8)
    for s in siniflar:
        for o in ogrenciler(s, n, tohum):
            L.append(o)
            satirlar = [('Öğrenci Numarası', o['no']), ('T.C. Kimlik No', o['tc']), ('Sınıfı/Şubesi', s), ('Adı Soyadı', o['ad']),
                        ('Baba Adı', o['baba']), ('Anne Adı', o['anne']), ('Cinsiyeti', o['cinsiyet']), ('Doğum Tarihi', o['dogum'])]
            if t > 760: c.showPage(); c.setFont('LS', 8); t = 40
            for e, v in satirlar:
                c.drawString(150, H - t, f'{e} : {v}'); t += 10
            t += 8
    c.showPage(); c.save(); return L


def devamsizliklar(sinif, n=10, tohum=1):
    """Deterministik uydurma devamsızlık: {no: {'d1': [s_oz, s_ozl, k_oz, k_ozl], 'd2': [...] | None}}. Karnedeki özürlü sistemdekinden az
    olabilir (gerçek raporda 651 öğrencinin 339'unda böyle). Her sınıfta ilk öğrenci sınırı aşar (özürsüz 12,5), üçüncü II. dönemli."""
    r = random.Random(f'dev-{sinif}-{tohum}'); out = {}
    for i, o in enumerate(ogrenciler(sinif, n, tohum)):
        oz = r.choice([0, 0.5, 1, 2, 3.5, 5]); ozl = r.choice([0, 1, 1.5, 3, 6.5]); kozl = max(0, ozl - r.choice([0, 0, 0.5, 1]))
        if i == 0: oz, ozl, kozl = 12.5, 2.0, 1.5
        d2 = [1.0, 2.0, 1.0, 1.5] if i == 2 else None
        out[o['no']] = {'d1': [oz, ozl, oz, kozl], 'd2': d2}
    return out


def devamsizlik_raporu(yol, siniflar=('9A', '10B'), n=10, tohum=1, okul=None, sayfa_alti=760, tarih='15/12/2026 20:20:58', yabanci=True, ozel=None):
    """OOK08001R010 Öğrenci Devamsızlık Toplamları (uygulama/devamsizlik.py'nin okuduğu düzen; konumlar gerçek rapordan). sayfa_alti:
    satırların indiği en alt nokta (küçük verilirse öğrenci satırları sayfa sonunda bölünür). 9A'nın beşinci öğrencisinin adı sarılır
    (soyadı Toplamlar satırında). yabanci: listede olmayan bir öğrenci (no 999) eklenir. ozel: {no: [s_oz, s_ozl, k_oz, k_ozl]} I. dönemi değiştirir
    (site görselleri). Dönüş: {no: {ad, sistem, karne, basarisiz}}."""
    from reportlab.pdfgen import canvas
    from uygulama import eokul as E
    _font(); okul = okul or OKUL; c = canvas.Canvas(yol, pagesize=(595.3, 841.9)); H = 841.9; sayfa_no = [0]; beklenen = {}

    def y(t): return H - t
    def sag(x1, t, s, f='LS', b=5.8): c.setFont(f, b); c.drawRightString(x1, y(t + 4.6), s)
    def sol(x0, t, s, f='LS', b=5.8): c.setFont(f, b); c.drawString(x0, y(t + 4.6), s)

    def basla(sinif):
        sayfa_no[0] += 1
        s = SINIFLAR[sinif]['baslik']; m = E.SUBE_BASLIK.match(s)
        alan = (m.group('alan') or '').strip()
        sinif_satiri = f"{m.group('y1')}-{m.group('y2')} Öğretim Yılı " + (f"{m.group('prog')} - " if m.group('prog') else '') + \
                       f"{m.group('sev')}. Sınıf / {m.group('sube')} Şubesi" + (f" ({alan})" if alan and not alan.startswith('(') else (f' {alan}' if alan else ''))
        for t, metin in ((23.2, 'T.C.'), (35.2, f"{E.buyuk(okul['il'])} VALİLİĞİ"), (47.2, f"{okul['ilce']} / {okul['ad']} Müdürlüğü"), (59.2, sinif_satiri),
                         (71.2, 'Öğrenci Devamsızlık Toplamları')):
            c.setFont('LS', 8.3); c.drawCentredString(297, y(t + 7), metin)
        c.setFont('LSB', 4.9); c.drawString(338.5, y(102), 'Sisteme Kayıt Edilen'); c.drawString(445.1, y(102), '*Başarı Durumunu Etkileyen (Karne)')
        for x, ad in ((49.1, 'NUMARASI'), (93.3, 'ADI'), (104.3, 'SOYADI'), (284.2, 'DÖNEMİ'), (317.0, 'ÖZÜRSÜZ'), (358.0, 'ÖZÜRLÜ'), (391.2, 'TOPLAM'),
                      (450.7, 'ÖZÜRSÜZ'), (492.5, 'ÖZÜRLÜ'), (533.8, 'TOPLAM')):
            c.drawString(x, y(112.5), ad)
        c.setLineWidth(.8); c.line(36, y(94.4), 576, y(94.4)); c.line(36, y(116.2), 576, y(116.2))
        return 119.5

    def bitir_sayfa():
        c.setFont('LS', 9); c.drawString(380, y(790), tarih.replace(' ', '      ')); c.setFont('LSB', 8.8); c.drawRightString(560, y(790), str(sayfa_no[0])); c.showPage()

    def satir(t, etiket, s_oz, s_ozl, k_oz, k_ozl, nokta, no=None, ad='', basarisiz=False):
        f = (lambda v: f'{v:.1f}'.replace('.', ',')) if not nokta else (lambda v: f'{v:.1f}')
        if no is not None: sag(77.0, t, str(no))
        if ad: sol(92.2, t, ad)
        if basarisiz: sol(91.5, t, '* Devamsızlıktan Başarısız', 'LSB')
        sol(281.2, t, etiket, 'LSB' if etiket.startswith('Toplam') else 'LS')
        for x1, v in ((345.2, s_oz), (376.7, s_ozl), (410.9, s_oz + s_ozl), (470.2, k_oz), (512.5, k_ozl), (551.5, k_oz + k_ozl)):
            sag(x1, t, f(v))

    for sinif in siniflar:
        t = basla(sinif); D = devamsizliklar(sinif, n, tohum); L = list(ogrenciler(sinif, n, tohum))
        for no, x in (ozel or {}).items():
            if no in D: D[no]['d1'] = list(x)
        if yabanci and sinif == siniflar[-1]: L.append({'no': 999, 'ad': 'LİSTEDE OLMAYAN ÖĞRENCİ'}); D[999] = {'d1': [1.0, 0, 1.0, 0], 'd2': None}
        for i, o in enumerate(L):
            d = D[o['no']]; ds = [('I.Dönem', d['d1'])] + ([('II.Dönem', d['d2'])] if d['d2'] else [])
            top = [sum(x[j] for _, x in ds) for j in range(4)]
            bas = top[2] > 10 or (top[2] + top[3]) > 30
            sarili = sinif == '9A' and i == 4 and len(o['ad'].split()) >= 2
            ad1 = ' '.join(o['ad'].split()[:-1]) if sarili else o['ad']; ad2 = o['ad'].split()[-1] if sarili else ''
            for j, (et, x) in enumerate(ds):
                if t > sayfa_alti: bitir_sayfa(); t = basla(sinif)
                satir(t, et, *x, nokta=False, no=o['no'] if j == 0 else None, ad=ad1 if j == 0 else ''); t += 11.1
            if t > sayfa_alti: bitir_sayfa(); t = basla(sinif)
            satir(t, 'Toplamlar:', *top, nokta=True, ad=ad2, basarisiz=bas); t += 12.05
            beklenen[o['no']] = {'ad': o['ad'], 'sistem': [top[0], top[1], top[0] + top[1]], 'karne': [top[2], top[3], top[2] + top[3]], 'basarisiz': bas,
                                 'donem': len(ds)}
        bitir_sayfa()
    c.save(); return beklenen


def uret(klasor, fotograf=True):
    """Sınamaların kullandığı takım: 9A (10 öğrenci), 10B (8), AL 11C (6), kimlik listesi (9A + 10B)."""
    os.makedirs(klasor, exist_ok=True)
    a = os.path.join(klasor, '9a.pdf'); b = os.path.join(klasor, '10b.pdf'); c = os.path.join(klasor, '11c.pdf'); k = os.path.join(klasor, 'kimlik.pdf')
    genel_liste(a, '9A', 10, fotograf, bos_foto=(905,)); genel_liste(b, '10B', 8, fotograf); genel_liste(c, 'AL', 6, fotograf)
    kimlik_listesi(k, ('9A', '10B'))
    d = os.path.join(klasor, 'devamsizlik.pdf'); devamsizlik_raporu(d, ('9A', '10B'), n=10, sayfa_alti=330)
    return {'9A': a, '10B': b, 'AL': c, 'kimlik': k, 'devamsizlik': d}


def ayni_harf(klasor, fotograf=False):
    """Aynı harfli şubeler: 9/A muhasebe (AMP) ve 9/A muhasebe sınavlı (ATP; alan ayraç içinde, iç ayraçlı), 10/B bilişim AMP ve ATP
    (alan da aynı, yalnız program farklı). Her biri 6 öğrenci."""
    os.makedirs(klasor, exist_ok=True); out = {}
    for k in ('MF', 'MFS', 'BTA', 'BTT'):
        out[k] = os.path.join(klasor, k.lower() + '.pdf'); genel_liste(out[k], k, 6, fotograf)
    return out


if __name__ == '__main__':
    print(uret(sys.argv[1] if len(sys.argv) > 1 else 'ornek'))
