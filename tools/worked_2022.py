"""Write the HL 2022 solutions into the two verified originals. Uses PyMuPDF and DejaVu Sans."""
from pathlib import Path
import math
import os
import json
import fitz

ROOT = Path(__file__).resolve().parents[1]
YEAR = 2022
FONT = Path(os.getenv("DEJAVU_DIR", "/usr/share/fonts/truetype/dejavu")) / "DejaVuSans.ttf"
FACE = fitz.Font(fontfile=str(FONT))
BLUE = (.03, .23, .62)
GREEN = (.0, .39, .17)
# Layout coordinates in a scaled view of the SEC original, from the top left.
ZOOM = .53
SCALES = dict(zip("5A 5B 5C 10C 10D 15D 15E".split(), [
    "0 5", "0 2 5", "0 2 3 5", "0 3 7 10", "0 3 5 8 10", "0 4 8 12 15", "0 3 6 9 12 15"
]))


class Paper:
    def __init__(self, number):
        self.stem = f"{YEAR}-P{number}"
        self.doc = fitz.open(ROOT / ".source" / (self.stem + ".pdf"))
        self.points = 0
        self.number = number

    def write(self, n, x, y, text, size=6.7, color=BLUE, width=None):
        p = self.doc[n-1]
        width = width or (280-x)
        size = min(size, width / FACE.text_length(str(text), fontsize=1))
        assert size >= 4.1, (n, text, size)
        assert all(FACE.has_glyph(ord(c)) for c in str(text)), (n, text)
        p.insert_text((x/ZOOM, y/ZOOM), str(text), fontsize=size/ZOOM, color=color,
                      fontname="WCSans", fontfile=str(FONT))

    def work(self, n, y, part, scale, rows, x=51, gap=13, size=6.7, width=None):
        if scale:
            self.points += int(scale[:-1])
            self.write(n, 5, y, part, 4.9, GREEN, 34)
            self.write(n, 5, y+7, scale, 5.2, GREEN, 34)
            self.write(n, 5, y+14, SCALES[scale], 4.7, GREEN, 35)
        for i, row in enumerate(rows.split("|") if rows else []):
            self.write(n, x, y+i*gap, row, size, width=width)

    def line(self, n, pts, weight=1.6, dash=None):
        self.doc[n-1].draw_polyline([(x/ZOOM,y/ZOOM) for x,y in pts], color=BLUE, width=weight, dashes=dash)

    def dot(self, n, x, y, r=1.1):
        self.doc[n-1].draw_circle((x/ZOOM,y/ZOOM),r/ZOOM, color=BLUE, fill=BLUE, width=.5)

    def save(self):
        assert self.points == 380, (self.stem, self.points)
        dest = ROOT / "worked"
        dest.mkdir(exist_ok=True)
        qs = json.loads((ROOT / "data/questions.json").read_text())[f"{YEAR}-{self.number}"]
        self.doc.set_toc([[1, f"Q{q['number']} · {q['skill']}", q["exam"][0]] for q in qs])
        self.doc.set_metadata({"title":f"Higher Level Mathematics {YEAR} · Paper {self.number} · Worked solutions", "author":"Well Connected • Original examination and scales by the State Examinations Commission"})
        self.doc.subset_fonts()
        self.doc.save(dest / (self.stem + ".pdf"), garbage=4, deflate=True)
        self.doc.close()


