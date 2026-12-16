"""2014–15 Higher Level teaching editions. Run after fetching the verified .source PDFs.

All coordinates are in points from the top left of the original examination page.
The green mark bands follow the detailed SEC marking notes for each sitting.
"""
from pathlib import Path
import math
import json
import fitz

root=Path(__file__).resolve().parents[1]
output=root/'worked'
output.mkdir(exist_ok=True)
questions=json.loads((root/'data/questions.json').read_text())
blue=(0.025,0.24,0.58)
green=(0.0,0.39,0.16)
font_path=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
if not font_path.is_file():
    from matplotlib import get_data_path
    font_path=Path(get_data_path())/'fonts/ttf/DejaVuSans.ttf'
font=fitz.Font(fontfile=str(font_path))

# The part labels follow the detailed notes. Some questions share a single scale.
parts={
    (2014,1):'''1(a) 1(b)i 1(b)ii   2(a) 2(b)i 2(b)ii   3(a) 3(b) 3(c)
        4(a) 4(b)   5(a) 5(b)i 5(b)ii   6(a)i 6(a)ii 6(b) 6(c)
        7(a)i 7(a)ii 7(b)i 7(b)ii   8(a) 8(b) 8(c) 8(d) 8(e)
        9(a) 9(b) 9(c) 9(d) 9(e) 9(f)i 9(f)ii''',
    (2014,2):'''1(a)i 1(a)ii 1(b)   2(a) 2(b)   3(a) 3(b) 3(c)
        4(a) 4(b) 4(c)   5(a) 5(b) 5(c)   6A(a) 6A(a) 6A(a) 6A(b)   6B(a) 6B(b) 6B(c)
        7(a) 7(b) 7(c)i 7(c)ii 7(c)iii 7(d)i 7(d)ii 7(d)iii
        8(a)i 8(a)ii 8(a)iii 8(a)iv 8(b)i 8(b)ii
        9(a)i 9(a)ii 9(a)iii 9(a)iv 9(a)v 9(b)i 9(b)ii 9(b)iii''',
    (2015,1):'''1(a) 1(b) 1(c)   2   3(a) 3(b)   4(a) 4(b)
        5(a) 5(b) 5(c)   6(a) 6(b)
        7(a)i 7(a)ii 7(b)i 7(b)ii 7(c) 7(d)i 7(d)ii
        8(a)i 8(a)ii 8(a)iii 8(b)i 8(b)ii 8(c) 8(d)
        9(a) 9(b) 9(c) 9(d) 9(e)''',
    (2015,2):'''1(a) 1(b) 1(c)   2(a) 2(b) 2(c)   3(a) 3(b) 3(c)
        4(a) 4(b)i 4(b)ii 4(c)   5(a) 5(b)   6(a) 6(b) 6(b) 6(b)
        7(a) 7(b) 7(c)i 7(c)ii
        8(a) 8(b) 8(c) 8(d)i 8(d)ii 8(e)i 8(e)ii 8(f)
        9(a) 9(b) 9(c)i 9(c)ii 9(d)i 9(d)ii'''
}


def paper(y,k):
    global year,number,doc,scales,total,labels
    labels=iter(parts[y,k].split())
    year,number=y,k
    doc=fitz.open(root/'.source'/f'{year}-P{number}.pdf')
    scales={'5B':[0,2,5],'5C':[0,2,4,5],'5D':[0,2,3,4,5],
            '10B':[0,5,10],'10C':[0,4,8,10],'10D':[0,2,5,8,10],
            '15C':[0,5,10,15],'15D':[0,4,7,11,15],'25E':[0,5,10,15,20,25]}
    if year==2014:
        scales.update({'5C':[0,2,3,5],'10C':[0,3,7,10]})
        if k==1:
            scales.update({'5B':[0,3,5],'5C':[0,3,4,5],'10C':[0,5,7,10],
                           '10D':[0,3,7,8,10],'15C':[0,7,10,15],'15D':[0,5,9,12,15]})
    total=0

def save():
    assert next(labels,None) is None
    assert total==(325 if (year,number)==(2014,2) else 300), total
    doc.set_toc([[1,f"Q{q['number']} · {q['skill']}",q['exam'][0]] for q in questions[f'{year}-{number}']])
    doc.set_metadata({'title':f'{year} Higher Level Mathematics · Paper {number} · Worked solutions',
                      'subject':'Teaching edition · SEC examination paper and marking scales'})
    doc.subset_fonts()
    doc.save(output/f'{year}-P{number}.pdf',garbage=4,deflate=True)
    doc.close()

def page(n):
    global p
    p=doc[n-1]
    p.insert_font(fontname='worked',fontbuffer=font.buffer)
    p.insert_text((84,34),'WORKED SOLUTIONS     /     HIGHER LEVEL MATHEMATICS     /     %s     /     PAPER %s'%(year,number),fontsize=8,fontname='hebo',color=blue)
    p.insert_text((532,34),'SEC marks',fontsize=8.5,fontname='hebo',color=green)

def mark(y,code):
    global total
    if not code: return
    part=next(labels)
    # This one 10C group has its own partial-credit bands in the detailed notes.
    vals=[0,3,7,10] if (year,number,part)==(2015,1,'7(b)i') else scales[code]
    total+=vals[-1]
    y=min(y,779-len(vals)*11)
    for i,t in enumerate([part,code]+vals):
        size=8.6 if i else 7.8
        x=565-fitz.get_text_length(str(t),fontname='hebo',fontsize=size)/2
        p.insert_text((x,y+(i-1)*11),str(t),fontsize=size,fontname='hebo',color=green)

