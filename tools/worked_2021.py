"""Rebuild 2021 from verified .source originals with matplotlib, reportlab and PyMuPDF.
The SEC scale is printed once per marking group. Coordinates in points from top left.
Run from any directory with Python 3.11+.
"""
import io
import json
from pathlib import Path
import fitz
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from matplotlib.mathtext import MathTextParser
from matplotlib.font_manager import FontProperties

ROOT = Path(__file__).resolve().parents[1]
BLUE, GREEN = (.025, .24, .58), (0, .39, .16)
SCALES = dict(zip("5B 5C 10C 10D 15D 20D".split(),
    ["0 2 5","0 2 3 5","0 3 7 10","0 3 5 8 10","0 4 8 12 15","0 5 10 15 20"]))
MATH = MathTextParser("path")
WIDTH, HEIGHT = 595.276, 841.89
SANS = "Study"
pdfmetrics.registerFont(TTFont(SANS, str(Path(__import__("matplotlib").get_data_path())/"fonts/ttf/DejaVuSans.ttf")))


def text(x, y, msg, size=11, color=BLUE, font=SANS, centre=False):
    c.setFillColorRGB(*color)
    c.setFont(font, size)
    (c.drawCentredString if centre else c.drawString)(x, HEIGHT-y, msg)


def formula(x, y, parsed):
    c.setFillColorRGB(*BLUE)
    for font, size, char, dx, dy in parsed.glyphs:
        name = Path(font.fname).stem
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, font.fname))
        c.setFont(name, float(size))
        c.drawString(float(x+dx), float(HEIGHT-y+dy), chr(char))
    for dx, dy, w, h in parsed.rects:
        c.rect(float(x+dx), float(HEIGHT-y+dy), float(w), float(h), stroke=0, fill=1)


def mark(y, code, part):
    if not code: return
    total.append(int(code[:-1]))
    for j, s in enumerate([part,code,*SCALES[code].split()]):
        text(566, y+10+j*11, s, 8.5 if j else 7.8, GREEN, "Helvetica-Bold", True)


def answer(y, bottom, code, part, rows, x=99, width=421):
    mark(y, code, part)
    for z in range(32, 18, -1):
        size = z/2
        lines = []
        for s in rows.split("|"):
            if s.startswith("!"):
                t = s[1:]
                fs = min(11.25, size*.8)
                lines.append((pdfmetrics.stringWidth(t, SANS, fs),fs+2,2,t,fs))
            else:
                p = MATH.parse(f"${s}$", prop=FontProperties(size=size, math_fontfamily="stix"))
                lines.append((p.width,p.height,p.depth,p,0))
        rem = bottom-y - sum(a[1] for a in lines)
        if max(a[0] for a in lines)<=width and rem>=6*(len(lines)+1):
            break
    else: raise ValueError((part, rows))
    gap = min(13, rem/(len(lines)+1))
    pos = y + gap
    for _,h,d,t,fs in lines:
        if fs: text(x,pos+h-d,t,fs)
        else: formula(x,pos+h-d,t)
        pos += h+gap


def segment(x,y,X,Y,dash=False):
    c.setLineWidth(1.35)
    c.setStrokeColorRGB(*BLUE)
    c.setDash([3,3] if dash else [])
    c.line(x,HEIGHT-y,X,HEIGHT-Y)
    c.setDash([])


def dot(x,y):
    c.setFillColorRGB(*BLUE)
    c.circle(x,HEIGHT-y,2.4,stroke=0,fill=1)


def build(year, papers):
    global c,total,WIDTH,HEIGHT
    (ROOT / 'worked').mkdir(exist_ok=True)
    index=json.loads((ROOT/'data/questions.json').read_text(encoding="utf-8"))
    for num,generate in enumerate(papers,1):
        key=f'{year}-P{num}.pdf'
        doc=fitz.open(ROOT/'.source'/key)
        WIDTH,HEIGHT=doc[0].rect.width,doc[0].rect.height
        total=[]
        buf=io.BytesIO()
        c=Canvas(buf,pagesize=(WIDTH,HEIGHT),invariant=True)
        for n in range(1,len(doc)+1):
            generate(n)
            c.showPage()
        c.save()
        print(key,len(total),sum(total))
        assert sum(total)==380 if year==2021 else sum(total)==300
        layer=fitz.open(stream=buf.getvalue(),filetype="pdf")
        for i,p in enumerate(doc):
            if layer[i].get_contents() and (layer[i].get_text().strip() or layer[i].get_drawings()):
                p.show_pdf_page(p.rect,layer,i)
        doc.set_toc([[1,f"Q{q['number']} · {q['skill']}",q['exam'][0]] for q in index[f'{year}-{num}']])
        doc.set_metadata({'title':f'{year} Higher Level Mathematics · Paper {num} · Worked solutions',
            'author':'Well Connected · Original examination and marking scales by the State Examinations Commission'})
        doc.save(ROOT/'worked'/key, garbage=4, deflate=True)
        doc.close()


