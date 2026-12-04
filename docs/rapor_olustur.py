"""Proje raporunu (docs/Proje_Raporu.pdf) güncel modelden üretir.

Gerekli ek paket: pip install reportlab      Çalıştırma: python docs/rapor_olustur.py
"""
import os
import sys

import numpy as np
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.shapes import Drawing, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import CondPageBreak, Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOK, 'backend'))
sys.dont_write_bytecode = True
import model  # noqa: E402
from validation import dogrulama_sonuclari  # noqa: E402

YAZI = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont('A', os.path.join(YAZI, 'arial.ttf')))
pdfmetrics.registerFont(TTFont('AB', os.path.join(YAZI, 'arialbd.ttf')))
pdfmetrics.registerFontFamily('A', normal='A', bold='AB', italic='A', boldItalic='AB')

stil = getSampleStyleSheet()
for ad in ('Title', 'Heading2', 'BodyText'):
    stil[ad].fontName = 'A' if ad == 'BodyText' else 'AB'
    if ad == 'BodyText':
        stil[ad].leading = 14
        stil[ad].spaceAfter = 6

icerik = []
P = lambda t: icerik.append(Paragraph(t, stil['BodyText']))
H = lambda t: icerik.append(Paragraph(t, stil['Heading2']))
GENISLIK = A4[0] - 40 * mm
RENK = [colors.HexColor(c) for c in ('#0984e3', '#00b894', '#e17055', '#6c5ce7')]


