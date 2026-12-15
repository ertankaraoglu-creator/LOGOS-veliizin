"""Belgeler (PDF, ReportLab; yazı tipi Liberation Sans): veli izin dilekçesi ve öğrenci belgesi. Yazdırma.

Belgeler bu bilgisayarda ŞİFRESİZ PDF olarak `Belgeler/<yıl>/` klasörüne yazılır (yazdırmak için; LOGOS Disiplin'deki düzen); Ayarlar'dan
silinir. Kasaya PDF yazılmaz. "Kaydet ve yazdır" PDF'i varsayılan yazıcıya gönderir (`yazdir`); gönderilemezse PDF'i açar.

Dilekçe: eski tek dosyalı HTML'deki kağıt düzeni: logo, antet (T.C. / KAYMAKAMLIK ya da VALİLİK / … Müdürlüğüne), sağda tarih, Konu,
dilekçe cümlesi, bilgi tablosu, dilekçeyi verenin imzası, okul idaresinin onay kutusu, altta kayıt no.
Öğrenci belgesi: e-Okul'un "Öğrenci Belgesi" düzeni (Ertan 03.11.2026): antet, ÖĞRENCİ BELGESİ, alanlar, sağda fotoğraf, iki cümle,
müdür yardımcısı ve okul müdürü imzaları.
Devamsızlık mektubu (Ertan 15.12.2026): tek A4; antet, öğrenci, dönem dönem devamsızlık, sınır ve kalan, değerlendirme, yönetmelik hükümleri,
velinin beyanı ve okul idaresinin imzası (`mektup`; metinler devamsizlik.py'de). Siyah beyaz yazıcıya uygun renkler.
"""
import base64, datetime, io, os, re, subprocess, sys, time
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Flowable, Image, KeepInFrame, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from uygulama import eokul as E, izin as IZ, ogrenci as OG, yerel, surum

FONT, FONT_B = 'LiberationSans', 'LiberationSans-Bold'
GRI = colors.HexColor('#6b7280'); CIZGI = colors.HexColor('#9ca3af'); ACIK = colors.HexColor('#f1f1f1')
_hazir = False


class Hata(Exception):
    """Kullanıcıya gösterilecek Türkçe hata (belge yazılamadı)."""


def fontlar():
    global _hazir
    if _hazir: return
    k = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fontlar')
    pdfmetrics.registerFont(TTFont(FONT, os.path.join(k, 'LiberationSans-Regular.ttf')))
    pdfmetrics.registerFont(TTFont(FONT_B, os.path.join(k, 'LiberationSans-Bold.ttf')))
    pdfmetrics.registerFontFamily(FONT, normal=FONT, bold=FONT_B, italic=FONT, boldItalic=FONT_B)
    _hazir = True


def st(boy=11, kalin=False, hiza=TA_LEFT, girinti=0, satir=None, renk=colors.black, once=0, sonra=0):
    return ParagraphStyle('s', fontName=FONT_B if kalin else FONT, fontSize=boy, leading=satir or boy * 1.35, alignment=hiza,
                          firstLineIndent=girinti, textColor=renk, spaceBefore=once, spaceAfter=sonra)


def e(s):
    return escape(str(s or ''))


def antet(okul, hitap=False):
    """['T.C.', 'KONAK KAYMAKAMLIĞI', 'Konak Atatürk Mesleki ve Teknik Anadolu Lisesi Müdürlüğüne'] (hitap) ya da MÜDÜRLÜĞÜ.
    LOGOS Ders Dağıtım ve Disiplin'deki kural: ilçe varsa ve Merkez değilse KAYMAKAMLIĞI, yoksa VALİLİĞİ."""
    il, ilce, ad = (okul.get('il') or '').strip(), (okul.get('ilce') or '').strip(), (okul.get('ad') or '').strip()
    B = E.buyuk
    idari = f'{B(ilce)} KAYMAKAMLIĞI' if ilce and B(ilce) != 'MERKEZ' else (f'{B(il)} VALİLİĞİ' if il else '')
    ad = okul_adi(okul)
    md = (ad + ' Müdürlüğüne') if hitap else (B(ad) + ' MÜDÜRLÜĞÜ')
    return [s for s in ('T.C.', idari, md) if s]


def okul_adi(okul):
    """Okulun adı başlık harfleriyle, 'Müdürlüğü' eki atılmış, 'Ve' küçük: 'Konak Atatürk Mesleki ve Teknik Anadolu Lisesi'."""
    ad = re.sub(r'\s+Müdürlüğü(ne)?$', '', (okul.get('ad') or '').strip(), flags=re.I)
    return re.sub(r'\b(Ve|İle)\b', lambda m: m.group(1).lower() if m.group(1) == 'Ve' else 'ile', E.baslik_harf(ad))


def klasor(yil=None):
    k = os.path.join(yerel.ayar_klasoru(), 'Belgeler')
    return os.path.join(k, str(yil)) if yil else k


def dosya_adi(s):
    return re.sub(r'[\\/:*?"<>|]+', '-', ' '.join(str(s).split()))[:120].strip(' .')