def put(x,y,text,z=11.6):
    if x+font.text_length(text,fontsize=z)>540: print('Check width',year,number,p.number+1,text)
    assert all(font.has_glyph(ord(c)) for c in text), text
    p.insert_text((x,y),text,fontname='worked',fontsize=z,color=blue)

def w(y,code,*rows,x=98,z=11.6,dy=20):
    mark(y,code)
    for i,t in enumerate(rows):
        put(x,y+i*dy,t,z)

def line(*pts,dashes=None):
    p.draw_polyline(pts,width=1.35,color=blue,dashes=dashes)

def dot(x,y):
    p.draw_circle((x,y),2.4,color=blue,fill=blue)

paper(2014,1)
page(3)
w(276,'15C','f(x) = a(x + 3)(x + 1)(x − 2)','f(0) = −6a = −6, so a = 1.')
w(360,'','f(x) = (x² + 4x + 3)(x − 2)','       = x³ + 2x² − 5x − 6.')
w(520,'5C','x³ + 2x² − 5x − 6 = −2x − 6','x(x² + 2x − 3) = 0','x(x + 3)(x − 1) = 0','x = −3, 0 or 1. Substitute into g(x) = −2x − 6.','The points are (−3, 0), (0, −6) and (1, −8).')
mark(739,'5C')
line((350,236),(500,311))
put(342,231,'g(x)',10)
page(4)
w(165,'5D','Real coefficients give the conjugate root 1 + 2i.','[z − (1 − 2i)][z − (1 + 2i)] = (z − 1)² + 4 = z² − 2z + 5.','Dividing the cubic by this quadratic gives 2z − 3.','The other two roots are 1 + 2i and 3/2.')
mark(497,'10C')
w(468,'','w = (1 − 2i)(1 + 2i)','   = 1 + 4 = 5.')
line((402,421),(515,478),(402,535))
for x,y,t in [(402,421,'1 + 2i'),(402,535,'1 − 2i'),(515,478,'w')]:
    dot(x,y)
    put(x-4 if t=='w' else x+4,y-11 if t=='w' else y-5,t,9)
w(647,'10C','The real axis bisects the angle at w by symmetry.','tan(θ/2) = 2/4 = 1/2','θ = 2 tan⁻¹(1/2) = 53.13…° ≈ 53°.')
page(5)
w(150,'10D','For n = 1, the sum is 1 and 1(1 + 1)/2 = 1.','Assume that 1 + 2 + … + k = k(k + 1)/2 for some k ≥ 1.','Add the next term to both sides.','1 + 2 + … + k + (k + 1) = k(k + 1)/2 + (k + 1)','                                    = (k + 1)(k + 2)/2.','This is the formula for k + 1. It holds for all n ≥ 1 by induction.')
w(460,'10D','2 + 4 + … + 2n = 2(1 + 2 + … + n)','                      = 2 × n(n + 1)/2 = n² + n.')
w(630,'5B','Subtract the first n even numbers from the sum up to 2n.','1 + 3 + … + (2n − 1) = 2n(2n + 1)/2 − (n² + n)','                             = 2n² + n − n² − n = n².')
page(6)
w(122,'15D','Let f(x) = 2x² − 3x − 6. For h ≠ 0,','f(x + h) − f(x) = 2(x + h)² − 3(x + h) − 6 − (2x² − 3x − 6)','                    = 4xh + 2h² − 3h.','[f(x + h) − f(x)] / h = 4x + 2h − 3.','Taking the limit as h → 0 gives f′(x) = 4x − 3.')
w(448,'10D','By the quotient rule, f′(x) = [2(x + 2) − 2x] / (x + 2)²','                                   = 4 / (x + 2)².','4 / (x + 2)² = 1/4  ⇒  (x + 2)² = 16.','x + 2 = ±4, so x = 2 or x = −6.','f(2) = 1 and f(−6) = 3. The points are (2, 1) and (−6, 3).')
page(7)
w(136,'5B','The derivative of sin(3x) is 3 cos(3x).','∫ 5 cos(3x) dx = (5/3) sin(3x) + C.')
w(318,'10C','f(x) = ∫ (2x − 2) dx = x² − 2x + C.','f(−2) = 0 gives 4 + 4 + C = 0, so C = −8.','f(x) = x² − 2x − 8.')
w(546,'10C','Average value = (1/3) ∫₀³ (x² − 2x − 8) dx','                    = (1/3) [x³/3 − x² − 8x]₀³','                    = (1/3)(9 − 9 − 24) = −8.')
page(8)
w(163,'10C','T₁ = ln a,   T₂ = 2 ln a,   T₃ = 3 ln a.','T₂ − T₁ = ln a = T₃ − T₂. The differences are equal.')
w(333,'5C','The log power rule gives Tₙ = n ln a.','Tₙ₊₁ − Tₙ = (n + 1) ln a − n ln a = ln a.','This is independent of n, so the common difference is d = ln a.')
w(505,'5C','(1 + 2 + … + 100) ln a = 10 100','5050 ln a = 10 100','ln a = 2, so a = e².')
page(9)
w(145,'5C','For each j from 1 to 10, Tⱼ₊₁₀ = Tⱼ + 10d.','Add these ten equalities.','T₁₁ + … + T₂₀ = T₁ + … + T₁₀ + 10(10d)','                   = T₁ + … + T₁₀ + 100d, as required.')
page(10)
w(245,'10B','Choose n = 1. Then a = 3, b = 4 and c = 5.','3² + 4² = 9 + 16 = 25 = 5².')
w(418,'10D','Notice that c = b + 1. Use the difference of two squares.','c² − b² = (c − b)(c + b)','          = 1 × (4n² + 4n + 1)','          = (2n + 1)² = a².','Hence a² + b² = c² for every natural number n.')
page(11)
w(205,'5D','The vertical distance from P to AC is 2 m. Use Pythagoras.','|PA|² = x² + 4,    |PB|² = (x − 5)² + 4,    |PC|² = (x − 7)² + 4.','f(x) = x² + (x − 5)² + (x − 7)² + 12','       = 3x² − 24x + 86.')
w(544,'15C','Complete the square.','f(x) = 3(x² − 8x + 16) + 86 − 48','       = 3(x − 4)² + 38.','Since 4 lies in [0, 7] and a square is non-negative,','k = 4 and the minimum value is 38 m².')
page(12)
w(330,'15C','The axis of symmetry is midway between the roots 0 and 48.','x = (0 + 48)/2 = 24','y = −0.013(24)² + 0.624(24) = 7.488.','The highest point is C(24, 7.488).')
w(567,'10C','Set y = 5. Then 0.013x² − 0.624x + 5 = 0.','x = [0.624 ± √(0.624² − 4 × 0.013 × 5)] / 0.026','   ≈ 10.166 or 37.834.','To the nearest metre, D(10, 5) and E(38, 5).')
page(13)
w(120,'','Let a ≈ 10.16582 be the smaller root.','Use symmetry for the two end areas.',z=11)
w(211,'10D','Area = 2 ∫₀ᵃ (−0.013x² + 0.624x) dx + 5(48 − 2a)','       = 2[−0.013x³/3 + 0.312x²]₀ᵃ + 5(48 − 2a)','       ≈ 193.723 m² ≈ 194 m².')
w(440,'10C','y = −0.013(x² − 48x) = −0.013[(x − 24)² − 576].','y − 7.488 = −0.013(x − 24)².')
w(680,'5B','The vertex is (3, −4) and the coefficient is −2.','y + 4 = −2(x − 3)².')
page(14)
w(234,'10C','100 − 23 = 77°C.','At t = 0, y = A × 1, so A = 77.',x=131)
put(131,323,'77')
w(410,'10C','At t = 5, y = 88 − 23 = 65.','65 = 77 exp(5k)  ⇒  5k = ln(65/77).','k = ln(65/77)/5 ≈ −0.0339 per minute (3 s.f.).')
w(622,'10C','At 50°C the temperature difference is 50 − 23 = 27.','27 = 77 exp(kt)  ⇒  t = ln(27/77) / k.','Using the unrounded k gives t ≈ 30.93 minutes, or 31 minutes.')
page(15)
w(110,'15C','f(t) = 77 exp(−0.0339t). Plot a few points, then join smoothly.','t','f(t)')
for j,t in enumerate((0,10,20,40,60,80,100)):
    put(145+54*j,130,str(t))
    put(145+54*j,150,f'{77*math.exp(-0.0339*t):.1f}')
