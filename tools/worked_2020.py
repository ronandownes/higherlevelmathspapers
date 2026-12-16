"""Rebuild the two 2020 higher level papers with the shared vector maths renderer."""
import io
import json
import fitz
from reportlab.pdfgen.canvas import Canvas
import worked_2024 as ink
from worked_2024 import answer, text, mark, segment, dot, ROOT, WIDTH, HEIGHT, BLUE, GREEN

SCALES = dict(zip("5B 5C 5D 10C 10D 15C 15D".split(), [
    "0 2 5", "0 3 4 5", "0 2 3 4 5", "0 4 8 10", "0 3 5 8 10",
    "0 5 10 15", "0 4 7 11 15"]))


def p1(n):
    if n==4:
        answer(178,320,'10C','1(a)i',r'!By the factor theorem, x + 3 is a factor when f(−3) = 0.|(-3)^2+5(-3)+p=0|9-15+p=0\quad\Rightarrow\quad p=6')
        answer(352,749,'5C','1(a)ii',r'!Let the smaller root be r. The larger one is r + 3.|f(x)=(x-r)(x-r-3)|=x^2-(2r+3)x+r(r+3)|!Compare coefficients of x.|-(2r+3)=5\quad\Rightarrow\quad r=-4|!The roots are −4 and −1. Their product gives the constant term.|p=(-4)(-1)=4|!Check by factorising.|x^2+5x+4=(x+4)(x+1)')
    if n==5:
        answer(83,268,'5C','1(a)iii',r'!No crossing means the discriminant is non-positive.|b^2-4ac=25-4p\leq0|p\geq\frac{25}{4}=6.25|!Only two integers in the given range work.|p=7\quad\mathrm{or}\quad p=8')
        answer(306,702,'5D','1(b)',r'\vert2x+5\vert-1\leq0|\vert2x+5\vert\leq1|!The expression inside the absolute value must lie between −1 and 1.|-1\leq2x+5\leq1|!Subtract 5 throughout.|-6\leq2x\leq-4|!Divide by 2. Both endpoints are included.|-3\leq x\leq-2')
    if n==6:
        answer(179,576,'5D','2(a)',r'!Multiply the first equation by −i. Since i² = −1, the coefficient becomes 1.|z_1=(-i)(-4+3i)|=4i-3i^2=3+4i|!Now isolate the second unknown.|3z_1-z_2=11+17i|z_2=3z_1-(11+17i)|=9+12i-11-17i=-2-5i|z_1=3+4i,\qquad z_2=-2-5i')
    if n==7:
        answer(110,294,'5C','2(b)i',r'!Divide the second term by the first, then use the conjugate.|r=\frac{5-i}{3+2i}\times\frac{3-2i}{3-2i}|=\frac{15-10i-3i+2i^2}{9-4i^2}=\frac{13-13i}{13}|=1-i')
        answer(343,740,'15D','2(b)ii',r'!There are eight multiplications by r from the first to the ninth term.|T_9=(3+2i)r^8|\vert r\vert=\sqrt{2},\qquad\arg r=-\frac{\pi}{4}|!Use de Moivre’s theorem.|(1-i)^8=(\sqrt{2})^8\left[\cos(-2\pi)+i\sin(-2\pi)\right]|=16(1+0i)=16|T_9=16(3+2i)|T_9=48+32i')
    if n==8:
        answer(151,370,'10C','3(a)',r'f(g(x))=6g(x)-5|=6\left(\frac{x+5}{6}\right)-5|=x+5-5|=x',width=197)
        answer(151,370,None,'',r'g(f(x))=\frac{f(x)+5}{6}|=\frac{6x-5+5}{6}|=\frac{6x}{6}|=x',x=324,width=196)
        text(160,391,'Yes. Both compositions give x for every real x.')
        answer(467,711,'5C','3(b)i',r'!For x > 0, take logarithms to base 5.|\log_5 y=\log_5(5x^2)|!A product becomes a sum. Bring down the exponent.|\log_5 y=\log_5 5+\log_5(x^2)|=1+2\log_5 x|!Compare with the required form.')
        text(202,740,'1',13);text(317,740,'2',13)
    if n==9:
        answer(107,674,'10D','3(b)ii',r'!Write 2 as log₅ 25 and combine the logarithms.|\log_5 y=\log_5 25+\log_5\left(\frac{126}{25}x-1\right)|=\log_5(126x-25)|!Equal logarithms have equal arguments.|y=126x-25|!We also know that y = 5x².|5x^2=126x-25|5x^2-126x+25=0|(5x-1)(x-25)=0|x=\frac{1}{5}\quad\mathrm{or}\quad x=25|!Both values give positive logarithm arguments. Convert back to y.|y=5\left(\frac{1}{5}\right)^2=\frac{1}{5}\quad\mathrm{or}\quad y=5(25)^2=3125')
    if n==10:
        answer(380,692,'15D','4(a)',r'!Differentiate each term, treating k as a constant.|f^\prime(x)=3x^2+2kx+15|!Use the given slope at x = 3.|3(3)^2+2k(3)+15=-12|42+6k=-12|6k=-54|k=-9')
    if n==11:
        answer(117,513,'5D','4(b)',r'!At the turning points, the derivative is zero.|f^\prime(x)=3x^2-18x+15=3(x-1)(x-5)|x=1\quad\mathrm{or}\quad x=5|!Substitute in the original function to get the coordinates.|f(1)=1-9+15+8=15|f(5)=125-225+75+8=-17|!Find the line through (1, 15) and (5, −17).|m=\frac{-17-15}{5-1}=-8|y-15=-8(x-1)|g(x)=-8x+23')
        answer(548,732,'5C','4(c)',r'f^{\prime\prime}(x)=6x-18|!The second derivative changes sign at x = 3.|f(3)=27-81+45+8=-1|g(3)=-8(3)+23=-1|!The point of inflection (3, −1) therefore lies on the line.')
    if n==12:
        answer(175,458,'15C','5(a)',r'!Use the monthly rate and the number of monthly payments.|i=\frac{0.287}{100}=0.00287,\qquad n=25\times12=300|!For payments at the end of each month,|A=\frac{Pi}{1-(1+i)^{-n}}|=\frac{250000(0.00287)}{1-(1.00287)^{-300}}=1244.063099\ldots|!The monthly repayment is €1,244.06.')
    if n==13:
        answer(260,340,'10D','5(b)',r'S=\frac{1771}{1.003}+\frac{1771}{1.003^2}+\cdots+\frac{1771}{1.003^{167}}+\frac{1771}{1.003^{168}}')
        answer(368,717,None,'',r'!The first remaining payment is one month away. In total there are|!14 × 12 = 168 payments to discount.|a=\frac{1771}{1.003},\qquad r=\frac{1}{1.003}|!Sum the finite geometric series.|S=\frac{a(1-r^{168})}{1-r}|=\frac{1771(1-1.003^{-168})}{0.003}|=233438.254945\ldots|!The balance to clear is €233,438.25.')
    if n==14:
        answer(104,500,'15C','6(a)',r'!Expand before applying the limit definition.|f(x)=(3x-5)(2x+4)=6x^2+2x-20|f(x+h)=6(x+h)^2+2(x+h)-20|=6x^2+12xh+6h^2+2x+2h-20|!Subtracting f(x) removes every term without h.|f^\prime(x)=\lim_{h\to0}\frac{f(x+h)-f(x)}{h}|=\lim_{h\to0}\frac{12xh+6h^2+2h}{h}|=\lim_{h\to0}(12x+6h+2)|=12x+2')
    if n==15:
        answer(104,246,'5C','6(b)i',r'!Use the chain rule. The derivative of the constant is zero.|h^\prime(x)=\frac{1}{2}\cdot\frac{2}{2x+3}+0|=\frac{1}{2x+3}')
        answer(446,690,'5D','6(b)ii',r'!The area under the derivative is the change in h.|\int_0^A h^\prime(x)\,dx=h(A)-h(0)=\ln3|\frac{1}{2}\ln(2A+3)-\frac{1}{2}\ln3=\ln3|\ln(2A+3)=3\ln3=\ln27|2A+3=27\quad\Rightarrow\quad A=12')
        text(260,717,'12',13)
    if n==16:
        mark(280,'10C','7(a)i')
        for j,t in enumerate([10,15,21,28,36]): text(307+40.25*j,325,str(t),12,centre=True)
        answer(351,393,None,'',r'!Starting from 6, add 4, then 5, 6, 7 and 8 in turn.')
        answer(469,558,'5C','7(a)ii',r'\frac{n(n+1)}{2}=1275\quad\Rightarrow\quad n^2+n-2550=0|(n-50)(n+51)=0')
        text(161,578,'Yes, 1275 is the 50th triangular number.')
        answer(649,752,None,'',r'!Take the positive solution n = 50 and verify it directly.|T_{50}=\frac{50\times51}{2}=1275')
    if n==17:
        answer(108,292,'5C','7(b)i',r'!Give both terms denominator 2.|\frac{n(n+1)}{2}+(n+1)=\frac{n(n+1)+2(n+1)}{2}|=\frac{(n+1)(n+2)}{2}')
        answer(338,523,'5C','7(b)ii',r'T_n+T_{n+1}=\frac{n(n+1)+(n+1)(n+2)}{2}|=\frac{(n+1)(2n+2)}{2}=(n+1)^2|!Since n + 1 is a natural number, this is always a square.')
        answer(571,722,'5C','7(b)iii',r'(n+1)^2=12544\quad\Rightarrow\quad n+1=112|n=111|!The smaller triangular number is|T_{111}=\frac{111\times112}{2}=6216')
    if n==18:
        answer(190,474,'5C','7(c)',r'!Put k = 3 in Euler’s formula. Expand the two cubes first.|(3+2\sqrt{2})^3=99+70\sqrt{2}|(3-2\sqrt{2})^3=99-70\sqrt{2}|N_3=\left(\frac{99+70\sqrt{2}-(99-70\sqrt{2})}{4\sqrt{2}}\right)^2|=\left(\frac{140\sqrt{2}}{4\sqrt{2}}\right)^2=35^2=1225')
    if n==19:
        answer(127,750,'15D','7(d)',r'!Base case. At n = 1, the left side is 1² and the right side is|\frac{1(1+1)(2+1)}{6}=1.|!Assume the result holds for some natural number k, so|1^2+2^2+\cdots+k^2=\frac{k(k+1)(2k+1)}{6}.|!Add the next square and apply the assumption.|1^2+\cdots+k^2+(k+1)^2|=\frac{k(k+1)(2k+1)}{6}+(k+1)^2|=\frac{(k+1)[k(2k+1)+6(k+1)]}{6}|=\frac{(k+1)(2k^2+7k+6)}{6}|=\frac{(k+1)(k+2)(2k+3)}{6}|=\frac{(k+1)((k+1)+1)(2(k+1)+1)}{6}.|!This proves the formula for k + 1 whenever it holds for k.|!Since it holds for 1, induction proves it for all positive integers.')
    if n==20:
        answer(325,521,'5C','8(a)i',r'!The radius OR is the hypotenuse of a right triangle.|\cos\theta=\frac{x}{5},\qquad\sin\theta=\frac{y}{5}|R=(5\cos\theta,\ 5\sin\theta)|!Both coefficients equal the radius.')
        text(235,543,'5',13);text(310,543,'5',13)
        answer(600,741,'10C','8(a)ii',r'!The width is twice x and the height twice y.|A(\theta)=(2x)(2y)=100\sin\theta\cos\theta|=50(2\sin\theta\cos\theta)=50\sin2\theta')
    if n==21:
        answer(83,452,'15D','8(a)iii',r'A^\prime(\theta)=100\cos2\theta|!Set the derivative equal to zero on the given interval.|\cos2\theta=0,\quad0\leq2\theta\leq\pi|2\theta=\frac{\pi}{2}\quad\Rightarrow\quad\theta=\frac{\pi}{4}|A^{\prime\prime}(\theta)=-200\sin2\theta,\quad A^{\prime\prime}(\pi/4)=-200<0|!This is the only interior maximum. Both endpoints give zero area.|2x=10\cos(\pi/4)=5\sqrt{2}|2y=10\sin(\pi/4)=5\sqrt{2}|!The sides have equal length, so the rectangle is a square.')
        answer(484,626,'5C','8(a)iv',r'A(\pi/4)=50\sin(\pi/2)=50|!The maximum area is 50 square units.')
    if n==22:
        answer(232,686,'10D','8(b)',r'!The triangles made by the lamp and the person are similar.|!They share the angle at the tip of the shadow and both have a right angle.|\frac{5}{\ell+x}=\frac{2}{x}|5x=2(\ell+x)|3x=2\ell\quad\Rightarrow\quad x=\frac{2}{3}\ell|!Differentiate with respect to time.|\frac{dx}{dt}=\frac{2}{3}\frac{d\ell}{dt}|!The person is approaching the lamp, so the distance is decreasing.|\frac{dx}{dt}=\frac{2}{3}(-1.5)=-1\ \mathrm{m/s}|!The shadow is shortening by 1 metre per second.')
    if n==23:
        answer(206,348,'10C','9(a)i',r'N(4.5)=450e^{0.065(4.5)}|=450e^{0.2925}=602.8977\ldots|!There are approximately 603 bacteria.')
        answer(399,584,'10C','9(a)ii',r'790=450e^{0.065t}|!Divide by 450, then take natural logarithms.|\ln(790/450)=0.065t|t=\frac{\ln(790/450)}{0.065}=8.658\ldots\approx8.7\ \mathrm{hours}')
    if n==24:
        answer(111,480,'10D','9(b)',r'!The interval lasts 12 − 3 = 9 hours. Divide the integral by 9.|\overline{N}=\frac{1}{9}\int_3^{12}450e^{0.065t}\,dt|=\frac{450}{9(0.065)}\left[e^{0.065t}\right]_3^{12}|=\frac{450}{9(0.065)}(e^{0.78}-e^{0.195})|=743.20098\ldots|!The average number of bacteria is 743.')
        answer(569,685,'10C','9(c)',r'N^\prime(t)=450(0.065)e^{0.065t}=29.25e^{0.065t}|N^\prime(12)=29.25e^{0.78}=63.808\ldots\approx63.8')
        text(96,730,'After 12 hours the colony is increasing at about 63.8 bacteria per hour.')
    if n==25:
        answer(95,322,'5C','9(d)',r'N^\prime(k)=29.25e^{0.065k}>90|e^{0.065k}>\frac{90}{29.25}|!Taking natural logarithms preserves the inequality.|k>\frac{\ln(90/29.25)}{0.065}=17.291\ldots|!The least natural number satisfying the inequality is k = 18.')
        answer(463,746,'10C','9(e)',r'!Equate the two functions at the same time t.|450e^{0.065t}=220e^{0.17t}|\frac{450}{220}=e^{(0.17-0.065)t}|\ln(450/220)=0.105t|t=\frac{\ln(450/220)}{0.105}=6.8154\ldots|!The populations are equal after approximately 7 hours.')


