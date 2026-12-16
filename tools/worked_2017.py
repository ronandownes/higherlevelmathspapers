"""Write the HL 2017 solutions into the two verified originals. Uses PyMuPDF and DejaVu Sans."""
from pathlib import Path
import math
import os
import json
import fitz

ROOT = Path(__file__).resolve().parents[1]
YEAR = 2017
FONT = Path(os.getenv("DEJAVU_DIR", "/usr/share/fonts/truetype/dejavu")) / "DejaVuSans.ttf"
FACE = fitz.Font(fontfile=str(FONT))
BLUE = (.03, .23, .62)
GREEN = (.0, .39, .17)
# Layout coordinates in a scaled view of the SEC original, from the top left.
ZOOM = .53
SCALES = {
    1: {"5B":"0 3 5","5C":"0 3 4 5","5D":"0 2 3 4 5","10B":"0 4 10",
        "10C":"0 5 8 10","10D":"0 4 7 8 10","15C":"0 5 10 15","15D":"0 5 8 12 15",
        "20C":"0 10 18 20","20D":"0 5 14 17 20"},
    2: {"5A":"0 5","5B":"0 3 5","5C":"0 2 4 5","5D":"0 2 3 4 5","10B":"0 5 10",
        "10C":"0 4 5 10","10D":"0 3 5 8 10","15C":"0 6 9 15","15D":"0 5 7 9 15"},
}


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
            self.write(n, 5, y+14, SCALES[self.number][scale], 4.7, GREEN, 35)
        for i, row in enumerate(rows.split("|") if rows else []):
            self.write(n, x, y+i*gap, row, size, width=width)

    def line(self, n, pts, weight=1.6, dash=None):
        self.doc[n-1].draw_polyline([(x/ZOOM,y/ZOOM) for x,y in pts], color=BLUE, width=weight, dashes=dash)

    def dot(self, n, x, y, r=1.1):
        self.doc[n-1].draw_circle((x/ZOOM,y/ZOOM),r/ZOOM, color=BLUE, fill=BLUE, width=.5)

    def save(self):
        assert self.points == 300, (self.stem, self.points)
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
    w(3,111,"(a)","5D","Factor out 2 from the quadratic and linear terms.|f(x) = 2[x² − (7/2)x] − 10|Half the x coefficient inside the brackets is −7/4.|f(x) = 2[(x − 7/4)² − 49/16] − 10|       = 2(x − 7/4)² − 49/8 − 80/8|       = 2(x − 7/4)² − 129/8")
    w(3,242,"(b)","10B","The square is least when x = 7/4.|Minimum point = (7/4, −129/8).")
    w(3,294,"(c)(i)","5B","The parabola opens upwards and its minimum lies below|the x-axis. It therefore crosses the axis twice.|Equivalently, the discriminant 49 + 80 = 129 is positive.")
    w(3,380,"(c)(ii)","5C","2(x − 7/4)² = 129/8|(x − 7/4)² = 129/16|x = 7/4 ± √(129/16)")
    w(4,78,"(a)","15D","∣z∣ = √(3 + 1) = 2 and arg z = 150° in quadrant II.|z = 2(cos 150° + i sin 150°)|By de Moivre’s theorem,|z⁴ = 16(cos 600° + i sin 600°)|    = 16(cos 240° + i sin 240°)|    = 16(−1/2 − i√3/2) = −8 − 8√3 i.")
    w(4,209,"(b)","10D","w = 3(cos 30° + i sin 30°)|To multiply in polar form, multiply the moduli and add the angles.|∣zw∣ = 2 × 3 = 6|arg(zw) = 150° + 30° = 180°|zw = 6(cos 180° + i sin 180°)|     = 6(−1 + 0i) = −6.",gap=16)
    w(5,79,"(a)","20D","Let f(x) = x²/3 − x + 3.|f(x + h) = (x + h)²/3 − (x + h) + 3|               = x²/3 + 2xh/3 + h²/3 − x − h + 3|Subtract the original value.|f(x + h) − f(x) = 2xh/3 + h²/3 − h|For h ≠ 0, divide through by h.|[f(x + h) − f(x)] / h = 2x/3 + h/3 − 1|Let h approach zero.|f′(x) = lim  (2x/3 + h/3 − 1) = 2x/3 − 1.|          h→0",gap=12)
    w(5,255,"(b)","5C","f(g(x)) = ln[3(x + 5)² + 2]|Let u = 3(x + 5)² + 2. Then u′ = 6(x + 5).|The derivative of ln u is u′/u.|d[f(g(x))]/dx = 6(x + 5) / [3(x + 5)² + 2]|When x = 1/4,  x + 5 = 21/4.|Derivative = 31.5 / 84.6875 = 504/1355 ≈ 0.372.")
    w(6,151,"(a)","15D","Daily factor r = 42.75/95 = 0.45.|At the reading on day n, the percentage is 95(0.45)ⁿ⁻¹.|95(0.45)ⁿ⁻¹ < 0.01|(n − 1) ln 0.45 < ln(0.01/95)|Since ln 0.45 is negative, division reverses the inequality.|n − 1 > ln(0.01/95) / ln 0.45 ≈ 11.47|The threshold is crossed at n ≈ 12.47, during the 12th interval.|Day 12 gives 0.01456%. Day 13 gives 0.00655%.|The first daily reading below 0.01% is on day 13,|twelve days after the initial reading.",gap=12)
    w(7,116,"(b)","10C","The first perimeter is 4 × 2 = 8 cm.|The second side is √(1² + 1²) = √2 cm.|Each side is scaled by r = √2/2.|Perimeters have the same common ratio.|Since 0 < r < 1, use the sum to infinity.|S∞ = 8/(1 − √2/2)|     = 8(1 + √2/2)/(1 − 1/2)|     = 16 + 8√2 cm.")
    w(8,80,"(a)","15C","f(−3) = 2(−3)³ + 5(−3)² − 4(−3) − 3|          = −54 + 45 + 12 − 3 = 0|So −3 is a root and x + 3 is a factor.|Divide by x + 3, or group terms as follows.|f(x) = 2x²(x + 3) − x(x + 3) − (x + 3)|       = (x + 3)(2x² − x − 1)|       = (x + 3)(2x + 1)(x − 1)|Set the remaining factors equal to zero.|2x + 1 = 0  or  x − 1 = 0|The other roots are −1/2 and 1.",gap=16)
    w(9,71,"(b)","5C","f′(x) = 6x² + 10x − 4 = 2(x + 2)(3x − 1)|Stationary points occur at x = −2 and x = 1/3.|f″(x) = 12x + 10|f″(−2) = −14 < 0, so f(−2) = 9 is a local maximum.|f″(1/3) = 14 > 0, so f(1/3) = −100/27 is a local minimum.")
    t(9,116,200,"(−2, 9)"); t(9,244,200,"(1/3, −100/27)",5.6)
    w(9,249,"(c)","5B","Adding a shifts both turning points vertically by a.|For one real root, both turning points must be strictly|above the x-axis or both strictly below it.|Minimum above zero gives −100/27 + a > 0.|Maximum below zero gives 9 + a < 0.|Hence a > 100/27  or  a < −9.|Equality gives a repeated root and another distinct root.")
    w(10,109,"(a)","15C","")
    def curve(x):
        return 96.6+151.4*x,305.6-75.5*math.exp(-x)
    p.line(10,[curve(i/100) for i in range(101)])
    for i in range(6):p.dot(10,*curve(i/5))
    t(10,252,279,"h(x)",6)
    w(10,359,"","","x               0         0.2        0.4        0.6        0.8        1.0|e⁻ˣ           1         0.82      0.67      0.55      0.45      0.37")
    w(11,68,"(b)","10C","The curves meet where eˣ = e⁻ˣ, which gives x = 0.|For x > 0, the upper curve is g(x) = eˣ.|Integrate the upper curve minus the lower curve.|Area = ∫₀⁰·⁷⁵ (eˣ − e⁻ˣ) dx|         = [eˣ + e⁻ˣ]₀⁰·⁷⁵|         = e⁰·⁷⁵ + e⁻⁰·⁷⁵ − (1 + 1)|         = 0.58936…|         ≈ 0.5894 square units.",gap=16)
    w(12,181,"(a)","10B","At the beginning of 2010, t = 0.|1 100 000 = S × e⁰ × 10⁶|S = 1.1")
    w(12,271,"(b)","10B","At the beginning of 2015, t = 5.|p(5) = 1.1e⁰·⁵ × 10⁶|        ≈ 1 813 593 people.")
    w(12,359,"(c)","5C","Change = p(6) − p(5)|              = 1.1(e⁰·⁶ − e⁰·⁵) × 10⁶|The population increases by about 190 737 people.")
    w(13,62,"(d)","15C","In 2011, t = 1. Work in millions.|3.709795 = 3.9eᵏ|k = ln(3.709795/3.9) = −0.0499999…|k ≈ −0.05 to two decimal places.")
    w(13,151,"(e)","5C","Equate the two populations in millions.|1.1e⁰·¹ᵗ = 3.9e⁻⁰·⁰⁵ᵗ|e⁰·¹⁵ᵗ = 39/11|t = ln(39/11) / 0.15 ≈ 8.44 years|This falls during 2018.")
    w(13,278,"(f)","5C","Integrate the population over 15 years and divide by 15.|Average in millions = (1/15) ∫₀¹⁵ 3.9e⁻⁰·⁰⁵ᵗ dt|= (1/15) [−78e⁻⁰·⁰⁵ᵗ]₀¹⁵|= (78/15)(1 − e⁻⁰·⁷⁵)|= 2.7436939… million|The predicted average population is 2 743 694.")
    w(14,68,"(g)","5C","Differentiate using the chain rule.|q′(t) = 3.9(−0.05)e⁻⁰·⁰⁵ᵗ × 10⁶|At the beginning of 2018, t = 8.|q′(8) = −195 000 e⁻⁰·⁴|        ≈ −130 712 people per year.|The population is falling by about 130 712 people per year.")
    w(15,124,"(a)","5C","Each payment A has a smaller present value the later it is due.|Discounting all t end-of-period payments gives|P = A/(1 + i) + A/(1 + i)² + … + A/(1 + i)ᵗ.|This is a geometric sum with ratio r = 1/(1 + i).|P = Ar(1 − rᵗ)/(1 − r)|   = (A/i)[1 − 1/(1 + i)ᵗ]|Multiply through by i(1 + i)ᵗ.|Pi(1 + i)ᵗ = A[(1 + i)ᵗ − 1]|Therefore A = P[i(1 + i)ᵗ / ((1 + i)ᵗ − 1)].",gap=16)
    w(16,71,"(b)(i)","10B","A = 0.025 × €5000 = €125 per month.")
    w(16,122,"(b)(ii)","10B","(1 + i)¹² = 1.2175,   so i = 1.2175¹ᐟ¹² − 1.|i ≈ 0.016535, giving 1.65% to three significant figures.",gap=12)
    w(16,232,"(b)(iii)","10C","")
    for row,entries in enumerate([["125","82.50"],["125","81.80","43.20","4914.30"],["125","81.09","43.91","4870.39"]]):
        for x,value in zip([110,158,210,262],entries):
            t(16,x-FACE.text_length(value,fontsize=6)/2,240.4+row*15.25,value,6)
    w(16,330,"(b)(iv)","5C","Use P = 5000, A = 125 and i = 0.0165.|125[(1.0165)ᵗ − 1] = 82.50(1.0165)ᵗ|42.50(1.0165)ᵗ = 125|t = ln(125/42.50) / ln(1.0165) = 65.92… months.|Repayment takes 66 months, or 5 years and 6 months.")
    w(17,134,"(b)(v)","10C","The weekly rate satisfies (1 + i)⁵² = 1.085.|i = 1.085¹ᐟ⁵² − 1 = 0.001570077…|Use P = 5000 and t = 156 weekly payments.|A = 5000i(1 + i)¹⁵⁶ / [(1 + i)¹⁵⁶ − 1]|Since (1 + i)¹⁵⁶ = 1.085³,|A = 5000i(1.085)³ / [(1.085)³ − 1]|   ≈ €36.16 per week.")
    w(17,311,"(b)(vi)","5B","Use the rounded payments from the previous parts.|Credit card total ≈ 66 × €125 = €8250.|Credit Union total ≈ 156 × €36.16 = €5640.96.|Estimated saving = €8250 − €5640.96 = €2609.04.")
    w(18,191,"(a)","20C","")
    ox,oy=73.55,256.65
    p.line(18,[(47,oy),(269,oy),(266,oy-1.6),(269,oy),(266,oy+1.6)],1.1)
    p.line(18,[(ox,260),(ox,163),(ox-1.6,166),(ox,163),(ox+1.6,166)],1.1)
    for i in range(0,23,2):
        xx=ox+i*7.45
        p.line(18,[(xx,oy-1.7),(xx,oy+1.7)],.85)
        t(18,xx-2.5,264,i,4.7)
    for i in range(1,7):
        yy=oy-15*i
        p.line(18,[(ox-1.7,yy),(ox+1.7,yy)],.85)
        t(18,66,yy+1.6,i,4.7)
    t(18,48,165,"f(t), m",5.2); t(18,251,264,"t, h",5.2)
    w(18,296,"","","The first high tide is at 02:00, where t = 0.|The vertical axis shows depth in metres.|One horizontal square represents one hour.|Two vertical squares represent one metre.|The next peak occurs 12 hours 34 minutes later.")
    w(19,58,"(b)(i)","10C","At high tide, a + b = 5.5.|At low tide, a − b = 1.7.|Adding gives 2a = 7.2, so a = 3.6.|Then b = 5.5 − 3.6 = 1.9.")
    w(19,170,"(b)(ii)","5C","The period is the time between high tides.|T = 12 + 34/60 hours|T = 2π/c, so c = 2π/(12 + 34/60).|c = 0.4999… ≈ 0.5 radians per hour.")
    w(19,287,"(c)","5C","Let u be the hours on either side of the afternoon high tide.|5.2 = 3.6 + 1.9 cos(0.5u)|cos(0.5u) = 1.6/1.9|u = 2 cos⁻¹(1.6/1.9) = 1.139… hours|That is about 1 hour 8 minutes before and after 14:34.|The two times are 13:26 and 15:42.")
    p.save()