for k,dashes in [(-0.0339,None),(-0.07,'[5 2] 0')]:
    line(*[(99+4.25*t,589.2-2.835*77*math.exp(k*t)) for t in range(101)],dashes=dashes)
put(211,485,'f(t)')
put(174,564,'g(t)')
w(715,'5C','Choose m = −0.07. It is more negative than k, so for t > 0,','77 exp(−0.07t) < f(t). The dashed curve cools faster.')
page(16)
w(128,'5C','f(t) = 77 exp(kt), so f′(t) = 77k exp(kt).','With k = ln(65/77)/5,','f′(1) ≈ −2.52 °C per minute,','f′(10) ≈ −1.86 °C per minute.')
w(565,'5C','Differentiate again.','f″(t) = 77k² exp(kt) > 0 because k ≠ 0 and exp(kt) > 0.','So f′ is increasing. The cooling rate becomes less negative.')
save()

paper(2014,2)
page(3)
w(252,'15D','Use the cosine rule, with AC opposite B.','cos B = (120² + 134² − 150²) / (2 × 120 × 134)','          = 9856 / 32160.','B = cos⁻¹(9856 / 32160) ≈ 72.15°.')
w(500,'5C','Area = ½ × 120 × 134 × sin B','       ≈ 7653.12 m² ≈ 7653 m², using the unrounded angle.')
w(652,'5C','D is the circumcentre, so DA = DB = DC.','Each cable is the hypotenuse of a right','triangle with legs DE and the same radius.','By Pythagoras their lengths are equal.',z=11)
page(4)
w(126,'15C','Use the addition formula with both angles equal to A.','cos 2A = cos(A + A)','           = cos A cos A − sin A sin A','           = cos² A − sin² A.')
w(502,'10D','Let r be the radius of Kate’s path.','Arc length = radius × angle in radians.','Helen’s radius is r + 1.2 metres.')
w(601,'','(r + 1.2)θ − rθ = 3','1.2θ = 3, so θ = 2.5 radians.')
page(5)
w(396,'10C','The only possible prize amounts are €5, €3, €0 and €0.','Choose one of 4 spins for the €5 and one of the remaining 3 for €3.','There are 4 × 3 = 12 distinct sequences of prizes.')
w(550,'5C','Game A pays out (5 + 0 + 6 + 3 + 0)/5 = €2.80 on average.','Game B pays out (2 + 5 + 0 + 3 + 1 + 4)/6 = €2.50 on average.','Choose B. It raises €0.50 per spin on average, compared with €0.20.')
w(700,'10C','Each spin has probability 1/6 of landing on €4.','P(X = 2) = 15 × (1/6)² × (5/6)⁴ ≈ 0.20094,','where 15 = 6 × 5 / 2 counts the pairs of successful spins.')
page(6)
w(418,'10C','−311 ≤ V ≤ 311 volts.')
w(510,'','The period is 2π/(100π) = 0.02 s.','There are 1/0.02 = 50 complete periods in one second.')
mark(654,'10C')
for x,t in zip([186,223,275,309,346,383,420,457,513],['269','156','0','−156','−269','−311','−269','−156','0']):
    put(x,695,t,10)