def p2(n):
    if n==4:
        answer(217,595,'15D','1(a)',r'!Find the slope of BC using the two given points.|m=\frac{3-(-12)}{-4-6}=\frac{15}{-10}=-\frac{3}{2}|!Use B = (6, −12) to write the line in standard form.|y+12=-\frac{3}{2}(x-6)|2y+24=-3x+18|3x+2y+6=0|!Apply the perpendicular distance formula at A = (2, −6).|d=\frac{\vert3(2)+2(-6)+6\vert}{\sqrt{3^2+2^2}}=\frac{0}{\sqrt{13}}=0')
        text(165,620,'0 units')
        text(170,663,'A lies on BC. The three points are collinear.')
    if n==5:
        answer(274,729,'10D','1(b)',r'!Rewrite the equation of line a in slope-intercept form.|x-2y+1=0|y=\frac{1}{2}x+\frac{1}{2}|!Let α be the inclination of line a to the positive x-axis.|\tan\alpha=\frac{1}{2}|\alpha=\tan^{-1}(0.5)=26.565051\ldots^\circ|!Subtract the smaller inclination from the larger.|\theta=60^\circ-\tan^{-1}(0.5)|=33.434948\ldots^\circ\approx33.435^\circ')
    if n==6:
        segment(415.5,243.5,373,219);segment(415.5,243.5,466.5,93,True)
        answer(302,756,'10D','2(a)',r'!Complete the square to find the centre and the radius.|(x-2)^2+(y+1)^2=4+4+1=9|A=(2,-1),\qquad AT=3|!Use the distance formula for AB.|AB^2=(5-2)^2+(8+1)^2=9+81=90|!The radius AT is perpendicular to the tangent BT at T.|!Apply Pythagoras in triangle ABT.|BT^2=AB^2-AT^2=90-9=81|BT=\sqrt{81}=9\ \mathrm{units}')
    if n==7:
        answer(91,610,'15D','2(b)',r'!The centres lie on the x-axis, so write a possible centre as (h, 0).|!The point (1, 4) is five units from this centre.|(1-h)^2+(4-0)^2=5^2|(1-h)^2=25-16=9|1-h=\pm3|!There are two possibilities.|1-h=3\quad\Rightarrow\quad h=-2|1-h=-3\quad\Rightarrow\quad h=4|!The centres are (−2, 0) and (4, 0). Substitute each into the standard form.|(x-h)^2+y^2=25')
        text(130,649,'(x + 2)² + y² = 25',12);text(360,649,'(x − 4)² + y² = 25',12)
    if n==8:
        answer(300,698,'15C','3(a)',r'!Use the angles marked from the slope in the diagram. In triangle EFH,|\angle EFH=180^\circ-52^\circ=128^\circ|\angle EHF=180^\circ-128^\circ-35^\circ=17^\circ|!By the sine rule,|\frac{FH}{\sin35^\circ}=\frac{6}{\sin17^\circ}\quad\Rightarrow\quad FH=11.7708\ldots\ \mathrm{m}|!In triangle FGH the vertical pole makes an obtuse angle with GF.|\angle FGH=90^\circ+5^\circ=95^\circ|\angle FHG=180^\circ-95^\circ-52^\circ=33^\circ|!Use the sine rule again.|FG=\frac{FH\sin33^\circ}{\sin95^\circ}=6.4353\ldots\approx6.44\ \mathrm{m}')
    if n==9:
        answer(357,755,'10D','3(b)',r'!The centre D is equally distant from the two tangents. Thus OD bisects|!the angle between them, giving angle DOA = 30°.|!Drop a perpendicular from D to OA. Its length is the radius r.|\sin30^\circ=\frac{r}{OD}=\frac{1}{2}\quad\Rightarrow\quad OD=2r|!The centres and the point of contact C are collinear.|OC=OD+DC=2r+r=3r|!The area ratio is the square of the radius ratio.|\frac{\mathrm{area\ of\ }s}{\mathrm{area\ of\ }c}=\frac{\pi(3r)^2}{\pi r^2}=9|k=9')
    if n==10:
        # Q4 follows SEC p. 33. The detailed scales differ from the p. 27 summary.
        answer(107,561,'15D','4(a)',r'!Let u be the half-angle.|u=\frac{\theta}{2},\qquad 0\leq u\leq2\pi|\tan u=-\frac{1}{\sqrt{3}}|!The reference angle is π/6. Tangent is negative in quadrants II and IV.|u=\pi-\frac{\pi}{6}=\frac{5\pi}{6}|u=2\pi-\frac{\pi}{6}=\frac{11\pi}{6}|!Double each value to recover the original angle.|\theta=\frac{5\pi}{3}\quad\mathrm{or}\quad\frac{11\pi}{3}')
        text(85,586,'Q4 uses the detailed scales on page 33 of the SEC marking scheme.',9,GREEN)
    if n==11:
        answer(260,715,'10D','4(b)',r'!The angle is given in radians. Use the sector area formula.|A_{\mathrm{sector}}=\frac{1}{2}r^2\theta=\frac{1}{2}(7)^2(1.2)=29.4\ \mathrm{cm}^2|!Subtract the shaded area to find the area of triangle COA.|A_{COA}=29.4-21=8.4\ \mathrm{cm}^2|!Use two sides and their included angle.|\frac{1}{2}(CO)(7)\sin(1.2)=8.4|CO=\frac{8.4}{3.5\sin(1.2)}=2.57499\ldots\ \mathrm{cm}|!Finally subtract CO from the full radius.|BC=7-CO=4.425\ldots\approx4.4\ \mathrm{cm}')
    if n==12:
        answer(135,420,'15C','5(a)i',r'!We know that A occurred, so the denominator is P(A).|P(B\mid A)=\frac{P(A\cap B)}{P(A)}|=\frac{1}{2}\div\frac{3}{4}|=\frac{1}{2}\times\frac{4}{3}=\frac{2}{3}')
        answer(462,708,'5C','5(a)ii',r'!First find P(B) using the addition rule.|P(A\cup B)=P(A)+P(B)-P(A\cap B)|\frac{11}{12}=\frac{3}{4}+P(B)-\frac{1}{2}|P(B)=\frac{11}{12}-\frac{3}{4}+\frac{1}{2}=\frac{8}{12}=\frac{2}{3}|!This equals P(B given A), so knowing A occurred leaves P(B) unchanged.')
        text(173,736,'A and B are independent.')
    if n==13:
        mark(223,'5C','5(b)')
        text(97,249,'List the remainders for the 16 equally likely pairs of segments.')
        values=[1,1,2,3]
        for j,t in enumerate(values):
            text(224+43*j,285,str(t),12,centre=True)
            text(174,315+30*j,str(t),12,centre=True)
            for k,u in enumerate(values):
                text(224+43*k,315+30*j,str((t+u)%3),12,centre=True)
        segment(151,295,375,295);segment(201,266,201,420)
        answer(433,610,None,'',r'!Remainder 0 occurs five times, 1 occurs five times and 2 occurs six times.|P(\mathrm{Liam})=\frac{5}{16},\quad P(\mathrm{Sorcha})=\frac{5}{16},\quad P(\mathrm{Lee})=\frac{6}{16}|!Lee has a greater chance of winning than either of the other two players.')
        text(226,636,'No.')
    if n==14:
        answer(169,397,'10D','6(a)',r'!Multiply each fuel type’s share by the Volkswagen proportion for that fuel.|P(\mathrm{diesel\ and\ VW})=0.30(0.70)=0.21|P(\mathrm{petrol\ and\ VW})=0.60(0.25)=0.15|P(\mathrm{hybrid/electric\ and\ VW})=0.10(0.09)=0.009|!The three fuel categories are mutually exclusive. Add their contributions.|P(\mathrm{VW})=0.21+0.15+0.009=0.369')
        answer(513,741,'10C','6(b)i',r'!Joe must pass. Choose exactly two of the other five to pass with him.|\binom{5}{2}=10|!For each choice there are three passes and three failures.|P=\frac{1}{4}\times\binom{5}{2}\left(\frac{1}{4}\right)^2\left(\frac{3}{4}\right)^3|=\frac{10\times27}{4^6}=\frac{135}{2048}')
    if n==15:
        answer(213,459,'5C','6(b)ii',r'!Let X count the passes. Each sequence of results has probability 1/2ⁿ.|P(X\leq2)=P(X=0)+P(X=1)+P(X=2)|=\frac{1+n+\binom{n}{2}}{2^n}|=\frac{2+2n+n(n-1)}{2^{n+1}}|=\frac{n^2+n+2}{2^{n+1}}')
        for x,t in [(171,'1'),(326,'1'),(478,'2')]: text(x,486,t,13)
    if n==16:
        answer(221,336,'10C','7(a)i',r'!The slant height is the hypotenuse. Apply Pythagoras.|h^2+3.3^2=9^2|h=\sqrt{81-10.89}=\sqrt{70.11}=8.373\ldots\approx8.37\ \mathrm{cm}')
        answer(359,473,'10C','7(a)ii',r'!Use the slant height for curved surface area.|A=\pi r\ell=\pi(3.3)(9)=29.7\pi|=93.3053\ldots\approx93.31\ \mathrm{cm}^2')
        answer(499,740,'10C','7(a)iii',r'!The arc forms the rim of the cup. Its length|!equals the circumference of that rim.|\frac{\theta}{360^\circ}\times2\pi(9)=2\pi(3.3)|\theta=\frac{3.3}{9}\times360^\circ=132^\circ',width=298)
    if n==17:
        answer(164,448,'10D','7(b)',r'!Similar triangles give the radius at the water level.|\frac{r}{7.37}=\frac{3.3}{8.37}|r=\frac{3.3(7.37)}{8.37}=2.90573\ldots\ \mathrm{cm}|!Use the water height and its corresponding radius.|V=\frac{1}{3}\pi r^2h=\frac{\pi}{3}\left(\frac{3.3(7.37)}{8.37}\right)^2(7.37)|=65.1640\ldots\approx65.2\ \mathrm{cm}^3')
        answer(508,735,'5D','7(c)',r'!Each second the pipe delivers a cylinder|!of water 2.5 cm long.|Q=\pi(0.8)^2(2.5)|=5.0265\ldots\ \mathrm{cm}^3/\mathrm{s}|t=\frac{65.2}{5.0265\ldots}\approx13\ \mathrm{s}',width=245)
    if n==18:
        answer(183,695,'10D','7(d)',r'!Let h be the water depth from the tip. The distance below the rim is x.|x=8.37-h|!Use similar triangles to express the radius in terms of h.|r=\frac{3.3h}{8.37}|!The water volume must equal 60 cubic centimetres.|\frac{1}{3}\pi\left(\frac{3.3h}{8.37}\right)^2 h=60|h^3=\frac{180(8.37)^2}{\pi(3.3)^2}|h=\sqrt[3]{\frac{180(8.37)^2}{\pi(3.3)^2}}=7.1699\ldots|x=8.37-7.1699\ldots=1.2000\ldots|!Draw the line 1.2 cm below the rim.')
    if n==19:
        answer(172,400,'15D','8(a)i',r'!The lower 75% are below the cut-off. The first entry at or above 0.7500|!in the standard normal table is 0.7517 at z = 0.68.|\frac{x-280}{90}=0.68\quad\Rightarrow\quad x=341.2|!Rounding up gives 342 marks by the SEC table method.|!With an inverse normal calculator the exact cut-off is 340.70, giving 341.|!The one-mark difference comes from rounding z before converting to marks.')
        answer(458,686,'10D','8(a)ii',r'!Standardise Eileen’s score.|z=\frac{260-280}{90}=-0.2222\ldots|!Use symmetry and the normal tables.|P(Z<-0.22)=1-P(Z<0.22)=1-0.5871=0.4129|!Her score is about the 41st percentile, above the 40th percentile.|!Yes, Eileen is eligible to re-sit.')
    if n==20:
        answer(93,207,'5B','8(b)i',r'!The middle 95% of the standard normal distribution lies between these|!z-scores. Each tail contains approximately 2.5% of the probability.|P(-1.96\leq Z\leq1.96)\approx0.95')
        answer(297,695,'10D','8(b)ii',r'!The radius of the interval is the margin of error.|1.96\sqrt{\frac{\hat p(1-\hat p)}{2500}}=0.01568|!Divide by 1.96 and square both sides.|\hat p(1-\hat p)=2500\left(\frac{0.01568}{1.96}\right)^2=0.16|\hat p^2-\hat p+0.16=0|(\hat p-0.8)(\hat p-0.2)=0|\hat p=0.8\quad\mathrm{or}\quad\hat p=0.2|!The sample proportion is greater than 0.5, so keep the larger root.|\hat p=0.8')
    if n==21:
        answer(191,568,'10C','8(c)',r'!Let μ be the population mean carry-on weight after the fee began.|H_0:\ \mu=12\ \mathrm{kg}\qquad H_1:\ \mu\ne12\ \mathrm{kg}|!Use a two-sided test at the 5% level. The critical values are ±1.96.|!Estimate the standard error using the sample standard deviation.|SE=\frac{4.5}{\sqrt{80}}\approx0.5031\ \mathrm{kg}|z=\frac{13.1-12}{4.5/\sqrt{80}}=2.186\ldots|!The test statistic lies above the upper critical value.|\vert z\vert=2.186\ldots>1.96')
        answer(602,702,None,'',r'!Reject the null hypothesis. At the 5% level there is sufficient evidence|!that the mean weight of passengers’ carry-on luggage has changed|!since the fee was introduced.')
    if n==22:
        answer(171,569,'10D','8(d)',r'!A total above 3000 kg means the average of the 40 weights exceeds 75 kg.|\frac{3000}{40}=75,\qquad SE=\frac{12}{\sqrt{40}}|z=\frac{75-73}{12/\sqrt{40}}=1.05409\ldots|!Using the two-decimal z-table as in the marking scheme,|P(\overline{X}>75)\approx1-P(Z<1.05)|=1-0.8531=0.1469=14.69\%|!A calculator using the unrounded z-score gives 14.59%. The difference|!comes from the two-decimal lookup.')
    if n==23:
        for x,t in [(123,4),(172,6),(217,9),(266,11),(317,14),(367,16),(465,25)]: text(x,264,str(t),12,centre=True)
        answer(294,748,'10D','8(e)',r'!The lower quartile gives B + C and the median gives D + E.|B+C=2(7.5)=15,\qquad D+E=2(12.5)=25|Q_3=7.5+12=19.5\quad\Rightarrow\quad F+G=39|G=23\quad\Rightarrow\quad F=16|!Use the mean to find the sum of the two endpoints.|A+H=8(13.5)-(15+25+39)=29|H-A=21\quad\Rightarrow\quad H=25,\ A=4|!Adjacent entries differ by at least 2. Since F = 16, E ≤ 14. Also E ≥ D + 2.|D+E=25\quad\Rightarrow\quad E=14,\ D=11|!Now C ≤ 9 and C ≥ B + 2.|B+C=15\quad\Rightarrow\quad C=9,\ B=6')
    if n==24:
        answer(308,451,'15C','9(a)',r'!After half an hour, the east-west and north-south separations are|90-15(0.5)=82.5\ \mathrm{km},\qquad30(0.5)=15\ \mathrm{km}|!By Pythagoras,|s=\sqrt{82.5^2+15^2}=83.8525\ldots\approx83.85\ \mathrm{km}')
        answer(542,741,'5C','9(b)',r'!After t hours the perpendicular separations are 90 − 15t and 30t.|s^2=(90-15t)^2+(30t)^2|=8100-2700t+225t^2+900t^2|!Take the positive square root because s is a distance.|s(t)=(1125t^2-2700t+8100)^{1/2}')
    if n==25:
        answer(111,445,'5D','9(c)',r'!Minimising the squared distance also minimises the distance.|D(t)=s(t)^2=1125t^2-2700t+8100|D^\prime(t)=2250t-2700|!Set the derivative equal to zero.|2250t-2700=0\quad\Rightarrow\quad t=\frac{2700}{2250}=1.2|!The second derivative is positive everywhere, so this is a minimum.|D^{\prime\prime}(t)=2250>0,\quad0<1.2<6')
        text(154,467,'1.2 hours')
        answer(488,583,None,'',r's(1.2)=\sqrt{1125(1.2)^2-2700(1.2)+8100}|=\sqrt{6480}=80.4984\ldots\ \mathrm{km}')
        text(173,601,'80.5 km')