def _foto(o, w_mm, h_mm):
    """Öğrencinin fotoğrafı (data URL) → ReportLab Image; döndürme uygulanır. Yoksa None."""
    d = o.get('foto')
    if not d or ',' not in d: return None
    try:
        from PIL import Image as PI
        im = PI.open(io.BytesIO(base64.b64decode(d.split(',', 1)[1]))).convert('RGB')
        don = int(o.get('foto_donus') or 0) % 360
        if don: im = im.rotate(-don, expand=True)
        b = io.BytesIO(); im.save(b, 'JPEG', quality=88); b.seek(0)
        return Image(b, width=w_mm * mm, height=h_mm * mm)
    except Exception:
        return None


def _kaydet(doc, akis, gecici, yol, alt):
    try:
        doc.build(akis, onFirstPage=alt, onLaterPages=alt)
    except Exception:
        _sil(gecici); raise
    for i in range(20):                                         # Windows: PDF okuyucuda açık dosyanın yerine yazılamaz
        try:
            os.replace(gecici, yol); return
        except PermissionError:
            if i == 19:
                _sil(gecici); raise Hata('Belge yazılamadı: aynı belge şu an bir PDF okuyucuda açık. Onu kapatıp yeniden deneyin.')
            time.sleep(0.1)


def _sil(y):
    try: os.remove(y)
    except OSError: pass


