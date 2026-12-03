"""Two small glowing handprints side by side."""
from lib import *

def hand_path():
    parts = []
    palm = rrect(-62, -35, 124, 130, 48)
    parts.append(palm)
    for (bx, by, ang, L, wd) in ((-44, -20, -14, 120, 31), (-15, -34, -4, 142, 32), (16, -34, 4, 136, 32), (45, -18, 16, 108, 29)):
        cap = rrect(-wd / 2, -L, wd, L + 20, wd / 2)
        parts.append(xform(cap, mat(bx, by, ang, 1, 1, 0, 0)))
    th = rrect(-18, -92, 36, 112, 18); parts.append(xform(th, mat(-64, 40, -58, 1, 1, 0, 0)))
    out = parts[0]
    for q in parts[1:]:
        r = skia.Op(out, q, skia.PathOp.kUnion_PathOp)
        if r is not None: out = r
    return out

_HAND = None

class Hands(Scene):
    name = "hands"
    def setup(self):
        global _HAND
        if _HAND is None: _HAND = hand_path()
        self.label = "PRINT x2"
        self.t_a = self.wt("two", default=self.start + 0.3); self.t_b = self.wt("miracles", default=self.start + 1.2)
    def draw(self, fx, t):
        if self.variant == 1: return self.chart(fx, t)
        if self.variant == 2: return self.stars(fx, t)
        v = self.variant
        sc = [1.35, 1.05, 1.6][v]; y = [1190, 1170, 1180][v]; gap = [170, 125, 190][v]
        rot = [(-6, 6), (-14, 14), (4, -4)][v]
        for i, (side, ta) in enumerate(((-1, self.t_a), (1, self.t_b))):
            d = eo3(prog(t, ta, ta + 1.1))
            if d <= 0: continue
            m = mat(470 + side * gap, y, rot[i], sc * (-1 if side > 0 else 1), sc)
            pth = xform(_HAND, m)
            pulse = 1 + 0.025 * math.sin(t * 5 + i)
            for k, (gs, al) in enumerate(((1.0, 0.95), (1.1, 0.35), (1.22, 0.14))):
                q = xform(pth, mat(0, 0, 0, gs * pulse, gs * pulse, 470 + side * gap, y)) if k else pth
                ln(fx, trim(q, 0, d), AMBER, al, 3.6 - k, glow=0.9 if k == 0 else 0.4)
            fillp(fx, pth, AMBER, 0.10 * d, glow=0.7)
            # print ridges (concentric arcs on the palm) + creases
            for r_ in (20, 34, 48):
                ln(fx, trim(xform(arc(0, 40, r_, 190, 350, 24), m), 0, d), WHITE, 0.28, 1.3, glow=0)
            ln(fx, trim(xform(P([(-45, 28), (-10, 44), (40, 30)]), m), 0, d), WHITE, 0.28, 1.3, glow=0)
        # two sparks of "miracle" when the second print lands
        sparks(fx, 470 + gap, y - 150 * sc, self.t_b + 0.5, t, n=12, speed=240, life=1.0, seed=21, gravity=-60)
    def chart(self, fx, t):
        """chorus 2: a doorframe growth chart with two measuring marks climbing"""
        u = t - self.start; d = eo3(prog(u, 0, 0.7)); base, top = 1470, 850
        for ci, (cx, ta, hh, lab) in enumerate(((300, self.t_a, 520, "1"), (640, self.t_b, 430, "2"))):
            ln(fx, seg(cx, base, cx, top), WHITE, 0.6 * d, 2.2, glow=0.1); ln(fx, seg(cx + 44, base, cx + 44, top), WHITE, 0.25 * d, 1.2, glow=0)
            for i in range(0, 20):
                y = base - i * 31; big = i % 5 == 0
                ln(fx, seg(cx, y, cx + (44 if big else 24), y), WHITE if not big else AMBER, (0.85 if big else 0.4) * d, 2 if big else 1.2, glow=0.3 if big else 0)
                if big and i: txt(fx, f"{i*3:02d}", cx - 12, y + 6, "mono", 15, WHITE, 0.5 * d, "r", clampsafe=False)
            for j, frac in enumerate((0.25, 0.5, 0.75)):      # faded older marks
                y = base - hh * frac; ln(fx, seg(cx - 30, y, cx + 74, y), WHITE, 0.22 * d, 1.4, glow=0); txt(fx, f"age {j*3+3}", cx + 82, y + 5, "mono", 14, WHITE, 0.3 * d)
            g = eo3(prog(t, ta, ta + 1.5)); y = base - hh * g
            if g > 0:
                ln(fx, P([(cx - 46, y), (cx + 90, y)]), AMBER, 1.0, 5, glow=1.0)
                ln(fx, P([(cx - 46, y), (cx - 70, y - 14), (cx - 70, y + 14)], True), AMBER, 1.0, 2.5, glow=1.0)
                txt(fx, f"No.{lab}  {int(60 + hh / 5 * g)}cm", cx + 98, y + 6, "mono", 20, AMBER, 0.95, glow=0.5, clampsafe=False)
                if g > 0.97: sparks(fx, cx + 20, y, ta + 1.5, t, n=10, speed=200, life=0.7, seed=ci + 40, gravity=-40)
        ln(fx, seg(150, base, 800, base), AMBER, 0.8 * d, 2.6, glow=0.5)

    def stars(self, fx, t):
        """final chorus: the two handprints redrawn as constellations"""
        u = t - self.start; d = eo3(prog(u, 0, 1.4))
        tips = [(-44, -20, -14, 120), (-15, -34, -4, 142), (16, -34, 4, 136), (45, -18, 16, 108)]
        for side, ta in ((-1, self.t_a), (1, self.t_b)):
            sc = 1.5; ox, oy = 470 + side * 175, 1190
            def M(p): return (ox + side * p[0] * sc, oy + p[1] * sc)
            pts = [(-58, 96)]
            th = (-64 + 92 * math.sin(math.radians(-58)), 40 - 92 * math.cos(math.radians(-58)))
            pts += [(-64, 40), th, (-64, 40)]
            for (bx, by, ang, L) in tips:
                a = math.radians(ang); pts += [(bx, by), (bx + L * math.sin(a), by - L * math.cos(a)), (bx, by)]
            pts += [(58, 96)]
            g = eo3(prog(t, ta, ta + 1.8))
            path = P([M(p) for p in pts]); ln(fx, trim(path, 0, g), AMBER, 0.85, 2, glow=0.8)
            ln(fx, trim(xform(_HAND, mat(ox, oy, 0, side * sc * -1, sc)), 0, g), WHITE, 0.16, 1.4, glow=0.1)
            for i, p in enumerate(pts):
                if i / len(pts) > g: break
                x, y = M(p); tw = 0.55 + 0.45 * math.sin(t * 3 + i * 1.7) ** 2; big = i % 3 == 1
                dot(fx, x, y, (5.5 if big else 3) * (0.8 + 0.4 * tw), WHITE if big else AMBER, 0.95 * tw, 1.4)
                if big:
                    for k in (0, 1): ln(fx, seg(x - 12 * tw, y, x + 12 * tw, y) if k == 0 else seg(x, y - 12 * tw, x, y + 12 * tw), WHITE, 0.6 * tw, 1.4, glow=0.8)
        ln(fx, arc(470, 1100, 120, 200, 340, 30), AMBER, 0.35 * d, 1.5, glow=0.6)   # a small arc between them
        for i in range(30):
            r = random.Random(100 + i); dot(fx, r.uniform(80, 860), r.uniform(830, 1480), 1.2, WHITE, 0.25 + 0.2 * math.sin(t * 2 + i), 0.2)

    def tags(self, t): return [("PRINTS", f"{int(t >= self.t_a) + int(t >= self.t_b):02d}/02"), ("TEMP", "36.6C")]

def build(start, end, words, variant=0): return Hands(start, end, words, variant)
