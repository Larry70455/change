"""Here's to the good: two vessels slide in and clink. v0 tumblers, v1 bottles, v2 champagne flutes."""
from paper.plib import *

def vessel(fx, kind, x, y, ang, liquid, seed, fillk=0.62, t=0.0):
    fx.cm.save(); fx.cm.translate(x, y); fx.cm.rotate(ang)
    if kind == 0:     # tumbler
        g = P([(-82, -175), (82, -175), (62, 140), (-62, 140)], True); lq = P([(-76 + 0, -175 + 175 * (1 - fillk) * 1.0), (76, -175 + 175 * (1 - fillk)), (62, 140), (-62, 140)], True)
        fill(fx, lq, liquid, 1, 1.5, seed, True); piece(fx, g, PAPERW, 0.35, seed, 6, 1.4, shadow=(9, 10), mul=False, off=(0, 0)); ink(fx, g, INK, 1, 6, 1.4, seed)
        for k in range(3): ink(fx, seg(-48 + k * 8, -80 + k * 90, -40 + k * 8, -20 + k * 90), PAPERW, 0.8, 6, 1.0, k)
    elif kind == 1:   # bottle
        body = P([(-60, 150), (-60, -40), (-46, -110), (-22, -150), (-22, -265), (22, -265), (22, -150), (46, -110), (60, -40), (60, 150)], True)
        fill(fx, body, liquid, 0.95, 1.4, seed, True); piece(fx, body, PAPERW, 0.25, seed, 6, 1.2, shadow=(9, 10), mul=False, off=(0, 0)); ink(fx, body, INK, 1, 6, 1.2, seed)
        piece(fx, rect(-60, -10, 120, 100), PAPERW, 1, seed + 3, 3.5, 0.8, shadow=None, mul=False, off=(0, 0)); ptxt(fx, "No.2", 0, 52, "serif", 40, INK, 1, "c", clampsafe=False)
        piece(fx, rect(-26, -285, 52, 26), INK, 1, seed + 4, 3, 0.6, shadow=None, mul=False, off=(0, 0))
    else:             # flute
        g = P([(-46, -250), (46, -250), (34, 60), (6, 110), (6, 190), (46, 205), (46, 218), (-46, 218), (-46, 205), (-6, 190), (-6, 110), (-34, 60)], True)
        lq = P([(-45, -250 + 250 * (1 - fillk)), (45, -250 + 250 * (1 - fillk)), (34, 60), (-34, 60)], True)
        fill(fx, lq, liquid, 0.95, 1.2, seed, True); piece(fx, g, PAPERW, 0.3, seed, 5.5, 1.2, shadow=(8, 9), mul=False, off=(0, 0)); ink(fx, g, INK, 1, 5.5, 1.2, seed)
        for k in range(6):
            ph = ((step12(t) * 0.5 + k * 0.173) % 1.0); dot(fx, -22 + (k * 17) % 44, 55 - 280 * ph, 4 + (k % 3), PAPERW, 0.95 * (1 - ph * 0.3)); 
    fx.cm.restore()

class Clink(Scene):
    name = "clink"
    def setup(self):
        self.label = ("tumblers", "bottles", "flutes")[self.variant]; self.t_c = max(self.wt("good", default=self.start + 1.4), self.start + 0.9)
    def draw(self, fx, t):
        v = self.variant; u = t - self.start; cy = (1330, 1320, 1290)[v]
        k = eio(prog(t, self.start + 0.1, self.t_c)); after = smooth(prog(t, self.t_c + 0.05, self.t_c + 0.9))
        off = lerp(330, 118, k) + 40 * after; tilt = lerp(3, 13, k) - 8 * after
        sway = 2.2 * math.sin(step12(t) * 3) if t > self.t_c else 0
        vessel(fx, v, CX - off, cy, tilt + sway, CORAL if v != 2 else YELLOW, 1, 0.62, t)
        vessel(fx, v, CX + off, cy, -tilt - sway, YELLOW if v != 2 else CORAL, 2, 0.55, t)
        topy = cy - (175, 265, 250)[v] - 4
        if t >= self.t_c:
            burst(fx, CX, topy + 20, self.t_c, t, 14, 60, 190, INK, 0.5, 6, 3)
            age = t - self.t_c
            for i in range(8):     # splash droplets arcing out
                a = -math.pi * (0.15 + 0.7 * i / 7); sp = 360 * (0.6 + 0.4 * ((i * 37) % 7) / 7); px_ = CX + sp * math.cos(a) * age * 1.1; py_ = topy + sp * math.sin(a) * age + 700 * age * age * 0.5
                if age < 0.9: dot(fx, px_, py_, 7 * (1 - age / 0.9) + 2, CORAL if i % 2 else YELLOW, 0.95, True)
            s = eback(prog(age, 0, 0.18)) * (1 - smooth(prog(age, 0.9, 1.3))); stamp(fx, "CLINK!", CX, topy - 80, -6, INK, 54, 1.0, max(s, 0.001)) if s > 0.02 else None
    def tags(self, t): return [("cheers", "x2")]
def build(start, end, words, variant=0): return Clink(start, end, words, variant)
