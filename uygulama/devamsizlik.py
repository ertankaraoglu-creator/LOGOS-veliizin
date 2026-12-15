"""Devamsızlık: e-Okul'un "Öğrenci Devamsızlık Toplamları" raporu (OOK08001R010) ve veliye devamsızlık mektubu (Ertan 15.12.2026).

Rapor: e-Okul › Ortaöğretim Kurum İşlemleri › Devamsızlık İşlemleri › Günlük Devamsızlık Girişi › Yazdır › OOK08001R010 Öğrenci
Devamsızlık Toplamları › Tümü › PDF. Bütün okul tek dosyada; şube başına sayfalar.
Düzen (gerçek raporda ölçüldü, 15.12.2026; 42 sayfa, 26 şube, 651 öğrenci; gerçek PDF depoya girmez):
  başlık  'T.C.' / 'İZMİR VALİLİĞİ' / 'Konak / … Lisesi Müdürlüğü' / '2026-2027 Öğretim Yılı AMP - 9. Sınıf / B Şubesi (HASTA VE YAŞLI
          HİZMETLERİ ALANI)' / 'Öğrenci Devamsızlık Toplamları'
  sütun   NUMARASI · ADI SOYADI · DÖNEMİ · "Sisteme Kayıt Edilen" ÖZÜRSÜZ ÖZÜRLÜ TOPLAM · "*Başarı Durumunu Etkileyen (Karne)" ÖZÜRSÜZ
          ÖZÜRLÜ TOPLAM (sayılar sağa yaslı; sütun, başlık sözcüğünün sağ kenarına en yakın olandır)
  satır   numara + ad + 'I.Dönem' + altı sayı ('57,5'); varsa 'II.Dönem' satırı; 'Toplamlar:' + altı sayı ('57.5'). Sınırı aşan öğrencinin
          Toplamlar satırının solunda '* Devamsızlıktan Başarısız'. Bir öğrencinin satırları sayfa sonunda bölünebilir.
  altbilgi raporun alındığı gün ve saat: '15/12/2026 20:20:58 4'.
Kullanılan sayı: "Başarı durumunu etkileyen (karne)" (Ertan: "pdf'te karne durumunu etkileyen kısım önemli"); sisteme kayıtlı sayılar da
saklanır, farklıysa mektupta not düşülür. Veri en azlığı: kasaya öğrencinin numarası ve sayıları yazılır; ad yalnız eşleştirme için okunur.

Mektup: Millî Eğitim Bakanlığı Ortaöğretim Kurumları Yönetmeliği md. 35 ve 36 (mevzuat.gov.tr'deki güncel metin, 15.12.2026'da okundu;
son değişiklik md. 36/5-b için RG 22/2/2025-32821). Sınırlar md. 36/5-a (genel: özürsüz 10, toplam 30) ve 36/5-b (özel durumlar).
"""
import datetime, os, re

from uygulama import eokul as E

TUR_AD = 'Öğrenci devamsızlık toplamları'
RAPOR_YOLU = ("e-Okul › Ortaöğretim Kurum İşlemleri › Devamsızlık İşlemleri › Günlük Devamsızlık Girişi › Yazdır › "
              "OOK08001R010 Öğrenci Devamsızlık Toplamları › Tümü › PDF")
SINIF_BASLIK = re.compile(r'^(?P<y1>\d{4})\s*-\s*(?P<y2>\d{4})\s*Öğretim\s+Yılı\s*(?:(?P<prog>[A-ZÇĞİÖŞÜ]{2,6})\s*-\s*)?(?P<sev>\d{1,2})\.\s*Sınıf'
                          r'\s*/\s*(?P<sube>[A-ZÇĞİÖŞÜ0-9]{1,3})\s*Şubesi\s*(?P<alan>.*?)\s*$')
