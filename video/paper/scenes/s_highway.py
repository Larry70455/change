"""Highway at speed. v0: one-point-perspective road at sunset with a car ahead. v1: side-on car over rolling parallax hills, dust puffs. v2: top-down lanes with cars overtaking."""
from paper.plib import *

def pole(fx, x, y, h, a=1.0, seed=0):
    ink(fx, seg(x, y, x, y - h), INK, a, max(2, h * 0.04), 0.8, seed); ink(fx, seg(x - h * 0.22, y - h * 0.9, x + h * 0.22, y - h * 0.9), INK, a, max(2, h * 0.03), 0.8, seed + 1)

class Highway(Scene):
    name = "highway"
    def setup(self): self.label = ("road", "side", "top")[self.variant]; self.t_run = self.wt("run", default=self.start + 2.0)
    def draw(self, fx, t): (self.road, self.side, self.top)[self.variant](fx, t)
    def shake(self, t): return 3.0 * (0.5 + 0.5 * math.sin(t * 20)) * smooth((t - self.start) / 0.5)
    def road(self, fx, t):
        u = t - self.start; hz = 925; b, _ = beat(t); sp = u * 0.62
        for q in range(14):        # sun rays fan
            a = math.radians(-170 + q * 12.5 + 3 * math.sin(t * 0.8)); ink(fx, seg(CX + 130 + 170 * math.cos(a), hz + 170 * math.sin(a), CX + 130 + 330 * math.cos(a), hz + 330 * math.sin(a)), YELLOW, 0.9, 8, 1.6, q)
        sun = circle(CX + 130, hz, 150); sunp = skia.Op(sun, rect(0, 0, 1080, hz), skia.PathOp.kIntersect_PathOp) or sun
        fill(fx, sunp, YELLOW, 1, 1.5, 2, True); halftone(fx, sunp, CORAL, (CX - 20, hz - 150, CX + 280, hz), lambda x, y: (y - (hz - 150)) / 150, 14, 6, 15, 0.9); ink(fx, sunp, INK, 1, 4.5, 1.5, 2)
        for j, (cc, hh, sd, sc) in enumerate(((CORAL, 80, 1, 0.12), (INK, 55, 2, 0.3))):
            pts = [(30, hz)] + [(30 + 880 * i / 32, hz - hh * (0.55 + 0.45 * noise1(i * 0.4 + sd * 7 + u * sc, sd))) for i in range(33)] + [(910, hz)]
            piece(fx, P(pts, True), cc, 1, sd, 4, 1.0, shadow=None, mul=False, off=(0, 0))
        road = P([(CX - 12, hz), (CX + 12, hz), (900, 1500), (40, 1500)], True); piece(fx, road, INK, 1, 7, 6, 1.0, shadow=None, mul=False, off=(0, 0))
        for k in range(12):
            z = (k / 12 + sp) % 1.0; zz = z ** 2.2; y = hz + (1500 - hz) * zz; z2 = z + 0.045; y2 = hz + (1500 - hz) * (z2 ** 2.2); wd = 5 + 24 * zz; wd2 = 5 + 24 * (z2 ** 2.2)
            if y2 > 1500: continue
            fx.cm.drawPath(P([(CX - wd * 0.5, y), (CX + wd * 0.5, y), (CX + wd2 * 0.5, y2), (CX - wd2 * 0.5, y2)], True), paint(PAPERW, 0.95))
        for sd in (-1, 1):
            fx.cm.drawLine(CX + sd * 14, hz, CX + sd * 430, 1500, paint(CORAL, 0.95, 8, fill=False))
            for k in range(6):
                z = (k / 6 + sp * 0.75) % 1.0; zz = z ** 2.0; y = hz + (1500 - hz) * zz; x = CX + sd * (60 + 520 * zz)
                if abs(x - CX) < 440: pole(fx, x, y, 30 + 340 * zz, 1, k + sd)
        # the car ahead: tail lights pulse on the beat, lane sway
        cx_ = CX + 30 * math.sin(u * 1.4); cy_ = 1390 + 4 * math.sin(u * 17)
        fx.cm.drawOval(skia.Rect.MakeLTRB(cx_ - 84, cy_ + 30, cx_ + 84, cy_ + 58), paint(INK, 0.9))
        for sd in (-1, 1): piece(fx, rrect(cx_ + sd * 52 - 14, cy_ + 28, 28, 22, 6), INK, 1, 9, 3, 0.5, shadow=None, mul=False, off=(0, 0))
        piece(fx, rrect(cx_ - 70, cy_ - 30, 140, 74, 18), CORAL, 1, 3, 4.5, 1.0, shadow=(7, 8), mul=False, off=(0, 0)); piece(fx, P([(cx_ - 50, cy_ - 30), (cx_ - 36, cy_ - 62), (cx_ + 36, cy_ - 62), (cx_ + 50, cy_ - 30)], True), PAPERW, 1, 4, 4, 0.8, shadow=None, mul=False, off=(0, 0))
        for sd in (-1, 1): dot(fx, cx_ + sd * 48, cy_ + 12, 11 + 4 * b, YELLOW); ink(fx, circle(cx_ + sd * 48, cy_ + 12, 11), INK, 1, 3, 0.4, sd)
        for i in range(10):    # speed streaks at the edges
            ph = ((u * 1.8 + i * 0.1) % 1.0); sd = -1 if i % 2 else 1; x = CX + sd * (200 + 260 * ph); y = hz + 40 + (1500 - hz - 60) * ph
            ink(fx, seg(x, y, x + sd * 40 * ph, y + 90 * ph), PAPERW, 0.7 * ph, 5, 0.5, i)
    def side(self, fx, t):
        u = t - self.start; gy = 1400; sp = u * 330; b, _ = beat(t)
        dot(fx, 700, 905, 98, YELLOW, 1, True); ink(fx, circle(700, 905, 98), INK, 1, 4.5, 1.5, 3)
        for q in range(12): a = math.radians(q * 30 + u * 8); ink(fx, seg(700 + 118 * math.cos(a), 905 + 118 * math.sin(a), 700 + 150 * math.cos(a), 905 + 150 * math.sin(a)), YELLOW, 0.9, 7, 1.2, q)
        for j, (cc, amp, spd, base_) in enumerate(((CORAL, 130, 0.12, 1290), (INK, 90, 0.35, 1355), (CORAL, 50, 0.7, 1385))):
            off = sp * spd; pts = [(30 + 880 * i / 44, base_ - amp * (0.5 + 0.5 * math.sin((30 + 880 * i / 44 + off) / (190 - j * 45)))) for i in range(45)]
            piece(fx, P(pts + [(910, gy), (30, gy)], True), cc, 1, j, 5, 1.0, shadow=None, mul=False, off=(0, 0))
        fx.cm.drawRect(skia.Rect.MakeLTRB(30, gy, 910, 1500), paint((34, 26, 62), 1)); fx.cm.drawLine(30, gy, 910, gy, paint(PAPERW, 0.5, 4, fill=False))
        for k in range(9):
            x = 30 + ((k * 130 - sp) % 1170) - 40
            if 40 < x < 880: fx.cm.drawRect(skia.Rect.MakeXYWH(x, gy + 48, 70, 12), paint(PAPERW, 0.95))
        for k in range(3):
            x = 30 + ((k * 420 - sp * 1.7) % 1260) - 120
            if 60 < x < 860: pole(fx, x, gy, 300, 1, k)
        bo = 5 * math.sin(u * 14) + 3 * b; cx, cy = 400, gy - 40 + bo
        fx.cm.drawOval(skia.Rect.MakeLTRB(cx - 230, gy + 40, cx + 230, gy + 70), paint(INK, 0.8))
        fx.cm.save(); fx.cm.translate(cx, cy + 60); fx.cm.rotate(-1.2 * math.sin(u * 14)); fx.cm.translate(-cx, -cy - 60)
        body = P([(cx - 195, cy + 20), (cx - 195, cy - 30), (cx - 100, cy - 42), (cx - 60, cy - 105), (cx + 80, cy - 105), (cx + 130, cy - 42), (cx + 195, cy - 30), (cx + 195, cy + 20)], True)
        piece(fx, body, CORAL, 1, 5, 6, 1.0, shadow=(9, 10), mul=False); piece(fx, P([(cx - 50, cy - 94), (cx + 70, cy - 94), (cx + 112, cy - 44), (cx - 86, cy - 44)], True), PAPERW, 1, 6, 4, 0.8, shadow=None, mul=False, off=(0, 0))
        dot(fx, cx + 180, cy - 6, 12, YELLOW); fx.cm.drawPath(P([(cx + 190, cy - 6), (cx + 420, cy - 70), (cx + 420, cy + 60)], True), paint(YELLOW, 0.4, mul=True))
        for wx in (cx - 112, cx + 112):
            dot(fx, wx, cy + 28, 46, INK); dot(fx, wx, cy + 28, 18, PAPERW); a = math.radians(u * 900)
            for q in range(4): fx.cm.drawLine(wx, cy + 28, wx + 20 * math.cos(a + q * 1.57), cy + 28 + 20 * math.sin(a + q * 1.57), paint(INK, 1, 4, fill=False))
        fx.cm.restore()
        for i in range(9):      # dust puffs
            ph = ((u * 1.6 + i / 9) % 1.0); px_ = cx - 220 - 330 * ph; py_ = gy + 30 - 40 * ph + 6 * math.sin(i); dot(fx, px_, py_, 14 + 34 * ph, PAPERW, 0.85 * (1 - ph)); fx.cm.drawCircle(px_, py_, 14 + 34 * ph, paint(INK, 0.5 * (1 - ph), 3, fill=False))
        for j in range(4):
            bx_ = ((u * 70 + j * 240) % 1050) - 80; by_ = 880 + 40 * j + 16 * math.sin(u * 2 + j); w_ = 14 * math.sin(u * 10 + j); ink(fx, P([(bx_ - 20, by_ + w_ * 0.6), (bx_, by_ - w_ * 0.3), (bx_ + 20, by_ + w_ * 0.6)]), INK, 0.8, 4, 0.6, j)
    def top(self, fx, t):
        u = t - self.start; x0, x1 = 250, 690; sp = u * 560; b, _ = beat(t)
        for sd in (-1, 1):                     # roadside trees scroll past
            for k in range(7):
                y = 790 + ((k * 150 + sp * 0.9) % 1050) - 80; x = (x0 - 95) if sd < 0 else (x1 + 95)
                if 800 < y < 1470: dot(fx, x, y, 34, CORAL if k % 2 else YELLOW, 1, True); ink(fx, circle(x, y, 34), INK, 1, 3.5, 1, k); dot(fx, x + 6, y + 6, 8, INK, 0.5)
        fx.cm.drawRect(skia.Rect.MakeLTRB(x0, 790, x1, 1500), paint(INK, 1))
        for lx in (x0 + 4, x1 - 4): fx.cm.drawLine(lx, 790, lx, 1500, paint(PAPERW, 0.9, 7, fill=False))
        for lane in (1, 2):
            for k in range(10):
                y = 790 + ((k * 110 + sp) % 1100) - 100
                if 790 < y < 1480: fx.cm.drawRect(skia.Rect.MakeXYWH(x0 + lane * (x1 - x0) / 3 - 5, y, 10, 58), paint(YELLOW, 0.95))
        W3 = (x1 - x0) / 3
        cars = ((CORAL, 1, 1100.0, 0.0), (PAPERW, 2, 880.0, 0.5), (YELLOW, 0, 1300.0, 1.2))
        for k, (c, lane0, y0, ph) in enumerate(cars):
            sw = smooth(0.5 + 0.5 * math.sin(u * 1.3 + ph * 3)); lane = lane0 + (1 if lane0 == 0 else -1) * 0.0
            cx = x0 + (lane + 0.5) * W3 + (W3 * 0.9 if k == 0 else 0) * (sw - 0.5) * (1 if k == 0 else 0) + 30 * math.sin(u * 2 + k)
            y = y0 - 190 * math.sin(u * 0.9 + ph * 2) - 20 * k
            if y > 1440 or y < 800: continue
            fx.cm.drawPath(P([(cx - 32, y - 14), (cx - 120, y - 250), (cx + 120, y - 250), (cx + 32, y - 14)], True), paint(YELLOW, 0.55, mul=True))
            piece(fx, rrect(cx - 42, y - 20, 84, 150, 18), c, 1, k, 4.5, 1.0, shadow=(7, 8), mul=False, off=(0, 0)); piece(fx, rrect(cx - 30, y + 14, 60, 50, 8), INK, 1, k + 5, 3, 0.6, shadow=None, mul=False, off=(0, 0))
            for sd_ in (-1, 1): dot(fx, cx + sd_ * 28, y + 120, 6 + 3 * b, CORAL if c != CORAL else YELLOW)
    def tags(self, t): return []
def build(start, end, words, variant=0): return Highway(start, end, words, variant)
