"""Two little miracles. v0: handprints stamped in ink. v1: a hand-drawn bar chart. v2: two stars joined into a constellation."""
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
    def draw(self, fx, t): (self.prints, self.chart, self.stars)[self.variant](fx, t)

    def prints(self, fx, t):
        sc = 1.4; y = 1190
        for i, (side, ta, c) in enumerate(((-1, self.t_a, CORAL), (1, self.t_b, YELLOW))):
            age = t - ta
            if age < 0: continue
            k = eo3(age / 0.14); s = sc * (1 + 0.35 * (1 - k)) ; x = 470 + side * 175
            m = mat(x, y, side * 8, s * (-1 if side > 0 else 1), s)
            p = xform(_HAND, m)
            fx.cm.drawPath(xform(p, mat(8, 9)), paint(INK, 0.18 * k))            # drop shadow of the stamp block
            fill(fx, p, c, k, 1.8, i, True)
            halftone(fx, p, INK, (x - 170, y - 260, x + 170, y + 190), lambda xx, yy: 0.25 + 0.5 * ((yy - y + 260) / 450), 14, 4.5, 45, 0.35 * k, True)
            ink(fx, p, INK, k, 5, 1.8, i + 4)
            if age < 0.5:
                for q in range(14):
                    a = q * 0.9 + i; d = 190 + 130 * eo3(age / 0.5) * (0.5 + 0.5 * math.sin(q * 3.1)); dot(fx, x + d * math.cos(a), y - 40 + d * math.sin(a) * 1.1, 6 * (1 - age / 0.5) + 1, c if q % 2 else INK, 0.9, True)
    def chart(self, fx, t):
        x0, y0, x1, y1 = 130, 840, 850, 1410
        ink(fx, P([(x0, y0), (x0, y1), (x1, y1)]), INK, 1, 6, 1.4, 1)
        for i in range(1, 6): fx.cm.drawLine(x0 + 8, y1 - i * 100, x1, y1 - i * 100, paint(INK, 0.12, 2, fill=False))
        for (ta, c, bx, lab, v) in ((self.t_a, CORAL, 250, "two", 1), (self.t_b, YELLOW, 520, "little miracles", 2)):
            k = eo3(prog(t, ta, ta + 0.7)) if t >= ta else 0; h = 380 * k * (1 if v == 1 else 1.28)
            if k <= 0: continue
            bar = rect(bx, y1 - h, 200, h); piece(fx, bar, c, 1, v, 5.5, 1.2, shadow=(10, 12), mul=False)
            hatch(fx, bar, (bx, y1 - h, bx + 200, y1), INK, 60, 16, 2.4, 0.35)
            ptxt(fx, f"{lab}", bx + 100, y1 + 44, "mono", 22, INK, 0.9 * k, "c", clampsafe=False)
            ptxt(fx, f"+{v}", bx + 100, y1 - h - 16, "sans", 48, INK, k, "c", clampsafe=False)
        k = prog(t, self.t_b, self.t_b + 1.2)
        arrow = P([(210, 1180), (390, 1060), (560, 1090), (760, 880)])
        ink(fx, trim(arrow, 0, k), INK, 1, 6, 2, 3)
        if k > 0.95: ink(fx, P([(730, 912), (762, 872), (794, 922)]), INK, 1, 6, 1.4, 4)
    def stars(self, fx, t):
        pts = [(200, 1360), (340, 1020), (470, 1190), (610, 880), (760, 1090), (700, 1380)]
        stars = [(80 + (i * 211) % 800, 830 + (i * 137) % 640) for i in range(16)]
        for i, (x, y) in enumerate(stars):
            if int(t * 3 + i) % 4: ink(fx, seg(x - 8, y, x + 8, y), INK, 0.7, 3, 0.5, i); ink(fx, seg(x, y - 8, x, y + 8), INK, 0.7, 3, 0.5, i + 30)
        k = prog(t, self.start + 0.2, self.t_b + 0.8)
        path = P(pts); pm = skia.PathMeasure(path, False)
        fx.cm.save(); eff = skia.DashPathEffect.Make([18, 14], 0); p = paint(INK, 0.8, 4, fill=False); p.setPathEffect(eff); fx.cm.drawPath(wob(trim(path, 0, k), 2, 3, fx.f, 20), p); fx.cm.restore()
        for i, (x, y) in enumerate(pts):
            big = i in (1, 4)
            if k < i / (len(pts) - 1) - 0.02: continue
            s = (30 if big else 14) * (1 + 0.1 * math.sin(step12(t) * 4 + i))
            st = star_poly(x, y, s * 0.45, s, 5 if not big else 6, step12(t) * 0.2)
            fill(fx, st, CORAL if i == 1 else YELLOW, 1, 1.0, i, True); ink(fx, st, INK, 1, 4, 1.0, i)
        for tt, (x, y) in ((self.t_a, pts[1]), (self.t_b, pts[4])): burst(fx, x, y, tt, t, 10, 40, 100, INK, 0.45, 4, 1)
    def tags(self, t): return [("count", "02")]
def build(start, end, words, variant=0): return Hands(start, end, words, variant)