DONEM = re.compile(r'^(?P<d>I{1,3}|IV)\.?\s*Dönem$')
SAYI = re.compile(r'^\d{1,3}(?:[.,]\d{1,2})?$')
ALTBILGI = re.compile(r'(\d{2})/(\d{2})/(\d{4})\s+(\d{1,2}):(\d{2})(?::\d{2})?')

# Devamsızlık durumu (md. 36/5): kod → (ekrandaki ad, özürsüz sınır, toplam sınır). 'genel' Ayarlar'daki sınırları kullanır.
# Mektupta durumun adı yazılmaz (sağlık, koruma gibi kişisel bilgi): yalnız bendi ve sınırları yazılır.
DURUMLAR = [('genel', 'Genel (md. 36/5-a)', None, None),
            ('yakin', 'Birinci dereceden yakınını kaybetti (özürsüz 10, toplam 40)', 10, 40),
            ('tedavi', 'Sürekli ya da yatarak tedavi, organ nakli, koruma ve bakım, tutukluluk (özürsüz 10, toplam 60)', 10, 60),
            ('ozel', 'Kaynaştırma / bütünleştirme, özel eğitim meslek lisesi (özürsüz 20, toplam 70)', 20, 70)]
DURUM = {k: (a, so, st) for k, a, so, st in DURUMLAR}


class Hata(Exception):
    pass


def sayi(s):
    """'57,5' ya da '57.5' → 57.5."""
    return float(str(s).replace(',', '.'))


def sinirlar(ayarlar, durum=None):
    """Öğrencinin devamsızlık sınırları {ozursuz, toplam, durum, bent}: genel durumda Ayarlar'daki sınırlar."""
    a = ayarlar or {}; d = durum if durum in DURUM else 'genel'
    if d == 'genel':
        try: so, st = int(a.get('sinir_ozursuz') or 10), int(a.get('sinir_toplam') or 30)
        except (TypeError, ValueError): so, st = 10, 30
        return {'ozursuz': so, 'toplam': st, 'durum': 'genel', 'bent': 'a'}
    _, so, st = DURUM[d]
    return {'ozursuz': so, 'toplam': st, 'durum': d, 'bent': 'b'}


# ------------------------------------------------------------------ rapor
def rapor_mu(metin_anahtari):
    """İlk sayfanın boşluksuz büyük harfli yazısında bu raporun başlığı var mı (eokul.tur_bul da kullanır)."""
    return 'ÖĞRENCİDEVAMSIZLIKTOPLAMLARI' in metin_anahtari


def _sinif(m):
    alan_ham = E._dis_ayrac(E.buyuk(m.group('alan') or ''))
    prog = m.group('prog') or ''
    metin = f"{prog + ' - ' if prog else ''}{m.group('sev')}. Sınıf / {m.group('sube')} Şubesi {alan_ham} {m.group('y1')}-{m.group('y2')} I. Dönem"
    return E.baslik_coz(metin)              # genel listeyle aynı alan / dal / ek ayrımı


def _sutunlar(W):
    """Sayfanın sütun başlıkları: {'no_x1', 'ad_x0', 'donem_x0', 'sayilar': [(x1, grup, ad)] (6), 'ust'} ya da None."""
    def bul(metin): return [w for w in W if w['text'] == metin]
    no, donem = bul('NUMARASI'), bul('DÖNEMİ')
    adlar = [w for w in W if w['text'] == 'ADI']
    S = sorted([w for w in W if w['text'] in ('ÖZÜRSÜZ', 'ÖZÜRLÜ', 'TOPLAM')], key=lambda w: w['x0'])
    if not (no and donem and adlar and len(S) == 6): return None
    karne = [w for w in W if 'Karne' in w['text'] or w['text'].startswith('*Başarı')]
    ayrac = min((w['x0'] for w in karne), default=(S[2]['x1'] + S[3]['x0']) / 2)
    sayilar = [(w['x1'], 'karne' if w['x0'] >= ayrac - 10 else 'sistem', {'ÖZÜRSÜZ': 'ozursuz', 'ÖZÜRLÜ': 'ozurlu', 'TOPLAM': 'toplam'}[w['text']]) for w in S]
    if [g for _, g, _ in sayilar] != ['sistem'] * 3 + ['karne'] * 3: return None
    return {'no_x1': no[0]['x1'], 'ad_x0': adlar[0]['x0'], 'donem_x0': donem[0]['x0'], 'sayilar': sayilar, 'ust': max(w['bottom'] for w in S)}