def paper2():
    p = Paper(2)
    w, t = p.work, p.write
    w(3,121,"(a)","10C","The order is fixed. There are three answers and four misses.|P = (1/5)³(4/5)⁴ = 256/78 125 = 0.0032768.")
    w(3,182,"(b)","5D","Choose three of the first six days. Day seven must be a success.|P = 20(1/5)³(4/5)³(1/5) = 0.016384.")
    w(3,252,"(c)","5B","P(no answer in n days) = (4/5)ⁿ.|P(at least one answer) = 1 − (4/5)ⁿ.")
    w(3,321,"(d)","5C","1 − (4/5)ⁿ > 0.99|(4/5)ⁿ < 0.01|n ln(4/5) < ln(0.01)|Dividing by ln(4/5) reverses the inequality.|n > ln(0.01)/ln(4/5) = 20.637…|The least whole number is 21 days.")
    w(4,127,"(a)","5A","")
    t(4,161,136,"−0.957")
    w(4,178,"(b)","5C","")
    def scatter(x,y):
        return 98.1+(x-40)*1.878,245-3.013*y
    for x,y in [(40,21),(48,16),(56,18),(64,16),(88,13),(96,11),(112,9)]:
        p.dot(4,*scatter(x,y),1.25)
    p.line(4,[scatter(40,20),scatter(112,9.2)],1.35)
    w(4,302,"(c)","5B","For every 1 km/h increase in speed, the car is predicted|to travel 0.15 km less per litre of fuel, on average.|The negative sign tells us that fuel efficiency falls as speed rises.")
    w(5,105,"(d)(i)","5C","Time = distance / speed.|Mary takes 260/96 hours. Jane takes 260/112 hours.|Difference in minutes = 60 × (260/96 − 260/112)|                                      = 23.214… minutes.|Mary took about 23 minutes longer.")
    w(5,245,"(d)(ii)","5C","At 96 km/h, Mary travels 11 km per litre.|At 112 km/h, Jane travels 9 km per litre.|Extra fuel used by Jane = 260/9 − 260/11 litres.|The cost per litre is €1.329.|Extra cost = (260/9 − 260/11) × €1.329|                  ≈ €6.98.")
    w(6,115,"(a)","10C","G divides AP in the ratio 2 : 1.|G = (A + 2P)/3, so 2P = 3G − A.|2P = (2, 4) − (0, 6) = (2, −2)|P = (1, −1)",width=132)
    w(6,218,"(b)","5C","The centroid lies on the median, so P is the midpoint of BC.|B = 2P − C|   = (2, −2) − (4, 2)|   = (−2, −4)")
    w(6,305,"(c)","10C","Slope of AC = (2 − 6)/(4 − 0) = −1.|Slope of BC = (2 + 4)/(4 + 2) = 1.|Their product is −1, so AC is perpendicular to BC.|The altitudes from A and B therefore lie on AC and BC.|They meet at C. Hence C is the orthocentre.")
    w(7,84,"(a)","10D","Start with x² + y² + Dx + Ey + F = 0.|A(0, 0) gives F = 0.|Substitute B(6.5, 0).|6.5² + 6.5D = 0, so D = −6.5.|Substitute C(10, 7).|100 + 49 − 65 + 7E = 0|7E = −84, so E = −12.|The circle has equation x² + y² − 6.5x − 12y = 0.",gap=16)
    w(7,284,"(b)","15C","Slope of AC = 7/10.|Slope of BC = 7/(10 − 6.5) = 2.|Both rays point downwards to the left, so the angle is acute.|tan ∠BCA = (2 − 0.7)/(1 + 2 × 0.7)|                   = 13/24|∠BCA = tan⁻¹(13/24) ≈ 28.44°.")
    w(8,111,"(a)","10C","∠AEF = ∠DEA = 90°.|∠FAE + ∠EAD = 90°|because ABCD is a rectangle.|∠ADE + ∠EAD = 90° in triangle ADE.|Hence ∠FAE = ∠ADE, so the triangles are similar by AA.",gap=12)
    w(8,207,"(b)","5C","AF = √(12² + 5²) = 13 cm.|By similarity, AD/AF = AE/FE = 12/5.|AD = 13 × 12/5 = 31.2 cm.")
    w(8,283,"(c)","5C","AG = 12 + 27 = 39 cm.|The scale factor from AFE to AGB is AG/AF = 39/13 = 3.|AB = 3 × AE = 3 × 12 = 36 cm.")
    w(8,358,"(d)","5C","BG = 3 × 5 = 15 cm and ED = √(31.2² − 12²) = 28.8 cm.|Remove triangles ABG and AED from the rectangle.|Area = 31.2 × 36 − ½(36)(15) − ½(12)(28.8)|         = 1123.2 − 270 − 172.8 = 680.4 cm².",gap=11)
    w(9,120,"(a)","15C","The line of sight JH is tangent to the Earth at H.|Thus AH is perpendicular to JH.|AJ = 6371 + 0.214 = 6371.214 km.|By Pythagoras, JH² = AJ² − AH².|JH = √(6371.214² − 6371²) = 52.219… km.|The horizon is about 52 km away.",gap=12)
    w(9,298,"(b)","10C","The radius of the circle of latitude is the horizontal|component of the Earth’s radius.|r = 6371 cos 53° = 3834.1635… km|Circumference = 2πr = 2π(6371 cos 53°)|                          ≈ 24 091 km.")
    w(10,214,"(a)","10C","The cylinder has radius R and height 2R.|Cylinder volume = πR²(2R) = 2πR³.|Each cone has radius R and height R.|Volume of both cones = 2 × (1/3)πR²(R) = (2/3)πR³.|Empty space = 2πR³ − (2/3)πR³|                       = (4/3)πR³.|This is the volume of the sphere of radius R.",gap=12)
    w(11,165,"(b)(i)","10B","The surface is 12 − 6 = 6 cm below the centre.|AB² + 6² = 12² by Pythagoras.|AB = √108 = 6√3 cm.")
    w(11,261,"(b)(ii)","10C","The smaller cone above water has height 6 cm.|By similarity, CD/12 = 6/12.|CD = 6 cm.")
    w(11,340,"(b)(iii)","5C","Sphere surface area at water level = π(6√3)² = 108π cm².|The water in the cylinder forms a ring.|Its area is π(12² − 6²) = 108π cm².|Both water surfaces have the same area.",gap=12)
    w(12,86,"(c)","5C","The water in the sphere has the same volume as that|in the cylinder at depth 6 cm.|Volume of the cylinder up to this level = π(12²)(6) = 864π.|Volume of the cone below the surface|= volume of the full lower cone minus the dry tip|= (π/3)[12²(12) − 6²(6)] = 504π.|Volume of water = 864π − 504π = 360π cm³.",gap=16)
    w(12,338,"(a)(i)","10D","Standardise the weight of 50 kg.|z = (50 − 63.5)/10 = −1.35|P(X > 50) = P(Z > −1.35) = Φ(1.35) = 0.9115|So 91.15% weighed more than Mariska.")
    w(13,73,"(a)(ii)","5D","If 1.5% are heavier, 98.5% are lighter.|Φ(z) = 0.985 gives z ≈ 2.17.|Kamal’s weight = 63.5 + 2.17 × 10 = 85.2 kg.")
    w(13,210,"(a)(iii)","15D","Let μ be the mean weight in 2016, in kg.|H₀    μ = 63.5|H₁    μ ≠ 63.5|The standard error is 10/√150 = 0.8165… kg.|z = (62 − 63.5)/(10/√150) = −1.837…|For a two-tailed test at 5%, the critical values are ±1.96.|Since −1.96 < −1.837 < 1.96, do not reject H₀.|There is insufficient evidence at the 5% level to conclude|that the population mean weight changed from 2015 to 2016.",gap=16)
    w(14,202,"(b)(i)","15C","")
    def fraction(x,y,a):
        top,bot=a.split("/")
        for dy,txt in [(-1.3,top),(6.1,bot)]:
            t(14,x-FACE.text_length(txt,fontsize=5.8)/2,y+dy,txt,5.8)
        p.line(14,[(x-4.3,y),(x+4.3,y)],.85)
    for x,y,v in [(66,338.7,"2/3"),(148,267,"1/2"),(148,384,"3/4"),(221,230,"1/2"),(224,290,"4/5"),(210,314,"1/5"),(211,344,"4/5"),(217,406.5,"7/8")]:
        fraction(x,y,v)
    for i,v in enumerate(["1/12","1/12","1/30","2/15","1/30","2/15","1/16","7/16"]):
        fraction(274 if i<2 else 273,192.4+30.15*i,v)
    w(15,57,"(b)(ii)","10C","Add the four branches that end in L.|P(L) = 1/12 + 1/30 + 1/30 + 1/16|         = 51/240 = 17/80.")
    w(15,147,"(b)(iii)","5C","We know the student was late, so condition on L.|P(R ∩ L) = 1/12 + 1/30 = 7/60|P(R given L) = P(R ∩ L) / P(L)|                       = (7/60) / (17/80)|                       = 28/51.")
    w(16,235,"(a)","10B","In right triangle ECT, tan 60° = TE/CT.|Hence TE = CT tan 60° = √3 × CT.")
    w(16,310,"(b)","5C","In right triangle DCT, DT² = 15² + CT².|In right triangle DTE, TE/DT = tan 30° = 1/√3.|Therefore TE = √(225 + CT²) / √3|                         = √[(225 + CT²)/3].")
    w(17,63,"(c)","10C","Let x = CT. Equate the two expressions for TE.|√3 x = √[(225 + x²)/3]|3x² = (225 + x²)/3|8x² = 225|CT = √(225/8) ≈ 5.3 m.",gap=13)
    w(17,170,"(d)","10B","Use the unrounded value of CT.|TE = √3 × √(225/8) = 9.185… m ≈ 9.2 m.")
    w(17,244,"(e)","5C","At the limiting angle, the tip just reaches the bank.|TF = TE, so cos ∠FTC = CT/TE = 1/√3.|Maximum ∠FTC = cos⁻¹(1/√3) ≈ 54.7°.")
    w(17,344,"(f)","10C","The tree can reach the bank on either side of CT.|Favourable angle = 2 × cos⁻¹(1/√3).|Percentage = [2 × 54.7356… / 360] × 100%|                    ≈ 30.4%.")
    p.save()


if __name__ == "__main__":
    paper1()
    paper2()
