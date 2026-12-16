"""Write both 2025 HL teaching editions on the unscaled SEC pages.

Run after the verified originals are in .source/. Uses PyMuPDF and ReportLab.
All positions are PDF points measured from the top left of each original page.
"""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path

import fitz
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
BLUE = (.045, .24, .50)
GREEN = (0, .40, .17)
GREY = (.25, .32, .37)
SCALES = {
    "5B": [0, 2, 5], "5C": [0, 2, 3, 5], "5D": [0, 2, 3, 4, 5],
    "10C": [0, 4, 6, 10], "15D": [0, 4, 7, 10, 15], "15C": [0, 4, 8, 15],
}


class Overlay:
    year = 2025

    def expected(self):
        return [30]*6 + [50]*4

    def __init__(self, number, doc):
        self.number = number
        self.doc = doc
        self.pdf = io.BytesIO()
        self.c = Canvas(self.pdf, pagesize=tuple(doc[0].rect)[2:], invariant=1)
        self.n = 1
        self.h = doc[0].rect.height
        self.questions = json.loads((ROOT / "data/questions.json").read_text(encoding="utf-8"))[f"{self.year}-{number}"]
        self.scales = dict(SCALES)
        # SEC uses different 10D bands on the two papers.
        self.scales["10D"] = [0, 2, 4, 6, 10] if number == 1 else [0, 3, 5, 7, 10]
        self.totals = [0] * len(self.questions)

    def text(self, x, y, s, size=12, bold=False, centre=False, colour=BLUE):
        font = "Strong" if bold else "Regular"
        w = pdfmetrics.stringWidth(s, font, size)
        if centre:
            x -= w / 2
        if colour == BLUE:
            assert x + w < 535, (self.number, self.n, x+w, s)
        if any(ord(ch) not in pdfmetrics.getFont(font).face.charWidths for ch in s):
            raise ValueError(f"Missing glyph in {s}")
        self.c.setFont(font, size)
        self.c.setFillColorRGB(*colour)
        self.c.drawString(x, self.h - y, s)

    def page(self, n):
        while self.n < n:
            self.c.showPage()
            self.n += 1
        self.q = max(q["number"] for q in self.questions if q["exam"][0] <= n)
        meta = self.questions[self.q-1]
        self.text(83, 25, f"Q{self.q}   ·   {meta['strand']}", 8.5, True, colour=GREY)
        self.text(83, 39, meta["skill"], min(8.3, 440 / pdfmetrics.stringWidth(meta["skill"],"Regular",1)), colour=GREY)
        self.text(557, 26, "Marks", 8, True, True, GREEN)

    def marks(self, y, scale, parts=""):
        self.totals[self.q-1] += self.scales[scale][-1]
        if parts:
            self.text(557, y-13, parts, 7.7, True, True, GREEN)
        self.text(557, y, scale, 8.7, True, True, GREEN)
        for i, v in enumerate(self.scales[scale]):
            self.text(557, y+13+11*i, str(v), 8.6, True, True, GREEN)

    def work(self, y, *lines, x=98, step=24, size=12.2):
        for line in lines:
            bold = line.startswith("*")
            line = line.lstrip("*")
            self.text(x, y, line, size if not bold else min(11.6, size), bold)
            y += step if line else step*.5

    def dot(self, x, y, radius=2.2):
        self.c.setFillColorRGB(*BLUE)
        self.c.circle(x, self.h-y, radius, stroke=0, fill=1)

    def path(self, pts, width=1.65, dashed=False):
        self.c.saveState()
        self.c.setStrokeColorRGB(*BLUE)
        self.c.setLineWidth(width)
        self.c.setLineJoin(1)
        if dashed:
            self.c.setDash(4, 3)
        p = self.c.beginPath()
        p.moveTo(pts[0][0], self.h-pts[0][1])
        for x,y in pts[1:]:
            p.lineTo(x, self.h-y)
        self.c.drawPath(p)
        self.c.restoreState()

    def finish(self, dest):
        assert self.totals == self.expected(), self.totals
        while self.n <= len(self.doc):
            self.c.showPage()
            self.n += 1
        self.c.save()
        with fitz.open(stream=self.pdf.getvalue(), filetype="pdf") as layer:
            for i,pg in enumerate(layer):
                if pg.get_text().strip() or pg.get_drawings():
                    self.doc[i].show_pdf_page(self.doc[i].rect, layer, i)
        self.doc.set_toc([[1, f"Q{q['number']} · {q['skill']}", q['exam'][0]] for q in self.questions])
        self.doc.set_metadata({
            "title": f"{self.year} Higher Level Mathematics · Paper {self.number} · Worked solutions and marks",
            "author": "Well Connected · Teaching edition. Original paper and marking scales by the SEC.",
        })
        dest.parent.mkdir(exist_ok=True, parents=True)
        self.doc.save(dest, garbage=4, deflate=True)


