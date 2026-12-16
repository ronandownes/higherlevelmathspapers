"""Write both 2019 HL teaching editions on the unscaled SEC pages.

Uses the verified originals in .source and the renderer in worked_2025.py.
"""
import argparse
import math
from pathlib import Path

from worked_2025 import Overlay, fonts, build


class Edition(Overlay):
    year = 2019

    def expected(self):
        return [25]*6 + ([45, 50, 55] if self.number == 1 else [50, 45, 55])

    def __init__(self, number, doc):
        super().__init__(number, doc)
        self.scales.update({
            "10C": [0, 4, 7, 10], "10D": [0, 4, 5, 8, 10],
            "15C": [0, 5, 10, 15], "15D": [0, 4 if number == 1 else 5, 7, 11, 15],
        })


def first(a):
    page, m, w, t = a.page, a.marks, a.work, a.text
    page(4)
    m(208, "10D")
    w(208, "*Expand and collect like powers of x.",
      "(2x + 1)(x² + px + 4)",
      "= 2x³ + 2px² + 8x + x² + px + 4",
      "= 2x³ + (2p + 1)x² + (8 + p)x + 4",
      "", "The coefficient of x is twice the coefficient of x².",
      "8 + p = 2(2p + 1)",
      "8 + p = 4p + 2",
      "6 = 3p", "*p = 2", step=33)

    page(5)
    m(123, "15D")
    w(123, "The denominators rule out x = −1/2 and x = 1/3.",
      "*Multiply throughout by 5(2x + 1)(3x − 1).",
      "15(3x − 1) + 2(2x + 1)(3x − 1) = 10(2x + 1)",
      "45x − 15 + 12x² + 2x − 2 = 20x + 10",
      "12x² + 27x − 27 = 0",
      "", "*Divide by 3 and factorise.",
      "4x² + 9x − 9 = 0",
      "(x + 3)(4x − 3) = 0",
      "*x = −3    or    x = 3/4",
      "Both values are allowed.", step=32)

    page(6)
    m(421, "5C")
    a.path([(127.2,339.7), (439,183.8)])
    a.dot(155.6,325.5)
    a.dot(382.3,212.2)
    t(445,185,"g(x)",11,True)
    w(426, "g(0) = 1 and g(2) = 9.",
      "Draw the straight line through (0, 1) and (2, 9).")
    m(541, "5C")
    t(98,541,"f(1.9) = 3",12.2)
    t(157.5,536.5,"1.9",8.6)
    t(176,541,"≈ 8.0636",12.2)
    w(572, "g(1.9) = 4(1.9) + 1 = 8.6",
      "*8.0636 < 8.6, so f(1.9) < g(1.9).", step=31)

    page(7)
    m(115, "15D")
    w(115, "*Base case, n = 2",
      "3² = 9 and 4(2) + 1 = 9. Equality holds.",
      "", "*Induction hypothesis",
      "Assume 3ᵏ ≥ 4k + 1 for some integer k ≥ 2.",
      "", "*Prove the claim for k + 1.",
      "Multiply both sides of the hypothesis by 3.",
      "3ᵏ⁺¹ ≥ 3(4k + 1) = 12k + 3",
      "We need at least 4(k + 1) + 1 = 4k + 5.",
      "(12k + 3) − (4k + 5) = 8k − 2 ≥ 14 > 0",
      "Hence 3ᵏ⁺¹ ≥ 4(k + 1) + 1.",
      "", "*By induction, 3ⁿ ≥ 4n + 1 for every integer n ≥ 2.", step=33)

    page(8)
    m(131, "5B")
    w(131, "3xy − 9x + 4y − 12",
      "= 3x(y − 3) + 4(y − 3)",
      "*= (3x + 4)(y − 3)", step=32)
    m(325, "10D")
    w(325, "*Replace y in part (a) by ln x.",
      "The logarithm requires x > 0.",
      "g(x) = (3x + 4)(ln x − 3) = 0",
      "3x + 4 = 0    or    ln x − 3 = 0",
      "The first gives x = −4/3, outside the domain.",
      "The second gives ln x = 3.",
      "*x = e³", step=32)

    page(9)
    m(110, "10D")
    w(110, "*Use the product rule for 3x ln x.",
      "Its derivative is 3 ln x + 3x(1/x) = 3 ln x + 3.",
      "g′(x) = 3 ln x + 3 − 9 + 4/x",
      "         = 3 ln x − 6 + 4/x",
      "", "Substitute x = e and use ln e = 1.",
      "g′(e) = 3 − 6 + 4/e",
      "        = −1.52848…",
      "*g′(e) ≈ −1.53", step=33)

    page(10)
    m(130, "5C")
    w(130, "Integrate each power separately and include the constant C.",
      "*4x⁴/4 − 6x²/2 + 10x + C = x⁴ − 3x² + 10x + C", step=31)
    m(501, "10D")
    w(501, "f(x) = ∫(6x² − 54x + 109) dx",
      "       = 2x³ − 27x² + 109x + C",
      "", "*Use A(2, 0) to find the constant.",
      "0 = 2(2³) − 27(2²) + 109(2) + C",
      "0 = 16 − 108 + 218 + C = 126 + C",
      "C = −126", "*f(x) = 2x³ − 27x² + 109x − 126", step=30)

    page(11)
    m(107, "10D")
    w(107, "*Since f(2) = 0, divide by x − 2.",
      "2x³ − 27x² + 109x − 126",
      "= 2x²(x − 2) − 23x(x − 2) + 63(x − 2)",
      "= (x − 2)(2x² − 23x + 63)",
      "= (x − 2)(2x − 9)(x − 7)",
      "", "The remaining roots are 9/2 and 7.",
      "*B is to the left of C, so its x-coordinate is 9/2.", step=34)
    for x,s in [(161,"4.5"), (194,"0"), (360,"7"), (394,"0")]:
        t(x,458,s,12,True,True)

    page(12)
    m(154, "10C")
    w(154, "The coefficients are real, so 3 − 2i is also a root.",
      "z² + pz + q = (z − 3 − 2i)(z − 3 + 2i)",
      "                    = (z − 3)² − (2i)²",
      "                    = z² − 6z + 9 + 4",
      "                    = z² − 6z + 13",
      "*Matching coefficients gives p = −6 and q = 13.", step=34)
    m(496, "5C")
    w(496, "r = √(2² + (−2√3)²) = √16 = 4",
      "cos θ = 2/4 = 1/2 and sin θ = −2√3/4 = −√3/2.",
      "The point is in the fourth quadrant, with reference angle π/3.",
      "θ = 2π − π/3 = 5π/3",
      "", "*v = 4[cos(5π/3) + i sin(5π/3)]", step=34)

    page(13)
    m(124, "10C")
    w(124, "*Squaring doubles the angle and squares the modulus.",
      "Let w = ρ(cos φ + i sin φ).",
      "ρ² = 4, so ρ = 2.",
      "2φ = 5π/3 + 2kπ, so φ = 5π/6 + kπ.",
      "", "Take k = 0 and k = 1 for the two distinct roots.",
      "w₁ = 2[cos(5π/6) + i sin(5π/6)]",
      "     = 2(−√3/2 + i/2) = −√3 + i",
      "w₂ = 2[cos(11π/6) + i sin(11π/6)]",
      "     = 2(√3/2 − i/2) = √3 − i",
      "*w = −√3 + i    or    w = √3 − i", step=31)

    page(14)
    m(146, "10C")
    w(146, "√32 = 4√2 and √128 = 8√2.",
      "x − 4√2 = 8√2 − 5x",
      "6x = 12√2", "*x = 2√2", step=27)
    m(386, "5C")
    w(387, "Since k is positive,",
      "√(32k²) = 4k√2, etc.",
      "Add all four values.",
      "(4 + 5 + 8 + 7)k√2 / 4",
      "= 24k√2 / 4", "*= 6k√2", x=104, step=33, size=11.4)
    w(387, "Arrange in increasing order.",
      "4k√2, 5k√2, 7k√2, 8k√2",
      "Average the middle two.",
      "(5k√2 + 7k√2) / 2",
      "= 12k√2 / 2", "*= 6k√2", x=331, step=33, size=11.4)

    page(15)
    m(114, "10D")
    w(114, "*Suppose √2 is rational.",
      "Then √2 = p/q for positive integers p, q with no common factor",
      "greater than 1. We can always reduce a fraction to lowest terms.",
      "", "Squaring gives p² = 2q², so p² is even.",
      "An odd integer has an odd square, so p must be even.",
      "Write p = 2k for some integer k.",
      "", "Now (2k)² = 2q², so 4k² = 2q².",
      "Hence q² = 2k². The same argument shows that q is even.",
      "", "*This gives a contradiction.",
      "Both p and q have factor 2, although p/q was in lowest terms.",
      "*Therefore √2 is irrational.", step=34)

    page(16)
    m(568, "10C")
    for x,s in zip([361,432,503], ["4/27","8/81","16/243"]):
        t(x,578,s,11.3,True,True)
    w(630, "Twice as many gaps, each a third as long, give a ratio of 2/3.")

    page(17)
    m(142, "5C")
    w(142, "First term a = 1/3 and common ratio r = 2/3.",
      "Sₙ = a(1 − rⁿ)/(1 − r)",
      "     = (1/3)[1 − (2/3)ⁿ] / (1 − 2/3)",
      "*Sₙ = 1 − (2/3)ⁿ", step=28)
    m(335, "5C")
    w(335, "Since 0 < 2/3 < 1, (2/3)ⁿ tends to 0 as n increases.",
      "*Total length removed = 1 − 0 = 1 unit.", step=33)
    m(528, "10C")
    for x,s in zip([220,263,306,348,391,434], ["2/3","2/9","7/9","8/9","7/27","25/27"]):
        t(x,532,s,10.6,True,True)
    w(594, "Step 1 leaves A = 2/3. Each third at step 2 has length 1/9.",
      "B = 2/9,   C = 2/3 + 1/9 = 7/9,   D = 1 − 1/9 = 8/9.",
      "E = B + 1/27 = 7/27 and F = D + 1/27 = 25/27.", step=27)

    page(18)
    m(116, "5B")
    w(116, "1/3 − 1/9 + 1/27 − 1/81 = (27 − 9 + 3 − 1)/81 = 20/81.",
      "At step 4, the middle third of [18/81, 21/81] is removed.",
      "*20/81 is an endpoint of that gap. Endpoints are always kept.", step=27)
    m(285, "10C")
    w(285, "This geometric series has first term 1/3 and ratio −1/3.",
      "Since |−1/3| < 1, its sum is a/(1 − r).",
      "S = (1/3) / (1 + 1/3) = (1/3) / (4/3)",
      "*The point is 1/4.", step=28)

    page(19)
    m(239, "10C")
    w(239, "*Set the calculator to radians.",
      "r(20) = 22 500 cos(20π/26) + 37 500",
      "         = 22 500 cos(10π/13) + 37 500",
      "         = 20 658.508…",
      "*Weekly revenue ≈ €20,659.", step=34)
    m(524, "10D")
    w(524, "22 500 cos(πt/26) + 37 500 = 26 250",
      "cos(πt/26) = −11 250 / 22 500 = −1/2",
      "One year covers one full turn, from 0 to 2π.",
      "πt/26 = 2π/3    or    πt/26 = 4π/3",
      "Multiply each angle by 26/π.",
      "*t = 52/3 weeks    or    t = 104/3 weeks", step=31)

    page(20)
    m(119, "5C")
    w(119, "*Use the chain rule.",
      "Let u = πt/26, so du/dt = π/26.",
      "The derivative of cos u with respect to u is −sin u.",
      "r′(t) = 22 500(−sin u)(π/26) + 0",
      "*r′(t) = −(22 500π/26) sin(πt/26)", step=34)
    m(390, "10C")
    w(390, "At t = 30, the angle is 30π/26 = 15π/13.",
      "r′(30) = −(22 500π/26) sin(15π/13)",
      "          = −(22 500π/26)(−0.46472…)",
      "          = 1 263.436…",
      "", "The weekly revenue is changing by about €1,263 per week.",
      "*Since r′(30) > 0, the revenue is increasing.", step=35)

    page(21)
    m(131, "15D")
    w(131, "*Find the stationary points.",
      "r′(t) = −(22 500π/26) sin(πt/26) = 0",
      "sin(πt/26) = 0",
      "In the first year, πt/26 = 0, π or 2π.",
      "Thus t = 0, 26 or 52.",
      "", "*Use the second derivative.",
      "r″(t) = −22 500(π/26)² cos(πt/26)",
      "r″(26) = −22 500(π/26)² cos π",
      "          = 22 500(π/26)² > 0, so t = 26 gives a minimum.",
      "", "At t = 0 and 52 the revenue is €60,000.",
      "At t = 26 the revenue is 37 500 − 22 500 = €15,000.",
      "*The minimum occurs 26 weeks after the beginning of July.", step=34)

    page(22)
    m(377, "5C")
    w(377, "The base is a diameter of length 2x, and the two sides total 2y.",
      "The curved edge is half the circumference, so its length is πx.",
      "*P = 2x + 2y + πx", step=33)
    m(586, "5C")
    w(586, "12 = (2 + π)x + 2y",
      "2y = 12 − (2 + π)x",
      "*y = [12 − (2 + π)x] / 2",
      "The radius and height are non-negative, so (2 + π)x ≤ 12.",
      "*0 ≤ x ≤ 12/(2 + π)", step=29)

    page(23)
    m(100, "15D", "i–ii")
    for x,s in [(466,"6"), (514,"0")]:
        t(x,109,s,12,True,True)
    w(99, "At x = 0, y = 12/2 = 6.",
      "At x = 12/(2 + π), y = 0.", step=22, size=11.5)
    ends = [(211.4,209.6), (211.4+113.36*12/(2+math.pi),379.4)]
    a.path(ends)
    for pt in ends:
        a.dot(*pt)
    w(445, "Join the intercepts (0, 6) and (12/(2 + π), 0) ≈ (2.334, 0).")
    m(550, "5C")
    w(554, "Write the line as y = 6 − [(2 + π)/2]x.",
      "*Slope = −(2 + π)/2 ≈ −2.57", step=27)
    w(640, "For each 1 m increase in the radius, the rectangle must be",
      "about 2.57 m shorter to keep the perimeter at 12 m.", step=27)

    page(24)
    m(180, "5C")
    w(180, "*Rectangle plus semicircle",
      "a(x) = 2xy + πx²/2",
      "       = x[12 − (2 + π)x] + πx²/2",
      "       = 12x − 2x² − πx² + πx²/2",
      "       = 12x − 2x² − πx²/2",
      "*a(x) = [24x − (4 + π)x²] / 2", step=37)
    m(499, "5B")
    w(499, "a(x) = 12x − [(4 + π)/2]x²",
      "Differentiate with 4 + π treated as a constant.",
      "a′(x) = 12 − [(4 + π)/2](2x)",
      "*a′(x) = 12 − (4 + π)x", step=37)

    page(25)
    m(127, "15D")
    w(127, "*Set the derivative equal to zero.",
      "12 − (4 + π)x = 0",
      "x = 12/(4 + π), which lies inside the allowed interval.",
      "a″(x) = −(4 + π) < 0, so the stationary point is a maximum.",
      "", "*Use the fixed perimeter to find the height.",
      "At the maximum, 12 = (4 + π)x.",
      "2y = 12 − (2 + π)x",
      "     = (4 + π)x − (2 + π)x",
      "     = 2x",
      "", "*Hence y = x.",
      "The rectangle’s height equals the radius of the semicircle.", step=36)


