"""Two little miracles. v0: handprints slam down in ink with splatter. v1: a bar chart grows with coins popping. v2: a constellation draws itself, two stars burst, a shooting star crosses."""
from paper.plib import *
import importlib.util, pathlib
_spec = importlib.util.spec_from_file_location("old_hands", str(pathlib.Path(__file__).resolve().parents[2] / "scenes" / "s_hands.py"))
_old = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_old)
_HAND = None

class Hands(Scene):
    name = "hands"
    def setup(self):
        global _HAND
        if _HAND is None: _HAND = _old.hand_path()
        self.label = ("prints", "chart", "stars")[self.variant]
        self.t_a = self.wt("two", default=self.start + 0.3); self.t_b = self.wt("miracles", default=self.start + 1.2)
    def shake(self, t):
        v = self.variant
        if v == 2: return 0
        return sum(9 * math.exp(-(t - tt) * 9) for tt in (self.t_a + 0.14, self.t_b + 0.14) if t >= tt)
    def draw(self, fx, t): (self.prints, self.chart, self.stars)[self.variant](fx, t)

    def prints(self, fx, t):
        y = 1175; b, _ = beat(t)
        for q in range(18):    # background paper-confetti dots
            ang = q * 0.7 + t * 0.3; dot(fx, 470 + 380 * math.cos(ang) * (0.6 + 0.4 * math.sin(q)), 1160 + 300 * math.sin(ang * 1.3), 7, YELLOW if q % 2 else CORAL, 0.35 + 0.2 * b, True)
        for i, (side, ta, c) in enumerate(((-1, self.t_a, CORAL), (1, self.t_b, YELLOW))):
            age = t - ta; x = 470 + side * 178
            if age < -0.5: continue
            fall = 1 - eo3(clamp((age + 0.5) / 0.64)) if age < 0.14 else 0.0         # descends from above and slams
            sq = (math.exp(-max(age - 0.14, 0) * 10) * math.cos(max(age - 0.14, 0) * 26)) if age > 0.14 else 0.0
            s = 1.42 * (1 + 0.55 * fall + 0.08 * sq); ox = side * 40 * fall; oy = -420 * fall
            m = mat(x + ox, y + oy, side * 7 + 22 * fall * side, s * (-1 if side > 0 else 1), s); p = xform(_HAND, m)
            if fall > 0.02: fx.cm.drawPath(xform(p, mat(10 + 30 * fall, 12 + 60 * fall)), paint(INK, 0.14))
            else: fx.cm.drawPath(xform(p, mat(8, 9)), paint(INK, 0.16))
            fill(fx, p, c, 1.0, 1.8, i, True)
            halftone(fx, p, INK, (x - 180, y - 270, x + 180, y + 190), lambda xx, yy: 0.2 + 0.5 * ((yy - y + 270) / 460), 14, 4.5, 45, 0.35, True)
            ink(fx, p, INK, 1.0, 5, 1.8, i + 4)
            if age > 0.14:
                a2 = age - 0.14
                ring(fx, x, y + 20, ta + 0.14, t, 330, c, 0.6, 14); burst(fx, x, y + 20, ta + 0.14, t, 16, 120, 300, INK, 0.5, 6, i + 2)
                for q in range(22):    # ink splatter
                    rr = random.Random(q + i * 40); ang = rr.uniform(0, 6.28); d = (170 + rr.uniform(0, 190)) * eo3(a2 / 0.5); sz = rr.uniform(3, 11) * (1 - smooth(a2 / 1.2))
                    dot(fx, x + d * math.cos(ang), y + d * math.sin(ang) * 1.1, sz, c if q % 2 else INK, 0.95, True)
                for q in range(5):     # drips
                    dx0 = x - 80 + q * 40 + 6 * q * side; ln_ = min(a2 * 120 * (0.5 + 0.2 * q), 40 + 22 * q); ink(fx, seg(dx0, y + 150, dx0, y + 150 + ln_), c, 0.95, 8, 0.6, q); dot(fx, dx0, y + 150 + ln_, 6, c, 0.95)
                for j in range(5): sparkle(fx, x + 230 * math.cos(j * 1.26 + t * 2), y - 20 + 210 * math.sin(j * 1.26 + t * 2), 14 + 8 * math.sin(t * 8 + j), PAPERW, 0.95 * smooth(a2 / 0.2), t * 3)
    def chart(self, fx, t):
        x0, y0, x1, y1 = 130, 840, 850, 1410; b, _ = beat(t)
        ink(fx, P([(x0, y0), (x0, y1), (x1, y1)]), INK, 1, 6, 1.4, 1)
        for i in range(1, 6): fx.cm.drawLine(x0 + 8, y1 - i * 100, x1, y1 - i * 100, paint(INK, 0.12, 2, fill=False))
        for (ta, c, bx, lab, v) in ((self.t_a, CORAL, 240, "two", 1), (self.t_b, YELLOW, 520, "miracles", 2)):
            k = spr(t - ta, 11, 5.0); h = 380 * (1 if v == 1 else 1.28) * clamp(k, 0, 1.25) if t >= ta else 0
            if h <= 1: continue
            bar = rect(bx, y1 - h, 200, h); piece(fx, bar, c, 1, v, 5.5, 1.2, shadow=(10, 12), mul=False)
            hatch(fx, bar, (bx, y1 - h, bx + 200, y1), INK, 60, 16, 2.4, 0.3)
            ptxt(fx, lab, bx + 100, y1 + 44, "mono", 24, INK, 0.9, "c", clampsafe=False); ptxt(fx, f"+{v}", bx + 100, y1 - h - 18 - 6 * b, "sans", 52, INK, 1, "c", clampsafe=False)
            for q in range(6):      # coins pop out of the bar top
                ph = (t - ta - 0.3 - q * 0.17) / 0.9
                if 0 < ph < 1: cxx = bx + 100 + 90 * math.sin(q * 2.3) * ph; cyy = y1 - h - 40 - 240 * math.sin(ph * math.pi) ; dot(fx, cxx, cyy, 22, YELLOW, 1 - ph ** 3); ink(fx, circle(cxx, cyy, 22), INK, 1 - ph ** 3, 3.5, 0.6, q)
            burst(fx, bx + 100, y1 - h, ta + 0.2, t, 10, 40, 120, INK, 0.4, 5, v)
        k = prog(t, self.t_b + 0.2, self.t_b + 1.2); arrow = P([(210, 1180), (390, 1060), (560, 1090), (760, 880)])
        ink(fx, trim(arrow, 0, k), INK, 1, 7, 2, 3)
        if k > 0.95:
            ink(fx, P([(728, 912), (762, 872), (796, 924)]), INK, 1, 7, 1.4, 4); sparkle(fx, 780, 870, 40 * (1 + 0.2 * math.sin(t * 9)), YELLOW, 1, t * 3); ring(fx, 770, 880, self.t_b + 1.2, t, 200, CORAL, 0.6, 8)
    def stars(self, fx, t):
        u = t - self.start; pts = [(200, 1360), (340, 1020), (470, 1190), (610, 880), (760, 1090), (700, 1380)]
        for i in range(26):
            x = 70 + (i * 211) % 800; y = 815 + (i * 137) % 640; ph = (t * 0.9 + i * 0.29) % 1.0
            sparkle(fx, x, y, 4 + 8 * abs(math.sin(ph * math.pi)), INK if i % 3 else CORAL, 0.8, i)
        moon = circle(790, 905, 62); fill(fx, moon, YELLOW, 1, 1.5, 3, True); ink(fx, moon, INK, 1, 4.5, 1.5, 3); cut = circle(812, 892, 52); hl = skia.Op(moon, cut, skia.PathOp.kDifference_PathOp)
        k = prog(t, self.start + 0.2, self.t_b + 0.9); path = P(pts); p = paint(INK, 0.85, 5, fill=False); p.setPathEffect(skia.DashPathEffect.Make([18, 14], u * 40))
        fx.cm.drawPath(wob(trim(path, 0, k), 2, 3, fx.f, 20), p)
        for i, (x, y) in enumerate(pts):
            if k < i / (len(pts) - 1) - 0.02: continue
            big = i in (1, 4); sp = spr(t - (self.start + 0.2 + i * 0.17), 14, 5); s = (34 if big else 15) * max(sp, 0.001) * (1 + 0.1 * math.sin(t * 5 + i))
            st = star_poly(x, y, s * 0.45, s, 5 if not big else 6, t * 0.4); fill(fx, st, CORAL if i == 1 else YELLOW, 1, 1.0, i, True); ink(fx, st, INK, 1, 4, 1.0, i)
        for tt, (x, y) in ((self.t_a, pts[1]), (self.t_b, pts[4])):
            burst(fx, x, y, tt, t, 12, 40, 150, INK, 0.5, 5, 1); ring(fx, x, y, tt, t, 220, YELLOW, 0.6, 9)
            if tt <= t < tt + 0.5: sparkle(fx, x, y, 90 * (1 - (t - tt) / 0.5), PAPERW, 1, t * 5)
        ss = ((u * 0.55) % 1.0)      # shooting star
        ink(fx, seg(150 + 700 * ss, 830 + 280 * ss, 150 + 700 * ss - 160, 830 + 280 * ss - 56), YELLOW, 1 - ss ** 3, 10, 1.0, 5); sparkle(fx, 150 + 700 * ss, 830 + 280 * ss, 16, PAPERW, 1 - ss ** 3, t * 4)
    def tags(self, t): return []
def build(start, end, words, variant=0): return Hands(start, end, words, variant)