page(7)
w(121,'','The mean is zero because positive and negative readings cancel.','σ = √[(4 × 156² + 4 × 269² + 2 × 311²) / 12]','   ≈ 219.89 V ≈ 220 V.')
w(331,'5C','kσ = 311 gives k ≈ 311/220 ≈ 1.414.')
w(513,'','For 60 periods each second, b/(2π) = 60.','b = 120π radians per second.','Taking a positive amplitude, a ≈ 1.414 × 110 ≈ 155.5 V.')
page(8)
w(191,'10C','½ × 10 × |OR| = 125/3','|OR| = 25/3. R lies left of O,','so R = (−25/3, 0).')
w(334,'10C','Slope of RS = 10 / (25/3) = 6/5. Hence y = (6/5)x + 10.','At x = −5, y = −6 + 10 = 4. Thus E lies on RS.')
w(526,'5C','E lies on the new line, so 4 = −5m + c, giving c = 5m + 4.','The intercepts are −c/m and c. Then ½ × c/m × c = 125/3.','3(5m + 4)² = 250m  ⇒  75m² − 130m + 48 = 0.','(5m − 6)(15m − 8) = 0.','Reject m = 6/5 because it gives the original line.','m = 8/15 and c = 20/3.')
page(9)
mark(247,'5B')
line((151,297),(203,221),(342,297),(151,297))
line((177,259),(272.5,259))
line((377,297),(403,259),(472.5,297),(377,297))
for x,y,t in [(199,216,'A'),(140,303,'B'),(345,303,'C'),(164,260,'D'),(277,258,'E'),(400,253,'A′'),(361,302,'B′'),(475,302,'C′')]:
    put(x,y,t,10)
w(339,'','ABC and A′B′C′ have equal corresponding angles.',x=152)
w(388,'','AB/A′B′ = BC/B′C′ = CA/C′A′.',x=145)
w(452,'5B','Take AD = A′B′ on AB. Draw DE parallel to BC,','meeting AC at E. Swap the triangles first if necessary.',x=157,z=10.8)
w(598,'10C','By parallel lines, ∠ADE = ∠ABC = ∠A′B′C′. Also ∠DAE = ∠B′A′C′.','Hence ADE and A′B′C′ are congruent by ASA, so AE = A′C′.','The intercept theorem gives AB/AD = AC/AE.','Therefore AB/A′B′ = AC/A′C′.','Repeat from vertex B to obtain BA/B′A′ = BC/B′C′.','Together these give the required three equal ratios.',z=11)
page(10)
for x,t0 in [(207,-85),(390,-145)]:
    line(*[(x+183*math.cos(math.radians(t)),349.5+183*math.sin(math.radians(t))) for t in range(t0,t0+51)])
line((207,349.5),(298.5,191.01),(390,349.5))
put(294,180,'A')
w(420,'5B','Draw arcs with centres B and C, both of radius BC.','Call their intersection A and join AB and AC.','All three sides are equal, so ∠ABC = 60°.')
page(11)
w(342,'10C','Triangles EAD and ECB share the angle at E.','∠EAD = ∠ECB since both stand on chord BD.','Thus △EAD and △ECB are similar by AA.')
w(477,'10C','Matching corresponding sides gives EA/EC = ED/EB.','Cross-multiplying gives EA × EB = EC × ED.')
w(653,'5C','AD/CB = ED/EB, so AD = 10 × 5.94/6.25 = 9.504.')
page(12)
w(474,'10B','Retired people and full-time students who are not seeking work.',z=11)
w(559,'5C','Order the ten totals at work, in thousands.','1773.4, 1784.8, 1803.4, 1813.4, 1828.6,','1867.0, 1903.3, 1954.9, 2049.6, 2060.4.','Median = (1828.6 + 1867.0)/2 = 1847.8 thousand.','IQR = Q₃ − Q₁ = 1954.9 − 1803.4 = 151.5 thousand.')
page(13)
for y,vals in [(160,['50.4%','10.1%','39.5%']),(448,['39.6%','8.0%','52.4%'])]:
    for x,t in zip((247,348,455),vals): put(x,y,t)
w(224,'5B','Divide each count by the total aged 15 and over, then multiply by 100.','100 × (1813.4, 364.1, 1421.6) / 3599.1 ≈ (50.4, 10.1, 39.5).',z=11)
w(484,'5B','Add 979.590 thousand to the last group and to the total.','100 × (1813.4, 364.1, 2401.19) / 4578.69 ≈ (39.6, 8.0, 52.4).')
w(657,'5B','Yes. The share at work fell from 46.1% to 39.6%, which may reduce','income tax receipts. Unemployment rose from 2.8% to 8.0% of the','population, so spending on unemployment supports may rise.',z=11)
page(14)
w(751,'','Compare the changes in the numbers at work using the first chart.',z=10)
page(15)
w(125,'5B','I disagree. From 2008 to 2012, the number of males at work fell by','1170.9 − 949.6 = 221.3 thousand. For females, the fall was','889.5 − 823.8 = 65.7 thousand. The decline was greater for males.')
w(334,'5B','Liam’s chart shows the actual numbers at work on the same scale.','Niamh’s chart shows shares. A share can rise even if the number falls.')
w(561,'5C','2012 percentage = 100 × 1773.4 / 3590.0 ≈ 49.40%.','2013 percentage = 100 × 1803.4 / 3586.2 ≈ 50.29%.','Assuming the same rise in percentage points,','2014 estimate = 50.29 + (50.29 − 49.40) ≈ 51.2%.')
page(16)
mark(217,'10C')
for x,y,t,angle in [(126,334,'0.997',-33),(302,229,'0.99',20),(300,325,'0.04',20),(307,376,'0.96',-20)]:
    p.insert_text((x,y),t,fontname='worked',fontsize=10,color=blue,morph=(fitz.Point(x,y),fitz.Matrix(angle)))
