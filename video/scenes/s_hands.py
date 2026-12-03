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
    def tags(self, t): return [("PRINTS", f"{int(t >= self.t_a) + int(t >= self.t_b):02d}/02"), ("TEMP", "36.6C")]

def build(start, end, words, variant=0): return Hands(start, end, words, variant)
