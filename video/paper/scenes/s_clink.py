"""Here's to the good: two vessels swing in, wind up, CLINK with a splash, then toast with confetti. v0 tumblers with ice, v1 bottles with foam, v2 champagne flutes with bubbles."""
from paper.plib import *

def vessel(fx, kind, x, y, ang, liquid, seed, t, level=0.62, slosh=0.0, vel=0.0):
    """glass in local coords (origin = base centre); liquid surface stays level in the world while the glass tilts"""
    cv = fx.cm; cv.save(); cv.translate(x, y); cv.rotate(ang)
    if kind == 0:   g = P([(-84, -330), (84, -330), (64, 0), (-64, 0)], True); H_, top = 330, -330
    elif kind == 1: g = P([(-62, 0), (-62, -190), (-48, -270), (-22, -310), (-22, -420), (22, -420), (22, -310), (48, -270), (62, -190), (62, 0)], True); H_, top = 190, -190
    else:           g = P([(-50, -420), (50, -420), (38, -150), (8, -90), (8, -10), (50, 6), (50, 24), (-50, 24), (-50, 6), (-8, -10), (-8, -90), (-38, -150)], True); H_, top = 270, -420
    base_y = 0 if kind != 2 else -150
    ysurf = base_y - (H_ if kind == 0 else 190 if kind == 1 else 270) * level
    cv.save(); cv.clipPath(g, skia.ClipOp.kIntersect, True)
    a = math.radians(-ang); ca, sa = math.cos(a), math.sin(a)
    def loc(wx, wy): return (wx * ca - wy * sa, wx * sa + wy * ca)
    pts = [loc(-260 + i * 40, ysurf + 6 * math.sin(i * 0.9 + t * 7) * (0.3 + slosh)) for i in range(14)]
    poly = P(pts + [loc(260, 200), loc(-260, 200)], True)
    cv.drawPath(poly, paint(liquid, 0.95, mul=True)); cv.drawPath(wob(P(pts), 1.2, seed, fx.f, 20), paint(PAPERW, 0.95, 8, fill=False))
    if kind == 0:    # two ice cubes bobbing
        for q in range(2): cv.save(); cv.translate(-22 + 46 * q + 6 * math.sin(t * 2 + q), ysurf + 30 + 10 * math.sin(t * 3 + q)); cv.rotate(18 * math.sin(t * 1.4 + q * 2)); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-24, -24, 48, 48), 8, 8), paint(PAPERW, 0.8)); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-24, -24, 48, 48), 8, 8), paint(INK, 0.6, 2.5, fill=False)); cv.restore()
    if kind == 2:    # champagne bubbles stream up
        for q in range(14):
            ph = (t * 0.55 + q * 0.071) % 1.0; bx = -26 + (q * 17) % 52 + 5 * math.sin(t * 6 + q); by = lerp(-110, ysurf, ph); cv.drawCircle(bx, by, 3 + (q % 3), paint(PAPERW, 0.95 * (1 - 0.3 * ph)))
    if kind == 1:    # fizz
        for q in range(8):
            ph = (t * 0.6 + q * 0.125) % 1.0; cv.drawCircle(-40 + (q * 23) % 80, lerp(-8, ysurf, ph), 3 + q % 3, paint(PAPERW, 0.9))
    cv.restore()
    piece(fx, g, PAPERW, 0.28, seed, 6, 1.2, shadow=(9, 10), mul=False, off=(0, 0), depth=False); ink(fx, g, INK, 1, 6, 1.2, seed)
    cv.drawLine(-0.62 * (62 if kind else 84), top + 40, -0.55 * (62 if kind else 84), top + 160, paint(PAPERW, 0.8, 7, fill=False))
    if kind == 1:
        piece(fx, rect(-62, -170, 124, 100), PAPERW, 1, seed + 3, 3.5, 0.8, shadow=None, mul=False, off=(0, 0)); ptxt(fx, "No.2", 0, -108, "serif", 44, INK, 1, "c", clampsafe=False)
        piece(fx, rect(-27, -440, 54, 28), INK, 1, seed + 4, 3, 0.6, shadow=None, mul=False, off=(0, 0))
    cv.restore()

