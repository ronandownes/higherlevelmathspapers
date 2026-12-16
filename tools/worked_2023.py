"""Overlay the verified SEC 2023 English papers. Requires PyMuPDF, ReportLab and Matplotlib 3.10."""
from io import BytesIO
from pathlib import Path
import math
import json

import fitz
import matplotlib
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import MathTextParser
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'worked'
BLUE = (.03, .23, .56)
GREEN = (0, .39, .16)
BANDS = {'5B':[0,2,5], '5C':[0,2,3,5], '5D':[0,2,3,4,5],
         '10C':[0,4,7,10], '10D':[0,3,5,8,10], '15C':[0,6,12,15],
         '15D':[0,4,8,12,15]}
matplotlib.rcParams['mathtext.fontset'] = 'stix'
maths = MathTextParser('path')
fonts = Path(matplotlib.get_data_path()) / 'fonts' / 'ttf'
for nick, file in [('Sans','DejaVuSans'), ('Strong','DejaVuSans-Bold')]:
    pdfmetrics.registerFont(TTFont(nick, str(fonts / (file+'.ttf'))))


def text(x, y, string, size=11, bold=False, colour=BLUE):
    font = 'Strong' if bold else 'Sans'
    assert x + pdfmetrics.stringWidth(string, font, size) <= (537 if colour==BLUE else 580), string
    canvas.setFillColorRGB(*colour)
    canvas.setFont(font, size)
    canvas.drawString(x, height-y, string)


def eq(x, y, expr, size=15):
    """Use vector glyphs, fraction bars and radicals so zooming preserves the maths."""
    layout = maths.parse('$'+expr+'$', prop=FontProperties(size=size))
    assert x+layout.width <= 535, expr
    canvas.setFillColorRGB(*BLUE)
    for face, pts, code, u, v in layout.glyphs:
        name = Path(face.fname).stem
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name,face.fname))
        assert code in pdfmetrics.getFont(name).face.charWidths, (name,code,expr)
        canvas.setFont(name,pts)
        canvas.drawString(x+u, height-y+v, chr(code))
    for u,v,w,h in layout.rects:
        canvas.rect(x+u, height-y+v,w,h,stroke=0,fill=1)


def work(y, *lines, x=98, gap=28, size=15):
    for line in lines:
        if line.startswith(':'):
            text(x,y,line[1:],11)
        else:
            eq(x,y,line,size)
        y += gap


def mark(y, code, part):
    # 20D differs between Paper 1 and Paper 2 in 2023.
    values = ([0,5,10,15,20] if paper==1 else [0,6,12,17,20]) if code=='20D' else BANDS[code]
    totals.append(values[-1])
    text(542, y-13, part, 7.7, True, GREEN)
    text(542, y, code, 9.1, True, GREEN)
    for i, value in enumerate(values):
        text(547, y+14+12*i, str(value), 9, True, GREEN)


def dot(x,y,r=2.2):
    canvas.setFillColorRGB(*BLUE)
    canvas.circle(x, height-y, r, stroke=0, fill=1)


def line(x,y,u,v):
    canvas.line(x,height-y,u,height-v)