for y,t in zip((228,281,326,379),['0.00297','0.00003','0.03988','0.95712']):
    put(467,y,t)
w(465,'5C','Add the probabilities of the two positive paths.','P(+) = 0.003 × 0.99 + 0.997 × 0.04','       = 0.00297 + 0.03988 = 0.04285.')
w(655,'5C','P(disease | +) = P(disease and +) / P(+)','                   = 0.00297 / 0.04285 ≈ 0.0693 (3 s.f.).')
page(17)
w(130,'5B','No, if treatment followed a single positive test. Only about 6.93% of','those who test positive would have the disease. Most would receive','unnecessary treatment unless there were a confirmatory test.')
w(426,'15D','H₀: p = 0.51. The success rate is unchanged.','Use the SEC’s approximate two-sided 95% interval.','Observed proportion = 296/500 = 0.592.','Using the 95% margin of error, 1/√500 ≈ 0.0447.','Under H₀ this gives 0.51 ± 0.0447, or [0.4653, 0.5547].','Since 0.592 exceeds the upper limit, reject H₀ at the 5% level.','There is evidence that Drug A is more successful.')
w(723,'5B','Maximum count within the same bound = 500(0.51 + 1/√500)','≈ 277.36. The largest whole number is 277 patients.',z=11)
page(18)
w(317,'15C','(x + 2)² + (y + 3)² = 19 + 4 + 9 = 32.','D = (−2, −3), radius = √32 = 4√2.',z=10.6)
w(431,'10C','DE = √[(3 + 2)² + (2 + 3)²] = 5√2.','The cogs touch externally, so DE is the sum of their radii.','Radius of k = 5√2 − 4√2 = √2.')
w(627,'10C','Slope of DE = 5/5 = 1. Its equation is x − y − 1 = 0.','Distance from C = |−2 − 2 − 1| / √(1² + 1²)','                       = 5/√2 = 5√2/2 = DE/2.')
page(19)
w(276,'5C','Midpoint of DE = (½, −½). To reach C, translate by (−5/2, 5/2).','E(3, 2) moves to (½, 9/2). The radius remains √2.','Equation of j: (x − ½)² + (y − 9/2)² = 2.')
w(575,'5C','The centres differ by 5 units horizontally','and by 5 units vertically.',z=11)
w(664,'','Width and height needed = 4√2 + 5 + √2 = 5 + 5√2 ≈ 12.07.','The smallest whole-number side length is 13.')
page(20)
mark(134,'5B')
p.draw_circle((401.5,180),92.5,color=blue,width=1.5)
dot(401.5,180)
put(465,256,'u')
w(420,'5C','For a circle of diameter d, area = π(d/2)² = πd²/4.','Since the right angle is at C, AB² = AC² + CB².','Area of u = πAB²/4 = πAC²/4 + πCB²/4','             = area of s + area of t.')
page(21)
w(318,'5C','By part (ii), the two outer semicircles on AC and CB together','have the same area as the semicircle on AB containing C.','From both sides subtract the two circular segments between','the chords AC and CB and the arc ACB of u.','On the first side the two lunes remain. On the other side the','triangle ABC remains. Their areas are therefore equal.')
save()

paper(2015,1)
page(3)
mark(360,'5C')
for x,t in zip((263,339,411,482),('3/2','9/8','27/32','81/128')):
    put(x,388,t)