def _satirlar(W, tol=3.0):
    L = []
    for w in sorted(W, key=lambda w: (w['top'], w['x0'])):
        if L and abs(L[-1]['top'] - w['top']) <= tol: L[-1]['w'].append(w)
        else: L.append({'top': w['top'], 'w': [w]})
    for s in L: s['w'].sort(key=lambda w: w['x0'])
    return L


def _degerler(ws, C):
    """Satırdaki sayılar → {'sistem': {ozursuz, ozurlu, toplam}, 'karne': {...}} (sütun: sağ kenarı en yakın başlık)."""
    out = {'sistem': {}, 'karne': {}}
    for w in ws:
        x1, g, ad = min(C['sayilar'], key=lambda c: abs(c[0] - w['x1']))
        out[g][ad] = sayi(w['text'])
    return out


def oku(pdf, dosya=''):
    """Açık pdfplumber belgesi → {'okul', 'yil', 'tarih', 'saat', 'ogrenciler': [...], 'siniflar': {anahtar: sınıf}, 'uyarilar': [...]}.
    Öğrenci: {no, ad, sinif (anahtar), donemler {'1': {sistem, karne}}, toplam {sistem, karne}, basarisiz}."""
    okul = None; il = ''; yil = None; tarih = None; saat = None; sinif = None; siniflar = {}
    ogr = []; uyar = []; cur = None; okunamayan = 0; tutarsiz = 0; sayfasiz = 0

    def bitir():
        nonlocal cur, tutarsiz
        if not cur: return
        if not cur['toplam'] and cur['donemler']:                      # 'Toplamlar' okunamadıysa dönemlerin toplamı
            cur['toplam'] = {g: {k: sum(d[g].get(k, 0) for d in cur['donemler'].values()) for k in ('ozursuz', 'ozurlu', 'toplam')} for g in ('sistem', 'karne')}
        if cur['toplam']:
            for g in ('sistem', 'karne'):
                t = cur['toplam'][g]
                if len(t) == 3 and abs(t['ozursuz'] + t['ozurlu'] - t['toplam']) > 0.01: tutarsiz += 1
            cur['ad'] = E.buyuk(' '.join(cur['ad'].split()))
            ogr.append(cur)
        cur = None

    for sn, sayfa in enumerate(pdf.pages, 1):
        W = sayfa.extract_words(x_tolerance=1.5, y_tolerance=2)
        C = _sutunlar([w for w in W if 85 < w['top'] < 125])
        bas_alt = C['ust'] if C else 115
        for s in _satirlar([w for w in W if w['top'] < bas_alt - 14], 2.0):     # başlık
            m = ' '.join(w['text'] for w in s['w'])
            if not okul: okul = E.okul_coz(m)
            if not il and E.buyuk(m).endswith('VALİLİĞİ'): il = E.baslik_harf(m[:-len('VALİLİĞİ')].strip())
            b = SINIF_BASLIK.match(' '.join(m.split()))
            if b:
                yeni = _sinif(b)
                if yeni:
                    yil = yil or yeni['yil']
                    k = E.sinif_anahtari(yeni)
                    if not sinif or k != sinif['anahtar']:
                        bitir(); sinif = dict(yeni, anahtar=k); siniflar.setdefault(k, sinif)
        alt_ust = sayfa.height; t = None                                     # altbilgi: raporun alındığı gün ve saat
        for s in _satirlar([w for w in W if w['top'] > sayfa.height * 0.75], 2.0):
            t = ALTBILGI.search(' '.join(w['text'] for w in s['w']))
            if t: alt_ust = s['top']; break
        if t and not tarih:
            try:
                tarih = datetime.date(int(t.group(3)), int(t.group(2)), int(t.group(1))).isoformat(); saat = f'{int(t.group(4)):02d}:{t.group(5)}'
            except ValueError: pass
        if not C:
            if any(w['top'] > 120 for w in W if SAYI.match(w['text'])): sayfasiz += 1
            continue
        for s in _satirlar([w for w in W if bas_alt + 1 < w['top'] < alt_ust - 1]):
            ws = s['w']
            no = [w for w in ws if w['x1'] <= C['ad_x0'] - 2 and w['text'].isdigit()]
            adw = [w for w in ws if w['x0'] >= C['ad_x0'] - 4 and w['x1'] <= C['donem_x0'] - 2]
            etiket = [w for w in ws if C['donem_x0'] - 8 <= w['x0'] < C['sayilar'][0][0] - 22]
            sayilar = [w for w in ws if w['x0'] >= C['sayilar'][0][0] - 22 and SAYI.match(w['text'])]
            et = ' '.join(w['text'] for w in etiket)
            if no:
                bitir()
                if not sinif: okunamayan += 1; continue
                cur = {'no': int(no[0]['text']), 'ad': '', 'sinif': sinif['anahtar'], 'donemler': {}, 'toplam': None, 'basarisiz': False}
            if cur is None:
                if sayilar or adw: okunamayan += 1
                continue
            ad_metin = ' '.join(w['text'] for w in adw)
            if 'Devamsızlıktan' in ad_metin or 'Başarısız' in ad_metin: cur['basarisiz'] = True
            elif ad_metin.strip('* '): cur['ad'] += ' ' + ad_metin              # sarılan uzun ad bir alt satırda devam eder
            if not sayilar: continue
            v = _degerler(sayilar, C)
            d = DONEM.match(et.replace(' ', ''))
            if d: cur['donemler'][str(len(d.group('d')) if d.group('d') != 'IV' else 4)] = v
            elif et.startswith('Toplam'): cur['toplam'] = v
            else: okunamayan += 1
    bitir()
    if not ogr: raise Hata('Bu PDF\'te öğrenci satırı okunamadı. Raporu e-Okul\'dan "Tümü" seçeneğiyle yeniden PDF olarak alıp deneyin.')
    gorulen = {}
    for o in ogr:
        if o['no'] in gorulen: uyar.append(f"Okul no {o['no']} raporda iki kez geçiyor; ikincisi alındı.")
        gorulen[o['no']] = o
    if okunamayan: uyar.append(f'{okunamayan} satır okunamadı (öğrencisi ya da sütunu belli değil); atlandı.')
    if tutarsiz: uyar.append(f'{tutarsiz} öğrencide özürsüz + özürlü toplamı tutmuyor; rapordaki toplam kullanıldı.')
    if sayfasiz: uyar.append(f'{sayfasiz} sayfanın sütun başlıkları bulunamadı; o sayfalar atlandı.')
    if not tarih: uyar.append('Raporun alındığı gün okunamadı; bugünün tarihi kullanılacak.')
    return {'dosya': os.path.basename(dosya), 'tur': 'devamsizlik', 'tur_ad': TUR_AD, 'sayfa': len(pdf.pages),
            'okul': dict(okul or {}, il=il) if (okul or il) else None, 'yil': yil, 'tarih': tarih, 'saat': saat,
            'ogrenciler': list(gorulen.values()), 'siniflar': siniflar, 'uyarilar': uyar}


