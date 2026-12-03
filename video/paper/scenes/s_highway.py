"""Highway. v0 one-point-perspective road at sunset; v1 side-on car over rolling hills; v2 top-down lanes."""
from paper.plib import *

def pole(fx, x, y, h, a=1.0, seed=0):
    ink(fx, seg(x, y, x, y - h), INK, a, max(2, h * 0.04), 0.8, seed); ink(fx, seg(x - h * 0.22, y - h * 0.9, x + h * 0.22, y - h * 0.9), INK, a, max(2, h * 0.03), 0.8, seed + 1)

class Highway(Scene):
    name = "highway"
    def setup(self): self.label = ("road", "side", "top")[self.variant]
    def draw(self, fx, t): (self.road, self.side, self.top)[self.variant](fx, t)

    def road(self, fx, t):
        u = t - self.start; hz = 930; vp = (CX, hz)
        sun = circle(CX + 130, hz, 150); sunp = skia.Op(sun, rect(0, 0, 1080, hz), skia.PathOp.kIntersect_PathOp) or sun
        fill(fx, sunp, YELLOW, 1, 1.5, 2, True); halftone(fx, sunp, CORAL, (CX - 20, hz - 150, CX + 280, hz), lambda x, y: (y - (hz - 150)) / 150, 14, 6, 15, 0.9)
        ink(fx, sunp, INK, 1, 4.5, 1.5, 2)
        for j, (cc, hh, sd) in enumerate(((CORAL, 70, 1), (INK, 48, 2))):       # hills
            pts = [(40, hz)] + [(40 + 860 * i / 30, hz - hh * (0.55 + 0.45 * noise1(i * 0.4 + sd * 7, sd))) for i in range(31)] + [(900, hz)]
            piece(fx, P(pts, True), cc, 1, sd, 4, 1.0, shadow=None, mul=False, off=(0, 0))
        road = P([(CX - 12, hz), (CX + 12, hz), (900, 1500), (40, 1500)], True)
        piece(fx, road, INK, 1, 7, 6, 1.0, shadow=None, mul=False, off=(0, 0))
        sp = step12(t) * 0.42
        for k in range(9):
            z = (k / 9 + sp) % 1.0; zz = z ** 2.2; y = hz + (1500 - hz) * zz; y2 = hz + (1500 - hz) * ((z + 0.05) ** 2.2); wd = 5 + 22 * zz; wd2 = 5 + 22 * ((z + 0.05) ** 2.2)
            if y2 > 1500: continue
            fx.cm.drawPath(P([(CX - wd * 0.5, y), (CX + wd * 0.5, y), (CX + wd2 * 0.5, y2), (CX - wd2 * 0.5, y2)], True), paint(PAPERW, 0.95))
        for sd in (-1, 1):
            fx.cm.drawLine(CX + sd * 14, hz, CX + sd * 430, 1500, paint(CORAL, 0.9, 7, fill=False))
            for k in range(5):
                z = (k / 5 + sp * 0.8) % 1.0; zz = z ** 2.0; y = hz + (1500 - hz) * zz; x = CX + sd * (60 + 520 * zz)
                if abs(x - CX) < 440: pole(fx, x, y, 30 + 330 * zz, 1, k + sd)
    def side(self, fx, t):
        u = t - self.start; gy = 1400; sp = step12(t) * 300
        fx.cm.drawCircle(700, 900, 95, paint(YELLOW, 1, mul=True)); ink(fx, circle(700, 900, 95), INK, 1, 4.5, 1.5, 3)
        for j, (cc, amp, spd, base_) in enumerate(((CORAL, 130, 0.15, 1300), (INK, 90, 0.4, 1360))):
            off = sp * spd
            pts = [(40 + 860 * i / 40, base_ - amp * (0.5 + 0.5 * math.sin((40 + 860 * i / 40 + off) / (170 - j * 40)))) for i in range(41)]
            piece(fx, P(pts + [(900, gy), (40, gy)], True), cc, 1, j, 5, 1.0, shadow=None, mul=False, off=(0, 0))
        fx.cm.drawRect(skia.Rect.MakeLTRB(40, gy, 900, 1500), paint(INK, 1))
        for k in range(8):
            x = 40 + ((k * 130 - sp) % 1040) - 40
            if 40 < x < 880: fx.cm.drawRect(skia.Rect.MakeXYWH(x, gy + 48, 70, 12), paint(PAPERW, 0.95))
        for k in range(3):
            x = 40 + ((k * 400 - sp * 1.6) % 1200) - 100
            if 60 < x < 860: pole(fx, x, gy, 290, 1, k)
        by = 4 * math.sin(step12(t) * 14); cx, cy = 420, gy - 100 + by
        body = P([(cx - 190, cy + 20), (cx - 190, cy - 30), (cx - 100, cy - 40), (cx - 60, cy - 100), (cx + 80, cy - 100), (cx + 130, cy - 40), (cx + 190, cy - 30), (cx + 190, cy + 20)], True)
        piece(fx, body, CORAL, 1, 5, 6, 1.0, shadow=(9, 10), mul=False)
        piece(fx, P([(cx - 50, cy - 90), (cx + 70, cy - 90), (cx + 110, cy - 42), (cx - 85, cy - 42)], True), PAPERW, 1, 6, 4, 0.8, shadow=None, mul=False, off=(0, 0))
        for wx in (cx - 112, cx + 112):
            dot(fx, wx, cy + 28, 44, INK); dot(fx, wx, cy + 28, 18, PAPERW)
            a = math.radians(step12(t) * 480)
            for q in range(3): fx.cm.drawLine(wx, cy + 28, wx + 18 * math.cos(a + q * 2.09), cy + 28 + 18 * math.sin(a + q * 2.09), paint(INK, 1, 4, fill=False))
        for k in range(4): ink(fx, seg(cx - 215 - 40 * k, cy - 10 + 22 * k - 20, cx - 290 - 40 * k - 10 * ((fx.f + k) % 2), cy - 10 + 22 * k - 20), INK, 0.7, 5, 0.6, k)
    def top(self, fx, t):
        u = t - self.start; x0, x1 = 250, 690; sp = step12(t) * 420
        fx.cm.drawRect(skia.Rect.MakeLTRB(x0, 790, x1, 1500), paint(INK, 1))
        for lx in (x0 + 4, x1 - 4): fx.cm.drawLine(lx, 790, lx, 1500, paint(PAPERW, 0.9, 7, fill=False))
        for lane in (1, 2):
            for k in range(9):
                y = 790 + ((k * 110 + sp) % 990) - 100
                if 790 < y < 1480: fx.cm.drawRect(skia.Rect.MakeXYWH(x0 + lane * (x1 - x0) / 3 - 5, y, 10, 56), paint(YELLOW, 0.95))
        for k, (lane, c, spd, y0) in enumerate(((0, CORAL, 0.0, 1250), (1, PAPERW, 0.35, 900), (2, YELLOW, 0.15, 1100))):
            y = 790 + ((y0 - 790 - sp * spd * 1.0 + 3000) % 800) if spd else y0 + 5 * math.sin(step12(t) * 9)
            cx = x0 + (lane + 0.5) * (x1 - x0) / 3
            if y > 1440 or y < 800: continue
            if lane == 0 or True:
                cone = P([(cx - 30, y - 20), (cx - 90, y - 230), (cx + 90, y - 230), (cx + 30, y - 20)], True); fill(fx, cone, YELLOW, 0.5, 0.0, 0, True)
            piece(fx, rrect(cx - 42, y - 20, 84, 150, 18), c, 1, k, 4.5, 1.0, shadow=(7, 8), mul=False, off=(0, 0))
            piece(fx, rrect(cx - 30, y + 14, 60, 50, 8), INK if c != INK else PAPERW, 1, k + 5, 3, 0.6, shadow=None, mul=False, off=(0, 0))
        for sd in (-1, 1):
            for k in range(6):
                y = 790 + ((k * 170 + sp * 0.9) % 1020) - 80; x = (x0 - 80) if sd < 0 else (x1 + 80)
                if 800 < y < 1470: dot(fx, x, y, 26, CORAL if k % 2 else YELLOW, 1, True); ink(fx, circle(x, y, 26), INK, 1, 3, 1, k)
    def tags(self, t): return [("mph", f"{int(60 + 25 * math.sin(t)):02d}")]
def build(start, end, words, variant=0): return Highway(start, end, words, variant)