def tablo(satirlar):
    t = Table(satirlar, colWidths=[GENISLIK / len(satirlar[0])] * len(satirlar[0]))
    t.setStyle(TableStyle([('FONTNAME', (0, 0), (-1, -1), 'A'), ('FONTNAME', (0, 0), (-1, 0), 'AB'),
                           ('FONTSIZE', (0, 0), (-1, -1), 9), ('GRID', (0, 0), (-1, -1), 0.4, colors.grey),
                           ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#EEF1F4'))]))
    icerik.extend([t, Spacer(1, 8)])


def grafik(egriler, kumeler, baslik):
    d = Drawing(GENISLIK, 150)
    g = LinePlot()
    g.x, g.y, g.width, g.height = 28, 22, GENISLIK - 45, 100
    g.data = [[(n['x'], n[k['id']]) for n in egriler] for k in kumeler]
    for i in range(len(kumeler)):
        g.lines[i].strokeColor = RENK[i]
        g.lines[i].strokeWidth = 1.4
    g.xValueAxis.valueMin, g.xValueAxis.valueMax = egriler[0]['x'], egriler[-1]['x']
    g.yValueAxis.valueMin, g.yValueAxis.valueMax, g.yValueAxis.valueStep = 0, 1, 0.5
    d.add(g)
    d.add(String(28, 138, baslik, fontName='AB', fontSize=9))
    for i, k in enumerate(kumeler):
        d.add(String(190 + i * 85, 138, '■ ' + k['ad'], fontName='A', fontSize=8, fillColor=RENK[i]))
    icerik.append(d)


bilgi = model.model_bilgisi()
yuzey = model.karar_yuzeyi()
M, S = np.array(yuzey['mamdani']), np.array(yuzey['sugeno'])

icerik.append(Paragraph('Bulanık Mantık Tabanlı Et Pişirme Derecesi Tahmin Sistemi', stil['Title']))
H('1. Giriş')
P('“Az pişmiş” ya da “orta” gibi ifadelerin kesin sınırları yoktur. Bu projede sıcaklık ve süreye göre pişme derecesini '
  'tahmin eden, bulanık mantık tabanlı bir karar destek sistemi geliştirilmiştir.')
H('2. Bulanık mantık')
P('Bulanık mantık Lotfi A. Zadeh tarafından 1965 yılında ortaya konmuştur. Klasik mantıkta bir eleman bir kümeye ya aittir '
  'ya da değildir; bulanık mantıkta üyelik 0 ile 1 arasında bir derecedir. Sistem dört aşamadan oluşur: bulanıklaştırma, '
  'kural tabanı, çıkarım ve durulaştırma.')
H('3. Sistem mimarisi')
P('Sunucu Python ile Flask ve scikit-fuzzy, arayüz React ile geliştirilmiştir. Arayüz sunucuyla HTTP üzerinden JSON '
  'alışverişi yapar. Küme tanımları yalnızca sunucuda tutulur; arayüz grafikleri bu bilgiden çizer.')
H('4. Girdi ve çıktı kümeleri')
for anahtar in ('sicaklik', 'zaman'):
    g = bilgi['girdiler'][anahtar]
    grafik(g['egriler'], g['kumeler'], f"{g['ad']} ({g['birim']})")
grafik(bilgi['cikti']['egriler'], bilgi['cikti']['kumeler'], 'Pişme derecesi')
H('5. Kural tabanı')
adlar = lambda g: {k['id']: k['ad'] for k in g['kumeler']}
s, z, c = adlar(bilgi['girdiler']['sicaklik']), adlar(bilgi['girdiler']['zaman']), adlar(bilgi['cikti'])
sozluk = {(k['sicaklik'], k['zaman']): c[k['cikti']] for k in bilgi['kurallar']}
tablo([['Sıcaklık \\ Süre', *z.values()]] + [[s[i], *[sozluk[i, j] for j in z]] for i in s])
H('6. Çıkarım ve durulaştırma')
P('Ana yöntem Mamdani çıkarımı ve ağırlık merkezi durulaştırmasıdır. Karşılaştırma için aynı kurallarla sıfırıncı derece '
  'Sugeno yöntemi de uygulanmıştır: sonuç, kural güçlerinin sabit çıktı değerleriyle ağırlıklı ortalamasıdır.')
tablo([['Ölçüm (tüm tam sayı girdiler)', 'Mamdani', 'Sugeno'],
       ['En düşük skor', f'{M.min():.1f}', f'{S.min():.1f}'],
       ['En yüksek skor', f'{M.max():.1f}', f'{S.max():.1f}'],
       ['En büyük tek adım sıçraması', f'{max(np.abs(np.diff(M, axis=a)).max() for a in (0, 1)):.1f}',
        f'{max(np.abs(np.diff(S, axis=a)).max() for a in (0, 1)):.1f}']])
P(f'İki yöntem arasındaki ortalama fark {np.abs(M - S).mean():.1f}, en büyük fark {np.abs(M - S).max():.1f} puandır.')
H('7. Makine öğrenmesi ile karşılaştırma')
P('Bulanık sistemden 1000 sentetik örnek üretilmiş, üç model bu örneklerle eğitilmiştir.')
tablo([['Model', 'R² (test)', 'MSE', '5 katlı R²']] +
      [[r['name'], str(r['r2']), str(r['mse']), f"{r['cv_r2']} ± {r['cv_std']}"] for r in dogrulama_sonuclari()])
P('Bu skorlar modellerin bulanık sistemi ne kadar iyi öğrendiğini gösterir; gerçek pişirme doğruluğu değildir.')
icerik.append(CondPageBreak(130 * mm))
H('8. Arayüz')
for dosya in ('panel.jpg', 'karar-yuzeyi.jpg'):
    yol = os.path.join(KOK, 'docs', 'img', dosya)
    if os.path.exists(yol):
        resim = Image(yol)
        oran = GENISLIK / resim.imageWidth
        resim.drawWidth, resim.drawHeight = GENISLIK, resim.imageHeight * oran
        icerik.extend([resim, Spacer(1, 8)])
H('9. Sonuç ve sınırlar')
P('Sistem sıcaklık ve süreden insan sezgisine uygun, açıklanabilir bir pişme derecesi üretmektedir. Model gerçek '
  'ölçümlerle doğrulanmamıştır; et kalınlığı ve başlangıç sıcaklığı dahil değildir. Gıda güvenliği için iç sıcaklık '
  'termometreyle ölçülmelidir. İleride üçüncü girdi eklenmesi ve parametrelerin gerçek ölçümlerle ayarlanması önerilir.')

cikti = os.path.join(KOK, 'docs', 'Proje_Raporu.pdf')
SimpleDocTemplate(cikti, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm,
                  bottomMargin=18 * mm, title='Bulanık Biftek proje raporu').build(icerik)
print('yazıldı:', cikti)