def paper_one(n):
    if n==4:
        mark(190,'15D','1(a)')
        text(98,192,'The expression inside the modulus could be 11 or −11.',bold=True)
        work(227,r'5+3m=11',r'3m=6',r'm=2')
        work(227,r'5+3m=-11',r'3m=-16',r'm=-\frac{16}{3}',x=320)
        mark(511,'10D','1(b)')
        work(513,':Multiply through by h(j + k).',r'j+k=hk',r'j=hk-k=k(h-1)',r'k=\frac{j}{h-1}\qquad(h\ne1)')
        text(98,642,'If h = 1, the original equation requires j = 0. Then any non-zero k works.',10)
    if n==5:
        mark(131,'5D','1(c)')
        work(133,':The other factor must have the form x + a.',
            r'(x^2-px+1)(x+a)=x^3+(a-p)x^2+(1-ap)x+a',
            ':Compare coefficients with the given cubic.',
            r'x^2:\quad a-p=0\quad\Rightarrow\quad a=p',
            r'x:\quad 1-ap=-2\quad\Rightarrow\quad p^2=3',
            r'p<0,\ \mathrm{so}\ p=-\sqrt{3}.',
            r'\mathrm{Constant}:\quad -3r=a=-\sqrt{3}\quad\Rightarrow\quad r=\frac{\sqrt{3}}{3}', gap=34)
        eq(235,541,r'-\sqrt{3}',13)
        eq(359,541,r'\sqrt{3}/3',13)
    if n==6:
        mark(163,'15D','2(a)')
        work(165,':At a local minimum the slope is zero.',r"f'(x)=2x+b",r"f'(3)=6+b=0\quad\Rightarrow\quad b=-6",
             r'f(3)=9-18+c=-1',r'c=8')
        eq(245,409,'-6',13)
        eq(366,409,'8',13)
        mark(535,'5C','2(b)')
        work(535,':Divide the first two fractions through by n.',
             r'\frac{1}{1+1/n}+1+\frac{1000}{n}+\left(\frac{1}{3}\right)^n',
             r'\frac{1}{n}\to0\quad\mathrm{and}\quad \left(\frac{1}{3}\right)^n\to0.',
             r'\mathrm{Limit}=1+1+0+0=2',gap=38)
    if n==7:
        mark(176,'10C','2(c)')
        for dx,dy in [(0,39.0),(-58.5,280.1)]:
            line(256.6+dx,223.7+dy,276.1+dx,281.9+dy)
            canvas.bezier(276.1+dx,height-281.9-dy,279.9+dx,height-249.4-dy,
                          306.7+dx,height-242.8-dy,335.1+dx,height-243.1-dy)
            for x,y in [(256.6,223.7),(276.1,281.9),(335.1,243.1)]: dot(x+dx,y+dy,1.8)
        text(414,204,'Down 2 units')
        eq(414,228,r'-2\leq x\leq 2',13)
        text(414,489,'Left 3 units')
        eq(414,513,r'-5\leq x\leq -1',13)
    if n==8:
        mark(132,'10D','3(a)')
        text(98,135,'Proof by contradiction',bold=True)
        work(170,r'\mathrm{Suppose}\ \sqrt{2}=\frac{a}{b},\qquad a,b\in\mathbb{N},\quad\gcd(a,b)=1.',
             r'2b^2=a^2',
             ':The square of an odd integer is odd, so a must be even.',
             r'\mathrm{Write}\ a=2k.\ \mathrm{Then}\quad 2b^2=4k^2,',
             r'b^2=2k^2.',
             ':By the same argument, b must also be even.',
             ':Thus a and b share the factor 2, contradicting our choice of lowest terms.',
             r'\therefore\ \sqrt{2}\ \mathrm{is\ irrational.}',gap=34)
    if n==9:
        mark(186,'10D','3(b)')
        work(187,r'\mathrm{Let}\ u=\log_3t.\quad \log_{3^k}t=\frac{\log_3t}{\log_3(3^k)}=\frac{u}{k}',
             r'u+\frac{u}{2}+\frac{u}{3}+\frac{u}{4}=10',
             r'12u+6u+4u+3u=120',
             r'25u=120\quad\Rightarrow\quad u=\frac{24}{5}',r't=3^{24/5}',gap=40)
        mark(506,'10C','3(c)')
        work(511,':It is the power to which 6 must be raised to give m.',r'x=\log_6m\quad\Longleftrightarrow\quad 6^x=m')
        work(644,r'm>6=6^1',r'\log_6m>1\quad\mathrm{since\ the\ base}\ 6>1.')
    if n==10:
        mark(170,'5C','4(a)')
        work(170,r'(1+i)^2+(3-2i)(1+i)+p=0',r'2i+(3+i-2i^2)+p=0',r'5+3i+p=0',r'p=-5-3i')
        mark(480,'15D','4(b)')
        work(480,r'r=\sqrt{(-1)^2+(\sqrt{3})^2}=2,\quad \theta=180°-60°=120°',
             r'w^2=2(\cos120°+i\sin120°)',
             ':Take the square root of the modulus and halve the arguments.',
             r'\arg w=\frac{120°+360°k}{2}=60°+180°k,\qquad k=0,1',
             r'w_1=\sqrt{2}(\cos60°+i\sin60°)=\frac{\sqrt{2}}{2}+\frac{\sqrt{6}}{2}i',
             r'w_2=\sqrt{2}(\cos240°+i\sin240°)=-\frac{\sqrt{2}}{2}-\frac{\sqrt{6}}{2}i',gap=37)
    if n==11:
        mark(338,'10D','4(c)')
        dot(217.65,171.55)
        dot(217.65,198.99)
        eq(202,165,'iu')
        eq(201,218,r'\overline{iu}')
        eq(130,359,r'i(a+bi)=ai+bi^2=-b+ai')
        eq(130,430,r'-b-ai')
        text(98,536,'The two plotted points are reflections in the real axis.')
        work(634,':Rotate 90° anticlockwise about the origin to obtain iu.',
             ':Then reflect in the real axis to obtain its conjugate.')
    if n==12:
        mark(191,'15C','5(a)')
        work(191,r'f(x)=(5x^2+7)^{-1}',':Differentiate the outer power, then multiply by the inner derivative.',
             r"f'(x)=-(5x^2+7)^{-2}(10x)",r"f'(x)=\frac{-10x}{(5x^2+7)^2}",gap=33)
        mark(469,'5D','5(b)')
        work(469,':Use the product rule and the chain rule.',
             r"g'(x)=\frac{1}{2}\sec^2\left(\frac{x}{2}\right)\ln x+\frac{1}{x}\tan\left(\frac{x}{2}\right)",
             r'\sec^2(\pi/4)=2,\qquad \tan(\pi/4)=1',
             r"g'(\pi/2)=\frac{1}{2}(2)\ln(\pi/2)+\frac{2}{\pi}(1)",
             r"g'(\pi/2)=\frac{2}{\pi}+\ln\left(\frac{\pi}{2}\right)",gap=40)
    if n==13:
        mark(337,'10D','5(c)')
        text(98,345,'Follow the two arrows from 3 via the middle symbol.')
        eq(98,375,r'g(f(3))=w')
        text(98,487,'The three elements of B go to three different images, x, w and z.')
        text(98,570,'No element of B maps to y in C.')
    if n==14:
        mark(205,'10C','6(a)i')
        work(206,r'x+4=x^2-2',r'x^2-x-6=0',r'(x-3)(x+2)=0',r'x=3\quad\mathrm{or}\quad x=-2')
        mark(441,'15D','6(a)ii')
        work(442,':Subtract the lower curve.',r'f(x)-g(x)=-x^2+x+6',
             r'A=\int_{-1}^{2}(-x^2+x+6)\,dx',gap=33)
        work(569,r'A=\left[-\frac{x^3}{3}+\frac{x^2}{2}+6x\right]_{-1}^{2}',
             r'A=\frac{34}{3}-\left(-\frac{31}{6}\right)=\frac{33}{2}\ \mathrm{square\ units}',gap=42)
    if n==15:
        mark(192,'5D','6(b)')
        work(193,r'\frac{d}{dx}e^{bx}=be^{bx}',r'\int_0^b be^{bx}\,dx=\left[e^{bx}\right]_0^b=e^{b^2}-1',
             r'e^{b^2}=e+1',r'b^2=\ln(e+1)',r'b=\sqrt{\ln(e+1)}\approx1.146\quad\mathrm{since}\ b>0.',gap=41)
    if n==16:
        mark(261,'5B','7(a)')
        work(267,r't=0\quad\Rightarrow\quad v(0)=109\ \mathrm{km/h}')
        mark(404,'10C','7(b)')
        work(404,r"v'(t)=2t^2-12t+13",r"v'(5)=50-60+13=3\ \mathrm{km/h\ per\ minute}")
        mark(566,'10C','7(c)')
        work(567,r"v'(t)=0\quad\Rightarrow\quad 2t^2-12t+13=0",
             r't=\frac{12\pm\sqrt{144-104}}{4}=3\pm\frac{\sqrt{10}}{2}',
             ':Only the smaller root lies between 0 and 4. There the slope changes',
             ':from positive to negative, so the speed is greatest at 1.42 minutes.',gap=32)
    if n==17:
        mark(126,'10D','7(d)')
        work(127,r'\mathrm{Average}=\frac{1}{5}\int_0^5\left(\frac{2}{3}t^3-6t^2+13t+109\right)dt',
             r'=\frac{1}{5}\left[\frac{t^4}{6}-2t^3+\frac{13t^2}{2}+109t\right]_0^5',
             r'=\frac{1}{5}\left(\frac{625}{6}-250+\frac{325}{2}+545\right)',
             r'\approx 112.33\ \mathrm{km/h}',gap=42)
        mark(587,'5C','7(e)')
        text(222,593,'B',bold=True)
        text(200,625,'The graph is increasing at t = 1.')
        text(200,666,'The slope is decreasing, so the graph bends down.')
    if n==18:
        mark(185,'5B','7(f)')
        work(186,':The quickest journey uses the maximum speed throughout.',
             r't=\frac{10}{100}\ \mathrm{hour}=0.1\times60=6\ \mathrm{minutes}',gap=35)
        mark(435,'5D','7(g)')
        work(435,':A mean speed of 100 km/h gives a total time of 6 minutes.',
             r'\mathrm{First\ 2\ min}:\quad 120\times\frac{2}{60}=4\ \mathrm{km}',
             r'\mathrm{Last\ 4\ min}:\quad \mathrm{mean\ speed}=\frac{6}{4/60}=90\ \mathrm{km/h}',
             ':With constant deceleration the mean is halfway between the two speeds.',
             r'\frac{120+v}{2}=90\quad\Rightarrow\quad v=60\ \mathrm{km/h}',
             r'\mathrm{Deceleration}=\frac{120-60}{4}=15\ \mathrm{km/h\ per\ minute}',gap=36)
    if n==19:
        mark(161,'5B','8(a)')
        work(163,r'F=P(1+i)^n',r'F=3000(1.024)^5\approx\mathrm{€}3377.70')
        mark(350,'10D','8(b)')
        work(351,':It is the amount invested today that would grow to €1000 after one year',
             ':at the given interest rate, i.e. €1000 divided by the annual growth factor.')
        work(552,r'4000=P(1.024)^6',r'P=\frac{4000}{(1.024)^6}\approx\mathrm{€}3469.45',gap=38)
    if n==20:
        mark(151,'5C','8(c)')
        work(153,r'(1+i)^4=1.024',r'i=1.024^{1/4}-1\approx0.005946\quad\Rightarrow\quad 0.59\%')
        mark(376,'15D','8(d)')
        work(378,r'r=1.0011.\quad\mathrm{The\ deposits\ earn\ 36,35,\ldots,1\ months\ of\ interest.}',
             r'Ar^{36}+Ar^{35}+\cdots+Ar^2+Ar',gap=34)
        work(544,r'12000=Ar\left(\frac{r^{36}-1}{r-1}\right)',
             r'A=\frac{12000(0.0011)}{1.0011(1.0011^{36}-1)}',
             r'A\approx\mathrm{€}326.60',gap=43)
    if n==21:
        mark(267,'10C','8(e)')
        work(269,':Weight each price by its share of ticket sales.',
             r'0.52(11)+0.15(x-5)+0.33x=13.85',
             r'5.72-0.75+0.48x=13.85',
             r'0.48x=8.88\quad\Rightarrow\quad x=\mathrm{€}18.50')
        mark(567,'5B','8(f)')
        work(569,':For a €100 selling price, the profit is €18 and the cost is €82.',
             r'\mathrm{Mark\ up}=\frac{18}{82}\times100\%\approx21.95\%\approx22\%',gap=37)
    if n==22:
        mark(167,'15D','9(a)')
        work(171,r'2^0,\ 2^1,\ 2^2,\ 2^3,\ 2^4\quad\Rightarrow\quad 1,\ 2,\ 4,\ 8,\ 16')
        work(291,r'3^k,\quad k=0,1,\ldots,7',':There are 8 possible exponents, so there are 8 factors.')
        work(467,r'\mathrm{Every\ factor\ is}\ 2^a3^b,\quad 0\leq a\leq10,\quad 0\leq b\leq12.',
             ':There are 11 choices for a and 13 independent choices for b.',
             r'11\times13=143\ \mathrm{factors}')
    if n==23:
        mark(153,'20D','9(b)')
        for x,y,t in [(174,180,'12'),(231,180,'6'),(338,152,'4'),(338,180,'3'),(392,180,'2'),(441,152,'12')]:
            text(x,y,t)
        def xy(x): return (129.06+28.32*x,590.28-28.32*12/x)
        points = [xy(1+i/20) for i in range(221)]
        for a,b in zip(points,points[1:]): line(*a,*b)
        for x in [1,2,3,4,6,12]: dot(*xy(x),2.6)
    if n==24:
        mark(192,'10D','9(c)i')
        work(194,r'y=12x^{-1}\quad\Rightarrow\quad\frac{dy}{dx}=-12x^{-2}',
             r'\mathrm{Slope\ at}\ x=p:\quad m=-\frac{12}{p^2}',
             ':Use the point on the curve and the tangent slope.',
             r'y-\frac{12}{p}=-\frac{12}{p^2}(x-p)',
             r'y=-\frac{12}{p^2}x+\frac{12}{p}+\frac{12}{p}',
             r'y=-\frac{12}{p^2}x+\frac{24}{p}',gap=45)
    if n==25:
        mark(327,'5D','9(c)ii')
        work(330,r'x=0\quad\Rightarrow\quad y=\frac{24}{p}',
             r'y=0\quad\Rightarrow\quad \frac{12x}{p^2}=\frac{24}{p}\quad\Rightarrow\quad x=2p',
             ':These intercepts give the height and base.',
             r'k=\frac{1}{2}(2p)\left(\frac{24}{p}\right)=24',gap=40)
        eq(142,648,'24',13)
    if n==26:
        mark(412,'5B','10(a)')
        for i in range(1,5):
            canvas.rect(309.6-14.2*i,height-400.8-28.4*i,28.4*i,28.4,stroke=1,fill=0)
        mark(602,'10C','10(b)')
        work(604,r'\mathrm{Height}=\frac{8}{3},\qquad\mathrm{widths}=\frac{2}{3},\ \frac{4}{3},\ 2',
             r'\mathrm{Area}=\frac{8}{3}\left(\frac{2}{3}+\frac{4}{3}+2\right)=\frac{8}{3}(4)=\frac{32}{3}\ \mathrm{square\ units}',gap=43)
    if n==27:
        mark(128,'5C','10(c)')
        work(130,r'\mathrm{Height}=\frac{8}{n}.\quad\mathrm{By\ similar\ triangles,\ width\ of\ row}\ k=\frac{2k}{n}.',
             r'A=\frac{8}{n}\cdot\frac{2}{n}(1+2+\cdots+n)',
             r'A=\frac{16}{n^2}\cdot\frac{n(n+1)}{2}',
             r'A=\frac{8(n+1)}{n}\ \mathrm{square\ units}',gap=44)
        mark(563,'10D','10(d)')
        work(565,r'\mathrm{Triangle\ area}=\frac{1}{2}(2)(8)=8',
             r'\frac{8(n-1)}{n}>0.95(8)\quad\Rightarrow\quad n-1>0.95n',
             r'0.05n>1\quad\Rightarrow\quad n>20',
             ':The first integer that works is 21.',gap=34)
    if n==28:
        mark(503,'10C','10(e)i')
        work(507,r'V=\int_0^h\frac{c^2x^2}{h^2}\,dx=\frac{c^2}{h^2}\left[\frac{x^3}{3}\right]_0^h',
             r'V=\frac{c^2}{h^2}\left(\frac{h^3}{3}-0\right)',
             r'V=\frac{c^2h}{3}\ \mathrm{cubic\ units}',gap=47)
    if n==29:
        mark(180,'10D','10(e)ii')
        work(181,r'S(x)=\frac{c^2}{h^2}x^2\quad\Rightarrow\quad\frac{dS}{dx}=\frac{2c^2x}{h^2}',
             ':Apply the chain rule because x changes with time.',
             r'\frac{dS}{dt}=\frac{dS}{dx}\frac{dx}{dt}=\frac{2c^2x}{h^2}(3)',
             r'\mathrm{At}\ x=\frac{h}{2}:\quad \frac{dS}{dt}=\frac{6c^2}{h^2}\cdot\frac{h}{2}=\frac{3c^2}{h}\ \mathrm{square\ units\ per\ second}',gap=46)


