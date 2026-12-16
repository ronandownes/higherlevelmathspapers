"""Typeset both 2018 HL solutions, reusing the maths primitives from worked_2023."""
from io import BytesIO
from pathlib import Path
import math
import json
import fitz
from reportlab.pdfgen.canvas import Canvas
import worked_2023 as pen
from worked_2023 import ROOT, OUT, GREEN, BLUE, text, eq, work, line, dot

# Use the separate bands in each paper's published rubric.
COMMON={'5B':[0,2,5],'10D':[0,3,5,8,10],'20D':[0,5,10,15,20]}
BANDS={
    1:{**COMMON,'5C':[0,3,4,5],'10C':[0,4,8,10],'15C':[0,5,10,15],'15D':[0,5,7,11,15]},
    2:{**COMMON,'5C':[0,2,4,5],'10C':[0,3,7,10],'15C':[0,4,11,15],'15D':[0,4,7,11,15],'20C':[0,7,13,20]},
}


def mark(y, code, part):
    values=BANDS[paper][code]
    totals.append(values[-1])
    text(550,y-12,part,6.6 if len(part)>7 else 7.5,True,GREEN)
    text(550,y,code,8.8,True,GREEN)
    for i, value in enumerate(values):
        text(554,y+13+11*i,str(value),8.8,True,GREEN)


def curve(pts):
    path=canvas.beginPath()
    path.moveTo(pts[0][0],height-pts[0][1])
    for x,y in pts[1:]:
        path.lineTo(x,height-y)
    canvas.drawPath(path)


def cell(x,y,label,size=11):
    canvas.setFillColorRGB(*BLUE)
    canvas.setFont('Strong',size)
    canvas.drawCentredString(x,height-y,label)