def p1(n):
    if n==4:
        answer(180,356,'10C','1(a)',r'!Multiply by the conjugate of the denominator.|\frac{(4-2i)(2-4i)}{(2+4i)(2-4i)}=\frac{8-20i+8i^2}{4+16}|=\frac{-20i}{20}=-i\qquad\Rightarrow\quad k=-1')
        answer(409,687,'10D','1(b)',r'!Let a + bi be a square root and compare parts.|(a+bi)^2=a^2-b^2+2abi=-5+12i|a^2-b^2=-5,\qquad 2ab=12|!Take moduli. The modulus of the square is 13.|a^2+b^2=\sqrt{(-5)^2+12^2}=13|2a^2=8\quad\Rightarrow\quad a=\pm2,\qquad b=\frac{6}{a}|!The signs match because the product is positive.|2+3i\quad\mathrm{or}\quad-2-3i')
    if n==5:
        answer(96,543,'10D','1(c)',r'!Write −8 in polar form, allowing for complete turns.|-8=8[\cos(\pi+2k\pi)+i\sin(\pi+2k\pi)]|!Take cube roots using de Moivre’s theorem.|z=2\left[\cos\frac{\pi+2k\pi}{3}+i\sin\frac{\pi+2k\pi}{3}\right]|!Three consecutive values of k give all the distinct roots.|k=0:\quad\theta=\frac{\pi}{3},\quad z=1+\sqrt{3}\,i|k=1:\quad\theta=\pi,\quad z=-2+0i|k=2:\quad\theta=\frac{5\pi}{3},\quad z=1-\sqrt{3}\,i')
    if n==6:
        answer(104,282,'10D','2(a)',r'\vert -3+p\vert = 5|!The expression inside the absolute value can be 5 or −5.|p-3=5\qquad\mathrm{or}\qquad p-3=-5|p=8\qquad\mathrm{or}\qquad p=-2')
    if n==7:
        answer(132,450,'20D','2(b)',r'!Since x + 4 is a factor, f(−4) = 0.|(-4)^3+q(-4)^2-22(-4)+56=0|16q+80=0\qquad\Rightarrow\qquad q=-5|!Divide by the known factor, then factorise the quadratic.|x^3-5x^2-22x+56=(x+4)(x^2-9x+14)|f(x)=(x+4)(x-2)(x-7)|!Set each factor equal to zero.|x=-4,\ 2,\ 7')
        for x,t in [(152,'−4'),(201,'2'),(241,'7')]:text(x,481,t)
    if n==8:
        answer(347,627,'10D','3(a)',r'!Multiplying the three face areas counts each dimension twice.|V^2=(xy)(xz)(yz)|(xyz)^2=(4\sqrt{3})(2\sqrt{2})(8\sqrt{6})|V^2=64\sqrt{36}=384|!Volume is positive, so take the positive square root.|V=\sqrt{64\times6}=8\sqrt{6}\ \mathrm{cm}^3')
    if n==9:
        answer(80,258,'10C','3(b)i',r'3x^2+8x-35=0|3x^2+15x-7x-35=0|(3x-7)(x+5)=0|x=\frac{7}{3}\quad\mathrm{or}\quad x=-5')
        answer(315,594,'10D','3(b)ii',r'!Write the first power as a multiple of a square.|3^{2m+1}=3(3^m)^2|!Let x = 3ᵐ. Then x must be positive.|3x^2+8x-35=0\quad\Rightarrow\quad x=\frac{7}{3}|3^m=\frac{7}{3}|m=\log_3 7-\log_3 3|m=\log_3 7-1')
    if n==10:
        answer(99,660,'15D','4(a)',r'!Base case, n = 1.|2^{3(1)-1}+3=4+3=7|!Assume the result holds for the positive integer k.|2^{3k-1}+3=7m\qquad(m\in\mathbb{Z})|!At the next step the power of 2 gains a factor of 8.|2^{3(k+1)-1}+3=8\cdot2^{3k-1}+3|=8(7m-3)+3|=56m-21|=7(8m-3)|!This is divisible by 7 since 8m − 3 is an integer.|!The result holds for all positive integers by induction.')
    if n==11:
        answer(102,238,'5B','4(b)i',r'a=p,\quad d=7|T_n=a+(n-1)d=p+7(n-1)')
        answer(273,660,'10C','4(b)ii',r'2021=p+7(n-1)|!The first term must have the same remainder as 2021 on division by 7.|2021=7(288)+5|!The smallest positive possibility is therefore 5.|p=5,\quad n=289|!Check the term number.|T_{289}=5+7(288)=2021')
    if n==12:
        answer(141,337,'10D','5(a)i',r'f^{\prime}(x)=6x^2+12x-12|=6(x^2+2x-2)|!Complete the square inside the brackets.|=6[(x+1)^2-3]|=6(x+1)^2-18')
        for x,t in [(183,'6'),(298,'1'),(430,'−18')]:text(x,359,t)
        answer(400,619,'10D','5(a)ii',r'g^{\prime}(x)=36|6(x+1)^2-18>36|(x+1)^2>9|x+1<-3\quad\mathrm{or}\quad x+1>3|x<-4\quad\mathrm{or}\quad x>2')
    if n==13:
        answer(342,731,'10D','5(b)',r'!Find the point of contact and the slope of the tangent.|h(\pi/6)=2\sin(\pi/3)=\sqrt{3}|h^{\prime}(x)=4\cos(2x)|h^{\prime}(\pi/6)=4\cos(\pi/3)=2|!Use the point–slope form of a line.|y-\sqrt{3}=2(x-\pi/6)|!At the y-intercept, x = 0.|k=\sqrt{3}-\frac{\pi}{3}\approx0.68')
    if n==14:
        answer(298,510,'10D','6(a)',r'!The graph has roots −1 and 3, and a vertical intercept of 6.|h^{\prime}(x)=a(x+1)(x-3)|h^{\prime}(0)=-3a=6\quad\Rightarrow\quad a=-2|h^{\prime}(x)=-2(x+1)(x-3)|h^{\prime}(x)=-2x^2+4x+6')
        answer(551,728,'10C','6(b)',r'!The largest slope occurs at the vertex of the derivative.|x=\frac{-4}{2(-2)}=1|h^{\prime}(1)=-2+4+6=8')
    if n==15:
        answer(96,373,'10D','6(c)',r'!Integrate the derivative and use the point (0, −2).|h(x)=\int(-2x^2+4x+6)\,dx|h(x)=-\frac{2}{3}x^3+2x^2+6x+C|h(0)=C=-2|h(x)=-\frac{2}{3}x^3+2x^2+6x-2')
    if n==16:
        for x,t in [(312,'40.5'),(440,'32.805'),(505,'29.5245')]:text(x,392,t,10,centre=True)
        mark(370,'5C','7(a)i')
        text(100,447,"Multiply the preceding length by 0.9 each time.")
        answer(512,620,'5C','7(a)ii',r'T_{25}=45(0.9)^{24}|T_{25}=3.5894\ldots\approx3.6\ \mathrm{cm}')
    if n==17:
        answer(94,370,'5C','7(a)iii',r'!Use the sum of the first 40 terms of the geometric series.|S_n=\frac{a(1-r^n)}{1-r}|S_{40}=\frac{45(1-0.9^{40})}{1-0.9}|S_{40}=443.3486\ldots\approx443\ \mathrm{cm}')
        answer(417,688,'10C','7(a)iv',r'45(0.9)^{p-1}<2|(p-1)\ln(0.9)<\ln(2/45)|!Dividing by a negative logarithm reverses the inequality.|p-1>\frac{\ln(2/45)}{\ln(0.9)}=29.551\ldots|p>30.551\ldots|!The first whole-number swing that works is 31.')
    if n==18:
        answer(96,373,'10C','7(b)i',r'!Use centimetres for both lengths. The angle is in radians.|s=r\theta\quad\Rightarrow\quad45=100\theta|\theta=0.45\ \mathrm{radians}|\theta=0.45\times\frac{180}{\pi}\ ^\circ\approx26^\circ')
        answer(438,615,'10C','7(b)ii',r'!Keep the unrounded angle in radians.|S_{\infty}=\frac{0.45}{1-0.9}=4.5\ \mathrm{radians}|4.5\times\frac{180}{\pi}\ ^\circ\approx258^\circ')
    if n==19:
        answer(109,494,'5C','7(b)iii',r'!The arc length is proportional to the angle for a fixed radius.|s_{\mathrm{total}}=100(4.5)=450\ \mathrm{cm}|!Half the accumulated angle gives half the total distance.|\frac{450}{2}=225\ \mathrm{cm}')
    if n==20:
        answer(170,349,'5C','8(a)i',r'h(10)=0.001(10)^3-0.12(10)^2+10p+5|30=1-12+10p+5|10p=36\quad\Rightarrow\quad p=3.6')
        mark(410,'15D','8(a)ii')
        for j,t in [(0,'5'),(2,'37'),(3,'32'),(5,'10'),(7,'12')]:text(129+48*j,452,t,11,centre=True)
        def pt(x):
            return 115+5.669*x,713-5.669*(.001*x**3-.12*x**2+3.6*x+5)
        for j in range(150):segment(*pt(j/2),*pt((j+1)/2))
        for x in [0,10,20,30,40,50,60,70,75]:dot(*pt(x))
    if n==21:
        answer(128,236,'5C','8(b)i',r'h^{\prime}(x)=0.003x^2-0.24x+3.6')
        answer(288,676,'10C','8(b)ii',r'!Find all stationary points, then compare them with both endpoints.|h^{\prime}(x)=0.003(x-20)(x-60)|h^{\prime}(x)=0\quad\Rightarrow\quad x=20\quad\mathrm{or}\quad x=60|h(0)=5,\qquad h(20)=37|h(60)=5,\qquad h(75)=21.875|!The greatest height is 37 m, reached at x = 20.')
    if n==22:
        answer(96,318,'5C','8(b)iii',r'h^{\prime\prime}(x)=0.006x-0.24|0.006x-0.24=0\quad\Rightarrow\quad x=40|!The second derivative changes from negative to positive here.|h(40)=64-192+144+5=21\ \mathrm{m}')
        answer(386,661,'10D','8(c)',r'!Divide the integral by the width of the interval.|\bar{h}=\frac{1}{75}\int_0^{75}(0.001x^3-0.12x^2+3.6x+5)\,dx|=\frac{1}{75}\left[0.00025x^4-0.04x^3+1.8x^2+5x\right]_0^{75}|=20.46875\ \mathrm{m}|!The average height is 20.47 m.')
    if n==23:
        answer(185,319,'5C','9(a)i',r'T(0)=Ae^0+20=95|A=95-20=75')
        answer(368,504,'5B','9(a)ii',r'!The room temperature is 20 °C.|!The coffee approaches this temperature as time increases.')
        answer(551,706,'10C','9(a)iii',r'T(10)=75e^{-0.81}+20=53.364\ldots\,^\circ\mathrm{C}|!Subtract the final temperature from the starting temperature.|95-53.364\ldots\approx42\,^\circ\mathrm{C}')
    if n==24:
        answer(114,289,'10D','9(b)',r'82=75e^{-0.081t}+20|e^{-0.081t}=\frac{62}{75}|t=\frac{\ln(62/75)}{-0.081}=2.3500\ldots\ \mathrm{min}|!This is 141 seconds, or 2 minutes 21 seconds.')
        answer(342,619,'10D','9(c)',r'T^{\prime}(t)=-0.081(75)e^{-0.081t}|-6.075e^{-0.081t}=-4.05|e^{-0.081t}=\frac{4.05}{6.075}=\frac{2}{3}|!Substitute the exponential directly into the temperature formula.|T(t)=75\left(\frac{2}{3}\right)+20=70\,^\circ\mathrm{C}')
    if n==25:
        answer(150,540,'10D','9(d)',r'!The volume is falling, so its derivative is negative.|V=x^3,\quad\frac{dV}{dt}=-\frac{1}{20}\ \mathrm{cm}^3/\mathrm{s}|V=\frac{1}{64}\quad\Rightarrow\quad x=\frac{1}{4}|!Differentiate with respect to time.|\frac{dV}{dt}=3x^2\frac{dx}{dt}|-\frac{1}{20}=3\left(\frac{1}{4}\right)^2\frac{dx}{dt}|\frac{dx}{dt}=-\frac{4}{15}\ \mathrm{cm/s}')
    if n==26:
        answer(216,350,'5C','10(a)i',r'60+41t-3t^2=0|(15-t)(3t+4)=0|!Reject the negative time. The tank empties after 15 days.')
        answer(387,523,'10C','10(a)ii',r'V^{\prime}(t)=41-6t|V^{\prime}(5)=41-30=11\ \mathrm{litres/day}')
        answer(564,698,'5B','10(a)iii',r'41-6t=0\quad\Rightarrow\quad t=\frac{41}{6}\ \mathrm{days}|V^{\prime\prime}(t)=-6<0\quad\Rightarrow\quad\mathrm{maximum}')
    if n==27:
        answer(78,215,'5B','10(a)iv',r'V(41/6)=60+41(41/6)-3(41/6)^2|=200.0833\ldots\approx200\ \mathrm{litres}')
    if n==28:
        answer(342,478,'5B','10(b)i',r'-1\leq\sin(\pi t/5)\leq1|0.5\leq I(t)\leq2.5|!Each annual increase is positive, so the radius grows every year.')
        answer(542,615,'10C','10(b)ii',r'I(5)=1.5+\sin\pi=1.5|I(6)=1.5+\sin(6\pi/5)\approx0.9122<1.5')
        answer(658,725,None,'',r'!The radius grows less in year 6 than in year 5.|!The tree is still growing.')
    if n==29:
        answer(245,381,'5C','10(b)iii',r'r(2)=r(0)+I(1)+I(2)|=10+1.5+\sin(\pi/5)+1.5+\sin(2\pi/5)|=13+\sin(\pi/5)+\sin(2\pi/5)')
        answer(456,730,'5C','10(b)iv',r'!The sine terms cancel in pairs five years apart.|\sin((t+5)\pi/5)=-\sin(t\pi/5)|r(10)=10+10(1.5)=25\ \mathrm{cm}|k=\frac{V_2}{V_1}=\frac{\pi(25)^2h}{\pi(10)^2h}=\frac{625}{100}=6.25')