# ------------------------------------------------------------------ veli izin dilekçesi
def dilekce(yol, okul, ayarlar, kayit, ogrenci, sinif, logo=None):
    """kayit: izin.duzelt çıktısı + no (kayıt numarası, 'YYYY-YY/0001'). ogrenci: kasadaki öğrenci. sinif: {sinif, alan, dal, kisa}.
    ayarlar: {dilekce_metin, dilekce_konu, onay_kutusu, onay_ad, onay_unvan, logo_goster, kayit_no_goster}."""
    fontlar(); os.makedirs(os.path.dirname(yol), exist_ok=True)
    gecici = yol + '.yaziliyor'
    doc = SimpleDocTemplate(gecici, pagesize=A4, leftMargin=22 * mm, rightMargin=20 * mm, topMargin=14 * mm, bottomMargin=14 * mm,
                            title='Veli izin dilekçesi', author=surum.AD, subject=okul.get('ad') or '')
    G = A4[0] - 42 * mm
    A = antet(okul, hitap=True)
    ust = [[_logo(logo, ayarlar), Paragraph('<br/>'.join(e(s) for s in A[:-1]), st(12.5, True, TA_CENTER, satir=17)),
            Paragraph(IZ.tarih_uzun(kayit['tarih']), st(11, hiza=TA_RIGHT))]]
    T = Table(ust, colWidths=[30 * mm, G - 70 * mm, 40 * mm])
    T.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                           ('TOPPADDING', (0, 0), (-1, -1), 0)]))
    akis = [T, Paragraph(e(A[-1]), st(12.5, True, TA_CENTER)), Spacer(1, 10 * mm)]
    akis.append(Paragraph(f"<b>Konu:</b> {e(ayarlar.get('dilekce_konu') or IZ.VARSAYILAN_KONU)}", st(12)))
    akis.append(Spacer(1, 6 * mm))
    # dilekçe cümlesi: tarih ve toplam kalın
    metin = e(IZ.metin(ayarlar.get('dilekce_metin') or IZ.VARSAYILAN_METIN, kayit, {'ad': ogrenci['ad'], 'sinif': E.sinif_metni(sinif), 'no': ogrenci['no']}))
    for parca in (IZ.tarihler_cumlesi(kayit['gunler']), IZ.toplam_metni(kayit['toplam'])):
        if parca: metin = metin.replace(e(parca), f'<b>{e(parca)}</b>', 1)
    akis.append(Paragraph(metin, st(12, hiza=TA_JUSTIFY, girinti=12.5 * mm, satir=18)))
    akis.append(Spacer(1, 8 * mm))
    # bilgi tablosu
    v = kayit['veli']; yak = IZ.yakinlik_metni(v.get('yakinlik'), v.get('yakinlik_aciklama'))
    alan_dal = E.alan_metni(sinif)                                        # 'Muhasebe ve Finansman (sınavlı)'
    satirlar = [[('k', 'Adı soyadı'), ('v', ogrenci['ad']), ('k', 'Okul no'), ('v', str(ogrenci['no']))],
                [('k', 'Sınıfı'), ('v', E.sinif_metni(sinif)), ('k', 'Alanı'), ('v', alan_dal or '-')],
                [('k', 'Baba adı'), ('v', ogrenci.get('baba') or '-'), ('k', 'Anne adı'), ('v', ogrenci.get('anne') or '-')],
                [('k', 'İzin günleri'), ('v3', IZ.gunler_listesi(kayit['gunler']) + (f". Toplam <b>{IZ.gun_sayisi_metni(kayit['toplam'])}</b>" if len(IZ.gruplar(kayit['gunler'])) > 1 else ''))]]
    veren = f"{e(v['ad'])} (öğrencinin {e(yak)})"
    if v.get('tc'): veren += f", T.C. kimlik no {e(v['tc'])}"
    if v.get('tel'): veren += f", tel. {e(v['tel'])}"
    satirlar.append([('k', 'Dilekçeyi veren'), ('v3', veren)])
    H, sty = [], [('GRID', (0, 0), (-1, -1), 0.6, colors.HexColor('#555555')), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                  ('LEFTPADDING', (0, 0), (-1, -1), 2.6 * mm), ('RIGHTPADDING', (0, 0), (-1, -1), 2.6 * mm),
                  ('TOPPADDING', (0, 0), (-1, -1), 1.6 * mm), ('BOTTOMPADDING', (0, 0), (-1, -1), 1.6 * mm)]
    for i, r in enumerate(satirlar):
        row = []
        for j, (t, x) in enumerate(r):
            if t == 'k':
                row.append(Paragraph(e(x), st(11, True, satir=14))); sty.append(('BACKGROUND', (j, i), (j, i), ACIK))
            else: row.append(Paragraph(x if t == 'v3' and ('<b>' in x or '&' in x) else (x if t == 'v3' else e(x)), st(11, satir=14)))
        if len(r) == 2: sty.append(('SPAN', (1, i), (3, i)))
        while len(row) < 4: row.append('')
        H.append(row)
    T = Table(H, colWidths=[G * .27, G * .33, G * .17, G * .23]); T.setStyle(TableStyle(sty))
    akis.append(T)
    o = IZ.devamsizlik_ozeti(kayit, {'ozursuz': ayarlar.get('sinir_ozursuz'), 'toplam': ayarlar.get('sinir_toplam')})
    if o: akis += [Spacer(1, 5 * mm), _devamsizlik_bolumu(IZ.devamsizlik_metni(o, kayit['tarih']), G)]
    akis.append(Spacer(1, 9 * mm if o else 12 * mm))
    # imza
    tel = Paragraph(f"Telefon: {e(v['tel'])}" if v.get('tel') else '', st(11))
    imza = Table([[Paragraph('İmza', st(9, renk=GRI))], [Paragraph(f"<b>{e(v['ad'])}</b>", st(11.5, hiza=TA_CENTER))],
                  [Paragraph(f'Öğrencinin {e(yak)}', st(11, hiza=TA_CENTER))]], colWidths=[64 * mm])
    imza.setStyle(TableStyle([('LINEBELOW', (0, 0), (0, 0), 0.7, colors.black), ('BOTTOMPADDING', (0, 0), (0, 0), 14 * mm),
                              ('TOPPADDING', (0, 0), (-1, -1), 1), ('BOTTOMPADDING', (0, 1), (-1, -1), 1)]))
    T = Table([[tel, imza]], colWidths=[G - 64 * mm, 64 * mm]); T.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'BOTTOM'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0)]))
    akis.append(T)
    if ayarlar.get('onay_kutusu', True):
        sol = [Paragraph('<b>Okul idaresi</b>', st(11)), Paragraph('Öğrencinin yukarıda belirtilen günlerde izinli sayılması uygundur.', st(10.5, satir=14)),
               Spacer(1, 4 * mm), Paragraph('Tarih: ...... / ...... / 20......', st(10.5))]
        sag = [Spacer(1, 13 * mm), Paragraph(e(ayarlar.get('onay_ad') or '') or '&nbsp;', st(11, True, TA_CENTER)), Paragraph(e(ayarlar.get('onay_unvan') or 'Müdür Yardımcısı'), st(10.5, hiza=TA_CENTER))]
        T = Table([[sol, sag]], colWidths=[G - 62 * mm, 62 * mm])
        T.setStyle(TableStyle([('BOX', (0, 0), (-1, -1), 0.7, colors.HexColor('#555555')), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                               ('TOPPADDING', (0, 0), (-1, -1), 3.5 * mm), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5 * mm), ('LEFTPADDING', (0, 0), (-1, -1), 4 * mm), ('RIGHTPADDING', (0, 0), (-1, -1), 4 * mm)]))
        akis += [Spacer(1, 12 * mm), KeepTogether([T])]
    kayit_no = kayit.get('no_metni') if ayarlar.get('kayit_no_goster', True) else ''

    def alt(c, d):
        c.saveState(); c.setFont(FONT, 7.5); c.setFillColor(GRI)
        if kayit_no: c.drawString(22 * mm, 9 * mm, f'Kayıt no: {kayit_no}')
        c.drawRightString(A4[0] - 20 * mm, 9 * mm, f'{surum.AD} · {time.strftime("%d.%m.%Y %H:%M")}'); c.restoreState()
    _kaydet(doc, akis, gecici, yol, alt)
    return yol