def dosya_oku(yol):
    """PDF yolu → oku() sonucu. Başka bir e-Okul raporuysa ne olduğunu söyleyen Hata."""
    with E._ac(yol) as pdf:
        ilk = E.anahtar(pdf.pages[0].extract_text(x_tolerance=1.5) or '') if pdf.pages else ''
        if not rapor_mu(ilk):
            tur = E.tur_bul(pdf)
            ne = E.TURLER.get(tur) if tur else None
            raise Hata(f'{os.path.basename(yol)}: bu PDF ' + (f'"{ne}" raporu' if ne else 'tanınan bir devamsızlık raporu değil') +
                       '. Beklenen rapor: OOK08001R010 Öğrenci Devamsızlık Toplamları.')
        return oku(pdf, yol)


# ------------------------------------------------------------------ kasadaki kayıt ve eşleştirme
def eslestir(rapor, ogrenciler):
    """Rapordaki öğrencileri kasadaki listeyle numara ve adla eşleştirir.
    → (kayitlar {no: {...}}, ozet {eslesen, kasada_yok [{no, ad, sinif}], ad_farkli [{no, rapordaki, kasadaki}], basarisiz})."""
    O = {str(o['no']): o for o in ogrenciler or []}
    kay = {}; yok = []; farkli = []; S = rapor.get('siniflar') or {}
    for r in rapor['ogrenciler']:
        o = O.get(str(r['no']))
        if not o:
            yok.append({'no': r['no'], 'ad': r['ad'], 'sinif': E.sube_kisa(S.get(r['sinif']) or {})}); continue
        if E.anahtar(o['ad']) != E.anahtar(r['ad']):
            farkli.append({'no': r['no'], 'rapordaki': r['ad'], 'kasadaki': o['ad']}); continue
        kay[str(r['no'])] = {'donemler': r['donemler'], 'toplam': r['toplam'], 'basarisiz': bool(r['basarisiz']),
                             'tarih': rapor.get('tarih'), 'saat': rapor.get('saat')}
    return kay, {'eslesen': len(kay), 'kasada_yok': yok, 'ad_farkli': farkli,
                 'basarisiz': sum(1 for k in kay.values() if k['basarisiz'])}


