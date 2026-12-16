"""Rebuild the 2016 worked editions from verified .source originals.
Reuse the local page, formula and colour helpers from worked_2021.
"""
import math
import worked_2021 as renderer
from worked_2021 import answer, text, mark, dot, segment


def p1(n):
    if n==3:
        answer(185,226,'5B','1(a)',r'!Real coefficients give a conjugate pair. The other root is −4 − 3i.')
        answer(259,478,'10C','1(b)',r'1+i=\sqrt{2}\left(\cos\frac{\pi}{4}+i\sin\frac{\pi}{4}\right)|!Raise the modulus to the eighth power and multiply the angle by 8.|(1+i)^8=(\sqrt{2})^8[\cos(2\pi)+i\sin(2\pi)]|=16(1+0i)=16')
        answer(528,748,'10C','1(c)',r'!Let w be the other root. The sum of the roots is −b/a.|(1+i)+w=-(-2+i)|w=(2-i)-(1+i)|w=1-2i|!Check the product of the roots.|(1+i)(1-2i)=3-i')
    if n==4:
        answer(99,234,'10C','2(a)',r'!The distance from 4 must be at least 2.|x-4\leq-2\qquad\mathrm{or}\qquad x-4\geq2|x\leq2\qquad\mathrm{or}\qquad x\geq6')
        answer(286,758,'15C','2(b)',r'!Use the linear equation to express x in terms of y.|2x+3y=-1\quad\Rightarrow\quad x=\frac{-1-3y}{2}|!Substitute in the quadratic equation.|\left(\frac{-1-3y}{2}\right)^2+\frac{-1-3y}{2}y+2y^2=4|!Multiply throughout by 4 and collect like terms.|1+6y+9y^2-2y-6y^2+8y^2=16|11y^2+4y-15=0|(11y+15)(y-1)=0|y=-\frac{15}{11}\quad\mathrm{or}\quad y=1|!Substitute each value in the linear equation.|(x,y)=\left(\frac{17}{11},-\frac{15}{11}\right)\quad\mathrm{or}\quad(-2,1)')
    if n==5:
        mark(154,'5C','3(a)i')
        for x,t,u in [(229,'2','0'),(298,'1.21','0.65'),(371,'0.74','1.72'),(474,'0.50','3')]:
            text(x,192,t,centre=True);text(x,223,u,centre=True)
        mark(254,'5C','3(a)ii')
        def pt(x,y):return 407.6+70.8*x,483-70.8*y
        for f in [lambda x:2*math.exp(-x),lambda x:math.exp(x)-1]:
            for j in range(90):
                x0=math.log(4)*j/90;x1=math.log(4)*(j+1)/90
                segment(*pt(x0,f(x0)),*pt(x1,f(x1)))
            for x in [0,.5,1,math.log(4)]:dot(*pt(x,f(x)))
        text(508,446,'f');text(510,274,'g')
        segment(*pt(math.log(2),0),*pt(math.log(2),1),True)
        mark(384,'5B','3(a)iii')
        text(108,425,'At the intersection,');text(108,454,'x ≈ 0.7.')
        answer(554,743,'10C','3(b)',r'\frac{2}{e^x}=e^x-1\quad\Rightarrow\quad e^{2x}-e^x-2=0|!Put u = eˣ. This is always positive.|u^2-u-2=(u-2)(u+1)=0|u=2\quad\Rightarrow\quad e^x=2|x=\ln2')
    if n==6:
        answer(100,575,'15D','4(a)',r'!Base case, n = 1.|8^1-1=7|!Assume that the statement is true for some positive integer k.|8^k-1=7m\qquad(m\in\mathbb{Z})|!At the next step, separate off one factor of 8.|8^{k+1}-1=8(8^k)-1|=8(7m+1)-1|=56m+7|=7(8m+1)|!Since 8m + 1 is an integer, the result holds for k + 1.|!By induction, 8ⁿ − 1 is divisible by 7 for every positive integer n.')
    if n==7:
        answer(119,238,'5C','4(b)i',r'\log_a\frac{8}{3}=3\log_a2-\log_a3|=3p-q')
        answer(307,468,'5D','4(b)ii',r'\log_a\frac{9a^2}{16}=\log_a9+2\log_a a-\log_a16|=2\log_a3+2-4\log_a2|=2q+2-4p')
    if n==8:
        answer(187,630,'10D','5(a)i',r'!The longest side is opposite the right angle. Apply Pythagoras.|(x-1)^2+(4x)^2=(5x-9)^2|x^2-2x+1+16x^2=25x^2-90x+81|8x^2-88x+80=0|x^2-11x+10=0|(x-1)(x-10)=0|x=1\quad\mathrm{or}\quad x=10|!At x = 1 the first side would have length zero. Reject this value.|x=10')
        answer(682,785,'5B','5(a)ii',r'!The three lengths are 9, 40 and 41.|9^2+40^2=81+1600=1681=41^2')
    if n==9:
        answer(76,294,'5B','5(b)i',r'!Suppose two inputs give the same output.|f(u)=f(v)\quad\Rightarrow\quad3u-2=3v-2|3u=3v\quad\Rightarrow\quad u=v|!Equal outputs imply equal inputs, so f is injective.')
        answer(340,474,'5B','5(b)ii',r'y=3x-2\quad\Rightarrow\quad x=\frac{y+2}{3}|!Interchange x and y to write the inverse.|f^{-1}(x)=\frac{x+2}{3}')
    if n==10:
        answer(111,355,'10D','6(a)',r'f^{\prime}(x)=\lim_{h\to0}\frac{(2x+2h+4)^2-(2x+4)^2}{h}|!Factor the numerator as a difference of squares.|=\lim_{h\to0}\frac{2h(4x+2h+8)}{h}|=\lim_{h\to0}(8x+4h+16)|=8x+16')
        answer(411,628,'15D','6(b)i–ii',r'!Use the product rule and the chain rule.|\frac{d}{dx}\sin(1/x)=-\frac{1}{x^2}\cos(1/x)|\frac{dy}{dx}=\sin(1/x)-\frac{x}{x^2}\cos(1/x)|\frac{dy}{dx}=\sin(1/x)-\frac{1}{x}\cos(1/x)')
    if n==11:
        answer(110,354,None,'',r'x=\frac{4}{\pi}\quad\Rightarrow\quad\frac{1}{x}=\frac{\pi}{4}|!Use radian mode for the trigonometric functions.|m=\sin(\pi/4)-\frac{\pi}{4}\cos(\pi/4)|m=\frac{\sqrt{2}}{2}\left(1-\frac{\pi}{4}\right)\approx0.15')
    if n==12:
        answer(202,418,'10C','7(a)i',r'V=\frac{4}{3}\pi r^3\quad\Rightarrow\quad\frac{dV}{dt}=4\pi r^2\frac{dr}{dt}|250=4\pi(20)^2\frac{dr}{dt}|\frac{dr}{dt}=\frac{250}{1600\pi}=\frac{5}{32\pi}\ \mathrm{cm/s}')
        answer(474,693,'10C','7(a)ii',r'A=4\pi r^2\quad\Rightarrow\quad\frac{dA}{dt}=8\pi r\frac{dr}{dt}|\frac{dA}{dt}=8\pi(20)\left(\frac{5}{32\pi}\right)|\frac{dA}{dt}=25\ \mathrm{cm}^2/\mathrm{s}')
    if n==13:
        answer(159,369,'10C','7(b)i',r'!At ground level the height is zero.|-x^2+10x=0|x(10-x)=0|x=0\ \mathrm{m}\quad\mathrm{or}\quad x=10\ \mathrm{m}')
        answer(416,743,'10C','7(b)ii',r'!Divide the area under the curve by the horizontal distance.|\bar{h}=\frac{1}{10}\int_0^{10}(-x^2+10x)\,dx|=\frac{1}{10}\left[-\frac{x^3}{3}+5x^2\right]_0^{10}|=\frac{1}{10}\left(-\frac{1000}{3}+500\right)|=\frac{50}{3}\ \mathrm{m}')
    if n==14:
        answer(253,473,'10C','8(a)i',r'f^{\prime}(x)=-0.548x+1.193|f^{\prime}(x)=0\quad\Rightarrow\quad x=\frac{1.193}{0.548}=2.1770\ldots|f^{\prime\prime}(x)=-0.548<0\quad\Rightarrow\quad\mathrm{maximum}|f(2.1770\ldots)=4.52858\ldots\approx4.529\ \mathrm{m}')
        answer(528,746,'5B','8(a)ii',r'!Use the slope where the ball enters the basket.|f^{\prime}(4.5)=-0.548(4.5)+1.193=-1.273|!Take the magnitude for the acute angle.|\theta=\tan^{-1}(1.273)\approx52^\circ')
    if n==15:
        answer(230,364,'5B','8(a)iii',r'\overrightarrow{AC}=(0-(-0.5),2-2.565)=(0.5,-0.565)|!Move the maximum by the same vector.|(2.177+0.5,4.529-0.565)=(2.677,3.964)')
        answer(394,725,'10D','8(a)iv',r'!Shift the curve 0.5 to the right, then down by 0.565.|g(x)=f(x-0.5)-0.565|=-0.274(x-0.5)^2+1.193(x-0.5)+3.23-0.565|=-0.274(x^2-x+0.25)+1.193x-0.5965+2.665|g(x)=-0.274x^2+1.467x+2|!Check the starting point. At x = 0 the height is 2 m.')
    if n==16:
        answer(314,454,'10D','8(b)i',r'y=4.99087(42.5-23.8)^{1.81}|=1000.4826\ldots|!1000 points',x=96,width=201)
        answer(314,454,None,'',r'y=15.9803(58.2-3.8)^{1.04}|=1020.0178\ldots|!1020 points',x=315,width=215)
        answer(522,742,'5B','8(b)ii',r'1295=15.9803(x-3.8)^{1.04}|x-3.8=\left(\frac{1295}{15.9803}\right)^{1/1.04}|x=72.2343\ldots\approx72.23\ \mathrm{m}')
    if n==17:
        answer(131,463,'10C','8(b)iii',r'!Convert the race time into seconds.|x=2(60)+1.84=121.84|1087=0.11193(254-121.84)^c|132.16^c=\frac{1087}{0.11193}|!Take logarithms to bring down the exponent.|c=\frac{\ln(1087/0.11193)}{\ln(132.16)}\approx1.88')
    if n==18:
        answer(384,602,'10C','9(a)i',r'!The successive distances form a geometric series with r = ½.|S_n=\frac{4(1-(1/2)^n)}{1-1/2}=7.9375|\left(\frac{1}{2}\right)^n=1-\frac{7.9375}{8}=\frac{1}{128}=2^{-7}|n=7\ \mathrm{stages}')
        answer(656,762,'10C','9(a)ii',r'S_{\infty}=\frac{a}{1-r}=\frac{4}{1-1/2}=8\ \mathrm{units}')
    if n==19:
        mark(142,'15D','9(a)iii')
        for j,t in enumerate(['0','1/4','0','−1/16','0','1/64'],3):text(135+46.8*j,181,t,10,centre=True)
        for j,t in enumerate(['0','2','0','−1/2','0','1/8','0','−1/32','0']):text(135+46.8*j,215,t,10,centre=True)
        answer(248,719,None,'',r'!In each direction the non-zero changes alternate in sign.|x=4-1+\frac{1}{4}-\frac{1}{16}+\cdots|y=2-\frac{1}{2}+\frac{1}{8}-\frac{1}{32}+\cdots|!Both geometric series have common ratio −¼.|x=\frac{4}{1-(-1/4)}=\frac{16}{5}|y=\frac{2}{1-(-1/4)}=\frac{8}{5}|!The limiting position is (3.2, 1.6).')
    if n==20:
        mark(160,'5B','9(b)i')
        for y,yy,t in [(206,183,'Female'),(206,206,'Male'),(252,229,'Female'),(276,276,'Female'),(276,299,'Male')]:
            segment(416,y,444,yy);segment(444,yy,438,yy-3);segment(444,yy,438,yy+3)
            text(477,yy+3,t,10,centre=True)
        answer(420,469,'10C','9(b)ii',r'G_6=3+5=8',x=119,width=166)
        answer(420,469,None,'',r'G_7=5+8=13',x=336,width=172)
        answer(563,742,'5B','9(b)iii',r'G_3=\frac{(1+\sqrt{5})^3-(1-\sqrt{5})^3}{8\sqrt{5}}|=\frac{(16+8\sqrt{5})-(16-8\sqrt{5})}{8\sqrt{5}}|=\frac{16\sqrt{5}}{8\sqrt{5}}=2')