def p2(n):
    if n==4:
        answer(211,347,'15D','1(a)',r'!There are 11 choices for the one left-footed player.|X\sim\mathrm{Bin}(11,0.15)|P(X=1)=11(0.15)(0.85)^{10}|=0.32484\ldots\approx0.325')
        answer(400,619,'10C','1(b)',r'!Fewer than three means zero, one or two.|P(X<3)=P(X=0)+P(X=1)+P(X=2)|=(0.85)^{11}+11(0.15)(0.85)^{10}| \qquad +55(0.15)^2(0.85)^9|=0.77881\ldots\approx0.78')
    if n==5:
        answer(108,328,'5C','1(c)',r'!Count right-footed players among the other ten.|Y\sim\mathrm{Bin}(10,0.85)|P(Y\geq8)=P(Y=8)+P(Y=9)+P(Y=10)|=45(0.85)^8(0.15)^2+10(0.85)^9(0.15)+(0.85)^{10}|=0.82019\ldots\approx0.82')
    if n==6:
        answer(129,348,'10C','2(a)',r'!A point on the line satisfies its equation.|3k-6\left(\frac{2k+2}{3}\right)+2=0|3k-4k-4+2=0|-k-2=0\quad\Rightarrow\quad k=-2')
        answer(416,719,'10D','2(b)',r's=2t+8|!Apply the perpendicular distance formula.|\frac{\vert4s+3t+6\vert}{\sqrt{4^2+3^2}}=1|\vert4(2t+8)+3t+6\vert=5|\vert11t+38\vert=5|!Only one solution is requested. Choose the positive branch.|11t+38=5\quad\Rightarrow\quad t=-3|s=2(-3)+8=2\qquad\Rightarrow\quad P=(2,-3)')
    if n==7:
        answer(229,366,'5C','2(c)i',r'AC=\sqrt{(16-4)^2+(11-2)^2}=15|AD=\frac{2}{3}AC=\frac{2}{3}(15)=10')
        answer(431,676,'5C','2(c)ii',r'!AB is horizontal and extends 33 units to the right.|B=(4+33,2)=(37,2)|!Since DE is parallel to AB, E is one third of the way from C to B.|E=(16,11)+\frac{1}{3}(21,-9)|E=(23,8)')
        for x,t in [(114,'37'),(157,'2'),(308,'23'),(354,'8')]:text(x,699,t)
    if n==8:
        answer(351,628,'15D','3(a)',r'!The line from the centre to the midpoint of a chord is perpendicular to it.|DB=\frac{1}{2}(4\sqrt{3})=2\sqrt{3}|CD^2=(3-1)^2+(2+2)^2=20|!Apply Pythagoras in triangle CDB.|r^2=CD^2+DB^2=20+12=32|r=4\sqrt{2}')
    if n==9:
        answer(96,344,'10D','3(b)i',r'!Complete the squares for the first circle.|(x+2)^2+(y-1)^2=100|C=(-2,1),\quad r_c=10,\qquad S=(7,13),\quad r_s=5|CS=\sqrt{9^2+12^2}=15|!The distance between the centres equals the sum of the radii.|!Hence the circles touch externally.')
        answer(405,710,'5B','3(b)ii',r'!Choose a centre on the same ray from C through S.|\overrightarrow{CS}=(9,12)|T=S+(9,12)=(16,25)|CT=2(15)=30|!A radius of 30 − 10 = 20 gives contact at the same point.')
    if n==10:
        answer(102,238,'10C','4(a)i',r'!Use the cosine addition formula with both angles equal.| \cos(2A)=\cos(A+A)|=\cos A\cos A-\sin A\sin A|=\cos^2 A-\sin^2 A')
        answer(298,631,'10D','4(a)ii',r'!Put A = θ/2 in the identity.|\cos\theta=\cos^2(\theta/2)-\sin^2(\theta/2)|=1-2\sin^2(\theta/2)|=1-2\left(\frac{1}{\sqrt{5}}\right)^2|=1-\frac{2}{5}=\frac{3}{5}')
    if n==11:
        answer(119,453,'10D','4(b)',r'!The tangent is negative, with reference angle 60°.|150^\circ\leq B+150^\circ\leq510^\circ|!The solutions repeat every 180°.|B+150^\circ=300^\circ\quad\mathrm{or}\quad480^\circ|B=150^\circ\quad\mathrm{or}\quad330^\circ')
    if n==12:
        answer(229,366,'15D','5(a)i',r'!Each cone has radius r and height r, where r is the sphere radius.|V_{\mathrm{space}}=\frac{4}{3}\pi r^3-2\left(\frac{1}{3}\pi r^2r\right)|=\frac{2}{3}\pi r^3=\frac{1}{2}V_{\mathrm{sphere}}')
        answer(427,535,'5B','5(a)ii',r'\frac{2}{3}\pi r^3=\frac{686}{3}\pi|r^3=343\quad\Rightarrow\quad r=7\ \mathrm{cm}')
    if n==13:
        answer(164,480,'10C','5(b)',r'!At 10:45 the first van has travelled for 1.75 hours.|60(1.75)=105\ \mathrm{km}|!Let t be the number of hours after the second van starts.|105+60t=95t|35t=105\quad\Rightarrow\quad t=3|!Three hours after 10:45 is 13:45.')
    if n==14:
        mark(145,'20D','6(a)')
        for x,y,s,t in [(163,159,1,''),(400,164,.6,'′')]:
            segment(x,y,x-37*s,y+90*s);segment(x,y,x+114*s,y+90*s);segment(x-37*s,y+90*s,x+114*s,y+90*s)
            text(x-2,y-2,'A'+t);text(x-37*s-11,y+90*s+6,'B'+t);text(x+114*s+3,y+90*s+6,'C'+t)
        segment(140.8,213,231.4,213);text(126,214,'D');text(236,214,'E')
        text(164,293,'Triangles ABC and A′B′C′ have equal corresponding angles.',10)
        text(164,340,'AB / A′B′ = BC / B′C′ = CA / C′A′',11)
        text(101,401,'In the larger triangle, mark D on AB and E on AC so that AD = A′B′',10)
        text(101,420,'and AE = A′C′. Join D to E. If the triangles are congruent, all ratios are 1.',10)
        answer(463,719,None,'',r'!AD = A′B′, AE = A′C′ and the included angles at A and A′ are equal.|\triangle ADE\cong\triangle A^\prime B^\prime C^\prime\quad(\mathrm{SAS})|!Thus ∠ADE = ∠A′B′C′ = ∠ABC. Equal corresponding angles give DE ∥ BC.|!By the parallel line theorem,|\frac{AB}{AD}=\frac{AC}{AE}\quad\Rightarrow\quad\frac{AB}{A^\prime B^\prime}=\frac{AC}{A^\prime C^\prime}.|!Repeat the construction from B, using the sides BA and BC.|\frac{AB}{A^\prime B^\prime}=\frac{BC}{B^\prime C^\prime}=\frac{CA}{C^\prime A^\prime}')
    if n==15:
        answer(275,551,'10D','6(b)',r'\angle HBQ=\angle HAP\qquad\mathrm{(alternate\ angles,\ }BQ\parallel AP\mathrm{)}|\angle QHB=\angle PHA\qquad\mathrm{(vertically\ opposite)}|\triangle HBQ\sim\triangle HAP\qquad\mathrm{(AA)}|!Corresponding sides are proportional.|\frac{HB}{AH}=\frac{QB}{AP}|!Cross-multiply to obtain the required identity.|AH\times QB=AP\times HB')
    if n==16:
        answer(304,438,'5C','7(a)',r'1\ \mathrm{h}\ 12\ \mathrm{min}=1.2\ \mathrm{h}|AB=25(1.2)=30\ \mathrm{km}|4+30+28=62\ \mathrm{km}')
        answer(503,719,'15D','7(b)',r'!Let x be the swimming speed in km/h. The running speed is 5.6x.|t_{\mathrm{swim}}+t_{\mathrm{run}}=4.8-1.2=3.6|\frac{4}{x}+\frac{28}{5.6x}=3.6|\frac{9}{x}=3.6\quad\Rightarrow\quad x=2.5\ \mathrm{km/h}')
    if n==17:
        answer(80,244,'10D','7(c)',r'!Use the cosine rule with the side opposite C equal to 30 km.|30^2=28^2+4^2-2(28)(4)\cos C|C=\cos^{-1}\left(\frac{28^2+4^2-30^2}{2(28)(4)}\right)\approx116.5^\circ')
        answer(311,446,'5C','7(d)',r'\mathrm{Area}=\frac{1}{2}ab\sin C|=\frac{1}{2}(28)(4)\sin C\approx50.1\ \mathrm{km}^2')
        answer(496,632,'10C','7(e)',r'!Use AB as the base. The perpendicular height is the shortest distance.|\frac{1}{2}(30)d=\mathrm{Area}|d=\frac{2\times\mathrm{Area}}{30}\approx3.3\ \mathrm{km}')
    if n==18:
        answer(346,480,'5C','7(f)',r'AB=30\,000\ \mathrm{m}|\tan(0.05^\circ)=\frac{AT}{30\,000}|AT=30\,000\tan(0.05^\circ)\approx26\ \mathrm{m}')
    if n==19:
        answer(169,361,'10D','8(a)i',r'!The top 10% lie above the 90th percentile.|\Phi(z)=0.90\quad\Rightarrow\quad z\approx1.28|x=176+1.28(36)=222.08|!The first whole number above the cut-off is 223 marks.')
        answer(425,701,'10D','8(a)ii',r'!Standardise both endpoints and use the normal tables.|z_1=\frac{165-176}{36}\approx-0.31,\qquad z_2=\frac{210-176}{36}\approx0.94|P(165<X<210)\approx\Phi(0.94)-\Phi(-0.31)|=0.8264-(1-0.6217)|=0.4481|!About 44.81% received the certificate.')
    if n==20:
        answer(148,313,'5C','8(b)i',r'z=\frac{\bar{x}-\mu_0}{s/\sqrt{n}}|=\frac{19.8-21}{5.2/\sqrt{60}}=-1.787\ldots\approx-1.79')
        answer(404,526,'10D','8(b)ii',r'!Double the tail probability for the two-tailed test.|p=2[1-\Phi(1.79)]|=2(1-0.9633)=0.0734')
        answer(558,707,None,'',r'p=0.0734>0.05|!Do not reject the null hypothesis at the 5% level.|!The sample gives insufficient evidence that the mean weekly study time|!differs from 21 hours.')
    if n==21:
        answer(145,309,'10D','8(c)i',r'!Draw without replacement. The first three keys must be non-office keys.|P=\frac{18}{23}\times\frac{17}{22}\times\frac{16}{21}\times\frac{5}{20}|=0.115189\ldots\approx0.1152')
        answer(392,610,'5C','8(c)ii',r'!There are six possible orders for the three types of key.|P=3!\times\frac{12}{23}\times\frac{6}{22}\times\frac{5}{21}|=0.20327\ldots\approx0.2033')
    if n==22:
        answer(270,380,'10D','9(a)i',r'\angle ABC=180^\circ-20^\circ=160^\circ|BC=\frac{1450\sin(8.57^\circ)}{\sin(160^\circ)}=631.7626\ldots\ \mathrm{km}|t=\frac{631.7626\ldots}{420}\times60\approx90\ \mathrm{min}')
        answer(456,733,'10D','9(a)ii',r'!Include the return flight and keep the unrounded distance.|AB=2(420)=840\ \mathrm{km}|d=840+631.7626\ldots+1450=2921.7626\ldots\ \mathrm{km}|t=\frac{d}{420}\times3600\approx25\,044\ \mathrm{s}|!Fuel required, using the unrounded time,|3.8t\approx95\,166\ \mathrm{litres}<100\,000\ \mathrm{litres}|!The plane can make the complete journey without refuelling.')
    if n==23:
        import math
        mark(137,'5C','9(b)i');text(162,213,'1/60 s');text(378,213,'[−110√2, 110√2]');text(100,185,'Period = 2π / (120π) = 1/60')
        mark(270,'10C','9(b)ii')
        segment(165,289,165,420);segment(159,353,497,353)
        for j in range(120):
            def pt(k):return 165+2.6*k,353-52*math.sin(math.pi*k/60)
            segment(*pt(j),*pt(j+1))
        text(107,305,'110√2');text(98,410,'−110√2');text(151,368,'0');text(472,375,'1/60');text(498,350,'t (s)');text(153,287,'V')
        segment(165,301,243,301,True);segment(165,405,399,405,True)
        answer(483,646,'5C','9(b)iii',r'!Evaluate the sine in radians.|V(6.67)=110\sqrt{2}\sin(800.4\pi)|=110\sqrt{2}\sin(0.4\pi)\approx147.95\ \mathrm{V}')
    if n==24:
        answer(98,233,'5C','9(b)iv',r'110\sqrt{2}\sin(120\pi t)=110|\sin(120\pi t)=\frac{1}{\sqrt{2}}|120\pi t=\frac{\pi}{4}\quad\Rightarrow\quad t=\frac{1}{480}\ \mathrm{s}')
        answer(307,500,'5C','9(b)v',r'!Differentiate by the chain rule.|V^{\prime}(t)=110\sqrt{2}(120\pi)\cos(120\pi t)|V^{\prime}(2)=13200\sqrt{2}\pi\cos(240\pi)|=13200\sqrt{2}\pi\approx58\,646\ \mathrm{V/s}')
    if n==25:
        answer(182,394,'10D','10(a)i',r'!Exactly two of the first nine must be O-negative.|P(X=2)=\binom{9}{2}(0.08)^2(0.92)^7|!The tenth donor must then also be O-negative.|P=36(0.08)^2(0.92)^7(0.08)|=0.01028\ldots\approx0.0103')
        answer(466,686,'10C','10(a)ii',r'!Use the complement of none of the five being O-negative.|P(X\geq1)=1-P(X=0)|=1-0.92^5=0.34091\ldots\approx0.3409')
    if n==26:
        answer(96,370,'10D','10(a)iii',r'1-0.92^n>0.97|0.92^n<0.03|n\ln(0.92)<\ln(0.03)|!The logarithm of 0.92 is negative, so reverse the inequality.|n>\frac{\ln(0.03)}{\ln(0.92)}=42.05\ldots|!At least 43 donors are needed.')
        answer(480,676,'10C','10(b)',r'!Assume the €70 repair charge applies even if the repair fails.|C_{\mathrm{success}}=70,\quad C_{\mathrm{failure}}=70+150+80=300|E(C)=0.8(70)+0.2(300)=116|!The expected cost is €116.')
    if n==27:
        answer(169,498,'10D','10(c)',r'!First calculate the expected annual payout per policy.|E(X)=120\,000(0.0001)+40\,000(0.002)|=12+80=92|!Spread the profit target across all policies.|\frac{900\,000}{18\,000}=50|!The premium needs to cover both the expected payout and profit.|92+50=142|!The annual premium is €142 per policy.')

if __name__ == '__main__':
    build(2021,[p1,p2])