w(474,'10C','Count the first drop once. Each of the next four heights is travelled','twice, once up and once down.','Distance = 2 + 2(3/2 + 9/8 + 27/32 + 81/128) = 653/64 m.')
w(642,'10C','The rebound heights form a geometric series with ratio 3/4.','Sum of all rises = (3/2) / (1 − 3/4) = 6 m.','Total vertical distance = 2 + 2 × 6 = 14 m.')
page(4)
w(151,'25E','Let p(x) = x³ − 3x² − 9x + 11.','Since p(1) = 1 − 3 − 9 + 11 = 0, x − 1 is a factor.','Divide by x − 1 to get x² − 2x − 11.','So (x − 1)(x² − 2x − 11) = 0.','','Either x = 1 or x² − 2x = 11.','Complete the square in the second equation.','(x − 1)² = 12','x − 1 = ±√12 = ±2√3.','','The three solutions are 1, 1 + 2√3 and 1 − 2√3.',dy=23)
page(5)
mark(185,'15D')
for x,t in [(267,'8'),(321,'9'),(427,'5'),(480,'0')]: put(x,178,t)
w(263,'','The spacing is h = 1. Give the first and last heights half weight.','Area ≈ (1/2)[0 + 2(5 + 8 + 9 + 8 + 5) + 0]','        = 35 square units.')
w(447,'10C','∫₃⁹ (−x² + 12x − 27) dx = [−x³/3 + 6x² − 27x]₃⁹','                                 = (−243 + 486 − 243) − (−9 + 54 − 81)','                                 = 0 − (−36) = 36.')
w(722,'','Percentage error = |35 − 36| / 36 × 100% ≈ 2.8%.')
page(6)
w(165,'15D','Rationalise the two denominators using their conjugates.','1/(2 + 3i) = (2 − 3i)/13','1/(3 − 2i) = (3 + 2i)/13','','2/z₁ = (2 − 3i + 3 + 2i)/13 = (5 − i)/13.','z₁ = 26/(5 − i)','    = 26(5 + i)/(25 + 1)','    = 5 + i.',dy=24)
w(584,'10C','The first term is 1, the ratio is ω and there are n terms.','Since ω ≠ 1, the denominator is non-zero.','S = (1 − ωⁿ)/(1 − ω) = (1 − 1)/(1 − ω) = 0.')
page(7)
w(140,'10C','A square root is non-negative, so x ≥ 0.','Square both sides to get x² = x + 6.','(x − 3)(x + 2) = 0. Reject x = −2.','Check x = 3 in the original equation. √(3 + 6) = 3, so x = 3.')
w(396,'5B','Write the square root as (x + 6) raised to the power ½.','dy/dx = 1 − 1/(2√(x + 6)), for x > −6.')
w(578,'10C','Set the derivative equal to zero.','2√(x + 6) = 1, so x + 6 = 1/4 and x = −23/4.','y = −23/4 − ½ = −25/4.','The derivative changes from negative to positive.','The turning point is a minimum at (−23/4, −25/4).')
page(8)
w(166,'10C','The monthly multiplier is 1 + 0.0035 = 1.0035.','Annual multiplier = 1.0035¹² ≈ 1.042818.','APR = (1.0035¹² − 1) × 100% ≈ 4.28%.')
w(395,'','Let i be the monthly rate as a decimal.','(1 + i)¹² = 1.045','i = 1.045^(1/12) − 1 ≈ 0.00367481.','The monthly rate is 0.367% to three significant figures.')
page(9)
w(156,'15C','There are 10 × 12 = 120 end-of-month payments.','Let R be the payment and let v = 1/1.0035.','Discount the repayments to the date of the loan.','','80 000 = R(v + v² + … + v¹²⁰)','           = Rv(1 − v¹²⁰)/(1 − v)','           = R(1 − v¹²⁰)/0.0035.','','R = 80 000 × 0.0035 / (1 − v¹²⁰) ≈ 817.587.','The monthly repayment is €818 to the nearest euro.',dy=23)
page(10)
w(414,'5B','At touchdown O(0, 0), f(0) = 0. Since f(0) = d, we get d = 0.')
w(533,'5B','Substitute P(−5, 0.15) into the cubic.','0.15 = 0.0024(−5)³ + 0.018(−5)² − 5c','0.15 = −0.30 + 0.45 − 5c. Hence c = 0.')
w(699,'10C','f′(x) = 0.0072x² + 0.036x.','f′(−4) = 0.0072(16) − 0.144 = −0.0288.')
page(11)
w(116,'5B','The tangent slopes down. Use its absolute slope for the angle below','the horizontal. θ = tan⁻¹(0.0288) ≈ 1.65°, or 2° to the nearest degree.')
w(251,'10D','f″(x) = 0.0144x + 0.036 = 0.0144(x + 2.5).','It changes from negative to positive at x = −2.5.','f(−2.5) = 0.0024(−2.5)³ + 0.018(−2.5)² = 0.075.','Hence the point of inflection is (−2.5, 0.075).')
w(458,'5C','f(−x − 5) = −0.0024(x + 5)³ + 0.018(x + 5)²','             = −0.0024(x³ + 15x² + 75x + 125)','                + 0.018(x² + 10x + 25)','             = −0.0024x³ − 0.018x² + 0.15','             = −y + 0.15. Hence the given point lies on the curve.')
w(708,'10C','The centre of symmetry is the midpoint of the point and its image.','Image = 2(−2.5, 0.075) − (−x − 5, −y + 0.15) = (x, y).',z=11)
page(12)
mark(195,'5B')
for x,t in zip((213,325,383,443,502),('4','12','16','20','24')): put(x,199,t)
mark(280,'5B')
line((127,434),(467,264))
for t in range(7): dot(127+56.69*t,434-28.35*t)
w(534,'5B','The gradient is 4 × 10⁶ cm³ per minute and the initial volume is zero.','V(t) = 4 × 10⁶ t cm³.')
w(656,'5B','Thickness = 1 mm = 0.1 cm.','V = base area × thickness = 0.1πr² cm³.')
page(13)
w(114,'10D','Differentiate V = 0.1πr² with respect to time.','dV/dt = 0.2πr dr/dt.','When r = 50 m = 5000 cm,','dr/dt = (4 × 10⁶)/(0.2π × 5000)','        = 4000/π ≈ 1273.24 cm per minute.')
w(353,'10C','Since V = 0.1A, we have A = 10V.','dA/dt = 10 dV/dt = 10 × 4 × 10⁶ = 4 × 10⁷ cm² per minute.','This is independent of t, so the rate is constant.')
w(614,'10C','At land, r = 1 km = 100 000 cm.','Area = π(100 000)² = π × 10¹⁰ cm².','Time = π × 10¹⁰ / (4 × 10⁷) = 250π minutes.','250π/60 ≈ 13.09 hours, so the answer is 13 hours.')
page(14)
w(255,'10C','Use radians. f(76) = 12.25 + 4.75 sin(152π/365) ≈ 16.8373 hours.','0.8373 × 60 ≈ 50.24 minutes.','The day lasts about 16 hours 50 minutes.')
w(487,'10C','12.25 + 4.75 sin(2πt/365) = 15.','sin(2πt/365) = 2.75/4.75.','One solution is t = [365/(2π)] sin⁻¹(2.75/4.75) ≈ 35.87.','Counting 36 days from 21 March gives 26 April.')
w(776,'10B','f′(t) = (9.5π/365) cos(2πt/365).')
page(15)
w(115,'10D','Since sin(2πt/365) ≤ 1, the maximum occurs when the sine is 1.','This happens when 2πt/365 = π/2, i.e. t = 91.25.','The longest day is 12.25 + 4.75 = 17 hours.')
w(486,'10D','Let b = 2π/365. Integrate over the 184 days and divide by 184.','An antiderivative is F(t) = 12.25t − (4.75/b) cos(bt).','','Average = [F(184) − F(0)] / 184','           = 12.25 + 4.75[1 − cos(184b)] / (184b)','           ≈ 15.24879 hours.','','0.24879 × 60 ≈ 14.93 minutes.','The average is 15 hours 15 minutes.',dy=22)
save()