def build(k):
    global canvas, height, paper, totals
    paper, totals = k, []
    doc=fitz.open(ROOT / '.source' / f'2023-P{k}.pdf')
    index=json.loads((ROOT / 'data/questions.json').read_text(encoding='utf-8'))[f'2023-{k}']
    buf=BytesIO()
    canvas=Canvas(buf,invariant=True,pageCompression=1)
    for n,page in enumerate(doc,1):
        height=page.rect.height
        canvas.setPageSize((page.rect.width,height))
        canvas.setStrokeColorRGB(*BLUE)
        canvas.setLineWidth(1.6)
        canvas.setLineCap(1)
        if k==1: paper_one(n)
        else: paper_two(n)
        canvas.showPage()
    canvas.save()
    assert sum(totals)==380, totals
    overlay=fitz.open('pdf',buf.getvalue())
    for i,p in enumerate(doc):
        if overlay[i].get_text().strip() or overlay[i].get_drawings():
            p.show_pdf_page(p.rect,overlay,i)
    doc.set_toc([[1,f"Q{q['number']} · {q['skill']}",q['exam'][0]] for q in index])
    doc.set_metadata({'title':f'2023 Higher Level Mathematics · Paper {k} · Worked solutions',
                      'subject':'Blue worked examples and green SEC mark bands. Paper © State Examinations Commission.'})
    OUT.mkdir(exist_ok=True)
    doc.save(OUT / f'2023-P{k}.pdf',garbage=4,deflate=True,no_new_id=True)