class Clink(Scene):
    name = "clink"
    def setup(self):
        self.label = ("tumblers", "bottles", "flutes")[self.variant]; self.t_c = max(self.wt("good", default=self.start + 1.5), self.start + 1.0)
    def shake(self, t): return 11 * math.exp(-(t - self.t_c) * 8) if t >= self.t_c else 0
    def draw(self, fx, t):
        v = self.variant; u = t - self.start; tc = self.t_c; b, _ = beat(t)
        cy = (1425, 1440, 1445)[v]; topy = cy - (330, 420, 420)[v]
        # sunburst backdrop pulses on impact
        for j in range(20):
            a_ = math.radians(j * 18 + t * 6); k_ = smooth((t - tc + 0.1) / 0.3) if t > tc - 0.1 else 0.0
            ink(fx, seg(CX + 190 * math.cos(a_), topy + 80 + 190 * math.sin(a_), CX + (260 + 90 * (j % 2) + 40 * math.exp(-(t - tc) * 4)) * math.cos(a_), topy + 80 + (260 + 90 * (j % 2)) * math.sin(a_)), YELLOW if j % 2 else CORAL, 0.9 * k_, 9, 1.4, j)
        enter = eo3(prog(t, self.start, tc - 0.3)); wind = smooth(prog(t, tc - 0.3, tc - 0.08)); hit = eo3(prog(t, tc - 0.08, tc)); after = prog(t, tc, tc + 1.0)
        off = lerp(430, 170, enter) + 26 * wind - 62 * hit + 8 * (1 - eo3(after * 2)) * 0 + 30 * smooth(after)         # swing in, pull back, strike, rebound
        tilt = lerp(-8, 4, enter) - 5 * wind + 24 * hit - 18 * smooth(after) + 2.5 * math.sin(u * 3.5) * smooth(after)
        lift = 70 * smooth(prog(t, tc + 0.15, tc + 0.9)) * (1 + 0.1 * math.sin(u * 4)); sl = abs(tilt) * 0.03 + 1.0 * math.exp(-(t - tc) * 3) * (t > tc)
        vessel(fx, v, CX - off, cy - lift - 24 * math.sin(enter * math.pi), tilt, CORAL if v != 2 else YELLOW, 1, t, 0.62, sl)
        vessel(fx, v, CX + off, cy - lift - 24 * math.sin(enter * math.pi), -tilt, YELLOW if v != 2 else CORAL, 2, t, 0.55, sl)
        if t >= tc:
            age = t - tc; ring(fx, CX, topy + 20, tc, t, 300, INK, 0.6, 9); ring(fx, CX, topy + 20, tc + 0.06, t, 200, YELLOW, 0.5, 12); burst(fx, CX, topy + 20, tc, t, 16, 50, 210, INK, 0.5, 6, 3)
            if age < 0.4: sparkle(fx, CX, topy + 20, 100 * eo3(age / 0.1) * (1 - age / 0.4), YELLOW, 1, 0.4)
            for i in range(14):    # liquid splashes arc out
                a = -math.pi * (0.1 + 0.8 * i / 13); sp = 420 * (0.55 + 0.45 * ((i * 37) % 7) / 7); px_ = CX + sp * math.cos(a) * age * 1.1; py_ = topy + sp * math.sin(a) * age + 820 * age * age * 0.5
                if age < 1.1: dot(fx, px_, py_, 9 * (1 - age / 1.1) + 2, CORAL if i % 2 else YELLOW, 0.95, True)
            s = eback(prog(age, 0, 0.2)) * (1 - smooth(prog(age, 1.2, 1.7)))
            if s > 0.02: stamp(fx, "CLINK!", CX, topy - 100, -6, INK, 66, 1.0, s)
            confetti(fx, CX, topy + 20, tc + 0.1, t, 36, 640, 2.4, 5, (CORAL, YELLOW, PAPERW, INK), 880, 15)
            if v == 1:         # foam spills over the bottle necks
                for sd in (-1, 1):
                    for q in range(6):
                        ph = ((age * 1.2 + q * 0.17) % 1.0); dot(fx, CX + sd * (off - 62 * 0 + 0) * 1.0 + 8 * q - 24, cy - 430 - lift - 40 * ph, 11 - 6 * ph, PAPERW, 0.95 * (1 - ph))
        for j in range(4):
            if t > tc + 0.3: sparkle(fx, CX + 260 * math.cos(j * 1.57 + t * 1.2), topy - 20 + 120 * math.sin(j * 1.57 + t * 1.2), 18 + 8 * math.sin(t * 8 + j), YELLOW, 0.95, t * 2)
    def tags(self, t): return []
def build(start, end, words, variant=0): return Clink(start, end, words, variant)