def karne(k):
    """Kayıttan başarı durumunu etkileyen toplam: {ozursuz, ozurlu, toplam}."""
    t = (k or {}).get('toplam') or {}
    g = t.get('karne') or {}
    return {a: float(g.get(a) or 0) for a in ('ozursuz', 'ozurlu', 'toplam')}


def durum(k, sinir):
    """Öğrencinin durumu: {'kod': normal|yaklasti|sinirda|asti, kalan_ozursuz, kalan_toplam, ...}. Sınırı 'aşan' (md. 36/5-a) sınırdan büyüktür;
    e-Okul 'Devamsızlıktan Başarısız' dediyse de aştı sayılır. Yaklaştı: özürsüzde 3, toplamda 5 günden az kaldı."""
    K = karne(k); so, st = sinir['ozursuz'], sinir['toplam']
    ko, kt = so - K['ozursuz'], st - K['toplam']
    if (k or {}).get('basarisiz') or ko < 0 or kt < 0: kod = 'asti'
    elif ko == 0 or kt == 0: kod = 'sinirda'
    elif ko <= 3 or kt <= 5: kod = 'yaklasti'
    else: kod = 'normal'
    return dict(K, kod=kod, kalan_ozursuz=ko, kalan_toplam=kt, sinir_ozursuz=so, sinir_toplam=st)


DURUM_AD = {'normal': 'Sınırın altında', 'yaklasti': 'Sınıra yaklaştı', 'sinirda': 'Sınırda', 'asti': 'Sınırı aştı'}


# ------------------------------------------------------------------ mektup metinleri
def gun(n):
    n = float(n)
    s = str(int(n)) if n == int(n) else str(n).replace('.', ',')
    return f'{s} gün'