def paper_two(n):
    if n==4:
        mark(362,'10C','1(a)')
        work(362,':The spins are independent. Multiply in the specified order.',
             r'P(6,9,6)=\frac{5}{12}\cdot\frac{3}{12}\cdot\frac{5}{12}',
             r'=\frac{25}{576}\approx0.0434',gap=40)
    if n==5:
        mark(142,'10D','1(b)')
        work(143,':The first seven spins must contain exactly two €9 wins.',
             ':Spin 8 must then give another €9.',
             r'p=\frac{3}{12}=\frac{1}{4}\qquad 1-p=\frac{3}{4}',
             r'P=\binom{7}{2}\left(\frac{1}{4}\right)^2\left(\frac{3}{4}\right)^5\cdot\frac{1}{4}',
             r'P=21(0.25)^3(0.75)^5\approx0.0779',gap=36)
        mark(443,'10D','1(c)')
        work(446,':Only two €9 wins give a total of at least €16.',
             r'P(\mathrm{less\ than\ €16})=1-P(9,9)',
             r'=1-\left(\frac{1}{4}\right)^2=\frac{15}{16}=0.9375',gap=38)
    if n==6:
        mark(126,'10C','2(a)')
        work(129,':Use complementary angles and the cosine difference formula.',
             r'\sin(A+B)=\cos[90°-(A+B)]',
             r'=\cos[(90°-A)-B]',
             r'=\cos(90°-A)\cos B+\sin(90°-A)\sin B',
             r'=\sin A\cos B+\cos A\sin B',gap=31)
        mark(410,'10C','2(b)')
        work(410,r'\sin75°=\sin(45°+30°)',
             r'=\sin45°\cos30°+\cos45°\sin30°',
             r'=\frac{\sqrt{2}}{2}\cdot\frac{\sqrt{3}}{2}+\frac{\sqrt{2}}{2}\cdot\frac{1}{2}',
             r'=\frac{\sqrt{6}+\sqrt{2}}{4}',gap=43)
    if n==7:
        mark(150,'10D','2(c)')
        work(151,r'\sin t=2\sin t\cos t',
             r'\sin t(1-2\cos t)=0',
             ':Keep both possibilities. Dividing by sin t would lose solutions.',
             r'\sin t=0\quad\Rightarrow\quad t=0°,\ 180°,\ 360°',
             r'\cos t=\frac{1}{2}\quad\Rightarrow\quad t=60°,\ 300°',
             r't\in\{0°,60°,180°,300°,360°\}',gap=38)
    if n==8:
        mark(129,'15D','3(a)')
        work(130,':Move the origin to (0, 11). The new vertices are',
             r'(4,-5),\quad(-3,-12),\quad(0,0).',
             r'\mathrm{Area}=\frac{1}{2}|x_1y_2-x_2y_1|',
             r'=\frac{1}{2}|4(-12)-(-3)(-5)|',
             r'=\frac{63}{2}=31.5\ \mathrm{square\ units}',gap=39)
        mark(478,'5B','3(b)i')
        work(478,':Average the two x values and the two y values.',
             r'M=\left(\frac{-1+5}{2},\frac{k+\ell}{2}\right)=\left(2,\frac{k+\ell}{2}\right)',gap=38)
    if n==9:
        mark(165,'10D','3(b)ii')
        work(166,':The midpoint is on the perpendicular bisector.',
             r'3(2)+2\left(\frac{k+\ell}{2}\right)-14=0\quad\Rightarrow\quad k+\ell=8',
             ':Perpendicular lines have slopes whose product is −1.',
             r'm_{\mathrm{bisector}}=-\frac{3}{2}\quad\Rightarrow\quad m_{AB}=\frac{2}{3}',
             r'\frac{\ell-k}{5-(-1)}=\frac{2}{3}\quad\Rightarrow\quad\ell-k=4',
             r'\mathrm{Add}:\quad2\ell=12\quad\Rightarrow\quad\ell=6,\quad k=8-6=2.',gap=41)
        eq(157,565,'6')
        eq(382,565,'2')
    if n==10:
        mark(205,'10C','4(a)i')
        work(208,r'(y+3)^2=(y-(-3))^2,\qquad r^2=12\quad\Rightarrow\quad r=2\sqrt{3}')
        eq(159,276,'h',13)
        eq(198,276,'-3',13)
        eq(410,276,r'2\sqrt{3}',13)
        mark(395,'15D','4(a)ii')
        work(395,r'\frac{|h-4(-3)+7|}{\sqrt{1^2+(-4)^2}}=5',
             r'|h+19|=5\sqrt{17}',
             r'h+19=5\sqrt{17}\quad\mathrm{or}\quad h+19=-5\sqrt{17}',
             r'h=-19+5\sqrt{17}\quad\mathrm{or}\quad h=-19-5\sqrt{17}',gap=44)
    if n==11:
        mark(311,'5D','4(b)')
        work(313,':The perpendicular bisector of the vertical chord is horizontal.',
             r'y=\frac{3+(-5)}{2}=-1\quad\Rightarrow\quad \mathrm{centre}=(h,-1)',
             r'(8,1)\ \mathrm{lies\ on}\ s:\quad(8-h)^2+(1+1)^2=20',
             r'(8-h)^2=16\quad\Rightarrow\quad h=4\ \mathrm{or}\ 12',
             r'(a,3)\ \mathrm{lies\ on}\ s:\quad(a-h)^2+16=20\quad\Rightarrow\quad a=h\pm2.',
             ':If h = 12 then a is 10 or 14, impossible since 0 < a < 5. Thus h = 4.',
             r's:\quad(x-4)^2+(y+1)^2=20',gap=38)
    if n==12:
        mark(354,'20D','5(a)')
        work(361,r'\sum x=17,\quad\sum x^2=59,\quad\bar x=\frac{17}{7}\approx2.4',
             r'\sigma=\sqrt{\frac{59}{7}-\left(\frac{17}{7}\right)^2}\approx1.6',gap=40)
        text(310,537,'−0.762',11,True)
        eq(99,637,r'r=\frac{7(14)-17(11)}{\sqrt{[7(59)-17^2][7(33)-11^2]}}\approx-0.762',13)
        text(98,670,'Only five cubes are chosen. More red cubes leave fewer places for')
        text(98,689,'green cubes, so the two counts tend to move in opposite directions.')
    if n==13:
        mark(367,'10C','5(b)')
        for y,t in [(373,'8'),(407,'24'),(474,'6')]: text(460,y,t,11,True)
        work(514,':Three faces at the 8 corners. Two faces along the edges, excluding ends.',
             r'4[(5-2)+(3-2)+(4-2)]=24',
             r'\mathrm{Inside}:\quad(5-2)(3-2)(4-2)=6',gap=31)
    if n==14:
        mark(177,'5B','6(a)')
        text(216,171,'False',bold=True)
        text(98,224,'Vertically opposite angles are equal. The converse fails.')
        text(98,247,'For example, the three angles in an equilateral triangle are all 60°,')
        text(98,270,'but they have different vertices and cannot be vertically opposite.')
    if n==15:
        mark(124,'15D','6(b)i')
        work(125,r'\angle EHD=\angle DBC=\theta\quad\mathrm{(alternate\ angles,}\ EH\parallel BC\mathrm{)}',
             r'\angle EFD=\theta\quad\mathrm{(given)}',
             ':The angles at E are both right angles, since CE is perpendicular to GH.',
             r'\angle FDE=\angle HDE=90°-\theta\quad\mathrm{(angle\ sum)}',
             ':ED is common to both triangles.',
             r'\triangle FED\cong\triangle HED\quad\mathrm{by\ ASA.}',
             r'|FE|=|EH|\quad\mathrm{as\ corresponding\ sides.}',gap=34)
        mark(444,'10D','6(b)ii')
        work(445,':AF and BH are parallel since they make equal angles with GH.',
             ':ABHF is a parallelogram, so FH = AB = 20 cm.',
             r'FE=EH=10\ \mathrm{cm},\qquad GF=50-10=40\ \mathrm{cm}',
             r'\tan\theta=\frac{AG}{GF}=\frac{90}{40}',
             r'\theta=\tan^{-1}(2.25)\approx66°',gap=36)
    if n==16:
        mark(410,'10C','7(a)')
        work(413,':Use the horizontal distance for the run.',
             r'|AC|=\sqrt{70^2-9^2}=\sqrt{4819}\ \mathrm{m}',
             r'\mathrm{Gradient}=\frac{9}{\sqrt{4819}}\times100\%\approx12.96\%\approx13\%',gap=40)
    if n==17:
        mark(478,'10D','7(b)')
        work(478,r'\angle POR=180°-88°-87°=5°',
             ':Use the sine rule in the horizontal triangle.',
             r'\frac{|RO|}{\sin87°}=\frac{20}{\sin5°}\quad\Rightarrow\quad|RO|\approx229.16\ \mathrm{m}',
             ':Now use the angle of elevation in right-angled triangle ROH.',
             r'|OH|=\frac{20\sin87°}{\sin5°}\tan17°\approx70.06\ \mathrm{m}\approx70\ \mathrm{m}',gap=39)
    if n==18:
        mark(433,'10D','7(c,d)')
        work(434,':Cosine ranges from −1 to 1, so the volume varies by 0.4 L about 2 L.',
             r'a=2-0.4=1.6\ \mathrm{L}\qquad b=2+0.4=2.4\ \mathrm{L}',gap=33)
        work(625,r"V'(t)>0:\quad\mathrm{volume\ increases,\ so\ she\ breathes\ in.}",
             r"V'(t)<0:\quad\mathrm{volume\ decreases,\ so\ she\ breathes\ out.}",
             r"V'(t)=0:\quad\mathrm{the\ volume\ is\ momentarily\ stationary.}",gap=32)
    if n==19:
        mark(150,'5B','7(e)i')
        work(153,r'V(0.5)=2-0.4\cos\left(\frac{\pi}{4}\right)',
             r'=2-0.2\sqrt{2}\approx1.717\ \mathrm{litres}',gap=39)
        mark(345,'10C','7(e)ii')
        work(345,r"V'(t)=0.4\cdot\frac{\pi}{2}\sin\left(\frac{\pi t}{2}\right)",
             r"V'(0.5)=0.2\pi\sin\left(\frac{\pi}{4}\right)\approx0.444\ \mathrm{litres/second}",gap=40)
        mark(609,'5D','7(f)')
        work(613,r'\mathrm{Midline}=\frac{3.6+1.3}{2}=2.45,\quad\mathrm{amplitude}=\frac{3.6-1.3}{2}=1.15',
             ':Start at the minimum, so subtract the cosine term.',
             ':Double the frequency by changing π/2 to π.',gap=28)
        eq(140,717,r'2.45-1.15\cos(\pi t)')
    if n==20:
        mark(232,'10D','8(a)')
        work(233,r'z=\frac{3.5-3.87}{0.36}\approx-1.03',
             ':Use symmetry and the standard normal table.',
             r'P(X<3.5)\approx1-\Phi(1.03)=1-0.8485=0.1515',gap=40)
        mark(515,'10C','8(b)i')
        work(517,r'\mathrm{Standard\ error}=\frac{0.36}{\sqrt{64}}=0.045',
             r'\bar x\pm1.96\frac{\sigma}{\sqrt{n}}=3.74\pm1.96(0.045)=3.74\pm0.0882',
             r'95\%\ \mathrm{interval}:\quad[3.6518,\ 3.8282]',gap=43)
    if n==21:
        mark(153,'5C','8(b)ii')
        eq(196,156,r'H_0:\ \mu=3.87\quad(\mu\ \mathrm{is\ the\ Galway\ mean})',13)
        eq(220,211,r'H_1:\ \mu\ne3.87',13)
        text(172,267,'Reject the null hypothesis at the 5% level.',10.5)
        text(98,289,'The sample supports the claim that the Galway mean differs.',10.5)
        text(98,340,'3.87 lies outside the 95% confidence interval [3.6518, 3.8282].',10.5)
        mark(506,'10D','8(c)')
        work(508,r'\mathrm{Margin\ of\ error}=0.435-0.35=0.085',
             r'1.96\sqrt{\frac{0.35(0.65)}{n}}=0.085',
             r'n=0.35(0.65)\left(\frac{1.96}{0.085}\right)^2\approx120.96',
             ':The estimated sample size is 121 teenagers.',gap=40)
    if n==22:
        mark(333,'10D','8(d)i')
        for x,y,t in [(123,606,'0.2'),(349,447,'0.8'),(348,517,'0.2'),(347,596,'0.8'),
                      (464,423,'0.9'),(465,500,'0.25'),(464,572,'0.9'),(466,662,'0.25'),
                      (192,481,'288000'),(192,635,'72000'),(299,481,'259200'),(299,635,'18000'),
                      (415,442,'207360'),(413,590,'14400'),(416,686,'3600'),
                      (522,442,'186624'),(522,521,'12960'),(518,590,'12960'),(521,686,'900')]:
            size=9
            canvas.setFont('Strong',size)
            canvas.setFillColorRGB(*BLUE)
            canvas.drawCentredString(x,height-y-3,t)
    if n==23:
        work(112,':Multiply along each path. The chance of winning again is still 0.8.',
             r'\mathrm{Day\ 2}:\quad360000(0.8)(0.9)=259200,\quad360000(0.2)(0.25)=18000',
             r'\mathrm{Day\ 3,\ upper\ paths}:\quad259200(0.8)(0.9)=186624,',
             r'\qquad\qquad\qquad\qquad\quad259200(0.2)(0.25)=12960.',
             r'\mathrm{Day\ 3,\ lower\ paths}:\quad18000(0.8)(0.9)=12960,',
             r'\qquad\qquad\qquad\qquad\quad18000(0.2)(0.25)=900.',gap=25,size=13)
        mark(366,'5C','8(d)ii')
        work(366,':Only those who played on all three days are eligible.',
             r'\mathrm{Total}=186624+12960+12960+900=213444',
             r'\mathrm{At\ least\ one\ loss}=12960+12960+900=26820',
             r'P=\frac{26820}{213444}=\frac{745}{5929}\approx0.1257',gap=37)
    if n==24:
        mark(382,'5B','9(a)i')
        work(386,r's^2=140',r's=\sqrt{140}\approx11.8\ \mathrm{cm}')
        mark(546,'10C','9(a)ii')
        work(548,':Add the areas of six equilateral triangles.',
             r'6\left(\frac{1}{2}x^2\sin60°\right)=140',
             r'x=\sqrt{\frac{140}{3\sin60°}}\approx7.3\ \mathrm{cm}',gap=39)
    if n==25:
        mark(346,'10C','9(b)i')
        work(349,':Use the cosine rule in triangle ADE.',
             r'4^2=8^2+6^2-2(8)(6)\cos\alpha',
             r'\cos\alpha=\frac{84}{96}=\frac{7}{8}\quad\Rightarrow\quad\alpha=\cos^{-1}\left(\frac{7}{8}\right)',gap=35)
        mark(559,'10D','9(b)ii')
        work(560,r'\cos\alpha=\frac{8}{|AC|}=\frac{7}{8}\quad\Rightarrow\quad |AC|=\frac{64}{7}',
             r'|CD|=\sqrt{(64/7)^2-8^2}=\frac{8\sqrt{15}}{7}',
             r'\mathrm{Area}=2\left(\frac{1}{2}\times8\times\frac{8\sqrt{15}}{7}\right)\approx35.41\ \mathrm{cm}^2',gap=43)
    if n==26:
        mark(496,'5B','9(c)i')
        work(496,':OP points along the negative x-axis. OQ is 45° above it.',
             r'\theta=180°-45°=135°',
             r'Q=(\cos135°,\sin135°)=\left(-\frac{1}{\sqrt{2}},\frac{1}{\sqrt{2}}\right)',gap=37)
    if n==27:
        mark(164,'10C','9(c)ii')
        work(165,r'P=(-1,0)\quad\Rightarrow\quad\mathrm{tangent\ at}\ P:\ x=-1.',
             ':OQ has slope −1. Its perpendicular, the tangent at Q, has slope 1.',
             r'y-\frac{1}{\sqrt{2}}=x+\frac{1}{\sqrt{2}}\quad\Rightarrow\quad y=x+\sqrt{2}',
             r'\mathrm{At}\ x=-1,\quad y=\sqrt{2}-1.',
             r'\mathrm{Centre}=(-1,\sqrt{2}-1)',
             r'\mathrm{Radius}=\mathrm{distance\ to}\ P=\sqrt{2}-1.',gap=42)
        eq(180,622,'-1',12)
        eq(218,622,r'\sqrt{2}-1',11)
        eq(414,622,r'\sqrt{2}-1',12)
    if n==28:
        mark(400,'10C','10(a)i')
        work(402,r'\mathrm{Let}\ x=|BE|.\ \mathrm{By\ similar\ triangles,}\quad\frac{x}{x+10}=\frac{12}{15}.',
             r'15x=12x+120\quad\Rightarrow\quad x=40\ \mathrm{cm}',gap=39)
        mark(547,'15D','10(a)ii')
        work(548,':Subtract the small cone’s curved area and add the circular base.',
             r'A=\pi(15)(50)-\pi(12)(40)+\pi(12)^2',
             r'A=(750-480+144)\pi',
             r'A=414\pi\approx1300.6\ \mathrm{cm}^2',gap=33)
    if n==29:
        mark(213,'5D','10(a)iii')
        work(214,':The outer arc must equal the circumference of the rim.',
             r'\frac{\theta}{360°}\cdot2\pi(50)=2\pi(15)\quad\Rightarrow\quad\theta=108°',
             ':Use the same centre for both arcs. The solid boundary encloses the net.',gap=35)
        cx,cy=302,595
        def at(r,theta):
            t=math.radians(theta)
            return cx+r*math.cos(t),cy-r*math.sin(t)
        for radius in (168,210,47):
            canvas.arc(cx-radius,height-cy-radius,cx+radius,height-cy+radius,36,108)
        for angle in [36,144]:
            canvas.setDash([3,3])
            line(cx,cy,*at(168,angle))
            canvas.setDash()
            line(*at(168,angle),*at(210,angle))
        dot(cx,cy)
        text(286,533,'108°',11,True)
        for t,a in [('40 cm',144),('50 cm',36)]:
            canvas.saveState()
            canvas.translate(cx,height-cy)
            canvas.rotate(a if a==36 else a-180)
            canvas.drawCentredString(92 if a==36 else -92,-16,t)
            canvas.restoreState()
        text(154,636,'Inner radius 40 cm       •       Outer radius 50 cm',11,True)
    if n==30:
        mark(143,'5B','10(b)i')
        work(144,':Each choice removes one available digit.',
             r'9\times8\times7\times6=3024\ \mathrm{codes}')
        mark(295,'5C','10(b)ii')
        work(295,':Choose the position of 2 in four ways. Fill the three remaining positions',
             ':from the other eight digits, without repetition.',
             r'4\times8\times7\times6=1344\ \mathrm{codes}')
        mark(526,'10C','10(b)iii')
        work(527,':List the first three digits in increasing order for each possible sum.',
             r'6:\ (1,2,3)\qquad7:\ (1,2,4)',
             r'8:\ (1,2,5),\ (1,3,4)',
             r'9:\ (1,2,6),\ (1,3,5),\ (2,3,4)',
             ':Each triple has 3! possible orders. The sum fixes the last digit.',
             r'7\times3!=42\ \mathrm{codes}',gap=28)


if __name__=='__main__':
    build(1)
    build(2)