def generate(papers):
    renderer.SCALES.update({'5C':'0 2 4 5','5D':'0 2 3 4 5','10B':'0 5 10',
                            '10D':'0 2 5 8 10','15C':'0 5 10 15','15D':'0 4 7 11 15'})
    renderer.build(2016,papers)


def p2(n):
    # The 10D band for Paper 2 differs from Paper 1.
    renderer.SCALES['10D']='0 3 5 8 10'
    if n==3:
        answer(203,421,'10C','1(a)',r'm_{AC}=\frac{4+2}{-3-6}=-\frac{2}{3}|m_{\perp}=\frac{3}{2}|y-3=\frac{3}{2}(x-5)|2y-6=3x-15|3x-2y=9',x=95,width=157)
        answer(468,754,'15D','1(b)',r'!The orthocentre is the intersection of two altitudes.|m_{AB}=\frac{3-(-2)}{5-6}=-5|!The altitude through C has slope 1/5.|y-4=\frac{1}{5}(x+3)\quad\Rightarrow\quad x-5y=-23|!Use the first altitude to eliminate x.|3x-2y=9,\qquad 3x-15y=-69|13y=78\quad\Rightarrow\quad y=6,\quad x=7|!The orthocentre is (7, 6).')
    if n==4:
        answer(135,326,'10C','2(a)',r'y-6=\frac{1}{7}(x+1)|7y-42=x+1|x-7y+43=0',x=102,width=197)
        answer(377,761,'15D','2(b)',r'!Write C = (h, k). Since C lies on XC,|h=7k-43|!The distance from the centre to the tangent equals the radius.|\frac{\vert3h+4k-21\vert}{\sqrt{3^2+4^2}}=5|!One circle is enough. Choose the positive case.|3(7k-43)+4k-21=25|25k=175\quad\Rightarrow\quad k=7,\quad h=6|!Use centre (6, 7) and radius 5.|(x-6)^2+(y-7)^2=25')
    if n==5:
        answer(110,328,'15C','3(a)',r'!Use the sum-to-product identities where the original fraction is defined.|\cos7A+\cos A=2\cos4A\cos3A|\sin7A-\sin A=2\cos4A\sin3A|\frac{\cos7A+\cos A}{\sin7A-\sin A}=\frac{2\cos4A\cos3A}{2\cos4A\sin3A}|=\frac{\cos3A}{\sin3A}=\cot3A')
        answer(375,705,'10D','3(b)',r'\cos2\theta=2\cos^2\theta-1|2\cos^2\theta-1=\frac{1}{9}|2\cos^2\theta=\frac{10}{9}|\cos^2\theta=\frac{5}{9}|!No quadrant is specified, so retain both signs.|\cos\theta=\pm\frac{\sqrt{5}}{3}')
    if n==6:
        answer(298,435,'15C','4(a)i',r'!∠ABD and ∠DBC are right angles because BD is perpendicular to AC.|!∠ADC = 90° since AC is a diameter.|!∠ADB + ∠BDC = 90° and ∠ADB + ∠DAB = 90° in triangle ABD.|!So ∠BDC = ∠DAB. The triangles are similar by AA.')
        answer(478,611,'5C','4(a)ii',r'!Corresponding sides of similar triangles are proportional.|\frac{AB}{BD}=\frac{BD}{BC}\quad\Rightarrow\quad\frac{x}{y}=\frac{y}{1}|y^2=x\quad\Rightarrow\quad y=\sqrt{x}')
    if n==7:
        mark(128,'5C','4(b)')
        a=181.02;u=358.68;v=u+72/2.54;y=265.35;mid=(a+v)/2;r=(v-a)/2
        h=math.sqrt((u-a)*(v-u))
        segment(u,y,v,y);segment(u,y,u,y-h);segment(a,y,u,y-h);segment(u,y-h,v,y)
        for j in range(120):
            def pt(i):return mid+r*math.cos(math.pi*i/120),y-r*math.sin(math.pi*i/120)
            segment(*pt(j),*pt(j+1))
        dot(mid,y);dot(v,y);dot(u,y-h)
        segment(u,y-7,u+7,y-7);segment(u+7,y-7,u+7,y)
        text(mid-5,282,'M');text(u+6,y-h-5,'D');text(v,280,'V');text(u-3,302,'1 cm')
        answer(338,580,None,'',r'!Extend TU by 1 cm to V. Mark M, the midpoint of TV.|!With centre M and radius MT, draw the semicircle on diameter TV.|!Draw the perpendicular to TV at U and mark its intersection D.|!By part (a), for lengths measured in centimetres,|UD^2=TU\times UV=TU\times1|UD=\sqrt{TU}')
    if n==8:
        mark(170,'5B','5(a)i')
        for x,col in [(276,'✓×✓'),(347,'×✓✓'),(418,'✓✓✓')]:
            for y,t in zip([207,234,261],col):text(x,y,t,14,centre=True)
        answer(306,440,'10C','5(a)ii',r'!Add the probabilities of the four mutually exclusive winning patterns.|P=\frac{1\cdot1\cdot3+1\cdot5\cdot1+4\cdot1\cdot1+1\cdot1\cdot1}{5\cdot6\cdot4}|P=\frac{3+5+4+1}{120}=\frac{13}{120}')
        text(143,580,'x + 0.1')
        answer(601,758,'10C','5(b)',r'P(B)=0.3+0.1=0.4|!Independence gives P(A ∩ B) = P(A)P(B).|0.1=(x+0.1)(0.4)|0.4x=0.06\quad\Rightarrow\quad x=0.15')
        text(110,785,'0.15')
    if n==9:
        mark(139,'10C','6(a)');text(100,176,'P(M, 3, 3) = (1/26) × (1/10) × (1/10) = 1/2600')
        mark(248,'10C','6(b)')
        for y,price,p,v in [(288,1000,1,'1000/2600'),(314,50,9,'450/2600'),(342,50,9,'450/2600'),(370,50,81,'4050/2600'),(397,0,2500,'0')]:
            for x,t in [(289,str(price)),(395,str(p)+'/2600'),(496,v)]:text(x,y,t,10,centre=True)
        answer(418,497,None,'',r'E(X)=\frac{5950}{2600}\approx 2.29|!The club charges €2 and expects to lose €0.29 per play.')
        answer(553,742,'5C','6(c)',r'!Add the required profit per play to the expected payout.|p=\frac{5950}{2600}+\frac{600}{845}|p=2.9985\ldots|!Charge €3.00 per play.')
    if n==10:
        answer(272,372,'10C','7(a)i',r'!AC is half the diagonal.|AC=\frac{\sqrt{3^2+2.5^2}}{2}|=1.95256\ldots\approx1.95\ \mathrm{m}',x=100,width=218)
        answer(430,564,'10B','7(a)ii',r'\tan50^\circ=\frac{AB}{AC}|AB=AC\tan50^\circ=2.32697\ldots\approx2.3\ \mathrm{m}')
        answer(604,736,'10C','7(a)iii',r'\cos50^\circ=\frac{AC}{BC}|BC=\frac{AC}{\cos50^\circ}=3.03764\ldots\approx3\ \mathrm{m}')
    if n==11:
        answer(86,305,'10C','7(a)iv',r'!In isosceles triangle BCD, the altitude bisects CD.|\cos\angle BCD=\frac{1.25}{BC}|!Using the rounded 3 m from (iii), as in the marking scheme,|\angle BCD=\cos^{-1}(1.25/3)\approx65^\circ|!Keeping the unrounded edge gives 65.70°, which rounds to 66°.')
        answer(373,705,'10D','7(a)v',r'!Use the unrounded vertical height h = AB for both pairs of faces.|h=2.32697\ldots|!The slant height of each face depends on its distance from the centre.|\ell_1=\sqrt{h^2+1.5^2},\qquad\ell_2=\sqrt{h^2+1.25^2}|A=2\left(\frac{1}{2}\times2.5\ell_1\right)+2\left(\frac{1}{2}\times3\ell_2\right)|A=14.8457\ldots\approx15\ \mathrm{m}^2')
    if n==12:
        answer(289,730,'5C','7(b)',r'\tan60^\circ=\frac{3}{AC}|AC=\frac{3}{\sqrt{3}}=\sqrt{3}\ \mathrm{m}|!The whole diagonal is twice this length.|CE=2\sqrt{3}\ \mathrm{m}|!Let s be the side length of the square and use Pythagoras.|s^2+s^2=(2\sqrt{3})^2|2s^2=12\qquad\Rightarrow\qquad s=\sqrt{6}\ \mathrm{m}')
    if n==13:
        mark(205,'5C','8(a)');text(158,225,'2π ÷ (π/6) = 12 hours');text(157,274,'[1.6 − 1.5, 1.6 + 1.5] = [0.1, 3.1] m')
        answer(318,392,'5B','8(b)',r'h_{\mathrm{max}}=1.6+1.5(1)=3.1\ \mathrm{m}')
        answer(482,653,'5C','8(c)',r'h^{\prime}(t)=-1.5\left(\frac{\pi}{6}\right)\sin\left(\frac{\pi t}{6}\right)|h^{\prime}(2)=-\frac{\pi}{4}\sin(\pi/3)|h^{\prime}(2)\approx-0.68\ \mathrm{m/h}')
        text(100,720,'Two hours after high tide the water level is falling at 0.68 m per hour.',11)
    if n==14:
        mark(150,'10C','8(d)i')
        for j,x in enumerate([149,198,240,282,328,373,417,461,510]):
            if j>1:text(x,186,str(j*3),centre=True)
            text(x,214,['3.1','1.6','0.1','1.6'][j%4],centre=True)
        mark(274,'10C','8(d)ii')
        def pt(t):
            return 108.7+14.17*t,727.2-141.7*(1.6+1.5*math.cos(math.pi*t/6))
        for j in range(240):segment(*pt(j/10),*pt((j+1)/10))
        for t in range(0,25,3):dot(*pt(t))
        for t in (9.5155,15.1274):
            x,y=pt(t);segment(108.7,y,x,y,True);segment(x,y,x,727,True);dot(x,y)
        text(254,470,'Entry',10);text(336,492,'Exit',10)
    if n==15:
        answer(80,153,'5B','8(e)',r'3.1-0.1=3.0\ \mathrm{m}')
        answer(247,327,'5B','8(f)',r'!Read entry at 2 m on the rising tide, about 9:30 a.m.|!Read exit at 1.5 m on the falling tide, about 3:10 p.m.|!Maximum time in port ≈ 5 hours 40 minutes.')
    if n==16:
        answer(181,262,'10D','9(a)i',r'z=\frac{60\,000-39\,400}{12\,920}\approx1.59|P(X>60\,000)\approx1-0.9441=0.0559\approx5.6\%')
        answer(333,440,'5C','9(a)ii',r'!The lowest 10% correspond to a z-score of about −1.28.|x=39\,400-1.28(12\,920)=22\,862.40|!The subsidy stops at approximately €22,862.')
        answer(538,752,'15D','9(a)iii',r'H_0:\mu=39\,400,\qquad H_1:\mu\ne39\,400|z=\frac{38\,280-39\,400}{12\,920/\sqrt{1000}}\approx-2.74|!The two-tailed critical values at 5% are −1.96 and 1.96.|!Since −2.74 < −1.96, reject the null hypothesis.|!There is evidence that mean annual income for full-time workers|!has changed since the national figures were published.')
    if n==17:
        answer(144,248,'10C','9(b)',r'\bar{x}\pm1.96\frac{s}{\sqrt{n}}=26\,974\pm1.96\frac{5120}{\sqrt{400}}|=26\,974\pm501.76|!The 95% confidence interval is €26,472.24 to €27,475.76.')
        answer(331,435,'5B','9(c)',r'!By the central limit theorem, the distribution of sample means is|!approximately normal for large independent random samples, even if|!individual farm sizes are skewed. This supports inference about the mean.')
        answer(498,715,'5C','9(d)',r'\frac{1}{\sqrt{n}}=0.045|\sqrt{n}=\frac{1}{0.045}|n=\left(\frac{1}{0.045}\right)^2=493.827\ldots|!Round up to 494 farmers.')

if __name__ == '__main__':
    generate([p1,p2])