paper(2015,2)
page(3)
mark(233,'10C')
for i in range(1,7):
    for j in range(1,7):
        if (i,j) not in [(1,2),(5,6)]:
            put(129+57*j,251.5+20.4*i,'W' if i+j>=9 else 'L',11)
w(436,'10C','There are 10 winning cells among 36 equally likely outcomes. P(W) = 5/18.',z=11)
w(518,'','By independence, P(three losses) = (13/18)³ ≈ 0.3767.')
w(606,'5C','There must be exactly two wins in the first nine throws, then a win.','There are 9 × 8 / 2 = 36 ways to position the first two wins.','P(third win on throw 10) = 36(5/18)²(13/18)⁷ × (5/18)','                                 ≈ 0.0791.')
page(4)
w(171,'10C','Standard error = 20.73/√100 = 2.073.','95% confidence interval = 90.45 ± 1.96 × 2.073','                                = 90.45 ± 4.06308.','The interval is approximately €86.39 to €94.51.')
w(368,'10D','H₀: μ = €94.     H₁: μ ≠ €94.','Two-sided test statistic z = (90.45 − 94)/2.073 ≈ −1.71.','At 5% significance, the critical values are −1.96 and 1.96.','Since |−1.71| < 1.96, we do not reject H₀.','The sample gives insufficient evidence that the mean differs from €94.')
w(633,'5C','2P(Z ≤ −1.71) ≈ 2(1 − 0.9564) = 0.0872.',x=176)
w(714,'','If the true mean were €94, the chance of a sample mean at least €3.55','away from €94 in either direction would be about 8.7%.',z=11)
page(5)
w(147,'10D','The first line has slope 3/4. The perpendicular slope is −4/3.','(t + 1)/(7 − 4) = −4/3  ⇒  t + 1 = −4.','Hence t = −5.')
w(293,'10C','Use the perpendicular distance from a point to a line.','d₁ = |3(10) − 4k − 12| / √(3² + 4²) = |18 − 4k|/5.')
w(449,'5D','On either angle bisector the perpendicular distances are equal.','|18 − 4k|/5 = |50 + 12k − 20|/13.','13(18 − 4k) = ±5(30 + 12k).','','Case 1. 234 − 52k = 150 + 60k, giving 112k = 84 and k = 3/4.','Case 2. 234 − 52k = −150 − 60k, giving 8k = −384 and k = −48.')
w(716,'','Take k = 3/4. Then d₁ = |18 − 3|/5 = 3.')
page(6)
mark(232,'5B')
put(164,159,'(1, −6)')
put(164,213,'√360 = 6√10')
w(315,'5C','Let S = (1, −6). The centres and B lie on one line.','K lies one third of the way from B to S.','K = (7, 12) + (1/3)(−6, −18) = (5, 6).')
w(481,'10C','The radius is 6√10 / 3 = 2√10.','(x − 5)² + (y − 6)² = (2√10)² = 40.')
w(646,'5C','Slope of KB = (12 − 6)/(7 − 5) = 3.','The tangent is perpendicular to KB, so its slope is −1/3.','y − 12 = −(x − 7)/3  ⇒  x + 3y − 43 = 0.')
page(7)
w(155,'15D','Where both sides are defined,','tan(A + B) = sin(A + B) / cos(A + B)','               = (sin A cos B + cos A sin B) / (cos A cos B − sin A sin B).','','Divide every term above and below by cos A cos B.','The numerator becomes tan A + tan B.','The denominator becomes 1 − tan A tan B.','','Therefore tan(A + B) = (tan A + tan B) / (1 − tan A tan B).',dy=23)
w(613,'10D','As 0° ≤ x ≤ 360°, we need 0° ≤ 3x ≤ 1080°.','In each revolution the sine is √3/2 at 60° and 120°.','3x = 60°, 120°, 420°, 480°, 780° or 840°.','Divide by 3.','x = 20°, 40°, 140°, 160°, 260° or 280°.')
page(8)
mark(172,'5C')
A=(255,238)
B=(159,452.5)
C=(489.5,450.5)
for u,v,opp in [(B,C,A),(A,B,C)]:
    mid=((u[0]+v[0])/2,(u[1]+v[1])/2)
    dx,dy=v[0]-u[0],v[1]-u[1]
    normal=(-dy/math.hypot(dx,dy),dx/math.hypot(dx,dy))
    for sign in (-1,1):
        cx,cy=mid[0]+sign*68*normal[0],mid[1]+sign*68*normal[1]
        for x,y in (u,v):
            angle=math.atan2(cy-y,cx-x)
            r=math.hypot(cx-x,cy-y)
            line(*[(x+r*math.cos(angle+t/100),y+r*math.sin(angle+t/100)) for t in range(-9,10)])
    line(*[(mid[0]+s*normal[0],mid[1]+s*normal[1]) for s in (-85,85)],dashes='[4 3] 0')
    dot(*mid)
    line(opp,mid)
dot(301.17,380.33)
put(309,375,'G')
w(590,'','For each of AB and BC, draw equal-radius arcs from the two ends.','Join the arc intersections. This perpendicular bisector locates the midpoint.','Join each midpoint to the opposite vertex. The medians meet at G,','the centroid.',z=11)
page(9)
mark(142,'5B')
for y in [135,190,245]: line((129,y),(465,y))
line((160,113),(230,267))
line((437,113),(353,267))
line((237,113),(153,267),dashes='[5 2] 0')
for x,y,t in [(152,130,'A'),(192,180,'B'),(226,240,'C'),(435,130,'D'),(403,185,'E'),(374,240,'F'),(232,130,'X'),(148,240,'Y')]:
    put(x,y,t)