def first(a):
    page, m, w, t = a.page, a.marks, a.work, a.text
    page(4)
    m(225, "10D")
    w(229, "*Distance from 3 is at most 12.",
      "−12 ≤ x − 3 ≤ 12", "Add 3 to all three expressions.", "*−9 ≤ x ≤ 15", step=31)
    m(475, "10C")
    w(476, "*Multiply each term in the first bracket by the second bracket.",
      "4x(2x + 5√x − 7) − 10√x(2x + 5√x − 7)",
      "= 8x² + 20x√x − 28x − 20x√x − 50x + 70√x",
      "The x√x terms cancel and (√x)² = x.",
      "*8x² − 78x + 70√x", step=31)

    page(5)
    m(160, "10D")
    w(161, "*Match the coefficients using the known factor.",
      "4x³ − 12x² − 7x + 30 = (2x + 3)(2x² + bx + 10)",
      "The x² coefficient is 2b + 6, so 2b + 6 = −12.",
      "Hence b = −9. The x coefficient is 20 + 3(−9) = −7, as required.",
      "", "*Factor the quadratic and set each factor equal to zero.",
      "(2x + 3)(2x² − 9x + 10) = 0",
      "(2x + 3)(2x − 5)(x − 2) = 0",
      "2x + 3 = 0            or            2x − 5 = 0            or            x − 2 = 0", step=32)
    for x,s in [(170,"−3/2"),(300,"5/2"),(466,"2")]:
        t(x,555,s,12,True,True)

    page(6)
    m(171,"5C")
    w(172,"Differentiate sin(4x) using the chain rule. The inner derivative is 4.",
      "*f′(x) = 2x + 4 cos(4x)", step=32)
    m(367,"10D")
    w(368,"*Find the point and the gradient.",
      "f(0) = 6 + 0 + sin(0) = 6, so the point is (0, 6).",
      "f′(0) = 0 + 4 cos(0) = 4",
      "y − 6 = 4(x − 0)",
      "*4x − y + 6 = 0", step=33)

    page(7)
    m(178, "15D", "i–iii")
    w(231,"Second slope = (4 − 1)/1","= 3, which exceeds 2.","*3 < x < 4", x=95,step=20,size=10.6)
    for x,y in [(458.7,208.7),(374,237.0)]:
        a.path([(x,251),(x,y),(331.5,y)],1.2,True)
        a.dot(x,y)
    t(306,240,"1/3",9)
    w(358,"Read off g(3) = 1. Now use 1 as the input.",
      "*g(g(3)) = g(1) = 1/3",step=25)
    a.path([(213.1,711.4),(255.6,583.1),(382.8,540.6)])
    a.dot(255.6,583.1)
    t(235,562,"g⁻¹(x)",10.5,True)
    t(262,602,"(1, 3)",10)

    page(8)
    m(175,"5B")
    w(176,"*Chain rule", "Let u = 3x⁵ − 4. Then du/dx = 15x⁴.",
      "d(u²⁸)/du = 28u²⁷", "*f′(x) = 28(3x⁵ − 4)²⁷ × 15x⁴",step=31)
    m(466,"10D")
    w(467,"g(x) = 3(2x − 7)⁻¹",
      "g′(x) = −3(2x − 7)⁻² × 2",
      "         = −6/(2x − 7)²",
      "", "For x ≠ 3.5 the denominator is positive, so g′(x) < 0.",
      "The function decreases strictly on each interval of its domain.",
      "*There are no local maxima or minima.",step=30)

    page(9)
    m(217,"15D")
    w(219,"*Integrate first, then apply both limits.",
      "An antiderivative of e⁵ˣ is e⁵ˣ/5.",
      "(e⁵ᵏ − e⁰)/5 = 9",
      "e⁵ᵏ − 1 = 45",
      "e⁵ᵏ = 46","5k = ln 46","*k = (ln 46)/5",step=37)

    page(10)
    m(166,"5D")
    w(167,"*Multiply above and below by the conjugate.",
      "(2 + 3i)(4 + 5i) / [(4 − 5i)(4 + 5i)]",
      "= (8 + 10i + 12i + 15i²) / (16 + 25)",
      "*= −7/41 + (22/41)i",step=31)
    m(434,"10C")
    w(436,"*Evaluate the square in two ways.",
      "By de Moivre, (cos θ + i sin θ)² = cos 2θ + i sin 2θ.",
      "By expansion, (cos θ + i sin θ)²",
      "= cos² θ + 2i cos θ sin θ + i² sin² θ",
      "= (cos² θ − sin² θ) + i(2 sin θ cos θ).",
      "Equal complex numbers have equal real parts. Hence",
      "*cos 2θ = cos² θ − sin² θ.",step=30)

    page(11)
    m(172,"15D")
    w(173,"*Use polar form.",
      "−64i = 64(cos 270° + i sin 270°)",
      "If z = r(cos θ + i sin θ), then by de Moivre",
      "z⁶ = r⁶(cos 6θ + i sin 6θ).",
      "Therefore r⁶ = 64 and 6θ = 270° + 360°k, for integer k.",
      "Thus r = 2 and θ = 45° + 60°k.",
      "", "*Choose two opposite roots.",
      "For k = 0,   z = 2(cos 45° + i sin 45°) = √2 + i√2.",
      "For k = 3,   z = 2(cos 225° + i sin 225°) = −√2 − i√2.",step=33)
    t(243,646,"√2 + i√2",12,True,True)
    t(243,684,"−√2 − i√2",12,True,True)

    page(12)
    m(206,"10D")
    w(209,"*Complete the square inside the bracket.",
      "g(x) = 5(x² + 4x) − 12",
      "       = 5[(x + 2)² − 4] − 12",
      "       = 5(x + 2)² − 20 − 12",step=32)
    t(229,393,"5(x + 2)² − 32",12,True,True)
    m(544,"10C")
    w(545,"*Use the power law, then the product law.",
      "ln[(e³p)⁵] = 5 ln(e³p)",
      "              = 5(ln e³ + ln p)",
      "              = 5(3 + ln p)",
      "*15 + 5 ln p",step=32)

    page(13)
    m(196,"10D")
    w(197,"*At a point on the y-axis, x = 0.",
      "2(0) − y = 7, so y = −7.",
      "The point (0, −7) must also satisfy the second equation.",
      "n = 0² + (−7) + 2(−7)²",
      "   = −7 + 98",step=29)
    t(149,380,"91",12,True,True)

    page(14)
    m(197,"10D")
    w(198,"*Choose the term 3 from zero, one or two of the seven factors.",
      "The first three binomial coefficients are 1, 7 and 7 × 6/2 = 21.",
      "(2p)⁷ + 7(2p)⁶(3) + 21(2p)⁵(3²)",
      "= 128p⁷ + (7 × 64 × 3)p⁶ + (21 × 32 × 9)p⁵",
      "*128p⁷ + 1344p⁶ + 6048p⁵",step=34)

    page(15)
    m(180,"10D")
    w(181,"*One real solution means the discriminant is zero.",
      "(−4r)² − 4(6m)(54m) = 0",
      "16r² = 1296m²",
      "r² = 81m²",
      "*Since r and m are positive, r = 9m.",step=32)
    m(444,"10C")
    w(445,"6mx² − 4(9m)x + 54m = 0",
      "6m(x² − 6x + 9) = 0",
      "Divide by 6m, which is positive.",
      "(x − 3)² = 0",step=32)
    t(149,627,"3",12,True,True)

    page(16)
    m(457,"5B")
    t(368,377,"22",11.6,True,True)
    t(441,377,"28.2",11.6,True,True)
    w(479,"A(2) = S(2) − S(1)","       = 37.8 − 15.8","*= 22 cm",step=27)
    w(479,"A(3) = S(3) − S(2)","       = 66 − 37.8","*= 28.2 cm",x=326,step=27)
    m(652,"10D","ii–iii")
    w(652,"Common difference d = 22 − 15.8 = 6.2 cm.",
      "A(n) = 15.8 + (n − 1) × 6.2",
      "*A(n) = 6.2n + 9.6",step=29)

    page(17)
    w(106,"A(100) = 6.2(100) + 9.6","*A(100) = 629.6 cm",step=31)
    m(298,"5C")
    w(301,"S(n) = (n/2)[2a + (n − 1)d]",
      "       = (n/2)[2(15.8) + (n − 1)6.2]",
      "       = (n/2)(6.2n + 25.4)",
      "*S(n) = 3.1n² + 12.7n",step=29)
    m(543,"5D")
    w(543,"10 m = 1000 cm. Solve 3.1n² + 12.7n − 1000 = 0.",
      "n = [−12.7 ± √(12.7² + 4 × 3.1 × 1000)] / (2 × 3.1)",
      "The positive root is 16.0285….",
      "S(16) = 996.8 cm and S(17) = 1111.8 cm.",
      "*The first stage above 1000 cm is k = 17.",step=29)

    page(18)
    m(267,"10D","i–ii")
    w(282,"Common ratio r = 0.53/0.5 = 1.06.",
      "*O₃ has length 0.53 × 1.06 = 0.5618 cm.",step=26)
    w(403,"For a geometric sequence, Sₙ = a(rⁿ − 1)/(r − 1).",
      "Here a = 0.5 and r = 1.06.",
      "*Total length = 0.5(1.06ⁿ − 1)/0.06 cm.",step=29)
    m(572,"15C")
    w(573,"*Count orbitals before finding the sum.",
      "Each lap has 18 orbitals, so k laps contain 18k orbitals.",
      "Substitute n = 18k into the sum above.",
      "*Total length = 0.5(1.06¹⁸ᵏ − 1)/0.06 cm.",step=31)

    page(19)
    m(195,"5C")
    w(196,"After the 15% reduction, the price is €870 × 0.85 = €739.50.",
      "The next 10% comes off this reduced price.",
      "*Jacob pays €739.50 × 0.90 = €665.55.",step=32)
    m(452,"10D")
    w(454,"*Convert the dollars to euro by dividing by the rate.",
      "Expected cost = €(95/1.183) = €80.3043…",
      "Actual cost = €(95/1.183 + 1.02) = €81.3243…",
      "95/d = 95/1.183 + 1.02",
      "d = 95/(95/1.183 + 1.02) = 1.16816…",
      "*d = 1.168",step=32)

    page(20)
    m(228,"15D","c–d")
    w(231,"Time = distance ÷ speed.",
      "Kayak for 2/6 h, then run for 8/12 h.",
      "*Total time = 1/3 + 2/3 = 1 hour.",step=26)
    w(363,"|SF| = √(2² + 8²) = √68 km",
      "Time = (√68 / 6) × 60 = 82.462… minutes.",
      "*82 minutes",step=27)
    m(634,"5D")
    w(635,"Kayaking distance = √(x² + 4) km. Running distance = (8 − x) km.",
      "Divide each distance by its corresponding speed and add.",
      "*T(x) = √(x² + 4)/6 + (8 − x)/12 hours.",step=29)

    page(21)
    m(177,"5D")
    w(178,"x / [6√(x² + 4)] = 1/12",
      "Multiply both sides by 12√(x² + 4).",
      "2x = √(x² + 4)",
      "4x² = x² + 4, so 3x² = 4.",
      "*Since x ≥ 0, x = 2/√3 ≈ 1.155 km.",step=33)
    m(595,"10C")
    t(246,593,"D",13,True)
    w(649,"There is just one turning point, a minimum. This leaves C and D.",
      "T(0) = 60 minutes and T(8) ≈ 82 minutes.",
      "*Only D has both a single minimum and T(0) < T(8).",step=24)

    page(22)
    m(256,"5C")
    w(257,"F(60) = 0.05(60²) − 8.5(60) + 800 = 470",
      "F(110) = 0.05(110²) − 8.5(110) + 800 = 470",
      "*Both speeds use 470 litres per 10 000 km.",step=32)
    m(453,"10D","ii–iii")
    w(457,"dF/dc = 2(0.05)c − 8.5 + 0",
      "*dF/dc = 0.1c − 8.5",step=31)

    page(23)
    w(204,"At t = 7, c = 78 + 9 ln(7²) = 113.026… km/h.",
      "dF/dc = 0.1(113.026…) − 8.5 = 2.8026…",
      "*dF/dc ≈ 2.8",step=32)
    m(421,"5B")
    w(423,"Since t > 0, ln(t²) = 2 ln t.",
      "c = 78 + 18 ln t",
      "*dc/dt = 0 + 18(1/t) = 18/t",step=29)
    m(607,"10D")
    w(609,"By the chain rule, dF/dt = (dF/dc)(dc/dt).",
      "At t = 7 this is approximately 2.8 × 18/7.",
      "*The rate is about 7.2 (litres per 10 000 km) per minute.",step=32)

    page(24)
    m(240,"10D","i–ii")
    for x,s in zip([219,304,389,432],["3.9","18.6","46.6","59.6"]):
        t(x,258,s,11,True,True)
    w(305,"v(1) = 8 exp(0.4) − 8 ≈ 3.9          v(3) = 8 exp(1.2) − 8 ≈ 18.6",
      "v(5) = −5² + 24(5) − 48.4 = 46.6",
      "v(6) = −6² + 24(6) − 48.4 = 59.6",step=30)
    def coord(z):
        v = 8*math.exp(.4*z)-8 if z <= 4 else -z*z+24*z-48.4
        return 192.95+28.345*z, 708.65-2.835*v
    a.path([coord(i/20) for i in range(161)])
    for i in range(9):
        a.dot(*coord(i))

    page(25)
    m(149,"10D")
    w(152,"*Divide the integral by the length of the time interval.",
      "Average speed = (1/4) ∫₄⁸ (−t² + 24t − 48.4) dt",
      "An antiderivative is F(t) = −t³/3 + 12t² − 48.4t.",
      "F(8) = −512/3 + 768 − 387.2 = 3152/15",
      "F(4) = −64/3 + 192 − 193.6 = −344/15",
      "Average speed = [3152/15 − (−344/15)] / 4",
      "                        = 58.2666… km/h",
      "*Average speed ≈ 58.3 km/h.",step=35)

    page(26)
    m(471,"5C")
    for x in range(-4,5):
        for y in range(-4,5):
            if abs(x)+abs(y)<=4 and (x+y)%2==0 and (x>0 or y<0):
                a.dot(295.1+16.99*x,541.9-16.99*y,3.15)

    page(27)
    m(117,"10D","b–c")
    w(120,"The maximum distance requires all 2000 steps in one direction.",
      "*(2000, 0),   (−2000, 0),   (0, 2000),   (0, −2000)",step=32)
    w(285,"Each step changes only one coordinate, by one unit.",
      "Reaching (4, 4) requires at least four steps right and four up.",
      "These eight steps also suffice.",
      "*The smallest possible n is 8.",step=32)

    page(28)
    m(127,"5B")
    w(138,"Subtract 1 to obtain 2n = t − 1. Then divide by 2.")
    t(163,172,"(t − 1)/2",11.6,True,True)
    m(368,"10C")
    w(370,"n + 1 = (t − 1)/2 + 1 = (t + 1)/2",
      "Also 2n + 1 = t.",
      "Q(n) = [(t + 1)/2]² / t²",
      "       = (t + 1)² / (4t²)",
      "*Q(n) = (t² + 2t + 1)/(4t²)",step=31)
    m(643,"5C")
    w(644,"Divide the numerator and denominator by t².",
      "Q(n) = (1 + 2/t + 1/t²)/4",
      "*As t → ∞, both fractions vanish. The limit is 1/4.",step=29)

    page(29)
    m(144,"15D","i–ii")
    t(234,156,"4",13,True,True)
    w(358,"*Base case",
      "H(1) = 4 and (1 + 1)² = 4, so the result holds for n = 1.",
      "", "*Inductive step",
      "Assume H(k) = (k + 1)² for some positive integer k.",
      "H(k + 1) = H(k) + 2k + 3                         by the recurrence",
      "             = (k + 1)² + 2k + 3                    by the assumption",
      "             = k² + 4k + 4",
      "             = (k + 2)² = [(k + 1) + 1]².",
      "The result for k therefore implies the result for k + 1.",
      "*By induction, H(n) = (n + 1)² for every positive integer n.",step=31)