def paper1():
    p = Paper(1)
    w, t = p.work, p.write
    w(4, 125, "(a)", "10C", "One real solution means a repeated root.|Set the discriminant equal to zero.|(−m)² − 4(3)(3) = 0|m² = 36|m = −6  or  m = 6")
    w(4, 258, "(b)", "5B", "Every real square is non-negative.|(2x + 3)² ≥ 0, so (2x + 3)² + 7 ≥ 7.|The left side can never be zero.")
    w(5, 58, "(c)(i)–(ii)", "15D", "Substitute x = −1.|3(−1)² + 2(−1) + 5 = 3 − 2 + 5 = 6 ≠ 0.|So −1 is not a root.")
    w(5, 172, "", "", "The remainder on division by x + 1 is f(−1).|From (i), f(−1) = 6.|Check by expanding the product below.|(x + 1)(3x − 1) + 6 = 3x² + 2x + 5|The quotient is 3x − 1 and the remainder is 6.")
    t(5,103,296,6)
    w(6, 79, "(a)", "5C", "Increase each power by one and divide by its new power.|∫ g(x) dx = (2/3)x³ + (5/2)x² + 6x + C")
    w(6, 284, "(b)(i)", "10D", "Region K runs from x = 0 to x = 2.|538 = ∫₀² (ax² + bx + c) dx|538 = [ax³/3 + bx²/2 + cx]₀²|538 = 8a/3 + 2b + 2c|Multiply both sides by 3/2.|4a + 3b + 3c = 807")
    w(7, 117, "(b)(ii)", "15D", "Subtract successive equations to eliminate c.|(2) − (1)     24a + 6b = 72|(3) − (2)     48a + 6b = −216|Subtract again to eliminate b.|24a = −288|a = −12|Substitute into 24a + 6b = 72.|−288 + 6b = 72,   so b = 60.|Use the first equation to find c.|4(−12) + 3(60) + 3c = 807|3c = 675,   so c = 225.", gap=15)
    for x,v in [(68,"−12"),(156,60),(246,225)]: t(7,x,333,v)
    w(8, 79, "(a)(i)", "5C", "iz = i(6 + 2i) = 6i + 2i² = −2 + 6i|z − iz = (6 + 2i) − (−2 + 6i)|           = 8 − 4i")
    w(8, 159, "(a)(ii)", "10D", "∣z∣² = 6² + 2² = 40|∣iz∣² = (−2)² + 6² = 40|∣z − iz∣² = 8² + (−4)² = 80|Both sides equal 80.")
    w(9, 60, "(a)(iii)", "5C", "The diameter is the distance from z to iz.|d² = 80 from part (ii).|r² = d²/4 = 20|Area = πr² = 20π square units.")
    w(9, 212, "(b)", "10D", "The point (√3, −1) is in quadrant IV.|r = √(3 + 1) = 2,    θ = −30°|By de Moivre’s theorem,|(√3 − i)⁹ = 2⁹[cos(−270°) + i sin(−270°)]|                = 512(0 + i) = 512i")
    t(9,119,368,0); t(9,207,368,512)
    w(10,109,"(a)","10C","Set n = 2 in the recurrence.|u₃ = √(u₂/u₁)|     = √(64/2)|     = √32 = √(2⁵)|     = 2⁵ᐟ²")
    w(11,107,"(b)(i)","10C","The middle term is the average of its neighbours.|5e⁻ᵏ + 5eᵏ = 2(13)|Let y = eᵏ. Then e⁻ᵏ = 1/y.|5/y + 5y = 26|Multiply by y, which is positive.|5y² − 26y + 5 = 0")
    w(11,254,"(b)(ii)","10D","(5y − 1)(y − 5) = 0|y = 1/5  or  y = 5|Since y = eᵏ, take the natural logarithm.|k = ln(1/5)  or  k = ln 5|k = −ln 5  or  k = ln 5")
    w(12,86,"(a)","5B","g(x) = x² − x⁻¹|g′(x) = 2x + x⁻²|          = 2x + 1/x²")
    w(12,190,"(b)(i)","15D","Divide by x + 1 to reduce the degree.|f(x) = (x + 1)(2x² − 23x + 63)|Split the middle term as −14x − 9x.|2x² − 23x + 63 = 2x(x − 7) − 9(x − 7)|                           = (2x − 9)(x − 7)|So (x + 1)(2x − 9)(x − 7) = 0.|Set each factor equal to zero.|x = −1,  x = 9/2  or  x = 7.")
    for x,v in [(104,"−1"),(159,"9/2"),(211,7)]: t(12,x,377,v)
    w(13,59,"(b)(ii)","10D","f′(x) = 6x² − 42x + 40|First locate the zeros of the derivative.|x = (42 ± √(42² − 4 × 6 × 40))/12|   = (42 ± √804)/12|The roots are 1.137… and 5.862… .|The parabola opens upwards, so f′(x) is negative|between the two roots.|To two decimal places,  1.14 < x < 5.86.")
    w(14,71,"(a)","15D","Start with the change in f over an interval h.|f(x + h) − f(x)|= 2(x + h)² + 4(x + h) − 2x² − 4x|= 2x² + 4xh + 2h² + 4x + 4h − 2x² − 4x|= h(4x + 2h + 4)|Divide by h before letting h approach 0.|f′(x) = lim  [f(x + h) − f(x)] / h|          h→0|         = lim  (4x + 2h + 4)|          h→0|         = 4x + 4")
    w(14,335,"(b)","10D","A = x(4x) = 4x²,   so dA/dx = 8x.|When 4x² = 225, the width x = 15/2 cm.|dA/dx = 8(15/2) = 60 cm² per cm.")
    w(15,201,"(c)","5C","Turning points of p|give zeros of p′ at|x = 1 and x = 3.|The maximum of p′|is 1 at x = 2.|p′(0) = −3.|By symmetry,|p′(4) = −3.",x=193,width=87)
    p.line(15,[(67.45+22.52*x,328.5-15*(1-(x-2)**2)) for x in [j/50 for j in range(201)]])
    w(16,161,"(a)–(b)","10D","h(4) = 2(4³) − 28.5(4²) + 105(4) + 70|       = 128 − 456 + 420 + 70|       = 162 BPM")
    w(16,239,"","","h′(x) = 3(2)x² − 2(28.5)x + 105|          = 6x² − 57x + 105")
    w(16,315,"(c)","5C","6(2²) − 57(2) + 105 = 24 − 114 + 105 = 15")
    w(16,369,"","","After two minutes, Hannah’s heart rate is increasing|at a rate of 15 beats per minute per minute.")
    w(17,186,"(d)","15D","Check both stationary points and both endpoints.|h′(x) = 6x² − 57x + 105 = 3(2x − 5)(x − 7)|h′(x) = 0  when x = 2.5 or x = 7.|h(0) = 70|h(2.5) = 2(2.5)³ − 28.5(2.5)² + 105(2.5) + 70|           = 185.625|h(7) = 94.5|h(8) = 110|The minimum is at the start and the maximum is|after two and a half minutes.",gap=15)
    t(17,107,371,70); t(17,234,371,185.625)
    w(18,77,"(e)","10C","The rate of decrease is greatest where h′ is least.|h′ is an upward-opening parabola.|At its minimum, h″(x) = 12x − 57 = 0.|x = 57/12 = 4.75 minutes|0.75 × 60 = 45 seconds|Time = 4 minutes 45 seconds.")
    w(18,251,"(f)(i)–(ii)","5C","b(x) = h(x) + 15|b′(x) = h′(x) because the constant differentiates to zero.")
    w(18,325,"","","k(x) = 0.9h(x)|k′(x) = 0.9h′(x)")
    w(19,128,"(g)","5B","Replace every x in h by 0.8x.|m(x) = 2(0.8x)³ − 28.5(0.8x)² + 105(0.8x) + 70|          = 2(0.512)x³ − 28.5(0.64)x² + 84x + 70|          = 1.024x³ − 18.24x² + 84x + 70")
    w(20,315,"(a)–(b)","15D","",x=48)
    for i,v in enumerate([12,42,102,132,102,42,12,42,102]):
        if i!=1:t(20,69.8+25.35*i-FACE.text_length(str(v),fontsize=6)/2,281,v,6)
    w(20,311,"","","Use radians. Each extra minute adds π/3 to the angle.|h(0) = 72 − 60 cos 0 = 12 m|h(2) = 72 − 60 cos(2π/3) = 102 m|After six minutes the heights repeat.")
    def wheel(x):
        return 52.3+27.05*x,162.6-.746*(72-60*math.cos(math.pi*x/3))
    p.line(21,[wheel(j/40) for j in range(321)])
    for i in range(9):p.dot(21,*wheel(i))
    w(21,215,"(c)","5C","Period = 2π/(π/3) = 6 minutes.|Minimum = 72 − 60 = 12.   Maximum = 72 + 60 = 132.")
    t(21,83,245,"6 min"); t(21,205,245,12); t(21,230,245,132)
    w(21,293,"(d)","10C","Each cycle is above 42 m from t = 1 to t = 5.|That gives 4 minutes in every 6.|50 = 8 × 6 + 2, so eight cycles give 32 minutes.|Both extra minutes can lie above 42 m.|Greatest time = 32 + 2 = 34 minutes.")
    w(22,99,"(e)","10D","72 − 60 cos(πt/3) = 110|cos(πt/3) = −38/60|First time = (3/π) cos⁻¹(−38/60) = 2.15494… min|The two times are symmetric about t = 3.|Second time = 6 − 2.15494…|                       = 3.85 minutes to two decimal places.")
    w(23,81,"(f)","10D","Average height = (1/8) ∫₀⁸ [72 − 60 cos(πt/3)] dt|= (1/8) [72t − (180/π) sin(πt/3)]₀⁸|= 72 − (180/8π) sin(8π/3)|= 72 − (180/8π)(√3/2)|≈ 65.8 m")
    w(24,128,"(a)","5B","15(0.6)²·⁵ = 4.182… mg|The amount remaining is 4.18 mg.")
    w(24,230,"(b)","10C","15(0.6)ᵗ = 1|(0.6)ᵗ = 1/15|t ln 0.6 = ln(1/15)|t = ln(1/15) / ln 0.6|   ≈ 5.3 days")
    w(25,89,"(c)","5A","Each day 60% of the previous amount remains.|The fourth injection adds 15 mg. The other three|have decayed for one, two and three days respectively,|so they contribute 15(0.6), 15(0.6)² and 15(0.6)³ mg.")
    w(25,197,"(d)","10C","There are 10 terms with a = 15 and r = 0.6.|S₁₀ = 15(1 − 0.6¹⁰)/(1 − 0.6)|        = 37.273… mg|        ≈ 37.27 mg")
    w(25,328,"(e)","5B","Since 0 < 0.6 < 1, the series converges.|S∞ = 15/(1 − 0.6) = 37.5 mg.")
    w(26,118,"(f)(i)","10C","A daily reduction of 15% leaves a factor of 0.85.|After n injections, the terms are|d + d(0.85) + … + d(0.85)ⁿ⁻¹.|Using the geometric sum,|Sₙ = d(1 − 0.85ⁿ)/(1 − 0.85)|     = d(1 − 0.85ⁿ)/(3/20)|     = 20d(1 − 0.85ⁿ)/3.")
    w(27,79,"(f)(ii)","5C","Set n = 7 and S₇ = 50.|20d(1 − 0.85⁷)/3 = 50|d = 150 / [20(1 − 0.85⁷)]|   = 11.03… mg|To the nearest milligram, d = 11 mg.")
    w(28,125,"(a)","5B","P(3) = 0.82 − 0.12 ln 4|        = 0.6536…|        ≈ 0.65")
    w(28,225,"(b)","10D","0.82 − 0.12 ln(t + 1) = 0.55|0.12 ln(t + 1) = 0.27|ln(t + 1) = 2.25|t + 1 = e²·²⁵|t = e²·²⁵ − 1 ≈ 8.49 hours")
    w(29,60,"(c)(i)–(ii)","10C","P′(t) = −0.12/(t + 1)|P′(1) = −0.12/2 = −0.06")
    w(29,158,"","","The proportion of digits recalled correctly decreases|as more time passes.")
    w(29,238,"(d)","10C","P′(t) = −0.12(t + 1)⁻¹|P″(t) = 0.12(t + 1)⁻² = 0.12/(t + 1)²|Both numerator and denominator are positive|throughout 0 ≤ t ≤ 12.|The graph is concave up everywhere on this interval.|There is no change in concavity, so no inflection point.")
    w(30,143,"(e)(i)","10C","A = B(t + 1)ᶜ|log₁₀ A = log₁₀ B + c log₁₀(t + 1)|c log₁₀(t + 1) = log₁₀ A − log₁₀ B|c = (log₁₀ A − log₁₀ B) / log₁₀(t + 1),   for t > 0.")
    w(30,297,"(e)(ii)","5C","Two years is 24 months.|c = (log₁₀ 80 − log₁₀ 47) / log₁₀ 25|   = 0.1652…|   ≈ 0.165")
    p.save()


