"""Rebuild 2024 from verified .source originals with matplotlib, reportlab and PyMuPDF.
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
SCALES = dict(zip("5A 5B 5C 5D 10B 10C 10D 15C 15D 20D".split(),
    ["0 5","0 2 5","0 2 3 5","0 2 3 4 5","0 4 10","0 4 6 10","0 3 5 7 10",
     "0 6 8 15","0 4 6 8 15","0 8 11 13 20"]))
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
        text(555, y+10+j*11, s, 8.5 if j else 7.8, GREEN, "Helvetica-Bold", True)


def answer(y, bottom, code, part, rows, x=98, width=425):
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


def p1(n):
    if n==4:
        answer(203,430,'10D','1(a)',r'!The square root is non-negative, so n must be at least 3.|(n-3)^2=3n+1|n^2-6n+9=3n+1|n^2-9n+8=0|(n-1)(n-8)=0|!Reject 1. Check 8 in the original equation.|8-3=\sqrt{3(8)+1}=5\quad\Rightarrow\quad n=8')
        answer(509,735,'10C','1(b)',r'!Use the product of the two denominators.|\frac{4}{2t+1}-\frac{7}{12t}|=\frac{4(12t)-7(2t+1)}{12t(2t+1)}|=\frac{48t-14t-7}{12t(2t+1)}|=\frac{34t-7}{12t(2t+1)}')
    if n==5:
        answer(156,609,'10D','1(c)',r'!Subtract twice the second equation from the first to eliminate y.|x+2y-2(y+3w)=143-2(-74)|x-6w=291|!Multiply by 4 and compare with the third equation.|4x-24w=1164|4x+5w=4|!Subtract to eliminate x.|29w=-1160\quad\Rightarrow\quad w=-40|!Substitute back.|x=291+6(-40)=51|y=-74-3(-40)=46|(x,y,w)=(51,46,-40)')
    if n==6:
        answer(164,419,'5D','2(a)',r'!Complete the square.|z^2+12z+36=-261+36|(z+6)^2=-225|z+6=\pm15i|z=-6+15i\quad\mathrm{or}\quad z=-6-15i')
        answer(456,739,'10D','2(b)',r'!The number is in the fourth quadrant.|r=\sqrt{1^2+(-\sqrt{3})^2}=2,\qquad \theta=-\frac{\pi}{3}|!Raise the modulus to the ninth power and multiply the angle by 9.|(1-\sqrt{3}\,i)^9=2^9[\cos(-3\pi)+i\sin(-3\pi)]|=512(-1+0i)|=-512+0i')
    if n==7:
        dot(413.2,164); text(419,158,"u",12)
        segment(262.5,251,413.2,164,True);segment(262.5,251,175.5,164,True)
        answer(381,495,'15D','2(c)',r'u=4\left(\frac{\sqrt{3}}{2}+\frac{1}{2} i\right)=2\sqrt{3}+2i|!Plot the point (3.46, 2).')
        answer(550,720,None,'',r'\arg(w)=\frac{3\pi}{4},\qquad\arg(u)=\frac{\pi}{6}|\angle wou=\frac{3\pi}{4}-\frac{\pi}{6}=\frac{7\pi}{12}\ \mathrm{radians}')
    if n==8:
        answer(126,196,'5B','3(a)',r'\int\cos(6x)\,dx=\frac{1}{6}\sin(6x)+C')
        answer(304,559,'5D','3(b)i',r'f(2)=2(8)-9(4)+5(2)-11=-21|!The point of contact is (2, −21).|f^{\prime}(x)=6x^2-18x+5|f^{\prime}(2)=24-36+5=-7|!Use the point and the gradient.|y+21=-7(x-2)')
        answer(593,704,'5C','3(b)ii',r'f^{\prime\prime}(x)=12x-18|12x-18=0\quad\Rightarrow\quad x=\frac{3}{2}|!The second derivative changes from negative to positive here.')
        text(132,723,'3/2')
    if n==9:
        segment(196,298.96,254,269.85); segment(310,154.35,377,120.72)
        for x,y in [(218.1,287.87),(344.98,136.79)]:
            dot(x,y);segment(x,y,x,214.5,True)
        answer(436,512,'15D','3(c)',r'!The slope of the straight line is 3 ÷ 6 = ½.|!Draw two parallel tangents to the curve. Read off the x-values.')
        text(258,532,'2.2');text(348,532,'6.7')
    if n==10:
        answer(130,584,'10D','4(a)',r'!Start with the difference quotient.|f^{\prime}(x)=\lim_{h\to0}\frac{f(x+h)-f(x)}{h}|f(x+h)=(x+h)^2-7(x+h)-10|=x^2+2xh+h^2-7x-7h-10|f(x+h)-f(x)=2xh+h^2-7h|!Factor out h and cancel before taking the limit.|\frac{f(x+h)-f(x)}{h}=\frac{h(2x+h-7)}{h}=2x+h-7,\quad h\ne0|f^{\prime}(x)=\lim_{h\to0}(2x+h-7)|f^{\prime}(x)=2x-7')
    if n==11:
        answer(149,433,'10D','4(b)',r'!Use the quotient rule.|u=6x+1,\quad u^{\prime}=6,\quad v=x^4+3,\quad v^{\prime}=4x^3|g^{\prime}(x)=\frac{vu^{\prime}-uv^{\prime}}{v^2}=\frac{6(x^4+3)-(6x+1)4x^3}{(x^4+3)^2}|g^{\prime}(-2)=\frac{6(19)-(-11)(-32)}{19^2}|g^{\prime}(-2)=-\frac{238}{361}')
        mark(550,'10B','4(c)');text(223,569,"False")
        answer(604,734,None,'',r'!A local minimum only compares values near the point.|h(x)=5+x^2(1-x)\quad\mathrm{is\ continuous.}|!Near zero, the added term is non-negative, so (0, 5) is a local minimum.|h(2)=5-4=1<5')
    if n==12:
        answer(185,412,'5C','5(a)',r'!An arithmetic sequence has a constant difference.|T_2-T_1=T_3-T_2|(5p-3)-(2p+1)=(6p+7)-(5p-3)|3p-4=p+10|2p=14\quad\Rightarrow\quad p=7')
        answer(478,705,'5C','5(b)',r'!There are four steps from the seventh term to the eleventh.|G_{11}=G_7r^4|6r^4=\frac{3}{8}|r^4=\frac{1}{16}|r=\frac{1}{2}\quad\mathrm{or}\quad r=-\frac{1}{2}')
    if n==13:
        answer(158,342,'20D','5(c)',r'!Each differentiation lowers the power by one.|F_1=2024x^{2023}|F_2=2024(2023)x^{2022}')
        answer(377,603,None,'',r'!After n differentiations, the power of x is 2024 − n.|F_{2024}=2024!\,x^0=2024!|!This is a non-zero constant. Its derivative is zero.|F_{2025}=0\quad\Rightarrow\quad n=2025')
    if n==14:
        answer(120,347,'10C','6(a)',r'!By the factor theorem, 4 must be a root.|h(4)=0|4^2+4b-12=0|4b=-4|b=-1')
        answer(517,644,'5B','6(b)i',r'f(1.2)=e^{9(1.2)}=e^{10.8}|f(1.2)\approx49020.8\approx4.9\times10^4')
    if n==15:
        answer(92,276,'5C','6(b)ii',r'\ln\sqrt{x}=3.5|\frac{1}{2}\ln x=3.5|\ln x=7|x=e^7')
        answer(312,539,'10C','6(b)iii',r'!Substitute f(x) into g.|g(f(x))=\ln\sqrt{e^{9x}}|=\ln(e^{9x/2})|=\frac{9x}{2}')
    if n==16:
        answer(225,437,'10D','7(a)',r'!Tax the first €40,000 and the remaining €14,000 separately.|0.20(40\,000)+0.40(14\,000)=8\,000+5\,600=13\,600|!Deduct the tax credit from the tax due.|13\,600-1\,775=11\,825|54\,000-11\,825=42\,175|!Net annual pay is €42,175.')
        answer(557,713,'15D','7(b)',r'!Discount each payment by the number of months until it falls due.|1+i=1+0.00279=1.00279|\frac{1647.75}{1.00279},\qquad\frac{1647.75}{(1.00279)^2},\qquad\frac{1647.75}{(1.00279)^3}')
    if n==17:
        answer(92,375,None,'',r'!The loan is the sum of the 300 discounted payments.|a=\frac{1647.75}{1.00279},\qquad r=\frac{1}{1.00279},\qquad n=25(12)=300|S_{300}=\frac{a(1-r^{300})}{1-r}|=\frac{1647.75}{0.00279}(1-1.00279^{-300})|=334\,562.61\ldots|!They borrowed €334,563 to the nearest euro.')
        answer(521,719,'10C','7(c)i',r'!Differentiate using the chain rule.|\frac{dF}{dt}=5000(0.04)e^{0.04t}=200e^{0.04t}|F^{\prime}(3.5)=200e^{0.14}\approx230.05|!After 3½ years the balance is increasing by €230 per year.')
    if n==18:
        answer(145,428,'10D','7(c)ii',r'!Divide the integral by the length of the time interval.|\overline{F}=\frac{1}{5}\int_0^5 5000e^{0.04t}\,dt|=1000\left[\frac{e^{0.04t}}{0.04}\right]_0^5|=25\,000(e^{0.2}-1)=5535.06\ldots|!The average balance is €5,535.')
        answer(492,704,'5B','7(c)iii',r'!Compare the balance after one year with the initial deposit.|\frac{F(1)-F(0)}{F(0)}=\frac{5000e^{0.04}-5000}{5000}=e^{0.04}-1|\mathrm{AER}=(e^{0.04}-1)\times100\%\approx4.08\%')
    if n==19:
        for i,t in enumerate([6,None,62,69,70,71,None]):
            if t: text(159.5+i*58.26,259,str(t),12,centre=True)
        answer(278,420,'10D','8(a)',r'!Subtract 240 and divide by 60 before cubing.|T(0)=(-4)^3+70=6,\qquad T(120)=(-2)^3+70=62|T(180)=(-1)^3+70=69,\qquad T(240)=0^3+70=70|T(300)=1^3+70=71')
        for i in range(361):
            v=152.25+.756*i,653.5-2.267*(70+((i-240)/60)**3)
            if i==0: path=c.beginPath();path.moveTo(v[0],HEIGHT-v[1])
            else: path.lineTo(v[0],HEIGHT-v[1])
            if not i%60: dot(*v)
        c.setStrokeColorRGB(*BLUE);c.setLineWidth(1.6);c.drawPath(path)
    if n==20:
        answer(325,439,'5C','8(b)',r'!Cosine ranges from −1 to 1.|21-19\leq S(t)\leq21+19|2\leq S(t)\leq40')
        text(192,455,'40');text(466,455,'2')
        answer(575,716,'10C','8(c)',r'S(t)=S(t)-2.4+0.03t|0.03t=2.4|t=\frac{2.4}{0.03}=80\ \mathrm{days}')
    if n==21:
        mark(251,'15C','8(d)');text(216,270,'L')
        answer(309,393,None,'',r'!The cosine term makes the graph rise and fall each year.|!The term 0.03t − 2.4 shifts the centre of the wave upwards over time.|!Graph L shows both features.')
        answer(469,738,'10C','8(e)',r'!Set the derivative equal to zero and use radian mode.|0.03=\frac{38\pi}{365}\sin\left(\frac{2\pi t}{365}\right)|\sin\left(\frac{2\pi t}{365}\right)=\frac{0.03(365)}{38\pi}|t=\frac{365}{2\pi}\sin^{-1}\left(\frac{0.03(365)}{38\pi}\right)\approx5.336|!At the first solution, the derivative changes from positive to negative.|!The first local maximum is reached after 5 days to the nearest day.')
    if n==22:
        answer(216,400,'5C','9(a)',r'C=\frac{\pi(4)^2}{3}(3(13)-4)|=\frac{16\pi}{3}(35)|=\frac{560\pi}{3}\ \mathrm{units}^3',width=260)
        answer(518,716,'10D','9(b)',r'!Substitute the radius 8 and height y.|\frac{\pi y^2}{3}(24-y)=36\pi y|!The height is positive, so we can divide both sides by πy.|\frac{y}{3}(24-y)=36')
    if n==23:
        answer(85,270,None,'',r'24y-y^2=108|y^2-24y+108=0|(y-6)(y-18)=0|y=6\quad\mathrm{or}\quad y=18|!The height cannot exceed 8, so reject 18.')
        text(180,287,"6 units")
        answer(431,643,'15C','9(c)',r'3\ \mathrm{litres}=3000\ \mathrm{cm}^3|\frac{\pi x^3}{12}=3000|x^3=\frac{36\,000}{\pi}|x=\sqrt[3]{\frac{36\,000}{\pi}}\approx22.5\ \mathrm{cm}')
    if n==24:
        answer(147,600,'10D','9(d)',r'!The diameter x depends on time. Apply the chain rule.|V=\frac{\pi}{12}x^3,\qquad\frac{dV}{dx}=\frac{\pi}{4}x^2|\frac{dV}{dt}=\frac{dV}{dx}\frac{dx}{dt}|450=\frac{\pi}{4}x^2\frac{dx}{dt}|\frac{dx}{dt}=\frac{1800}{\pi x^2}|!Now substitute x = 20 cm.|\frac{dx}{dt}=\frac{1800}{\pi (20)^2}=\frac{4.5}{\pi}\approx1.4\ \mathrm{cm/s}')
    if n==25:
        answer(197,537,'10C','9(e)',r'!Square both sides to remove the square root.|S^2=\pi^2r^2(r^2+h^2)|S^2-\pi^2r^4=\pi^2r^2h^2|h^2=\frac{S^2-\pi^2r^4}{\pi^2r^2}|!Use the positive square root for a height.|h=\frac{\sqrt{S^2-\pi^2r^4}}{\pi r}')
    if n==26:
        answer(221,363,'5B','10(a)i',r'W(15)=0.667(15)+1.5(15)^2-0.025(15)^3|W(15)=263.13\ \mathrm{mm}\approx263\ \mathrm{mm}')
        answer(397,538,'5B','10(a)ii',r'!Differentiate each term using the power rule.|W^{\prime}(x)=0.667+2(1.5)x-3(0.025)x^2|W^{\prime}(x)=0.667+3x-0.075x^2')
    if n==27:
        answer(180,520,'10D','10(b)',r'1.1+2.73x-0.078x^2>24|0.078x^2-2.73x+22.9<0|!Find the two roots of the corresponding quadratic equation.|x=\frac{2.73\pm\sqrt{2.73^2-4(0.078)(22.9)}}{2(0.078)}|x\approx13.94\quad\mathrm{or}\quad x\approx21.06|!The quadratic opens upwards, so it is negative between the roots.|!The whole days are 14 through 21 inclusive.')
    if n==28:
        answer(457,740,'5D','10(c)i',r'!Subtract the lower curve from the upper one, then double the area.|A=2\int_0^1[s(x)-c(x)]\,dx|=2\int_0^1(2x-2x^2)\,dx|=2\left[x^2-\frac{2x^3}{3}\right]_0^1|=2\left(1-\frac{2}{3}\right)=\frac{2}{3}\ \mathrm{square\ units}')
    if n==29:
        answer(113,299,'15C','10(c)ii',r'!For reflection in the y-axis, replace x with −x.|k(x)=s(-x)=2(-x)-(-x)^2|k(x)=-x^2-2x+0|!Compare the coefficient of x and the constant term.')
        text(203,315,'−2');text(413,315,'0')
        segment(249,545,254,550);segment(254,550,262,539)
        mark(534,'10D','10(d)')
        answer(592,650,None,'',r'0.9p-r')
        answer(681,737,None,'',r'0.9(p-r)=0.9p-0.9r|!Option 2 costs 0.1r more. Since r is positive, Option 1 is cheaper.')


def p2(n):
    if n==4:
        answer(383,440,'15D','1(a)',r'!34 must occur more often than 57, which occurs twice. So a = 4.')
        answer(475,588,None,'',r'!The smallest possible value is 20 and the largest is 69.|69-20=49|!Only these endpoints give the required range. Hence b = 0 and c = 9.')
        answer(623,736,None,'',r'!With 22 values, average the 11th and 12th entries.|\frac{(40+d)+45}{2}=43.5|85+d=87\quad\Rightarrow\quad d=2')
    if n==5:
        answer(418,531,'15C','1(b,c)',r'!All seven swimmers improved. Those who swam farther in the first test|!generally improved more. The shortest swim increased by 3 m while the|!longest increased by 289 m.')
        text(267,629,'0.9145',14)
        answer(655,744,None,'',r'!Enter the seven pairs as two columns in linear regression mode.|r=0.91451\ldots\approx0.9145')
    if n==6:
        answer(268,453,'10C','2(a)',r'!For a fair game, the expected prize equals the €10 entry fee.|0(0.30)+2(0.40)+(x-10)(0.28)+x(0.02)=10|0.80+0.28x-2.80+0.02x=10|0.30x=12|x=40')
        text(215,556,'0',14); text(435,556,'0.5',14)
        answer(580,694,'5B','2(b)',r'!Mutually exclusive events have no outcomes in common.|P(A\cap B)=0|P(A\cup B)=0.1+0.4-0=0.5')
    if n==7:
        answer(133,388,'10C','2(c)',r'!To make the complement as large as possible, minimise the union.|P(C\cup D)=0.5+0.7-P(C\cap D)|!The overlap cannot be larger than the smaller probability.|P(C\cap D)\leq0.5|!The maximum overlap occurs when C is contained in D. Then|P(C\cup D)=1.2-0.5=0.7|P((C\cup D)^\prime)=1-0.7=0.3\quad\mathrm{(maximum)}')
        answer(458,571,'5A','2(d)',r'!I am more likely to wear a coat if it is raining than if it is dry.|!Knowing whether it rains changes the probability of my wearing a coat.')
    if n==8:
        answer(139,352,'15C','3(a)',r'!Take AB as the base. The perpendicular height is the vertical component of BC.|h=13\sin110^\circ|A=10(13\sin110^\circ)|=122.160\ldots\ \mathrm{cm}^2|\approx122\ \mathrm{cm}^2')
        answer(461,716,'5D','3(b)',r'0^\circ\leq 2X\leq720^\circ|\cos^{-1}(\sqrt{3}/2)=30^\circ|!Cosine is positive in quadrants I and IV. Include both full turns.|2X=30^\circ,\ 330^\circ,\ 390^\circ,\ 690^\circ|!Divide each angle by 2.|X=15^\circ,\ 165^\circ,\ 195^\circ,\ 345^\circ')
    if n==9:
        answer(129,497,'10D','3(c)',r'!Use the sine rule. Side ML is opposite the angle at K.|\frac{\sin\theta}{45}=\frac{\sin25^\circ}{15\sqrt{3}}|\sin\theta=\sqrt{3}\sin25^\circ\approx0.7320|\theta_1=\sin^{-1}(\sqrt{3}\sin25^\circ)\approx47.05^\circ|!Supplementary angles have the same sine.|\theta_2=180^\circ-\theta_1\approx132.95^\circ|!Both leave room for the given 25° angle.|\theta=47^\circ\quad\mathrm{or}\quad133^\circ')
    if n==10:
        import math
        mark(157,'15D','4(a)')
        P,Q,R=(140.6,345.6),(273,541.9),(453.5,371.8)
        for u,v,w in [(P,Q,R),(R,Q,P)]:
            mx,my=(u[0]+v[0])/2,(u[1]+v[1])/2
            dx,dy=(v[0]-u[0])/2,(v[1]-u[1])/2
            h=68/math.hypot(dx,dy)
            a,b=(mx-dy*h,my+dx*h),(mx+dy*h,my-dx*h)
            segment(*a,*b,True)
            c.setLineWidth(.9)
            for x,y in [u,v]:
                for j,k in [a,b]:
                    r=math.hypot(x-j,y-k)
                    c.arc(x-r,HEIGHT-y-r,x+r,HEIGHT-y+r,math.degrees(math.atan2(y-k,j-x))-6,12)
            segment(mx,my,*w)
            dot(mx,my)
        dot(289.03,419.77);text(285,406,'G',12)
        text(188,441,'M');text(376,452,'N')
        text(86,175,'Draw arcs of equal radius from P and Q. Join the arc intersections to find')
        text(86,194,'the midpoint M of PQ. Repeat on QR to find its midpoint N.')
        text(86,626,'Join each midpoint to the opposite vertex. The medians RM and PN')
        text(86,645,'intersect at G, the centroid.')
    if n==11:
        segment(275,207.5,315,282);text(269,201,'X');text(314,297,'Y')
        answer(351,412,'15D','4(b)',r'!Through B draw the line parallel to DF, meeting AD at X and CF at Y.')
        answer(440,724,None,'',r'!Compare triangles XAB and YCB.|AB=CB\quad\mathrm{(given)}|\angle XAB=\angle YCB\quad\mathrm{(alternate\ angles,\ } AD\parallel CF\mathrm{)}|\angle XBA=\angle YBC\quad\mathrm{(vertically\ opposite)}|!The triangles are congruent by ASA, so BX = BY.|!DEBX and EFYB are parallelograms. In each, both pairs of opposite|!sides are parallel by the given parallels and the construction.|!Opposite sides of a parallelogram are equal, so|DE=BX=BY=EF.')
    if n==12:
        answer(151,230,'10D','5(a)i',r'(x+2)^2+(y-3)^2=4+9-5=8|r=\sqrt{8}=2\sqrt{2}')
        text(157,252,'−2');text(203,252,'3');text(419,252,'2√2')
        answer(403,658,'10D','5(a)ii',r'!The larger circle has centre (2, −1) and radius √72 = 6√2.|!Find the distance between the centres.|d=\sqrt{(2+2)^2+(-1-3)^2}=\sqrt{32}=4\sqrt{2}|!Compare with the difference in radii.|R-r=6\sqrt{2}-2\sqrt{2}=4\sqrt{2}=d|!Hence the circles touch internally.')
    if n==13:
        answer(258,740,'10D','5(b)',r'!The centre lies on x = 9. Write it as (9, k).|!The two given points are the same distance from the centre.|(9-7)^2+(k-10)^2=(9-12)^2+(k-8)^2|4+k^2-20k+100=9+k^2-16k+64|104-73=4k|k=\frac{31}{4}|!Use either point to find the squared radius.|r^2=4+\left(\frac{31}{4}-10\right)^2=4+\frac{81}{16}=\frac{145}{16}|!Substitute the centre and squared radius in the circle equation.|\left(x-9\right)^2+\left(y-\frac{31}{4}\right)^2=\frac{145}{16}')
    if n==14:
        answer(148,403,'5D','6(a)',r'!Moving from A to C takes us one quarter of the way from A to B.|\overrightarrow{AC}=(6-1,\ 11-13)=(5,-2)|\overrightarrow{CB}=3\overrightarrow{AC}=(15,-6)|B=(6+15,\ 11-6)|B=(21,5)')
        answer(482,737,'10C','6(b)',r'!Write the line in standard form.|3y=4x-33\quad\Rightarrow\quad 4x-3y-33=0|d=\frac{\vert ax_1+by_1+c\vert}{\sqrt{a^2+b^2}}|=\frac{\vert4(5)-3(-2)-33\vert}{\sqrt{4^2+(-3)^2}}|=\frac{\vert-7\vert}{5}=\frac{7}{5}=1.4')
    if n==15:
        answer(336,450,'15D','6(c)',r'!Order does not matter, so divide the number of ordered pairs by 2.|\binom{16}{2}=\frac{16\times15}{2}=120')
        answer(499,683,None,'',r'!A horizontal line needs both points in the same row.|!There are four rows, each giving six pairs.|4\binom{4}{2}=4\times6=24|P(\mathrm{horizontal})=\frac{24}{120}=\frac{1}{5}')
    if n==16:
        answer(232,346,'5C','7(a)i',r'z=\frac{50-48.2}{10.6}\approx0.17|P(X<50)\approx P(Z<0.17)=0.5675')
        answer(395,537,'10C','7(a)ii',r'!If 10% are at least A years old, 90% are younger.|P(Z<z)=0.90\quad\Rightarrow\quad z\approx1.28|A=48.2+1.28(10.6)=61.768\approx62\ \mathrm{years}')
        answer(635,734,'5C','7(b)i',r'!Choose the two pool users. The other four did not use the pool.|\binom{6}{2}\left(\frac{1}{5}\right)^2\left(\frac{4}{5}\right)^4=15(0.2)^2(0.8)^4=0.24576')
    if n==17:
        answer(113,297,'5C','7(b)ii',r'!Each customer has probability 0.8 of not using the pool.|0.8^n\approx0.0047|n\approx\frac{\ln(0.0047)}{\ln(0.8)}\approx24.02|!Check the nearest integer.|0.8^{24}=0.004722\ldots\approx0.0047\quad\Rightarrow\quad n=24')
        answer(466,722,'15D','7(c)',r'!Let B mean a room was booked and N mean the new system was shown.|P(N\cap B)=0.55\times\frac{2}{5}=0.22|P(\mathrm{old}\cap B)=0.45\times\frac{1}{3}=0.15|!Only people who booked are eligible for selection.|P(B)=0.22+0.15=0.37|P(N\mid B)=\frac{0.22}{0.37}=\frac{22}{37}=59.46\ldots\%\approx59\%')
    if n==18:
        mark(198,'10D','7(d)')
        text(100,239,'H₀   p = 0.75, where p is the 2024 proportion rating PK Hotels best.')
        text(100,296,'H₁   p ≠ 0.75   (two-sided test)')
        answer(337,534,None,'',r'\hat p=\frac{765}{1000}=0.765|!Approximate 95% margin of error for a sample proportion.|E=\frac{1}{\sqrt{1000}}\approx0.03162|!Construct the 95% confidence interval.|\hat p\pm E=0.765\pm0.03162\approx[0.7334,\ 0.7966]')
        text(100,580,'Fail to reject H₀ at the 5% level. There is insufficient evidence of a change')
        text(100,597,'in the proportion of customers who rate PK Hotels the best in Europe.')
        text(100,650,'The proposed proportion, 0.75, lies inside the 95% confidence interval.')
    if n==19:
        answer(169,300,'5C','8(a)',r'!One side is the height, 15 cm.|!The other is the circumference.|2\pi r=10\pi\approx31.4\ \mathrm{cm}',width=235)
        text(195,327,'15 cm');text(337,327,'31.4 cm')
        segment(465.5,416,510.5,416);segment(510.5,416,510.5,362);segment(510.5,362,465.5,416)
        text(484,428,'6',10);text(515,391,'11',10)
        answer(485,713,'5D','8(b)',r'!From the centre, move 6 cm across and 11 cm up to the cylinder rim.|!The hypotenuse is the radius of the sphere. By Pythagoras,|r^2=6^2+11^2=157|r=\sqrt{157}\ \mathrm{cm}|V=\frac{4}{3}\pi r^3=\frac{4}{3}\pi(\sqrt{157})^3|V=8240.206\ldots\approx8240.2\ \mathrm{cm}^3')
    if n==20:
        answer(443,528,'20D','8(c)i,ii',r'!The axis of symmetry CD passes through the centre. It is a diameter.|!The angle CBD is an angle in a semicircle, so it is 90°.')
        answer(598,739,None,'',r'!By symmetry CD is perpendicular to AB, so both angles at E are 90°.|!In right triangle BCE the two acute angles add to 90°.| \angle BCE=90^\circ-\angle CBE|!From part (i), the same subtraction gives the angle DBE.|\angle DBE=90^\circ-\angle CBE=\angle BCE')
    if n==21:
        answer(57,170,None,'',r'!We have two pairs of equal corresponding angles.|\angle BEC=\angle DEB,\qquad\angle BCE=\angle DBE|!Thus triangles BCE and DBE are similar by AA.')
        answer(272,400,'10C','8(c)iii',r'ED=20-h,\quad BE=r,\quad CE=h|\frac{BE}{DE}=\frac{CE}{BE}\quad\Rightarrow\quad\frac{r}{20-h}=\frac{h}{r}|r^2=h(20-h)=20h-h^2')
        answer(449,700,'10C','8(c)iv',r'V=\frac{\pi}{3}r^2h=\frac{\pi}{3}(20h^2-h^3)|\frac{dV}{dh}=\frac{\pi}{3}(40h-3h^2)=\frac{\pi}{3}h(40-3h)|!Set the derivative equal to zero.|h=0\quad\mathrm{or}\quad h=\frac{40}{3}|!On 0 < h < 20, the derivative changes from positive to negative at|!h = 40/3. Both endpoints give zero volume, so this is the maximum.')
        text(126,721,'40/3 cm')
    if n==22:
        answer(431,559,'5B','9(a)i',r'!For centre (a, b) and radius r, use the standard circle equation.|(x-a)^2+(y-b)^2=r^2|(x-1)^2+(y-17)^2=144')
    if n==23:
        answer(92,375,'5C','9(a)ii',r'!Substitute the point (a, 8) into the equation of the circle.|(a-1)^2+(8-17)^2=144|(a-1)^2=144-81=63|a-1=\pm\sqrt{63}|a=1\pm3\sqrt{7}|!Discard the negative root because a > 0.|a=1+3\sqrt{7}')
        answer(460,644,'10C','9(a)iii',r'!The shortest path is along the line from P towards the centre.|PC=\sqrt{(10-1)^2+(6-17)^2}=\sqrt{202}|!Subtract the radius, then convert to metres.|d=100(\sqrt{202}-12)=221.267\ldots\ \mathrm{m}|\approx221\ \mathrm{m}')
    if n==24:
        answer(338,466,'5B','9(b)',r'!The vertical tangent in the first quadrant is one radius to the right of C.|x=1+12|x=13')
        answer(611,739,'10D','9(c)',r'y=\frac{1}{3}x-3\quad\Rightarrow\quad m_w=\frac{1}{3}|!The perpendicular slope is −3. Use P = (10, 6).|y-6=-3(x-10)\quad\Rightarrow\quad3x+y=36')
    if n==25:
        answer(57,340,None,'',r'!Intersect the perpendicular with the road. Multiply the first equation by 3.|9x+3y=108|x-3y=9|!Add to eliminate y.|10x=117\quad\Rightarrow\quad x=11.7|y=36-3(11.7)=0.9|!The y-coordinate lies between 0 and 8, so the foot is on the road.|(x,y)=(11.7,\ 0.9)')
        answer(445,728,'15D','9(d)',r'!The distance is 1200 ÷ 100 = 12 units. The starting point is (9, 0).|(x-9)^2+y^2=12^2|!On the road, x − 9 = 3y. Substitute this into the distance equation.|(3y)^2+y^2=144\quad\Rightarrow\quad10y^2=144|y=\sqrt{14.4}=3.7947\ldots\quad\mathrm{(first\ quadrant)}|x=9+3\sqrt{14.4}=20.3841\ldots|(x,y)\approx(20.4,\ 3.8)')
    if n==26:
        answer(567,694,'5B','10(a)i',r'!B and N lie on the same arc centred at O. Their radii are equal.|OB=ON=OM+MN|OB=20+100=120\ \mathrm{cm}')
    if n==27:
        answer(77,219,'10C','10(a)ii',r'!OT is half the width of the windscreen. Triangle OTB is right-angled at T.|\cos\angle BOT=\frac{OT}{OB}=\frac{90}{120}=0.75|\angle BOT=\cos^{-1}(0.75)=41.4096\ldots^\circ\approx41.4^\circ')
        answer(288,699,'10D','10(a)iii',r'!Use the angle from part (ii). The two outside angles are equal by symmetry.|\theta=\angle BOB^\prime=180^\circ-2(41.4^\circ)=97.2^\circ|!Find the radius of the smaller sector using triangle OMA.|\sin41.4^\circ=\frac{OM}{OA}=\frac{20}{OA}|OA=\frac{20}{\sin41.4^\circ}\approx30.24\ \mathrm{cm}|!Subtract the two sectors, which have the same angle.|A=\frac{\theta}{360^\circ}\pi(OB^2-OA^2)|=\frac{97.2}{360}\pi\left(120^2-\left(\frac{20}{\sin41.4^\circ}\right)^2\right)|=11438.69\ldots\ \mathrm{cm}^2|\approx11439\ \mathrm{cm}^2')
    if n==28:
        answer(440,723,'10D','10(b)',r'!The outer radii are equal. The distance between E and E′ is 180 cm.|OE=OE^\prime=x|!Apply the cosine rule to the side opposite the 105° angle.|180^2=x^2+x^2-2x^2\cos105^\circ|32400=x^2(2-2\cos105^\circ)|x=\frac{180}{\sqrt{2-2\cos105^\circ}}|OE\approx113.4\ \mathrm{cm}')
    if n==29:
        answer(142,269,'5B','10(c)i',r'!There are three choices at each of the five lights.|3\times3\times3\times3\times3=3^5=243')
        answer(318,446,'10D','10(c)ii,iii',r'!Start with red. Each middle light can be any colour. The last must be|!green or orange.|1\times3\times3\times3\times2=54')
        answer(495,679,None,'',r'!There are three choices for the first light.|!Each later light can be either of the two colours different from the one|!immediately before it.|3\times2\times2\times2\times2=3\times2^4=48')


def build(k):
    global c,total
    total=[]
    original = fitz.open(ROOT/'.source'/f'2024-P{k}.pdf')
    buf=io.BytesIO()
    c=Canvas(buf,pagesize=(WIDTH,HEIGHT),invariant=True)
    for n in range(1,len(original)+1):
        if 4<=n<=29:
            text(83,31,'HIGHER LEVEL    /    2024    /    PAPER '+str(k)+'      ·      Worked solutions',9,BLUE,'Helvetica-Bold')
            text(540,31,'Marks',8,GREEN,'Helvetica-Bold')
            (p1 if k==1 else p2)(n)
        c.showPage()
    c.save()
    print(k,sum(total))
    assert sum(total)==380
    layer=fitz.open(stream=buf.getvalue(),filetype='pdf')
    for n in range(3,29):
        original[n].show_pdf_page(original[n].rect,layer,n)
    qs=json.loads((ROOT/'data/questions.json').read_text(encoding="utf-8"))[f'2024-{k}']
    original.set_toc([[1, f"Q{q['number']} - {q['skill']}", q["exam"][0]] for q in qs])
    original.set_metadata(dict(title=f'2024 Higher Level Mathematics · Paper {k} · Worked solutions',author='Well Connected · Examination material by the State Examinations Commission'))
    dest=ROOT/'worked'
    dest.mkdir(exist_ok=True)
    original.save(dest/f'2024-P{k}.pdf',garbage=4,deflate=True)
    original.close()
    layer.close()


if __name__=="__main__":
    build(1)
    build(2)