def paper_one(n):
    if n==3:
        mark(238,'15D','1(a)')
        work(238,':Eliminate y by taking twice the first equation minus three times the second.',
             r'-5x-8z=-50',
             r'5\times\mathrm{third\ equation}:\quad5x-15z=-65',
             r'\mathrm{Add}:\quad-23z=-115\quad\Rightarrow\quad z=5',
             r'x=3(5)-13=2',
             r'2(2)+3y-5=-4\quad\Rightarrow\quad y=-1',
             r'(x,y,z)=(2,-1,5)',gap=32)
        mark(553,'10D','1(b)')
        work(554,r'\frac{2x-3}{x+2}-3\geq0\quad\Rightarrow\quad\frac{-x-9}{x+2}\geq0',
             ':Multiply by the positive square of the denominator, since x ≠ −2.',
             r'-(x+9)(x+2)\geq0\quad\Rightarrow\quad(x+9)(x+2)\leq0',
             ':The product is non-positive between the roots, including the roots.',
             r'-9\leq x<-2\qquad\mathrm{(exclude\ the\ zero\ denominator)}',gap=36)
    if n==4:
        mark(144,'10C','2(a)')
        work(145,r'\frac{5x-8}{x^2}=\frac{x+8}{5x-8}',
             r'(5x-8)^2=x^2(x+8)',r'25x^2-80x+64=x^3+8x^2',
             r'x^3-17x^2+80x-64=0',gap=39)
        mark(425,'10C','2(b)')
        work(437,r'f(1)=1-17+80-64=0',
             ':By the factor theorem, x − 1 divides f(x). Group the terms.',
             r'f(x)=x^2(x-1)-16x(x-1)+64(x-1)',
             r'=(x-1)(x^2-16x+64)',
             r'=(x-1)(x-8)^2',r'f(8)=(8-1)(8-8)^2=0',gap=33)
        eq(187,717,'8')
    if n==5:
        mark(148,'5C','2(c)')
        work(150,r'x=1:\quad 1,-3,9,\ldots\qquad r=-3\quad\Rightarrow\quad |r|>1',
             ':This series diverges.',
             r'x=8:\quad64,32,16,\ldots\qquad r=\frac{1}{2}',
             ':Now the absolute value of the ratio is less than 1.',
             r'S_\infty=\frac{a}{1-r}=\frac{64}{1-0.5}=128',gap=40)
        eq(135,447,'8')
        eq(370,447,'128')
    if n==6:
        mark(159,'10D','3(a)')
        work(160,r"h'(x)=-2\sin(2x)",
             r"m=h'(\pi/3)=-2\sin(2\pi/3)=-2\cdot\frac{\sqrt{3}}{2}=-\sqrt{3}",
             r'\tan\theta=-\sqrt{3}',
             ':The slope is negative, so the angle of inclination is obtuse.',
             r'\theta=180°-60°=120°',gap=38)
        mark(489,'15D','3(b)')
        work(491,r'\mathrm{Average}=\frac{1}{\pi/4-0}\int_0^{\pi/4}\cos(2x)\,dx',
             r'=\frac{4}{\pi}\left[\frac{1}{2}\sin(2x)\right]_0^{\pi/4}',
             r'=\frac{2}{\pi}\left(\sin\frac{\pi}{2}-\sin0\right)=\frac{2}{\pi}',gap=48)
    if n==7:
        mark(144,'15D','4(a)')
        work(146,r'\mathrm{Let}\ z=\cos\theta+i\sin\theta.\quad z^1=\cos\theta+i\sin\theta,\ \mathrm{so\ the\ base\ case\ holds.}',
             r'\mathrm{Assume}\ z^k=\cos(k\theta)+i\sin(k\theta)\ \mathrm{for\ a\ positive\ integer}\ k.',
             r'z^{k+1}=z^k z',
             r'=(\cos k\theta+i\sin k\theta)(\cos\theta+i\sin\theta)',
             r'=(\cos k\theta\cos\theta-\sin k\theta\sin\theta)',
             r'\quad+i(\sin k\theta\cos\theta+\cos k\theta\sin\theta)',
             ':Apply the cosine and sine addition formulae.',
             r'z^{k+1}=\cos((k+1)\theta)+i\sin((k+1)\theta)',
             ':The statement therefore holds for all positive integers by induction.',gap=35)
        mark(612,'10C','4(b)')
        work(615,r'-\frac{1}{2}+\frac{\sqrt{3}}{2}i=\cos120°+i\sin120°',
             r'(\cos120°+i\sin120°)^3=\cos360°+i\sin360°=1',gap=40)
    if n==8:
        mark(281,'10C','5(a)i')
        work(283,r'S_n=\frac{n}{2}\,[2a+(n-1)d]',
             r'\mathrm{Row\ 1}:\quad S_{45}=\frac{45}{2}[8+44(3)]=3150',
             r'\mathrm{Row\ 2}:\quad S_{45}=\frac{45}{2}[14+44(5)]=5265',
             r'\mathrm{Difference}=5265-3150=2115',gap=40)
        mark(540,'10D','5(a)ii')
        work(541,':Find the first two entries of row 60 using the columns.',
             r'T_1=4+59(3)=181,\qquad T_2=7+59(5)=302',
             r'd=302-181=121',
             r'T_{70}=181+69(121)=8530',gap=37)
    if n==9:
        mark(140,'5C','5(b)')
        work(144,r'a_3=2-4=-2,\qquad a_4=-2-2=-4',
             r'a_5=-4-(-2)=-2,\qquad a_6=-2-(-4)=2',
             r'a_7=2-(-2)=4,\qquad a_8=4-2=2',
             ':The pair 4, 2 repeats, so the sequence repeats every six terms.',
             r'2019=6(336)+3\quad\Rightarrow\quad a_{2019}=a_3=-2',gap=41)
        eq(160,441,'-2')
    if n==10:
        mark(535,'10C','6(a)')
        work(541,r'x^3=x\quad\Rightarrow\quad x(x^2-1)=0',
             r'x(x-1)(x+1)=0\quad\Rightarrow\quad x=-1,0,1',
             r'y=x\quad\Rightarrow\quad(-1,-1),\quad(0,0),\quad(1,1)',gap=35)
        curve([(299.4+141.73*(j/200)**3,287.8-141.73*(j/200)) for j in range(-223,224)])
        eq(423,141,r'k^{-1}',13)
    if n==11:
        mark(132,'10C','6(b)i')
        work(133,':The two lobes have equal areas by half-turn symmetry.',
             r'A=2\int_0^1(x-x^3)\,dx',
             r'=2\left[\frac{x^2}{2}-\frac{x^4}{4}\right]_0^1',
             r'=2\left(\frac{1}{2}-\frac{1}{4}\right)=\frac{1}{2}\ \mathrm{square\ unit}',gap=41)
        mark(382,'5B','6(b)ii')
        work(385,':Reflect the cubic in the line y = x. The blue curve on the previous page',
             ':passes through the same three points.',
             r'k^{-1}(x)=\sqrt[3]{x}')
    if n==12:
        mark(270,'15C','7(a)')
        work(271,r'35.96=k\ln(1-35/80)=k\ln(45/80)',
             r'k=\frac{35.96}{\ln(45/80)}\approx-62.5',
             r't(x)\approx-62.5\ln(1-x/80)',gap=39)
        mark(453,'5C','7(b)')
        work(453,r'100=-62.5\ln(1-x/80)',
             r'1-x/80=e^{-1.6}',
             r'x=80(1-e^{-1.6})\approx64\ \mathrm{wpm}',gap=34)
        mark(633,'20D','7(c)')
        for i,v in enumerate([0,8,18,29,43,61,87,130]): cell(180.5+48.7*i,655,str(v))
        work(710,r't(50)=-62.5\ln(1-50/80)\approx61.30\ \mathrm{days}.',
             ':Plot each pair and draw a smooth curve through the points.')
    if n==13:
        def point(x,y): return 105+5.669*x,257.6-1.417*y
        curve([point(i/4,-62.5*math.log(1-i/320)) for i in range(281)])
        for i,v in enumerate([0,8,18,29,43,61,87,130]): dot(*point(10*i,v))
        canvas.setDash([5,3])
        line(*point(0,0),*point(70,105))
        canvas.setDash()
        eq(437,80,'t(x)',13)
        eq(298,159,'p(x)',13)
        mark(328,'5C','7(d)')
        eq(107,377,r'p(x)=1.5x:\quad\mathrm{join}\ (0,0)\ \mathrm{to}\ (70,105)\ \mathrm{with\ a\ straight\ line.}',13)
        mark(428,'5B','7(e)i')
        eq(108,448,r'x\approx62\ \mathrm{wpm\ at\ the\ second\ intersection.}',13)
        mark(532,'5C','7(e)ii')
        work(532,r'h(x)=1.5x+62.5\ln(1-x/80)',
             r"h'(x)=1.5-\frac{62.5}{80-x}=0",
             r'x=80-\frac{62.5}{1.5}=\frac{115}{3}',
             r"h''(x)=-\frac{62.5}{(80-x)^2}<0,\ \mathrm{so\ this\ is\ a\ maximum.}",
             r'h(115/3)\approx16.73\ \mathrm{days}\approx17\ \mathrm{days}',gap=40)
    if n==14:
        mark(298,'10C','8(a)')
        work(302,r'f(0)=\frac{e^0}{\sqrt{2\pi}}=\frac{1}{\sqrt{2\pi}}',
             r'A=\left(0,\frac{1}{\sqrt{2\pi}}\right)',gap=41)
        mark(429,'10C','8(b)')
        work(433,':By symmetry, x runs from −1 to 1. The width is 2.',
             r'\mathrm{Area}=2\times\frac{1}{\sqrt{2\pi e}}\approx0.484\ \mathrm{square\ units}',gap=36)
        mark(571,'10C','8(c)')
        work(572,r"f'(x)=\frac{1}{\sqrt{2\pi}}e^{-x^2/2}(-x)=-xf(x)",
             ':By symmetry, C has x-coordinate 1.',
             r"f'(1)=-\frac{1}{\sqrt{2\pi e}}<0\quad\Rightarrow\quad f\ \mathrm{is\ decreasing\ at}\ C.",gap=43)
    if n==15:
        mark(109,'10D','8(d)')
        work(110,r"f'(x)=-xf(x)",
             r"f''(x)=-f(x)-xf'(x)=(x^2-1)f(x)",
             r"f''(-1)=0\qquad\mathrm{and}\quad f(x)>0\ \mathrm{for\ all}\ x.",
             r"x<-1:\quad x^2-1>0\quad\Rightarrow\quad f''(x)>0",
             r"-1<x<1:\quad x^2-1<0\quad\Rightarrow\quad f''(x)<0",
             ':The concavity changes at x = −1, so B is a point of inflection.',gap=37)
    if n==16:
        mark(351,'10C','9(a)')
        for x,t in [(340,'3'),(424,'9'),(510,'27')]: cell(x,374,t)
        for x,t in [(340,'3/4'),(510,'27/64')]: cell(x,416,t)
        text(107,476,'Each step triples the number of triangles and keeps ¾ of the area.')
        mark(549,'5B','9(b)i')
        eq(108,568,r'N_n=3^n')
        mark(668,'5C','9(b)ii')
        work(669,r'3^k>10^9\quad\Rightarrow\quad k\ln3>9\ln10',
             r'k>\frac{9\ln10}{\ln3}\approx18.86\quad\Rightarrow\quad k=19',gap=38)
    if n==17:
        mark(133,'10C','9(c)i')
        work(133,r'(3/4)^h<1/100\quad\Rightarrow\quad h\ln(3/4)<\ln(1/100)',
             ':The inequality reverses when dividing by the negative logarithm.',
             r'h>\frac{\ln(1/100)}{\ln(3/4)}\approx16.008\quad\Rightarrow\quad h=17',gap=42)
        mark(345,'5B','9(c)ii')
        work(346,r'0<\frac{3}{4}<1\quad\Rightarrow\quad\lim_{n\to\infty}\left(\frac{3}{4}\right)^n=0.',
             ':The fraction remaining tends to zero.',gap=41)
    if n==18:
        mark(150,'10C','9(d)i')
        for x,t in [(280,'9/2'),(432,'81/8'),(508,'243/16')]: cell(x,170,t)
        eq(107,239,r'P_n=3^n\times\frac{3}{2^n}=3\left(\frac{3}{2}\right)^n')
        mark(339,'5C','9(d)ii')
        work(343,r'P_{35}=3\left(\frac{3}{2}\right)^{35}\approx4\,368\,328.82',
             ':To the nearest unit, the total perimeter is 4 368 329 units.',gap=42)
        mark(584,'5C','9(d)iii')
        text(108,609,'The area tends to zero because each step multiplies it by ¾.')
        text(108,701,'The perimeter grows without bound because each step multiplies it by 1.5.')