def _devamsizlik_bolumu(m, G):
    """Dilekçenin devamsızlık bölümü (devamsızlık mektubu gibi): başlık, sayılar, sınırlar, velinin öğrendim cümlesi. Tek parça."""
    S = m['sutunlar']; n = len(S)
    H = [[Paragraph(e(m['baslik']), st(11, True, satir=14))] + [''] * (n - 1),
         [Paragraph(e(a), st(10, True, TA_CENTER, satir=13)) for a, _ in S],
         [Paragraph(e(v), st(11.5, True, TA_CENTER, satir=14)) for _, v in S]]
    alt = (e(m['cumle']) + '<br/>' if m['cumle'] else '') + e(m['onay'])
    H.append([Paragraph(alt, st(10.5, satir=14))] + [''] * (n - 1))
    T = Table(H, colWidths=[G / n] * n)
    T.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.6, colors.HexColor('#555555')), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                           ('SPAN', (0, 0), (-1, 0)), ('SPAN', (0, 3), (-1, 3)), ('BACKGROUND', (0, 0), (-1, 1), ACIK),
                           ('LEFTPADDING', (0, 0), (-1, -1), 2.6 * mm), ('RIGHTPADDING', (0, 0), (-1, -1), 2.6 * mm),
                           ('TOPPADDING', (0, 0), (-1, -1), 1.6 * mm), ('BOTTOMPADDING', (0, 0), (-1, -1), 1.6 * mm)]))
    return KeepTogether([T])


def _logo(logo, ayarlar):
    if not logo or not ayarlar.get('logo_goster', True): return ''
    try:
        b = io.BytesIO(base64.b64decode(logo.split(',', 1)[1])); return Image(b, width=20 * mm, height=20 * mm, kind='proportional')
    except Exception:
        return ''


# ------------------------------------------------------------------ öğrenci belgesi
def ogrenci_belgesi(yol, okul, ayarlar, ogrenci, sinif, tarih, kisi=None):
    """e-Okul'un Öğrenci Belgesi düzeni. kisi: alanları elle tamamlanmış kopya (tc, dogum_yeri, burslu, dal...). ayarlar:
    {belge_mudur, belge_mudur_yrd, belge_burslu ('- / -'), belge_metin}."""
    fontlar(); os.makedirs(os.path.dirname(yol), exist_ok=True)
    o = dict(ogrenci, **(kisi or {})); gecici = yol + '.yaziliyor'
    doc = SimpleDocTemplate(gecici, pagesize=A4, leftMargin=22 * mm, rightMargin=20 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                            title='Öğrenci belgesi', author=surum.AD, subject=okul.get('ad') or '')
    G = A4[0] - 42 * mm
    okul_kisa = okul_adi(okul); il = E.buyuk(okul.get('il') or '')
    satir2 = f'{il} VALİLİĞİ' if il else ''
    satir3 = (f"{E.baslik_harf(okul['ilce'])} / " if okul.get('ilce') else '') + f'{okul_kisa} Müdürlüğü'
    akis = [Paragraph('<br/>'.join(f'<b>{e(x)}</b>' for x in ('T.C.', satir2, satir3) if x), st(11, hiza=TA_CENTER, satir=15)),
            Spacer(1, 18 * mm), Paragraph('<b>ÖĞRENCİ BELGESİ</b>', st(12.5, hiza=TA_CENTER)), Spacer(1, 12 * mm)]
    okul_ad = E.buyuk(okul_kisa)
    if sinif.get('program_ad'): okul_ad += f" ({sinif['program_ad']})"
    alan_dal = sinif.get('alan', '')
    if alan_dal: alan_dal += ' ALANI' + (f" ({sinif['ek']})" if sinif.get('ek') else '')       # e-Okul yazımı: '… ALANI (SINAVLI)'
    if o.get('dal') or sinif.get('dal'): alan_dal += f" / {E.baslik_harf(o.get('dal') or sinif.get('dal'))}"
    sinif_metni = f"{sinif.get('program') + ' - ' if sinif.get('program') else ''}{sinif.get('seviye', '')}. Sınıf / {sinif.get('sube', '')} Şubesi" if sinif.get('seviye') else sinif.get('sinif', '')
    alanlar = [('Öğrencinin Adı Soyadı', o['ad']), ('T.C. Kimlik Numarası', o.get('tc') or ''), ('Baba Adı', o.get('baba') or ''),
               ('Anne Adı', o.get('anne') or ''), ('Doğum Yeri', o.get('dogum_yeri') or ''), ('Doğum Tarihi', IZ.tarih_kisa(o['dogum']).replace('.', '/') if o.get('dogum') else ''),
               ('Okulu', okul_ad), ('Alanı/Dalı', alan_dal or '-'), ('Sınıfı', sinif_metni), ('Numarası', str(o['no'])),
               ('Öğrenci Belgesinin Alındığı Tarih', IZ.tarih_kisa(tarih).replace('.', '/')), ('Burslu / Yatılı', o.get('burslu') or ayarlar.get('belge_burslu') or '- / -')]
    V = [[Paragraph(e(k), st(9.5, satir=13)), Paragraph(': ' + (e(v) if v else '<font color="#9ca3af">…………………</font>'), st(9.5, satir=13))] for k, v in alanlar]
    T = Table(V, colWidths=[54 * mm, G - 54 * mm - 48 * mm])
    T.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('TOPPADDING', (0, 0), (-1, -1), 2.2 * mm), ('BOTTOMPADDING', (0, 0), (-1, -1), 2.2 * mm)]))
    foto = _foto(o, 36, 46) or Table([['']], colWidths=[36 * mm], rowHeights=[46 * mm], style=[('BOX', (0, 0), (-1, -1), 0.4, CIZGI)])
    D = Table([[T, foto]], colWidths=[G - 48 * mm, 48 * mm])
    D.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0), ('ALIGN', (1, 0), (1, 0), 'RIGHT')]))
    akis += [D, Spacer(1, 16 * mm)]
    cocuk = 'kızı' if o.get('cinsiyet') == 'K' else ('oğlu' if o.get('cinsiyet') == 'E' else 'çocuğu')
    kalip = ayarlar.get('belge_metin') or 'Yukarıda açık kimliği yazılı {BABA} {COCUK} {OGRENCI} okulumuzun devamlı öğrencisidir.'
    c1 = kalip.replace('{BABA}', o.get('baba') or '…………').replace('{COCUK}', cocuk).replace('{OGRENCI}', o['ad'])
    akis += [Paragraph(e(c1), st(10.5, satir=15)), Spacer(1, 4 * mm),
             Paragraph(e(ayarlar.get('belge_metin2') or 'Bu belge öğrencinin isteği üzerine düzenlenerek kendisine verilmiştir.'), st(10.5, satir=15)), Spacer(1, 26 * mm)]
    imz = Table([[Paragraph(f"{e(E.buyuk(ayarlar.get('belge_mudur_yrd') or ''))}<br/>MÜDÜR YARDIMCISI", st(10, hiza=TA_CENTER, satir=14)),
                  Paragraph(f"{e(E.buyuk(ayarlar.get('belge_mudur') or ''))}<br/>OKUL MÜDÜRÜ", st(10, hiza=TA_CENTER, satir=14))]], colWidths=[G / 2, G / 2])
    akis.append(KeepTogether([imz]))

    def alt(c, d):                                              # resmî belge: altında program adı yazmaz (Ertan 03.11.2026)
        pass
    _kaydet(doc, akis, gecici, yol, alt)
    return yol