def build(k):
    ink.SCALES=SCALES
    ink.total=[]
    original = fitz.open(ROOT/'.source'/f'2020-P{k}.pdf')
    buf=io.BytesIO()
    c=ink.c=Canvas(buf,pagesize=(WIDTH,HEIGHT),invariant=True)
    for n in range(1,len(original)+1):
        if 4<=n<=25:
            text(83,31,'HIGHER LEVEL    /    2020    /    PAPER '+str(k)+'      ·      Worked solutions',9,BLUE,'Helvetica-Bold')
            text(540,31,'Marks',8,GREEN,'Helvetica-Bold')
            (p1 if k==1 else p2)(n)
        c.showPage()
    c.save()
    print(k,sum(ink.total))
    assert sum(ink.total)==300
    layer=fitz.open(stream=buf.getvalue(),filetype='pdf')
    for n in range(3,25):
        original[n].show_pdf_page(original[n].rect,layer,n)
    qs=json.loads((ROOT/'data/questions.json').read_text(encoding="utf-8"))[f'2020-{k}']
    original.set_toc([[1, f"Q{q['number']} - {q['skill']}", q["exam"][0]] for q in qs])
    original.set_metadata(dict(title=f'2020 Higher Level Mathematics · Paper {k} · Worked solutions',author='Well Connected · Examination material by the State Examinations Commission'))
    dest=ROOT/'worked'
    dest.mkdir(exist_ok=True)
    original.save(dest/f'2020-P{k}.pdf',garbage=4,deflate=True)
    original.close()
    layer.close()


if __name__=="__main__":
    build(1)
    build(2)