def build(k):
    global canvas, height, paper, totals
    paper, totals = k, []
    doc=fitz.open(ROOT / '.source' / f'2018-P{k}.pdf')
    index=json.loads((ROOT / 'data/questions.json').read_text(encoding='utf-8'))[f'2018-{k}']
    buf=BytesIO()
    pen.canvas=canvas=Canvas(buf,invariant=True,pageCompression=1)
    for n,page in enumerate(doc,1):
        pen.height=height=page.rect.height
        canvas.setPageSize((page.rect.width,height))
        canvas.setStrokeColorRGB(*BLUE)
        canvas.setLineWidth(1.6)
        canvas.setLineCap(1)
        if k==1: paper_one(n)
        else: paper_two(n)
        canvas.showPage()
    canvas.save()
    assert sum(totals)==300, totals
    overlay=fitz.open('pdf',buf.getvalue())
    for i,p in enumerate(doc):
        if overlay[i].get_text().strip() or overlay[i].get_drawings():
            p.show_pdf_page(p.rect,overlay,i)
    doc.set_toc([[1,f"Q{q['number']} · {q['skill']}",q['exam'][0]] for q in index])
    doc.set_metadata({'title':f'2018 Higher Level Mathematics · Paper {k} · Worked solutions',
                      'subject':'Blue worked examples and green SEC mark bands. Paper © State Examinations Commission.'})
    OUT.mkdir(exist_ok=True)
    doc.save(OUT / f'2018-P{k}.pdf',garbage=4,deflate=True,no_new_id=True)