# ------------------------------------------------------------------ devamsızlık mektubu
# Okullar çoğu zaman siyah beyaz yazıcıdan çıkarır (Ertan 15.12.2026: "renkli yazılar silik çıkmasın"): yazı renkleri griye çevrilince de koyu
# kalır (parlaklık ≤ %35: lacivert %22, turuncu %31, kırmızı %29, ikincil gri %33); zeminler açık, çizgiler orta gri. Durumun anlamı renkte
# değil yazıda ("Değerlendirme: Sınırı aştı"). Sınama: api_sina mektubun siyah beyaz görüntüsünde yazının koyuluğunu ölçer.
LACIVERT = colors.HexColor('#1f3a75'); ZEMIN = colors.HexColor('#eef2f8'); KENAR = colors.HexColor('#7b879c'); IKINCIL = colors.HexColor('#4b5563')
DURUM_RENK = {'normal': ('#1f3a75', '#f3f6fb'), 'yaklasti': ('#9a3412', '#fff7ed'), 'sinirda': ('#b91c1c', '#fef2f2'), 'asti': ('#b91c1c', '#fef2f2')}


class _Baslik(Flowable):
    """Ortalanmış, harf aralıklı başlık ve altında ince çift çizgi (resmî ama özenli). k: boyut katsayısı."""
    def __init__(self, metin, alt, k=1.0):
        super().__init__(); self.metin, self.alt, self.k = metin, alt, k; self.en = 0; self.height = 13.5 * mm * k

    def wrap(self, en, *a): self.en = en; return en, self.height

    def draw(self):
        c = self.canv; k = self.k; c.setFillColor(LACIVERT); c.setFont(FONT_B, 13.5 * k)
        c.drawCentredString(self.en / 2, 7.8 * mm * k, self.metin, charSpace=1.6 * k)
        c.setFont(FONT, 8.5 * k); c.setFillColor(IKINCIL); c.drawCentredString(self.en / 2, 3.8 * mm * k, self.alt)
        c.setStrokeColor(LACIVERT); c.setLineWidth(1.1); c.line(0, 1.5 * mm * k, self.en, 1.5 * mm * k)
        c.setLineWidth(.35); c.line(0, .6 * mm * k, self.en, .6 * mm * k)


def _gun(n):
    n = float(n); return (str(int(n)) if n == int(n) else str(n).replace('.', ',')) + ' gün'