def orthocentre(a):
    # Work in the original diagram's page coordinates.
    A, B, C = 268+364.5j, 517.6+247.5j, 94.25+164.9j

    def foot(x, y, z):
        return y + ((x-y)/(z-y)).real * (z-y)

    def xy(z):
        return z.real, z.imag

    def unit(z):
        return z / abs(z)

    f, g, h = foot(A,B,C), foot(C,A,B), foot(B,A,C)
    H = A + ((C-A)/(g-C)).imag / ((f-A)/(g-C)).imag * (f-A)
    for p in (g,h):
        start = A + 17*unit(p-A) if p == h else A
        a.path([xy(start),xy(p+15*unit(p-A))], 1, True)
    for p in (f,C,B):
        a.path([xy(p),xy(H+18*unit(H-p))], 1.15)
    for base,vertex,side in [(f,A,B),(g,C,A),(h,B,A)]:
        u, v = 10*unit(vertex-base), 10*unit(side-base)
        a.path([xy(base+u),xy(base+u+v),xy(base+v)], 1)
    a.dot(*xy(H), 2.8)
    a.text(H.real+21, H.imag+16, "H", 13, True)


def second(a):
    page, m, w, t = a.page, a.marks, a.work, a.text
    page(4)
    m(245, "10C")
    w(245, "*There are two possible orders, BG and GB.",
      "P(BG) = (12/20)(8/19) = 96/380",
      "P(GB) = (8/20)(12/19) = 96/380",
      "These events are mutually exclusive, so add the probabilities.",
      "*P(one of each) = 192/380 = 48/95", step=33)
    m(537, "10D")
    w(537, "*The required order is BBBG.",
      "After each boy is picked, there is one fewer boy available.",
      "All 8 girls are still available for the fourth selection.",
      "P(BBBG) = (12/20)(11/19)(10/18)(8/17)",
      "*               = 88/969", step=34)

    page(5)
    m(185, "5C")
    w(185, "Question 1 is compulsory, so choose 3 of the remaining 6 in A.",
      "Section A gives 6! / (3! × 3!) = 20 choices.",
      "Section B gives 8! / (4! × 4!) = 70 choices.",
      "Each choice in A can go with any choice in B.",
      "*Total = 20 × 70 = 1,400 combinations.", step=33)

    page(6)
    m(175, "10C")
    w(175, "*Find the slope.",
      "m = (0 − b)/(a − 0)",
      "    = −b/a",
      "Use the intercept (0, b).",
      "y − b = (−b/a)(x − 0)",
      "Multiply by a, giving ay − ab = −bx.",
      "Hence bx + ay = ab.",
      "Divide by ab, which is non-zero.",
      "*x/a + y/b = 1", step=33)
    m(568, "5B")
    w(568, "The point-slope equation is y − y₁ = m(x − x₁).",
      "Through (6, 0) this gives y − 0 = m(x − 6).",
      "*y = m(x − 6)", step=36)

    page(7)
    m(144, "10D")
    w(144, "*At P both equations must hold.",
      "Substitute y = m(x − 6) into the equation of k.",
      "4x + 3m(x − 6) = 25",
      "4x + 3mx − 18m = 25",
      "(4 + 3m)x = 25 + 18m",
      "x = (25 + 18m)/(4 + 3m)",
      "", "*Substitute back to obtain y.",
      "y = m[(25 + 18m)/(4 + 3m) − 6]",
      "   = m[25 + 18m − 6(4 + 3m)]/(4 + 3m)",
      "   = m/(4 + 3m)",
      "", "*P = ( (25 + 18m)/(4 + 3m),  m/(4 + 3m) )",
      "Here m ≠ −4/3 because the lines intersect.", step=38)

    page(8)
    m(152, "10C")
    w(152, "*Substitute the coordinates of the point into the circle.",
      "(−2 − 2)² + (k − 3)² = 65",
      "16 + (k − 3)² = 65",
      "(k − 3)² = 49",
      "Take both square roots.",
      "k − 3 = 7    or    k − 3 = −7",
      "*k = 10    or    k = −4", step=36)

    page(9)
    m(131, "15D")
    w(131, "*Let the radius be r.",
      "The circle touches both axes,",
      "so its centre is (r, r).",
      "The perpendicular distance",
      "to the tangent is also r.",
      "", "Use the distance from (r, r) to 3x − 4y + 6 = 0.",
      "r = |3r − 4r + 6| / √(3² + (−4)²)",
      "5r = |6 − r|",
      "", "6 − r = 5r    or    6 − r = −5r",
      "6 = 6r         or    6 = −4r",
      "r = 1           or    r = −3/2",
      "A radius must be positive, so take r = 1.",
      "", "Centre (1, 1), radius 1.",
      "*(x − 1)² + (y − 1)² = 1", step=35)

    page(10)
    m(135, "10C")
    w(135, "*Apply the cosine addition formula.",
      "cos 2θ = cos(θ + θ)",
      "            = cos θ cos θ − sin θ sin θ",
      "            = cos² θ − sin² θ",
      "            = (1 − sin² θ) − sin² θ",
      "*            = 1 − 2 sin² θ", step=31)

    page(11)
    m(113, "15D")
    w(113, "*Take a cube of side 1.",
      "The face diagonal is √(1² + 1²) = √2.",
      "By Pythagoras, a space diagonal",
      "has length √[(√2)² + 1²] = √3.",
      "", "Choose two adjacent vertices A and B.",
      "Let O be the centre of the cube, where the diagonals bisect",
      "each other. Then OA = OB = √3/2 and AB = 1.",
      "", "*Apply the cosine rule to triangle AOB.",
      "Let θ = ∠AOB.",
      "1² = (√3/2)² + (√3/2)² − 2(√3/2)(√3/2) cos θ",
      "1 = 3/2 − (3/2) cos θ",
      "(3/2) cos θ = 1/2",
      "*cos θ = 1/3",
      "The cosine is positive, so this is the acute angle.", step=34)

    page(12)
    m(182, "15D")
    orthocentre(a)
    w(555, "*H is the orthocentre.",
      "Draw the perpendicular from A to BC and extend it past A.",
      "Extend AB past A, then draw the perpendicular from C to AB.",
      "The two altitudes meet at H, outside this obtuse triangle.",
      "Check that the perpendicular from B to AC also passes through H.",
      step=33)

    page(13)
    m(391, "10D")
    w(391, "CD is half a diameter, so CD = OD = OC.",
      "Triangle OCD is equilateral, hence ∠ODC = 60°.",
      "Since CD is parallel to AB, alternate angles give ∠AOD = 60°.",
      "OA = OD, so ∠OAD = (180° − 60°)/2 = 60°.",
      "Thus ∠BAE = 60° because A, D and E are collinear.",
      "", "BE is a tangent at B, so the radius OB is perpendicular to BE.",
      "Hence ∠ABE = 90°.",
      "*∠BEA = 180° − 90° − 60° = 30°.", step=32)

    page(14)
    m(168, "10C")
    w(168, "*Find P(F) first.",
      "P(F) = 1/4 + 1/5 = 9/20.",
      "F and S are independent.",
      "P(F ∩ S) = P(F) × P(S)",
      "1/5 = (9/20) × P(S)",
      "P(S) = (1/5) × (20/9) = 4/9",
      "", "*Subtract the overlap to find the S-only region.",
      "x = 4/9 − 1/5 = (20 − 9)/45 = 11/45",
      "", "*All four regions must add to 1.",
      "y = 1 − 1/4 − 1/5 − 11/45",
      "   = (180 − 45 − 36 − 44)/180",
      "   = 55/180 = 11/36", step=37)
    t(165,750,"11/45",12,True,True)
    t(360,750,"11/36",12,True,True)

    page(15)
    m(256, "15D")
    w(256, "Let n be the number of German children. There are 2n Irish",
      "children and 10 Spanish children, giving 3n + 10 in total.",
      "", "P(German first) = n/(3n + 10)",
      "After that, 2n + 10 of the 3n + 9 remaining are non-German.",
      "[n/(3n + 10)] × [(2n + 10)/(3n + 9)] = 1/6",
      "6n(2n + 10) = (3n + 10)(3n + 9)",
      "12n² + 60n = 9n² + 57n + 90",
      "3n² + 3n − 90 = 0",
      "n² + n − 30 = 0",
      "(n + 6)(n − 5) = 0",
      "Reject −6, so there are 5 German children.",
      "*Total = 3(5) + 10 = 25 children.", step=34)

    page(16)
    m(448, "10C")
    w(448, "OD = OB − DB = 90 − 30 = 60 cm.",
      "Triangle ODA is right-angled at D.",
      "AD² = OA² − OD² = 90² − 60² = 4,500",
      "*AD = √(900 × 5) = 30√5 cm.", step=35)

    page(17)
    m(110, "5C")
    w(110, "Let θ = ∠DOA.",
      "cos θ = OD/OA = 60/90 = 2/3",
      "θ = cos⁻¹(2/3) = 0.841068… radians",
      "*∠DOA ≈ 0.84 radians", step=34)
    m(350, "10D")
    w(350, "*Subtract triangle AOC from sector AOC.",
      "Use radius 0.9 m and central angle 2θ = 2 cos⁻¹(2/3).",
      "Sector area = (1/2)(0.9)²(2θ) = 0.6812656… m²",
      "Triangle area = (1/2)(0.9)² sin(2θ) = 0.4024922… m²",
      "Segment area = 0.6812656… − 0.4024922…",
      "*                         = 0.278773… m² ≈ 0.28 m²", step=30)
    m(617, "5C")
    w(617, "Volume = cross-sectional area × length",
      "            = 0.278773… × 2.5 = 0.69693… m³",
      "*Volume ≈ 0.70 m³", step=24)

    page(18)
    m(295, "15D")
    w(295, "*Use the same radius, 1.25 cm, in all three volumes.",
      "Hemisphere = (2/3)πr³",
      "                     = (2/3)π(1.25)³",
      "Cylinder = πr²h",
      "               = π(1.25)²(3.5)",
      "Cone = (1/3)πr²h",
      "          = (1/3)π(1.25)²(1.5)",
      "", "*Add the three volumes.",
      "V = π(1.25)²[(2/3)(1.25) + 3.5 + 1.5/3]",
      "   = 23.725569… cm³",
      "*V ≈ 23.73 cm³", step=34)

    page(19)
    m(347, "5C")
    w(347, "The remaining 2% forms a small cone.",
      "V = 0.02 × 23.725569… = 0.474511… cm³",
      "", "*Use similar triangles to write the radius in terms of h.",
      "r/h = 1.25/1.5 = 5/6, so r = 5h/6.",
      "V = (1/3)π(5h/6)²h = 25πh³/108",
      "h³ = 108V/(25π)",
      "h = ∛[108(0.474511…)/(25π)] = 0.867348…",
      "*h ≈ 0.87 cm", step=35)

    page(20)
    m(193, "10C")
    w(193, "Sample proportion p = 174/800 = 0.2175.",
      "Standard error = √[p(1 − p)/800]",
      "Margin of error = 1.96√[(0.2175)(0.7825)/800] = 0.02858794…",
      "The 95% confidence interval is 0.2175 ± 0.02858794…",
      "*95% confidence interval = (0.1889, 0.2461)", step=33)
    m(500, "15D")
    w(500, "*Standardise the speed, then use the upper tail.",
      "z = (95 − 87.3)/12 = 0.64166…",
      "Using the normal table at z = 0.64 gives P(Z ≤ 0.64) = 0.7389.",
      "P(X > 95) ≈ 1 − P(Z ≤ 0.64)",
      "                 = 1 − 0.7389 = 0.2611",
      "*About 26% of cars are expected to exceed 95 km/h.", step=30)

    page(21)
    m(134, "10C")
    w(134, "If 70% are faster, 30% are slower. The area to the left is 0.30.",
      "The normal table gives z ≈ −0.52.",
      "(x − 87.3)/12 ≈ −0.52",
      "*x ≈ 87.3 − 0.52(12) = 81.06, or 81 km/h.", step=32)
    m(421, "5B")
    t(163,420,"There is evidence that the mean speed has changed.",11.4,True)
    w(467, "The p-value 0.024 is below 0.05, so reject the null hypothesis",
      "of an unchanged mean at the 5% significance level.", step=24)
    m(611, "5C")
    w(611, "This is a two-tailed test, so each tail has area 0.024/2 = 0.012.",
      "The mean fell, so use the lower tail. The table gives z ≈ −2.26.",
      "The standard error is 12/√100 = 1.2 km/h.",
      "Sample mean = 87.3 + (−2.26)(1.2) = 84.588 km/h",
      "*The sample mean was 84.6 km/h.", step=28)

    page(22)
    m(369, "10C")
    w(369, "Apply the cosine rule with included angle 68°.",
      "SG² = 30² + 58² − 2(30)(58) cos 68° = 2,960.369…",
      "*SG = 54.409… m ≈ 54.4 m", step=28)
    m(524, "10C")
    w(524, "Let θ = ∠HSG. Its opposite side is GH, of length 30 m.",
      "By the sine rule, sin θ / 30 = sin 68° / SG.",
      "sin θ = 30 sin 68° / 54.409273…",
      "θ is acute because GH is shorter than SG.",
      "θ = sin⁻¹(30 sin 68° / 54.409273…) = 30.74562…°",
      "*∠HSG ≈ 30.75°", step=30)

    page(23)
    m(110, "15C")
    w(110, "Area = (1/2) × GH × SH × sin ∠GHS",
      "       = (1/2)(30)(58) sin 68° = 806.649953…",
      "*Area ≈ 806.65 m²", step=27)
    m(257, "5B")
    w(257, "HS is tangent to the incircle. The perpendicular height from P",
      "to HS is therefore r.",
      "*Area of HSP = (1/2)(58)r = 29r m².", step=27)
    m(401, "5C")
    w(401, "Join P to the three vertices. Each triangle has height r.",
      "Using SG = 54.4 m from part (a),",
      "area of SGH = (1/2)(30)r + (1/2)(54.4)r + (1/2)(58)r",
      "*                     = 15r + 27.2r + 29r = 71.2r m².", step=28)
    m(578, "5C")
    w(578, "Equate the two expressions for the area.",
      "71.2r = 806.65",
      "r = 806.65 / 71.2 = 11.329…",
      "*r ≈ 11.3 m", step=32)

    page(24)
    m(297, "5C")
    w(297, "*Find the horizontal distance PS.",
      "P is the incentre, so SP bisects ∠HSG.",
      "∠HSP = 30.745625…° / 2 = 15.372812…°",
      "The perpendicular distance from P to HS is the inradius r.",
      "Using unrounded values, r = 2 × area / perimeter = 11.328615…",
      "sin ∠HSP = r / PS, so PS = r / sin ∠HSP ≈ 42.73 m.",
      "", "*Use the angle of elevation in right-angled triangle PST.",
      "tan 14° = ST / PS",
      "ST = PS tan 14° = 10.65468… m",
      "*The pole is 10.7 m high.",
      "Using the rounded answers 11.3 m and 30.75° gives 10.6 m.", step=32)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font-dir",type=Path,default=Path("/usr/share/fonts/truetype/dejavu"))
    fonts(parser.parse_args().font_dir)
    build(2019, Edition,(first,second))