def second(a):
    page,m,w,t = a.page,a.marks,a.work,a.text
    page(4)
    m(232,"5C")
    w(232,"*Substitute the point (p, 5) into the equation.",
      "3p − 2(5) + 28 = 0",
      "3p + 18 = 0, so 3p = −18.",step=32)
    t(151,360,"−6",12,True,True)
    m(502,"10D")
    w(502,"The slope of l is −1/3.",
      "For h, rearrange to y = (2/5)x + 2. Its slope is 2/5.",
      "For the acute angle θ,",
      "tan θ = |(m₂ − m₁)/(1 + m₁m₂)|",
      "         = |(2/5 + 1/3)/(1 − 2/15)| = (11/15)/(13/15) = 11/13.",
      "*θ = tan⁻¹(11/13) = 40.236…° ≈ 40°.",step=32)

    page(5)
    m(212,"15D")
    w(213,"*Use the slope to connect the intercepts.",
      "Slope = (0 − b)/(a − 0) = −b/a = −2/3, so b = 2a/3.",
      "Both intercepts therefore have the same sign.",
      "", "*Use the area to find both possibilities.",
      "½ |a| |b| = 12",
      "½ a(2a/3) = 12",
      "a² = 36, so a = 6 or a = −6.",
      "The corresponding values of b are 4 and −4.",
      "Substitute each value of b into y = −(2/3)x + b.",step=33)
    t(152,619,"y = −(2/3)x + 4",12,True)
    t(152,661,"y = −(2/3)x − 4",12,True)

    page(6)
    m(144,"5C")
    w(147,"Compare with (x − h)² + (y − k)² = r².",
      "h = 4, k = −2 and r = √45 = 3√5.",step=28)
    for x,s in [(165,"4"),(206,"−2"),(432,"3√5")]:
        t(x,218,s,12,True,True)
    m(314,"10D")
    w(316,"*A tangent is perpendicular to the radius at the point of contact.",
      "Slope of radius = [−5 − (−2)] / (−2 − 4)",
      "                         = (−3)/(−6) = 1/2",
      "Slope of tangent = −2.",
      "Use (−2, −5) in the point–slope equation.",
      "y + 5 = −2(x + 2)",
      "*y = −2x − 9",step=34)

    page(7)
    m(189,"15D")
    w(189,"*Complete the squares to find the centre and radius.",
      "(x + 14)² − 196 + (y − 23)² − 529 + k = 0",
      "(x + 14)² + (y − 23)² = 725 − k",
      "The centre is (−14, 23) and r² = 725 − k.",
      "", "*The distance from the centre to a tangent equals the radius.",
      "For the horizontal tangent y = k, that distance is |k − 23|.",
      "(k − 23)² = 725 − k",
      "k² − 46k + 529 = 725 − k",
      "k² − 45k − 196 = 0",
      "(k − 49)(k + 4) = 0",step=34)
    t(261,650,"49",12,True,True)
    t(363,650,"−4",12,True,True)

    page(8)
    m(450,"5B")
    w(453,"Count every region inside A once.",
      "*P(A) = (23 + 18 + 13 + 6)/240 = 60/240 = 1/4.",step=26)
    m(595,"5C")
    w(595,"Directly, P(A ∪ C) = (60 + 16 + 41)/240 = 117/240.",
      "P(C) = (13 + 6 + 16 + 41)/240 = 76/240.",
      "P(A ∩ C) = (13 + 6)/240 = 19/240.",
      "P(A) + P(C) − P(A ∩ C) = (60 + 76 − 19)/240 = 117/240.",
      "*The two sides agree.",step=27)

    page(9)
    m(101,"5D")
    t(163,96,"Yes",12,True)
    w(168,"P(A ∩ B) = (18 + 6)/240 = 1/10.",
      "P(B) = (18 + 6 + 56 + 16)/240 = 96/240 = 2/5.",
      "P(A)P(B) = (1/4)(2/5) = 1/10.",
      "*P(A ∩ B) = P(A)P(B), so the events are independent.",step=31)
    m(430,"15D")
    w(430,"*The two people are chosen without replacement.",
      "All three, then none gives (6/240)(67/239).",
      "None, then all three gives (67/240)(6/239).",
      "Add these mutually exclusive possibilities.",
      "*P = 2 × 6 × 67 / (240 × 239) = 67/4780.",step=28)

    page(10)
    m(212,"15D","i–ii")
    w(214,"The median is the mean of the sixth and seventh ages.",
      "*(x + 18)/2 = 17.5, so x + 18 = 35 and x = 17.",step=25)
    w(332,"The middle two of the upper six ages are 19 and 22.",
      "Q₃ = (19 + 22)/2 = 20.5",
      "*IQR = Q₃ − Q₁ = 20.5 − 13 = 7.5 years.",step=26)
    a.path([(271,532),(275,537),(283,525)],2.1)
    m(582,"5C")
    w(600,"The sum increases while the number of values remains 10.",
      "The mean therefore increases.",
      "The median depends only on the fifth and sixth ordered values.",
      "Increasing the tenth value leaves both unchanged.",
      "*Only the mean changes.",step=27)

    page(11)
    m(249,"10D")
    w(250,"*Use each interval midpoint to represent its class.",
      "Midpoints are 27, 33, 39, 45, 51 and 57 years.",
      "Total frequency = 4 + 5 + 9 + k + 4 + 2 = 24 + k.",
      "Weighted sum = 27(4) + 33(5) + 39(9) + 45k + 51(4) + 57(2)",
      "                      = 942 + 45k.",
      "(942 + 45k)/(24 + k) = 40.4",
      "942 + 45k = 969.6 + 40.4k",
      "4.6k = 27.6",
      "*k = 6",step=34)

    page(12)
    m(385,"15D")
    w(386,"*Match a side and its adjacent angles.",
      "|AC| = |BC| because C is the midpoint of [AB].",
      "∠DCA = ∠ECB because they are vertically opposite angles.",
      "∠DAC = ∠EBC because AD ∥ EB and AB is a transversal",
      "(alternate angles).",
      "The equal side lies between the two equal angles.",
      "*Therefore triangles ACD and BCE are congruent by ASA.",step=33)

    page(13)
    m(259,"5B")
    w(260,"|XQ′| = |XQ| + |QQ′| = 8 + 4 = 12 cm.",
      "*k = |XQ′| / |XQ| = 12/8 = 1.5",step=31)
    m(550,"10D")
    w(551,"|XP′| = 1.5 × 3 = 4.5 cm.",
      "|P′Q| = 8 − 4.5 = 3.5 cm and |PQ| = 8 − 3 = 5 cm.",
      "The shaded and original parallelograms have the same height.",
      "Their areas are therefore in the ratio of their bases.",
      "*Shaded area = (3.5/5) × 20 = 14 cm².",step=31)

    page(14)
    m(177,"5D")
    w(178,"*Start with one full turn.",
      "sin 30° = 1/2 and sin(180° − 30°) = 1/2.",
      "Hence A = 30° + 360°k or A = 150° + 360°k, for integer k.",
      "Taking k = −1, 0, 1 gives all six angles in the interval.",
      "*A = −330°, −210°, 30°, 150°, 390°, 510°.",step=34)
    m(659,"15D")
    w(665,"|sin x| repeats after π radians and takes all values from 0 to 1.",
      "Multiply by 4 and subtract 1 to get values from −1 to 3.",step=25)
    for x,s in [(171,"π"),(390,"−1"),(437,"3")]:
        t(x,729,s,12,True,True)

    page(15)
    m(289,"10D")
    w(290,"*Let B be the angle ∠CBA. Its opposite side has length 2.",
      "2² = 3² + 4² − 2(3)(4) cos B",
      "24 cos B = 9 + 16 − 4 = 21",
      "cos B = 21/24 = 7/8",
      "", "*Use a right triangle to find the tangent exactly.",
      "B is acute. Take the adjacent side as 7 and hypotenuse as 8.",
      "By Pythagoras, the opposite side has length √(8² − 7²) = √15.",
      "tan B = opposite / adjacent",step=34)
    t(185,723,"√15/7",11.6,True,True)

    page(16)
    m(481,"10D","i–ii")
    for x,u,v in [(290,"1","6.4"),(369,"10","64.3"),(449,"3","19.3")]:
        t(x,495,u,12,True,True)
        t(x,619,v,12,True,True)
    w(660,"The total measured length is 1 + 10 + 3 = 14 cm.",
      "Each centimetre represents 90/14 metres.",
      "Multiply 1, 10 and 3 by 90/14 before rounding.",step=26)

    page(17)
    m(344,"10C")
    w(345,"*Add the volumes of the hemisphere, cylinder and cone.",
      "(2/3)πx³ + πx²(7x) + (1/3)πx²(4x) = 6738",
      "(2/3 + 7 + 4/3)πx³ = 6738",
      "9πx³ = 6738",
      "x = ∛[6738/(9π)] = 6.1998… m",
      "Total length = x + 7x + 4x = 12x",
      "                   = 12 × 6.1998… m",step=35)
    t(214,696,"74.4 m",12,True,True)

    page(18)
    m(442,"10D","i–ii")
    w(445,"Centre (20, 0) and radius √178 give",
      "*(x − 20)² + y² = 178.",step=31)
    w(597,"Substitute x = 7 and y = 3.",
      "(7 − 20)² + 3² = (−13)² + 9 = 169 + 9 = 178.",
      "*The equation is satisfied, so (7, 3) lies on s.",step=30)

    page(19)
    m(105,"5C")
    w(105,"The base CD has length 3 − (−3) = 6 km.",
      "Its line is x = 7, so the distance from B to CD is 20 − 7 = 13 km.",
      "*Area of DBC = ½ × 6 × 13 = 39 km².",step=30)
    m(280,"5C")
    w(281,"Let M = (7, 0), the midpoint of [CD]. BM bisects ∠CBD.",
      "tan ∠CBM = 3/13",
      "*∠CBD = 2 tan⁻¹(3/13) = 25.989…° ≈ 26°.",step=31)
    m(511,"10D")
    w(511,"*Each segment is a sector less its triangle.",
      "Using 26° from (iv), sector CBD has area",
      "(26/360) × π × 178 = 40.3869… km².",
      "Segment at B has area 40.3869… − 39 = 1.3869… km².",
      "Segment at A has area 23.4837 − 21 = 2.4837 km².",
      "*Combined area ≈ 3.87 km² with the rounded angle.",
      "Keeping the unrounded angle throughout gives 3.85 km².",step=29)

    page(20)
    m(313,"10D")
    w(329,"The diagonal is twice OB.",
      "(2|OB|)² = 6² + 6² = 72",
      "|OB|² = 18",
      "*|OB| = 3√2 m",step=30,size=11.6)
    w(329,"OP is perpendicular to OB.",
      "|OP|² = |PB|² − |OB|²",
      "         = 11² − 18 = 103",
      "*|OP| = √103 m",x=322,step=30,size=11.6)
    m(574,"5C")
    w(575,"One face has area ½ |AP| |AB| sin ∠PAB.",
      "Area of one face ≈ ½ × 11 × 6 × sin 74.2° = 31.75… m².",
      "All four faces are congruent.",
      "*Total area ≈ 4 × 31.75… ≈ 127 m².",step=32)

    page(21)
    m(183,"5C")
    w(159,"*Use the length of a sloping edge as the compass radius.",
      "Swing equal arcs from the two ends of each free side.",step=22)
    # The given base measures 85.04 pt. Each sloping side represents 11 m.
    side = 85.04
    radius = side*11/6
    height = math.sqrt(radius**2 - (side/2)**2)
    tl,bl,br = (250.04,376.39),(250.04,461.43),(335.08,461.43)
    for p,q,tip in [(tl,bl,(tl[0]-height,tl[1]+side/2)),
                    (bl,br,(bl[0]+side/2,bl[1]+height))]:
        for x,y in (p,q):
            angle = math.atan2(tip[1]-y,tip[0]-x)
            a.path([(x+radius*math.cos(angle+i/100),y+radius*math.sin(angle+i/100))
                    for i in range(-19,20)],.8)
        a.path([p,tip,q])
        a.dot(*tip,1.75)

    page(22)
    m(242,"10C")
    w(242,"*Work out the correct angle first.",
      "tan A = 17.5/15",
      "A = tan⁻¹(17.5/15) = 49.3987…°",
      "Percentage error = |52 − 49.3987…| / 49.3987… × 100%",
      "*Percentage error ≈ 5.3%.",step=32)

    page(23)
    m(109,"10D")
    w(111,"The angle opposite x is 180° − 35° = 145°.",
      "The angle opposite 10 m is 180° − 145° − 22° = 13°.",
      "*Apply the sine rule.",
      "x / sin 145° = 10 / sin 13°",
      "x = 10 sin 145° / sin 13° = 25.4978… m",
      "*x ≈ 25.5 m",step=32)
    m(414,"10D")
    w(414,"*The angles are measured 1.25 m above ground.",
      "Let y be the height above that horizontal line.",
      "sin 22° = y / 25.5",
      "y = 25.5 sin 22° = 9.552… m",
      "h = 1.25 + 9.552…",
      "*h ≈ 10.8 m",step=32)

    page(24)
    m(389,"15D","i–ii")
    for x,y,s in [(146,515,"0.933"),(308,386,"0.99"),(308,446,"0.01"),
                  (308,563,"0.922"),(496,442,"0.0007"),(496,506,"0.0728"),(496,559,"0.8602")]:
        t(x,y,s,11.3,True,True)
    w(625,"*Multiply along each path. Round only the final products.",
      "0.067 × 0.01 = 0.00067 ≈ 0.0007",
      "0.933 × 0.078 = 0.072774 ≈ 0.0728",
      "0.933 × 0.922 = 0.860226 ≈ 0.8602",step=28)

    page(25)
    m(124,"10C","iii–iv")
    w(123,"Add the probabilities of the two paths ending in a positive test.",
      "*P(positive) = 0.0663 + 0.0728 = 0.1391.",step=32)
    w(273,"Of the positive results, take the fraction with diabetes.",
      "P(diabetes | positive) = P(diabetes and positive) / P(positive)",
      "                                 = 0.0663 / 0.1391",
      "*P(diabetes | positive) ≈ 0.4766.",step=28)
    m(491,"5D")
    w(492,"*Use the complement of at least two.",
      "Let X be the number with diabetes. Then X ~ Bin(5, 0.067).",
      "P(X ≥ 2) = 1 − P(X = 0) − P(X = 1)",
      "             = 1 − 0.933⁵ − 5(0.067)(0.933)⁴",
      "             = 0.0391716…",
      "*P(X ≥ 2) ≈ 0.0392.",step=32)

    page(26)
    m(140,"5B")
    w(139,"Order within A does not matter. Choose 10 of the 20 people.",
      "*C(20, 10) = 20!/(10! × 10!) = 184 756.",step=32)
    m(312,"5B")
    w(310,"List the 10 people in A in a fixed order.",
      "There are 10 choices of partner for the first, then 9, then 8, …",
      "*10 × 9 × ⋯ × 1 = 10! = 3 628 800 sets of pairs.",step=31)
    m(573,"10C")
    w(574,"*Keep the eight people in X in a fixed order.",
      "Arrange the 16 people in Y into eight successive pairs.",
      "The order within each pair does not matter. Divide by 2 eight times.",
      "Number = 16! / 2⁸ = 81 729 648 000",
      "*≈ 8.173 × 10¹⁰ sets of pairings.",step=30)

    page(27)
    m(303,"5D")
    for x,s in zip([178,238,296,356],["280","340","400","460"]):
        t(x,319,s,11.7,True,True)
    w(400,"The centre is 400 and each step is one standard deviation, 60.",
      "The central 68% lies between 400 − 60 and 400 + 60.",step=31)
    m(551,"10D")
    w(551,"*Standardise the score and take the upper tail.",
      "z = (420 − 400)/60 = 1/3 ≈ 0.33",
      "From the normal table, P(Z ≤ 0.33) = 0.6293.",
      "P(X > 420) ≈ 1 − 0.6293 = 0.3707",
      "*The required proportion is 0.37 to two decimal places.",step=30)

    page(28)
    m(299,"5D")
    w(300,"*For country X, use the standard error of the sample mean.",
      "SE = 66.2/√2161 ≈ 1.4241",
      "Margin of error = 1.96 × 66.2/√2161 ≈ 2.7912",
      "95% confidence interval = 387 ± 2.7912…",
      "*95% confidence interval ≈ [384.2, 389.8].",step=32)
    m(626,"10C","i–ii")
    w(626,"Under the null hypothesis, the population mean is 400.",
      "z = (sample mean − hypothesised mean) / standard error",
      "   = (403 − 400)/(70.6/√2724) = 2.21778…",
      "*z ≈ 2.22",step=28)

    page(29)
    w(134,"The alternative is two-sided. Include both tails.",
      "P(Z ≤ 2.22) = 0.9868",
      "p = 2 × P(Z ≥ 2.22)",
      "*p = 2(1 − 0.9868) = 0.0264.",step=29)
    w(298,"Since 0.0264 < 0.05, reject the null hypothesis.",
      "There is evidence that the mean score in country Y differs from 400.",step=24)
    m(457,"5B")
    w(478,"Split the list of students in Z into two groups according to",
      "whether or not they have a pet at home.",
      "Randomly select 1260 different students from each group.",
      "This matches the population split of 50% in each group.",step=27)
    w(646,"Pet ownership is unlikely to explain much variation in maths scores,",
      "so stratifying by it is unlikely to improve the estimate appreciably.",step=23)

    page(30)
    m(252,"15D")
    w(252,"The probabilities sum to 1, so 0.19 + p + 3r = 1 and p = 0.81 − 3r.",
      "Since p ≥ 0, the largest possible r is 0.27, when p = 0.",
      "E(X) = 0(0.19) + p + 2(2r) + 3r = p + 7r = 0.81 + 4r.",
      "This increases with r, so take r = 0.27.",
      "*Maximum expected mark = 0.81 + 4(0.27) = 1.89.",step=30)


def fonts(folder):
    for name,suffix in [("Regular",""),("Strong","-Bold")]:
        pdfmetrics.registerFont(TTFont(name, str(folder / f"DejaVuSans{suffix}.ttf")))


def build(year, editor, solutions):
    sources = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))
    for number,write in enumerate(solutions,1):
        key = f"{year}-P{number}"
        paper = ROOT / ".source" / f"{key}.pdf"
        if hashlib.sha256(paper.read_bytes()).hexdigest() != sources[key]["sha256"]:
            raise ValueError(f"{key} does not match the source edition")
        with fitz.open(paper) as doc:
            overlay = editor(number,doc)
            write(overlay)
            overlay.finish(ROOT / "worked" / f"{key}.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font-dir",type=Path,default=Path("/usr/share/fonts/truetype/dejavu"))
    fonts(parser.parse_args().font_dir)
    build(2025,Overlay,(first,second))