def _mektup_akisi(okul, ayarlar, M, logo, G, k=1.0):
    """Bir mektubun akışı. G: kullanılabilir genişlik (pt). k: yazı, boşluk ve dolgu katsayısı; mektup() sayfaya sığana kadar küçültür
    (sütun genişlikleri değişmez, yalnız yazı ve boşluklar küçülür: tablolar yazıyla aynı genişlikte kalır)."""
    def S(boy, kalin=False, hiza=TA_LEFT, satir=None, **x):
        return st(boy * k, kalin, hiza, satir=(satir or boy * 1.35) * k, **{a: (b * k if a in ('once', 'sonra', 'girinti') else b) for a, b in x.items()})
    def P(metin, *a, **x): return Paragraph(metin, S(*a, **x))
    def bosluk(v): return Spacer(1, v * mm * k)
    def dolgu(ust, alt, sol=None, sag=None):
        L = [('TOPPADDING', (0, 0), (-1, -1), ust * mm * k), ('BOTTOMPADDING', (0, 0), (-1, -1), alt * mm * k)]
        if sol is not None: L.append(('LEFTPADDING', (0, 0), (-1, -1), sol * mm))
        if sag is not None: L.append(('RIGHTPADDING', (0, 0), (-1, -1), sag * mm))
        return L
    def bolum(metin, sag=''):
        return P(f'<font name="{FONT_B}" color="#1f3a75">{e(metin)}</font>' + (f'  <font size="{8 * k:.2f}" color="#4b5563">{e(sag)}</font>' if sag else ''),
                 9, satir=12, once=3 * mm, sonra=1.3 * mm)

    A = antet(okul)
    T = Table([[_logo(logo, ayarlar), P('<br/>'.join(e(x) for x in A), 11.5, True, TA_CENTER, satir=15),
                P(IZ.tarih_kisa(M['tarih']), 10.5, hiza=TA_RIGHT)]], colWidths=[G * .15, G * .7, G * .15])
    T.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                           ('TOPPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 0)]))
    akis = [T, bosluk(4.5), _Baslik('ÖĞRENCİ DEVAMSIZLIK DURUMU BİLDİRİMİ', 'Ortaöğretim Kurumları Yönetmeliği md. 36 gereğince veli bilgilendirmesi', k),
            bosluk(3)]
    o = M['ogrenci']; v = M['veli']
    akis.append(P('Sayın Veli,', 11, satir=15))
    akis.append(P(f"Velisi bulunduğunuz, aşağıda bilgileri yazılı öğrencimizin e-Okul sisteminde <b>{e(IZ.tarih_uzun(M['rapor_tarihi']))}</b> "
                  "tarihi itibarıyla kayıtlı devamsızlık durumu ve devamsızlıkla ilgili yönetmelik hükümleri aşağıda bilgilerinize sunulmuştur.",
                  10.5, hiza=TA_JUSTIFY, girinti=10 * mm, satir=14.5, once=1 * mm))
    # öğrenci
    H = [[P('Adı soyadı', 9.5, True, satir=12), P(e(o['ad']), 10.5, True, satir=13), P('Okul no', 9.5, True, satir=12), P(e(o['no']), 10.5, satir=13)],
         [P('Sınıfı', 9.5, True, satir=12), P(e(o['sinif']), 10.5, satir=13), P('Alanı / dalı', 9.5, True, satir=12), P(e(o.get('alan') or '-'), 10, satir=12.5)]]
    T = Table(H, colWidths=[G * .17, G * .38, G * .16, G * .29])
    T.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), .5, KENAR), ('BACKGROUND', (0, 0), (0, -1), ZEMIN), ('BACKGROUND', (2, 0), (2, -1), ZEMIN),
                           ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), *dolgu(1.1, 1.2, 2.4)]))
    akis += [bolum('ÖĞRENCİ'), T]
    # devamsızlık tablosu
    Sn = M['sinir']; D = M['durum']
    def h(x, kalin=False, renk=colors.black, boy=10.5): return P(x, boy, kalin, TA_CENTER, satir=13, renk=renk)
    R = [[h(x, True, colors.white, 9.5) for x in ('Dönem', 'Özürsüz', 'Özürlü', 'Toplam')]]
    R += [[h(ad), h(_gun(d['ozursuz'])), h(_gun(d['ozurlu'])), h(_gun(d['toplam']))] for ad, d in M['donemler']]
    t = M['toplam']
    R.append([h('Toplam', True), h(_gun(t['ozursuz']), True), h(_gun(t['ozurlu']), True), h(_gun(t['toplam']), True)])
    R.append([h('Yönetmelikteki sınır', boy=9.5), h(_gun(Sn['ozursuz'])), h('—'), h(_gun(Sn['toplam']))])
    def kalan(n): return f'aşıldı ({_gun(-n)})' if n < 0 else _gun(n)
    kr = colors.HexColor(DURUM_RENK[D['kod']][0])
    R.append([h('Kalan süre', boy=9.5), h(kalan(D['kalan_ozursuz']), True, kr if D['kalan_ozursuz'] <= 3 else colors.black), h('—'),
              h(kalan(D['kalan_toplam']), True, kr if D['kalan_toplam'] <= 5 else colors.black)])
    n = len(R)
    T = Table(R, colWidths=[G * .31, G * .23, G * .23, G * .23])
    T.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), .5, KENAR), ('BACKGROUND', (0, 0), (-1, 0), LACIVERT), ('BACKGROUND', (0, n - 3), (-1, n - 3), ZEMIN),
                           ('LINEABOVE', (0, n - 3), (-1, n - 3), 1, LACIVERT), ('LINEABOVE', (0, n - 2), (-1, n - 2), 1, LACIVERT),
                           ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), *dolgu(.9, 1)]))
    akis += [bolum('DEVAMSIZLIK DURUMU', '(gün; başarı durumunu etkileyen, karneye yansıyan devamsızlık)'), T]
    if M.get('sistem_notu'): akis.append(P(e(M['sistem_notu']), 8, renk=IKINCIL, satir=10.5, once=1 * mm))
    renk, zemin = DURUM_RENK[D['kod']]
    kutu = Table([[P(f'<font name="{FONT_B}" color="{renk}">Değerlendirme: {e(M["durum_ad"])}</font><br/>{e(M["durum_cumlesi"])}', 10, satir=13.2)]], colWidths=[G])
    kutu.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), colors.HexColor(zemin)), ('LINEBEFORE', (0, 0), (0, -1), 3, colors.HexColor(renk)),
                              *dolgu(1.8, 2, 3.5, 3)]))
    akis += [bosluk(2), kutu]
    # yönetmelik
    Y = [[P(f'{i}.', 8.8, True, satir=11, renk=LACIVERT), P(f'{e(m)} <font color="#4b5563">({e(d)})</font>', 8.8, hiza=TA_JUSTIFY, satir=11)]
         for i, (d, m) in enumerate(M['hukumler'], 1)]
    T = Table(Y, colWidths=[G * .04, G * .96])
    T.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0), *dolgu(.35, .45)]))
    akis += [bolum('YÖNETMELİK HÜKÜMLERİ', '(MEB Ortaöğretim Kurumları Yönetmeliği)'), T]
    # imzalar: velinin beyanı (solda, iki sütunlu alanlar) ve okul idaresi (sağda)
    GV = G * .66 - 7 * mm                                                   # veli kutusunun iç genişliği
    def et(x): return P(e(x), 8.5, renk=IKINCIL, satir=11.5)
    def de(x, kalin=False): return P(x, 10, kalin, satir=12.5)
    nokta = '<font color="#9ca3af">' + '.' * 34 + '</font>'
    ad = (f'<b>{e(v["ad"])}</b>' if v.get('ad') else nokta) + f' <font color="#1f2937">(öğrencinin {e(v["yakinlik"])})</font>'
    F = [[et('Adı soyadı'), de(ad), '', '']]; tam = [0]                      # tam: dört sütuna yayılan satırlar
    if v.get('tc') and v.get('tel'): F.append([et('T.C. kimlik no'), de(e(v['tc'])), et('Cep telefonu'), de(e(v['tel']))])
    elif v.get('tc') or v.get('tel'):                                       # yalnız biri yazıldıysa boş alan ("-") basılmaz
        tam.append(len(F)); F.append([et('T.C. kimlik no' if v.get('tc') else 'Cep telefonu'), de(e(v.get('tc') or v.get('tel'))), '', ''])
    if v.get('adres'): tam.append(len(F)); F.append([et('Adres'), de(e(v['adres'])), '', ''])
    F.append([et('Tarih'), de(e(IZ.tarih_kisa(M['imza_tarihi'])) if M.get('imza_tarihi') else '<font color="#4b5563">.... / .... / 20....</font>'), et('İmza'), de('')])
    alanlar = Table(F, colWidths=[GV * .21, GV * .3, GV * .19, GV * .3])
    sty = [('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 1.5 * mm), *dolgu(.8, .8),
           ('TOPPADDING', (0, -1), (-1, -1), 5 * mm * k), ('LINEBELOW', (3, -1), (3, -1), .5, KENAR)] + [('SPAN', (1, i), (3, i)) for i in tam]
    alanlar.setStyle(TableStyle(sty))
    veli = [P(f'<font name="{FONT_B}" color="#1f3a75">VELİNİN BEYANI</font>', 9, satir=12),
            P('Öğrencimin yukarıdaki devamsızlık durumunu ve yönetmelik hükümlerini okudum, anladım.', 10, True, satir=13, once=.8 * mm, sonra=1.5 * mm),
            alanlar]
    d = M['duzenleyen']
    idare = [P(f'<font name="{FONT_B}" color="#1f3a75">OKUL İDARESİ</font>', 9, satir=12), bosluk(13),
             P(e(d.get('ad') or '') or '&nbsp;', 10.5, True, TA_CENTER, satir=13), P(e(d.get('unvan') or 'Müdür Yardımcısı'), 10, hiza=TA_CENTER, satir=13),
             P('İmza / Mühür', 8.5, hiza=TA_CENTER, renk=IKINCIL, satir=11, once=.8 * mm)]
    T = Table([[veli, idare]], colWidths=[G * .66, G * .34])
    T.setStyle(TableStyle([('BOX', (0, 0), (0, 0), .6, KENAR), ('BOX', (1, 0), (1, 0), .6, KENAR), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                           *dolgu(2.4, 2.8, 3.5, 3.5)]))
    akis += [bosluk(3.5), T]
    return akis


def _yukseklik(akis, en):
    from reportlab.pdfgen.canvas import Canvas
    c = Canvas(io.BytesIO()); t = 0
    for f in akis:
        w, h = f.wrapOn(c, en, 10_000); t += h + f.getSpaceBefore() + f.getSpaceAfter()
    return t


def _sigdir(okul, ayarlar, M, logo, G, Y):
    """Mektubu tek sayfaya sığdıran katsayı: önce olduğu gibi; uzarsa yazı ve boşluklar adım adım küçülür (en çok %22)."""
    k = 1.0
    while True:
        akis = _mektup_akisi(okul, ayarlar, M, logo, G, k)
        if k <= .78 or _yukseklik(akis, G) <= Y: return akis
        k = round(k - .03, 2)


def mektup(hedef, okul, ayarlar, mektuplar, logo=None):
    """Devamsızlık mektubu (Ertan 15.12.2026; "tek A4'te işi bitirmeliyiz"): her mektup TEK A4 sayfa. Uzun mektupta yazı ve boşluklar
    küçülür (_sigdir); son çare KeepInFrame. mektuplar: bir mektup (dict) ya da liste (toplu yazdırma: her biri ayrı sayfa). hedef: dosya
    yolu ya da BytesIO (önizleme). Mektup alanları Api._mektup_hazirla'da."""
    fontlar()
    L = mektuplar if isinstance(mektuplar, list) else [mektuplar]
    yol = hedef if isinstance(hedef, str) else None
    if yol: os.makedirs(os.path.dirname(yol), exist_ok=True)
    gecici = (yol + '.yaziliyor') if yol else hedef
    sol, sag, ust, alt_ = 20 * mm, 20 * mm, 13 * mm, 15 * mm
    doc = SimpleDocTemplate(gecici, pagesize=A4, leftMargin=sol, rightMargin=sag, topMargin=ust, bottomMargin=alt_,
                            title='Öğrenci devamsızlık durumu bildirimi', author=surum.AD, subject=okul.get('ad') or '')
    G = A4[0] - sol - sag - 12; Y = A4[1] - ust - alt_ - 12 - 2          # çerçevenin iç alanı (6 pt dolgu)
    akis = []
    for i, M in enumerate(L):
        if i: akis.append(PageBreak())
        akis.append(KeepInFrame(0, 0, _sigdir(okul, ayarlar, M, logo, G, Y), mode='shrink'))
    nolar = [M.get('kayit_no') if ayarlar.get('kayit_no_goster', True) else '' for M in L]
    zaman = time.strftime('%d.%m.%Y %H:%M')

    def alt(c, d):
        c.saveState(); c.setFont(FONT, 7.5); c.setFillColor(IKINCIL)
        no = nolar[min(c.getPageNumber(), len(nolar)) - 1]
        if no: c.drawString(sol, 9 * mm, f'Kayıt no: {no}')
        c.drawRightString(A4[0] - sag, 9 * mm, f'{surum.AD} · {zaman}'); c.restoreState()
    if yol: _kaydet(doc, akis, gecici, yol, alt)
    else: doc.build(akis, onFirstPage=alt, onLaterPages=alt)
    return hedef


def pdf_resmi(bayt, olcek=1.45):
    """PDF'in ilk sayfası → PNG data URL (önizleme; pypdfium2 pakette)."""
    import pypdfium2 as pdfium
    pdf = pdfium.PdfDocument(bayt)
    try:
        im = pdf[0].render(scale=olcek).to_pil()
        b = io.BytesIO(); im.save(b, 'PNG'); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode('ascii')
    finally:
        pdf.close()


# ------------------------------------------------------------------ yazdırma ve açma
def yazdir(yol):
    """PDF'i varsayılan yazıcıya gönderir. Dönüş: 'yazici' (gönderildi), 'acildi' (gönderilemedi, PDF açıldı) ya da Hata.
    Sınamada (LV_SINAMA) hiçbir program açılmaz."""
    if os.environ.get('LV_SINAMA'): return 'sinama'
    if sys.platform == 'win32':
        try:
            os.startfile(yol, 'print'); return 'yazici'                     # ilişkili programın "Yazdır" eylemi (Adobe, Edge çoğu kurulumda)
        except OSError:
            ac(yol); return 'acildi'
    if sys.platform == 'darwin' or sys.platform.startswith('linux'):
        try:
            subprocess.run(['lp', yol], check=True, capture_output=True, timeout=20); return 'yazici'
        except Exception:
            ac(yol); return 'acildi'
    ac(yol); return 'acildi'


def ac(yol):
    if os.environ.get('LV_SINAMA'): return
    try:
        if sys.platform == 'win32': os.startfile(yol)
        elif sys.platform == 'darwin': subprocess.Popen(['open', yol])
        else: subprocess.Popen(['xdg-open', yol])
    except Exception:
        raise Hata('Belge açılamadı: ' + os.path.basename(yol))


def belgeleri_sil(yil=None):
    """Belgeler klasörünü boşaltır (yıl verilirse yalnız o yıl); silinen dosya sayısı."""
    import shutil
    k = klasor(yil); n = 0
    if os.path.isdir(k):
        for kok, _, dosyalar in os.walk(k): n += len(dosyalar)
        shutil.rmtree(k, ignore_errors=True)
    return n