w(299,'','AD, BE and CF are parallel, with AB = BC.',x=143)
w(339,'','DE = EF.',x=150)
w(390,'5B','Through B draw XY parallel to DF, meeting AD at X and CF at Y.',x=112,z=11)
w(466,'10C','In triangles ABX and CBY, AB = CB by assumption.','∠ABX = ∠CBY as vertically opposite angles.','∠BAX = ∠BCY as alternate angles on parallel lines.','Hence the triangles are congruent by ASA, so XB = BY.','','XDEB and BEFY are parallelograms. Thus DE = XB and EF = BY.','Therefore DE = EF.','','If AC and DF are parallel, the original strips are parallelograms,','so DE = AB = BC = EF directly.')
page(10)
scales['15C']=[0,5,12,15]
line((250.8,271.5),(448,343))
put(238,275,'T')
w(504,'15C','Both radii to the tangent are perpendicular to HK.','Draw BT parallel to HK. Then THKB is a rectangle.','AT = 4r − r = 3r and BT = 8r.','','Apply Pythagoras to triangle ATB.','(3r)² + (8r)² = (20√73)²','73r² = 400 × 73, so r² = 400.','Taking the positive radius gives r = 20 cm.')
page(11)
w(108,'15C','ABKH is a trapezium with parallel sides AH = 80 and BK = 20.','Their perpendicular separation is HK = 8 × 20 = 160.','Area = ½(80 + 20) × 160 = 8000 cm².')
w(376,'5C','tan ∠HAB = BT/AT = 8/3. By symmetry,','∠HAP = 2 tan⁻¹(8/3) ≈ 138.9°.')
w(496,'5D','Add the two trapezia and the two exposed circular sectors.','Using the angle from (i), their angles are 221.1° and 138.9°.','Area ≈ 2 × 8000 + π(80² × 221.1 + 20² × 138.9)/360','        ≈ 28 833.4 cm², giving 28 833 cm² with the rounded angle.','','Keeping the unrounded angle throughout gives 28 834 cm².','The one-unit difference is due to rounding in part (i).')
page(12)
w(218,'10C','0.7 × 0.8 × 0.8 = 0.448.',x=177)
w(353,'10C','0.3 × 0.4 × 0.6 = 0.072.',x=177)
w(506,'15D','The four mutually exclusive paths ending in S are','SSS      0.7 × 0.8 × 0.8 = 0.448','SUS      0.7 × 0.2 × 0.6 = 0.084','USS      0.3 × 0.6 × 0.8 = 0.144','UUS      0.3 × 0.4 × 0.6 = 0.072','','P(success on throw 3) = 0.448 + 0.084 + 0.144 + 0.072 = 0.748.')
page(13)
w(141,'5C','Condition on the outcome of throw n.','pₙ₊₁ = 0.8pₙ + 0.6(1 − pₙ)','        = 0.6 + 0.2pₙ.')
w(336,'10B','In the long run the two successive probabilities approach p.','p = 0.6 + 0.2p  ⇒  0.8p = 0.6.','Hence p = 0.6/0.8 = 0.75.')
w(532,'5C','Subtract the recurrence from the long-run equation.','aₙ₊₁ = p − pₙ₊₁ = (0.6 + 0.2p) − (0.6 + 0.2pₙ)','        = 0.2(p − pₙ) = 0.2aₙ.','As a₁ = 0.75 − 0.7 = 0.05 > 0, all the terms are positive.','The ratio aₙ₊₁ / aₙ = 0.2 = 1/5 is constant, so the sequence is geometric.')
page(14)
w(110,'5C','aₙ = 0.05(1/5)ⁿ⁻¹. This sequence is strictly decreasing.','a₆ = 0.05/3125 = 0.000016 > 0.00001.','a₇ = 0.05/15 625 = 0.0000032 < 0.00001.','The smallest n is 7.')
w(335,'5B','0.75',x=178)
w(427,'','The throws are dependent. The probability of success is 0.8 after a','success and 0.6 after a miss. Bernoulli trials must be independent.')
page(15)
line((486.5,189.5),(486.5,393),dashes='[5 2] 0')
w(200,'10C','Join Joan to the centre of the green.','This bisects the angle between the tangents.','The radius to a tangent is perpendicular to it.','sin(α/2) = 15/150 = 0.1.','α = 2 sin⁻¹(0.1) ≈ 11.5°.',x=106,z=11)
w(600,'10C','Use the cosine rule with the included angle at T.','AH² = 190² + 385² − 2 × 190 × 385 × cos 18°','       ≈ 45 185.43.','AH ≈ 212.57 m, or 213 m to the nearest metre.')
page(16)
w(276,'5B','At the moment the ball is struck, t = 0.','h(0) = −6(0)² + 22(0) + 8 = 8 m.')
w(445,'10C','At B the height above OB is zero.','−6t² + 22t + 8 = 0  ⇒  −2(3t + 1)(t − 4) = 0.','The flight lasts 4 seconds. Reject t = −1/3.','','OB = 38 × 4 = 152 m.','tan ∠OBK = 8/152 = 1/19.','The angle of elevation is tan⁻¹(1/19) ≈ 3.01°, or 3°.')
page(17)
w(225,'5B','tan θ = h/d = 1/2.','Hence d = 2h.','Also CD + h = 25.',x=101)
put(156,340,'2h')
put(156,361,'25 − h')
w(455,'5D','In right-angled triangle GDC, d² + CD² = GC².','(2h)² + (25 − h)² = 25²','4h² + 625 − 50h + h² = 625','5h(h − 10) = 0.','Since h is positive, h = 10 m.')
save()