def durum_cumlesi(D, sinir):
    """Mektuptaki durum kutusunun cümlesi."""
    so, st = sinir['ozursuz'], sinir['toplam']
    if D['kod'] == 'asti':
        asan = [ad for ad, k in (('özürsüz', D['kalan_ozursuz']), ('toplam', D['kalan_toplam'])) if k < 0] or ['devamsızlık']
        return ('Öğrencinizin ' + ' ve '.join(asan) + ' devamsızlığı yönetmelikte belirtilen süreyi aşmıştır. Yönetmeliğin 36. maddesinin '
                '5. fıkrası gereğince öğrenciniz ders puanları ne olursa olsun bu öğretim yılında başarısız sayılır ve durumu bu yazıyla '
                'tarafınıza bildirilir.')
    if D['kod'] == 'sinirda':
        dolan = [f'{ad} devamsızlık süresi ({gun(n)})' for ad, k, n in (('özürsüz', D['kalan_ozursuz'], so), ('toplam', D['kalan_toplam'], st)) if k == 0]
        return ('Öğrencinizin ' + ' ve '.join(dolan) + ' dolmuştur. Bundan sonra yapacağı her devamsızlık sınırı aşar ve öğrenciniz ders puanları '
                'ne olursa olsun başarısız sayılır. Öğrencinizin okula devamını sağlamanızı önemle rica ederiz.')
    kalan = f"Özürsüz devamsızlık sınırına {gun(D['kalan_ozursuz'])}, toplam devamsızlık sınırına {gun(D['kalan_toplam'])} kalmıştır."
    if D['kod'] == 'yaklasti':
        return kalan + ' Öğrencinizin devamsızlığı sınıra yaklaşmıştır; okula düzenli devamını sağlamanızı önemle rica ederiz.'
    return kalan + ' Öğrencinizin okula düzenli devamını sağlamanız için gereken desteği vermenizi rica ederiz.'


def hukumler(sinir, meslek=False):
    """Mektuptaki yönetmelik bilgilendirmesi: [(dayanak, metin)]. Metinler yönetmeliğin güncel hâlinden, sadeleştirilmeden kısaltılarak."""
    so, st = sinir['ozursuz'], sinir['toplam']
    if sinir['bent'] == 'a':
        h3 = (f'Devamsızlık süresi özürsüz {so} günü, toplamda {st} günü aşan öğrenciler, ders puanları ne olursa olsun başarısız sayılır ve '
              'durumları yazılı olarak velilerine bildirilir.', 'md. 36/5-a')
    else:
        h3 = (f'Öğrencinize yönetmeliğin 36. maddesinin 5. fıkrasının (b) bendi kapsamında özürsüz {so} günü geçmemek kaydıyla toplam {st} gün '
              'devamsızlık süresi uygulanır. Bu süreyi aşan öğrenci, ders puanları ne olursa olsun başarısız sayılır.', 'md. 36/5')
    h5 = ('Devamsızlık süresini dolduran ve öğrenim hakkı bulunan öğrenciler o öğretim yılında derslere devam edemez, sınavlara giremez; '
          'teşekkür, takdir, onur ve üstün başarı belgesi alamaz.')
    if meslek: h5 += ' Varsa işletmeyle yapılan sözleşmeleri feshedilerek sigorta çıkışları yapılır.'
    return [('md. 36/1', 'Okula devam zorunludur. Veliler, öğrencilerinin okula devamını sağlamakla yükümlüdür.'),
            ('md. 36/2-b, 35/1', 'Günlük ders saatinin 2/3\'ü ve daha fazlasına gelmeyen öğrencinin devamsızlığı bir gün, diğerleri yarım gün '
                                 'sayılır. Her beş geç kalma yarım gün devamsızlıktan sayılır.'),
            (h3[1], h3[0]),
            ('md. 36/7', 'Devamsızlığa ilişkin özür belgesi ya da yazılı veli beyanı, özür gününü izleyen en geç 5 iş günü içinde velisi '
                         'tarafından okul yönetimine verilir.'),
            ('md. 36/5-b', h5)]


def meslek_okulu(okul_adi):
    return 'MESLEK' in E.buyuk(okul_adi or '')