def paper2():
    p = Paper(2)
    w, t = p.work, p.write
    w(4,198,"(a)(i)","5C","Age 23 or younger = 12 785 + 1353 = 14 138.|Postgraduates aged 24 or older = 8576 − 2922 = 5654.|Total postgraduates = 1353 + 5654 = 7007.")
    t(4,174,146,5654); t(4,232,146,7007); t(4,114,161,"14 138")
    w(4,295,"(a)(ii)","10D","P(O) = 8576/22 714,    P(U) = 15 707/22 714|P(O) × P(U) ≈ 0.2611|P(O ∩ U) = 2922/22 714 ≈ 0.1286|These probabilities are different.")
    t(4,86,362,"O and U are dependent.")
    w(5,73,"(b)","5C","The first person can be born on any day of the week.|The other two must each match that day.|P(all match) = 1 × (1/7) × (1/7) = 1/49.")
    w(5,225,"(c)","10D","Girls make up 3/5 of the original class.|Let g = 3k and b = 2k.|After the eight new students join,|(3k + 4)/(5k + 8) = 4/7.|21k + 28 = 20k + 32|k = 4|So b = 2(4) = 8 and g = 3(4) = 12.|Check after the change. 16/28 = 4/7.")
    t(5,99,382,8);t(5,218,382,12)
    w(6,80,"(a)","10C","C is four fifths of the way from A to B.|B − A = (−9, 7)|C = (8, −4) + (4/5)(−9, 7)|   = (8 − 36/5, −4 + 28/5)|   = (4/5, 8/5)")
    w(6,280,"(b)","5C","Use the point (q, r) and slope m.|y − r = m(x − q)|At the y-intercept, x = 0.|y − r = −mq|y = r − mq")
    t(6,84,377,0); t(6,106,377,"r − mq")
    w(7,87,"(c)","15D","Let m be the slope of j.|Choose one orientation for the angle of 30°.|tan 30° = (m + 2)/(1 − 2m)|1/√3 = (m + 2)/(1 − 2m)|1 − 2m = √3 m + 2√3|(2 + √3)m = 1 − 2√3|m = (1 − 2√3)/(2 + √3)|Multiply top and bottom by 2 − √3.|m = (1 − 2√3)(2 − √3)/(4 − 3)|m = 8 − 5√3",gap=16)
    w(8,88,"(a)","5C","Complete the squares.|(x − 1)² + (y + 4)² = 17 − k|The right side is the radius squared.|17 − k = (5√3)² = 75|k = −58")
    w(8,205,"(b)","10C","The centre is (5, −2).|Slope of radius = (−4 + 2)/(9 − 5) = −1/2|The tangent is perpendicular to the radius.|Its slope is the negative reciprocal of −1/2.|Slope of tangent = 2.")
    w(9,130,"(c)","15D","A circle touching both axes has its centre r units|from each. In quadrant IV the centre is (r, −r).|The point (1, −8) lies on both circles.|(1 − r)² + (−8 + r)² = r²|1 − 2r + r² + 64 − 16r + r² = r²|r² − 18r + 65 = 0|(r − 5)(r − 13) = 0|r = 5 or r = 13.|The two equations are|(x − 5)² + (y + 5)² = 25|and  (x − 13)² + (y + 13)² = 169.",gap=16)
    w(10,76,"(a)(i)","10C","Use the addition identity with the second angle −B.|tan(A − B) = tan(A + (−B))|= [tan A + tan(−B)] / [1 − tan A tan(−B)]|Since tan(−B) = −tan B,|tan(A − B) = (tan A − tan B)/(1 + tan A tan B).")
    w(10,252,"(a)(ii)","10C","15° = 60° − 45°|tan 15° = (tan 60° − tan 45°)/(1 + tan 60° tan 45°)|              = (√3 − 1)/(1 + √3)|              = (√3 − 1)/(√3 + 1)|Hence c = 3.")
    w(11,206,"(b)","10C","Write x for the length of each equal side.|Apply the cosine rule opposite the angle of 45°.|[10√(2 − √2)]² = x² + x² − 2x² cos 45°|100(2 − √2) = 2x² − √2 x²|100(2 − √2) = x²(2 − √2)|Divide by 2 − √2, which is positive.|x² = 100|Since x is a length, AC = 10.",gap=15)
    w(12,97,"(a)(i)–(ii)","10C","Sample proportion = 135/400 = 0.3375")
    w(12,168,"","","Margin of error = 1/√400 = 0.0500|95% interval = 0.3375 ± 0.0500|                       = [0.2875, 0.3875]")
    w(12,282,"(a)(iii)","5C","Use the sample proportion in the standard error.|SE = √[(0.3375)(0.6625)/400]|95% interval = 0.3375 ± 1.96 × SE|                       = 0.3375 ± 0.04633…|                       ≈ [0.2912, 0.3838]")
    w(13,141,"(b)","15D","H₀    μ = €20.79, where μ is the population mean monthly spend.")
    t(13,51,169,"H₁    μ ≠ €20.79. This is a two-tailed test.")
    w(13,207,"","","Standard error = 8.12/√500 ≈ 0.3631|z = (22.16 − 20.79)/(8.12/√500)|   ≈ 3.77|At 5% significance, the critical values are −1.96 and 1.96.")
    t(13,51,323,"Reject H₀. There is evidence that mean monthly spend changed.")
    t(13,51,361,"The test statistic, 3.77, is greater than 1.96.")
    w(14,101,"(a)","15D","")
    X,Y,Z=(95.082,163.2612),(220.056,139.0932),(177.0306,105.099)
    C=(161.108,169.477)
    for a,b,h in [(X,Z,22),(Z,Y,16)]:
        dx,dy=b[0]-a[0],b[1]-a[1]
        length=math.hypot(dx,dy)
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        def bp(u):
            return mid[0]+u*dy/length,mid[1]-u*dx/length
        p.line(14,[bp(h+8),C,bp(-math.dist(mid,C)-9)],1.2)
        for u in [-h,h]:
            q=bp(u)
            for origin in [a,b]:
                theta=math.atan2(q[1]-origin[1],q[0]-origin[0])
                rad=math.dist(q,origin)
                p.line(14,[(origin[0]+rad*math.cos(theta+i*.018),origin[1]+rad*math.sin(theta+i*.018)) for i in range(-8,9)],1.0)
    p.dot(14,*C);t(14,158,186,"C")
    w(14,210,"","","Construct the perpendicular bisectors of XZ and YZ.|Their intersection C is equidistant from X, Y and Z.")
    w(15,57,"(b)","10D","∠ADB = 90° because AB is a diameter.|Triangle ABD is isosceles, so ∠ABD = 45°.|∠ACD = ∠ABD = 45° as both stand on chord AD.|In triangle ACD, ∠ADC = 180° − 45° − 40° = 95°.")
    w(15,281,"(c)","5B","Assume that O is inside the triangle PQR.|Join O to P, Q and R. All three radii are equal.|∠PRO = ∠RPO and ∠ORQ = ∠OQR by isosceles triangles.|Thus ∠PRQ = ∠RPO + ∠OQR < ∠RPQ + ∠PQR.|This implies 2∠PRQ < 180°, so ∠PRQ < 90°.|This contradicts the given obtuse angle at R.|Therefore O cannot be inside the triangle.")
    w(16,123,"(a)","10C","Radius = 10/2 = 5 cm|Cylinder volume = πr²h|450π = 25πh|h = 18 cm")
    w(16,260,"(b)","10D","Volume of a cone = πr²h/3.|The height doubles and the radius|is multiplied by k.|Volume ratio = 2k²|150π/(12π) = 2k²|k² = 150/24 = 6.25|As k is positive, k = 2.5.")
    w(17,206,"(c)","10D","The sector uses 216/360 of a circle of radius 8 cm.|Arc length = (216/360) × 2π × 8 = 9.6π cm.|This arc becomes the circumference of the base.|2πr = 9.6π|r = 4.8 cm")
    t(17,98,332,"9.6π cm");t(17,222,332,"4.8 cm")
    w(18,64,"(d)(i)","5B","V = (4/3)πr³ = (4/3)π(2.7)³|   ≈ 82.448 cm³")
    w(18,203,"(d)(ii)","10D","Let r be the radius of the flat circular base.|πr² = 5.4,   so r² = 5.4/π.|Let x be the height of the sphere’s centre above the base.|By Pythagoras, x² + r² = 2.7².|x = √(2.7² − 5.4/π) = 2.360… cm|The total height is 2.7 + x = 5.060… cm.|To the nearest millimetre, the height is 5.1 cm.")
    w(19,221,"(e)","5C","EB = 15 cm since E is the midpoint of AB.|EC = √(15² + 30²) = 15√5 cm.|Triangles EOB and EBC share angle E and each has a right angle.|By similarity, EO/EB = EB/EC.|EO = 15²/(15√5) = 15/√5 = 3√5 cm.")
    w(20,265,"(a)(i)–(ii)","10C","")
    def scatter(x,y):
        return 96.1+2.443*x,357.55-1.747*y
    for x,y,label in [(30,40,"G"),(17,30,"H")]:
        xx,yy=scatter(x,y)
        p.dot(20,xx,yy,1.3)
        t(20,xx-7,yy-3,label)
    p.line(20,[scatter(0,11),scatter(59,70)],1.2)
    for x,y in [(20,31),(49,60)]:
        p.line(20,[scatter(0,y),scatter(x,y),scatter(x,0)],1,"[4 3]")
    w(21,101,"(a)(iii)–(iv)","5C","")
    t(21,193,108,"31");t(21,140,126,"49")
    p.line(21,[(198,180),(200,183),(204,176)])
    w(21,211,"","","K is within the observed range, so this is interpolation.|L requires extrapolation well beyond the data.|The trend might change outside the observed range.")
    w(21,300,"(a)(v), (b)","5B","Enter the eight paired observations in two calculator lists.|For city x and motorway y, use linear regression.|Σx = 172,   Σy = 257,   Σxy = 5722|Σx² = 3900,   Σy² = 8461|r = 0.9659… ≈ 0.966",gap=10)
    w(22,128,"","","The points follow a U-shaped curve. Falling and rising|trends balance out, giving little linear correlation.|A value near zero can occur for a strong curved relationship.")
    w(22,251,"(c)","10D","The total must be 13 × 52 = 676.|534 + S + M = 676,   so S + M = 142.|Six known scores are below 54, the seventh score.|Both missing scores must exceed 54 and be distinct.|The smallest possible score is 55.|The other would then be 142 − 55 = 87.|Both are allowed, so either can be S.")
    t(22,105,380,55); t(22,234,380,87)
    w(23,173,"(d)(i)","10C","Expected cost without replacement = 0.095 × €20 000|                                                                = €1900|Expected cost with replacement = €1450 + 0.005 × €20 000|                                                           = €1550|Expected saving = €1900 − €1550 = €350.")
    t(23,88,263,"Replace the head gasket now.")
    w(23,318,"(d)(ii)","10C","Use independence to multiply the three no-failure probabilities.|P(none) = (1 − 0.095)(1 − 0.041)(1 − 0.073)|P(at least one) = 1 − (0.905)(0.959)(0.927)|                         = 0.19547… ≈ 0.195")
    w(24,259,"(a)","10D","Area of Field 1 = ½ × 30 × 35 × sin 50°|                          = 402.17… m²|The fields have the same perpendicular height from C.|Their areas are in the same ratio as their bases.|Area of Field 2 = (10/30) × 402.17… ≈ 134 m².")
    t(24,102,370,"402 m²"); t(24,223,370,"134 m²")
    w(25,65,"(b)","10C","Use the cosine rule to find BC.|BC² = 35² + 30² − 2(35)(30) cos 50°|BC = √775.14… = 27.84… m|Perimeter = 30 + 35 + 27.84…|                   ≈ 93 m")
    w(26,202,"(c)(i)","5C","Distance from P₁ to O = 10/cos 45° = 10√2 km.|Convert to metres before dividing by 343.|Time = 10 000√2/343 = 41.23… s ≈ 41 s.")
    w(26,310,"(c)(ii)","10C","Using the 41 seconds from part (i),|the plane flies 255 × 41 = 10 455 m.|It is now 455 m beyond the vertical through O.|tan θ = 455/10 000|θ = tan⁻¹(0.0455) ≈ 2.6°")
    w(27,204,"(d)(i)","5B","Both sides measure the same time in seconds.|Sound travels √(100 + d²) km at 0.343 km/s|while the plane covers 2d km at 0.255 km/s.|Each time equals distance divided by speed.")
    w(27,289,"(d)(ii)","10D","√(100 + d²) = (686/255)d|Square both sides.|100 + d² = (686/255)²d²|d² = 100 / [(686/255)² − 1]|d = 4.00… km since distance is positive.|To one decimal place, d = 4.0 km.")
    w(28,110,"(a)(i)","10D","z = (240 − 225)/12 = 1.25|P(T > 240) = 1 − Φ(1.25)|                   = 1 − 0.8944 = 0.1056|So 10.56% of the runners took more than 240 s.")
    w(28,208,"(a)(ii)","5C","The fastest 20% have the shortest times.|Φ(z) = 0.20 gives z ≈ −0.84.|Time = 225 + 12(−0.84) = 214.92 s.|The qualifying time is about 215 seconds.")
    w(28,332,"(b)","5C","Three clean starts must precede the false start.|P = (0.95)³(0.05)|   = 0.04286875 ≈ 0.0429")
    w(29,84,"(c)","10D","Let X be the number of teams dropping the baton.|X follows a binomial distribution with n = 20 and p = 0.1.|P(X ≤ 2) = P(X = 0) + P(X = 1) + P(X = 2)|= 0.9²⁰ + 20(0.1)(0.9)¹⁹ + 190(0.1)²(0.9)¹⁸|= 0.12157… + 0.27017… + 0.28517…|= 0.67692… ≈ 0.6769")
    w(29,257,"(d)","5C","The possible pairs are (1, 100), (2, 99), …, (50, 51).|That gives 50 favourable unordered pairs.|Total pairs = 300 × 299 / 2 = 44 850.|Probability = 50/44 850 = 1/897.")
    w(30,204,"(e)","15E","In the Windy Marathon, 5264 runners finished ahead.|5264/6000 ≈ 0.8773, giving z ≈ 1.16 from the table.|Estimated time = 254 + 1.16 × 38 = 298.08 minutes.|Use the same time for the Sunny Marathon.|z = (298.08 − 247)/29 ≈ 1.76|Φ(1.76) ≈ 0.9608|Estimated position ≈ 0.9608 × 2000 = 1921.6.|She finished about 1922nd.",gap=16)
    p.save()


if __name__ == "__main__":
    paper1()
    paper2()