def paper_two(n):
    if n==3:
        mark(289,'15C','1(a)')
        work(291,r'E(\mathrm{prize})=\frac{9000}{20}+\frac{7000}{10}+\frac{3000}{4}',
             r'=450+700+750=1900',
             ':Expected loss = entry fee − expected prize.',
             r'E(\mathrm{loss})=2000-1900=\mathrm{€}100',gap=34)
        mark(578,'10D','1(b)')
        work(580,r'P(\mathrm{a\ prize})=\frac{1}{20}+\frac{1}{10}+\frac{1}{4}=\frac{2}{5}',
             ':The expected extra prize money must cover the €100 shortfall.',
             r'\frac{2}{5}x=100\quad\Rightarrow\quad x=250',
             ':Each prize must increase by €250.',gap=37)
    if n==4:
        mark(220,'5B','2(a)')
        work(250,r'P(Z<z_1)=0.67\quad\Rightarrow\quad z_1\approx0.44\quad\mathrm{from\ the\ standard\ normal\ table.}',size=14)
        mark(431,'10C','2(b)i')
        work(434,r'z_{\mathrm{Maths}}=\frac{65-70}{15}=-\frac{1}{3}\approx-0.333',
             r'z_{\mathrm{English}}=\frac{68-72}{10}=-0.4',gap=41)
        text(165,555,'Maths',bold=True)
        text(170,580,'Mary’s Maths z-score is higher because −0.333 > −0.4.')
        text(98,610,'In standard deviation units, her Maths mark lies closer to the mean.')
    if n==5:
        mark(113,'5C','2(b)ii')
        work(115,r'P(Z<z)=0.85\quad\Rightarrow\quad z\approx1.04',
             r'x=72+10(1.04)=82.4\quad\Rightarrow\quad\mathrm{minimum\ whole\ mark}=83.',gap=36)
        mark(249,'5C','2(b)iii')
        work(252,r'\frac{52-72}{10}=-2,\qquad\frac{82-72}{10}=1',
             r'P(-2<Z<1)=0.8413-(1-0.9772)=0.8185=81.85\%',gap=36)
    if n==6:
        mark(168,'15C','3(a)i')
        work(187,':Ten choices for each of the first five digits. The final zero is fixed.',
             r'10^5\times1=100\,000\ \mathrm{codes}',gap=26)
        mark(292,'5B','3(a)ii')
        work(306,':The block 2018 can start at position 1, 2 or 3. Two digits remain free.',
             r'3\times10\times10=300\ \mathrm{codes}',gap=26)
        mark(437,'5C','3(b)')
        work(438,r'\frac{(n+3)!}{(n+1)!}\times\frac{(n+2)!}{(n+1)!}=(n+3)(n+2)(n+2)',
             r'=(n+3)(n^2+4n+4)',
             r'=n^3+4n^2+4n+3n^2+12n+12',
             r'=n^3+7n^2+16n+12',gap=41)
        for i,v in enumerate(['1','7','16','12']): cell(155+96*i,718,v)
    if n==7:
        mark(134,'20C','4(a)')
        work(135,r'0°\leq2x\leq720°',
             ':Cosine is negative in quadrants II and III. The reference angle is 30°.',
             r'2x=150°,\ 210°,\ 510°,\ 570°',
             r'x=75°,\ 105°,\ 255°,\ 285°',gap=41)
        mark(492,'5C','4(b)')
        work(493,':Since A is acute, its sine is positive.',
             r'\sin A=\sqrt{1-\cos^2A}=\sqrt{1-\frac{y^2}{4}}=\frac{\sqrt{4-y^2}}{2}',
             r'\sin(2A)=2\sin A\cos A',
             r'=2\cdot\frac{\sqrt{4-y^2}}{2}\cdot\frac{y}{2}=\frac{y\sqrt{4-y^2}}{2}',gap=42)
    if n==8:
        mark(110,'10C','5(a)')
        eq(98,158,r'2(-2)+3(1)+1=-4+3+1=0\quad\Rightarrow\quad A\in m.')
        mark(245,'10D','5(b)')
        work(248,':The shortest path is perpendicular',':to n. A normal vector is (2, 3).',
             r'B=(-2+2t,\ 1+3t)',r'2(-2+2t)+3(1+3t)=51',
             r'-1+13t=51\quad\Rightarrow\quad t=4',gap=32)
        eq(98,486,r'B=(-2+8,1+12)=(6,13)')
    if n==9:
        mark(302,'5C','5(c)')
        work(304,':Both radii at the points of contact are perpendicular to the parallel lines.',
             ':The two centres therefore lie on AB. Write the radii as r and 3r.',
             r'|AB|=2r+6r=8r,\qquad\overrightarrow{AB}=(8,12)',
             r'\mathrm{Centre\ of}\ s=A+\frac{1}{8}\overrightarrow{AB}=(-1,5/2)',
             r'r^2=1^2+(3/2)^2=\frac{13}{4}',
             r's:\quad(x+1)^2+\left(y-\frac{5}{2}\right)^2=\frac{13}{4}',gap=41)
    if n==10:
        mark(163,'15D','6(a)')
        a,b,c=(291,154),(164,283),(449,283)
        line(*a,*b)
        line(*a,*c)
        line(*b,*c)
        eq(286,146,'A')
        eq(147,296,'B')
        eq(456,296,'C')
        for i in [1,2,3,4]:
            x=291-127*i/5
            y=154+129*i/5
            z=291+158*i/5
            if i!=2: canvas.setDash([3,3])
            line(x,y,z,y)
            canvas.setDash()
            dot(x,y,1.8)
            dot(z,y,1.8)
            if i==2:
                eq(x-18,y+4,'X')
                eq(z+7,y+4,'Y')
        work(363,r'X\in[AB],\quad Y\in[AC],\quad XY\parallel BC.',
             r'|AX|:|XB|=s:t,\qquad s,t\in\mathbb{N}')
        eq(103,522,r'|AY|:|YC|=s:t')
        work(638,':Divide AB into s + t equal segments, with s on AX and t on XB.',
             ':Through each division point draw a parallel to BC, meeting AC.',
             ':The diagram illustrates s = 2 and t = 3.',gap=30)
    if n==11:
        work(123,':Parallel lines cutting off equal segments on one transversal cut off',
             ':equal segments on another transversal.',
             ':Thus AC is divided into s + t equal segments, each of length k, say.',
             r'|AY|=sk,\qquad |YC|=tk.',
             r'|AY|:|YC|=sk:tk=s:t\quad\mathrm{as\ required.}',gap=39)
        mark(627,'10C','6(b)')
        work(631,r'|XY|=\sqrt{4^2+3^2}=5\ \mathrm{cm}',
             ':XYCZ is a parallelogram, so ZC = XY = 5 cm.',
             r'XZ\parallel AC\quad\Rightarrow\quad |BZ|:|ZC|=|BX|:|XA|=2:1',
             r'|BZ|=2(5)=10\ \mathrm{cm}',gap=32)
    if n==12:
        mark(454,'10D','7(a)')
        work(454,r'V_A=\frac{4}{3}\pi(3^3)=36\pi\ \mathrm{cm}^3',
             ':The five volumes form a geometric series with common ratio 1.75.',
             r'S_5=36\pi\cdot\frac{1.75^5-1}{1.75-1}\approx2324.24\ \mathrm{cm}^3',
             r'\mathrm{Total}=2324\ \mathrm{cm}^3\quad\mathrm{to\ the\ nearest\ cubic\ centimetre.}',gap=39)
    if n==13:
        mark(179,'10C','7(b)i')
        work(149,r'4\pi r^2=503\quad\Rightarrow\quad r=\sqrt{\frac{503}{4\pi}}\approx6.33\ \mathrm{cm}',
             ':Subtract the diameter of the sphere from 120 cm.',
             r'h_E=120-2\sqrt{\frac{503}{4\pi}}\approx107.3\ \mathrm{cm}',gap=45)
        mark(358,'10D','7(b)ii')
        work(366,r'\pi(1)^2h_A=71.3\pi\quad\Rightarrow\quad h_A=71.3\ \mathrm{cm}',
             r'h_A+4d=h_E\quad\Rightarrow\quad d=\frac{107.3-71.3}{4}=9\ \mathrm{cm}',
             ':Add 9 cm for each successive bar.',gap=36)
        for i,t in enumerate(['71.3','80.3','89.3','98.3','107.3']): cell(139+85*i,555,t,10)
    if n==14:
        mark(345,'15C','7(c)')
        work(342,':Nine bars occupy 18 cm. The two end spaces occupy 40 cm.',
             r'\mathrm{Each\ of\ 8\ gaps}=\frac{150-40-18}{8}=11.5\ \mathrm{cm}',gap=28)
        mark(506,'5B','7(d)')
        work(509,r'r_B=3\sqrt[3]{1.75}\approx3.615\ \mathrm{cm}',
             r'\mathrm{Horizontal\ separation}=11.5+2=13.5',
             r'\mathrm{Vertical\ separation}=9+r_B-3\approx9.615',
             r'\mathrm{Rod}=\sqrt{13.5^2+(6+r_B)^2}-3-r_B',
             r'\approx9.959\ \mathrm{cm}\approx10.0\ \mathrm{cm}',gap=41,size=14)
    if n==15:
        mark(212,'20D','8(a)i')
        work(214,r'\mathrm{Standard\ error}=\frac{0.12}{\sqrt{10}}\approx0.03795\ \mathrm{g}',
             r'z_1=\frac{4.6-4.64}{0.12/\sqrt{10}}\approx-1.05,\qquad z_2=\frac{4.7-4.64}{0.12/\sqrt{10}}\approx1.58',
             ':Use the standard normal table at these rounded z-scores.',
             r'P(4.6<\bar X<4.7)\approx\Phi(1.58)-[1-\Phi(1.05)]',
             r'=0.9429-(1-0.8531)=0.7960',gap=43)
        mark(574,'15C','8(a)ii')
        work(576,r'\hat p=\frac{324}{400}=0.81',
             r'0.81\pm1.96\sqrt{\frac{0.81(0.19)}{400}}\approx0.81\pm0.03845',
             r'95\%\ \mathrm{confidence\ interval}:\quad [0.77,0.85]',gap=43)
    if n==16:
        mark(156,'5C','8(b)i')
        for x,y in [(386,175),(447,231),(386,288),(510,347)]:
            line(x-7,y,x-2,y+5)
            line(x-2,y+5,x+9,y-9)
        mark(436,'10D','8(b)ii–iii')
        work(438,r'\hat p(1-\hat p)=\hat p-\hat p^2=\frac{1}{4}-\left(\hat p-\frac{1}{2}\right)^2',
             ':Subtracting a square gives the largest value when the square is zero.',
             r'\mathrm{Maximum}=\frac{1}{4}\quad\mathrm{at}\quad\hat p=\frac{1}{2}.',gap=38)
        work(663,r'\mathrm{Largest\ radius}=1.96\sqrt{\frac{0.25}{800}}\approx0.03465',
             ':This is about 3.46 percentage points.',gap=37)
    if n==17:
        mark(191,'10D','8(c)')
        work(192,':There are 26 payments, including the first one on retirement day.',
             r'\mathrm{Payment\ in\ year}\ k=20000(1.01)^k',
             r'\mathrm{Present\ value\ of\ that\ payment}=20000\left(\frac{1.01}{1.024}\right)^k',
             r'\mathrm{Let}\ r=\frac{1.01}{1.024}=\frac{505}{512}.',
             r'\mathrm{Fund}=20000(1+r+r^2+\cdots+r^{25})',
             r'=20000\left(\frac{1-r^{26}}{1-r}\right)\approx\mathrm{€}440\,132.40',gap=45)
    if n==18:
        mark(638,'10C','9(a)')
        work(641,r'\mathrm{Sine\ rule}:\quad\frac{10}{\sin15°}=\frac{30}{\sin\angle COD}',
             r'\sin\angle COD=3\sin15°\approx0.77646',
             r'\angle COD\approx51°\quad\mathrm{(acute\ angle\ shown)}',gap=37)
    if n==19:
        mark(111,'5C','9(b)i')
        eq(182,132,'360°')
        eq(397,132,r'[10,30]\ \mathrm{cm}',13)
        mark(218,'5C','9(b)ii')
        for i,t in enumerate(['18.28','10','18.28','30']): cell(276+65*i,238,t)
        eq(99,372,r'f(90°)=f(270°)=\sqrt{30^2-10^2}-10\approx18.28',13)
        eq(99,410,r'f(180°)=30-10-10=10\ \mathrm{cm}',13)
        mark(496,'10C','9(b)iii')
        ox,oy=154,719
        def pos(a,f): return ox+a*0.945,oy-6.15*f
        line(ox,oy,514,oy)
        line(ox,oy,ox,500)
        text(106,507,'f (cm)',10)
        text(509,738,'α',11)
        for k in range(0,31,5):
            y=pos(0,k)[1]
            line(ox-3,y,ox+3,y)
            text(132,y+3,str(k),9)
        for k in range(0,361,90):
            x=pos(k,0)[0]
            line(x,oy-3,x,oy+3)
            text(x-10,oy+17,f'{k}°',9)
        def model(d):
            a=math.radians(d)
            return pos(d,math.sqrt(900-100*math.sin(a)**2)+10*math.cos(a)-10)
        curve([model(d) for d in range(361)])
        for k in range(0,361,90): dot(*model(k),2.6)
    if n==20:
        mark(132,'5B','9(b)iv')
        text(160,129,'Diagram 2',bold=True)
        text(101,176,'The graph is steepest there among the three positions. A one-degree')
        text(101,198,'increase therefore gives the largest change in the position of C.')
        mark(477,'5C','9(c)')
        work(482,r'|AO|=31+r,\qquad |BO|=r',
             ':Apply the cosine rule to triangle AOB.',
             r'r^2=36^2+(31+r)^2-72(31+r)\cos10°',
             r'r(72\cos10°-62)=36^2+31^2-72(31)\cos10°',
             r'r=\frac{2257-2232\cos10°}{72\cos10°-62}\approx6.61\ \mathrm{cm}\approx7\ \mathrm{cm}',gap=41)


if __name__=='__main__':
    build(1)
    build(2)
