"""Hallway seen through a doorframe: warm light spills from the far room; two laughs ripple out."""
from lib import *

class Hall(Scene):
    name = "hall"; label = "HALLWAY"
    def setup(self):
        self.t_me = self.wt("me", default=self.start + 3); self.t_you = self.wt("you", default=self.start + 4)
    def draw(self, fx, t):
        u = t - self.start; d = eo3(prog(u, 0, 1.2))
        N = (70, 790, 870, 1500); vx, vy = 470, 1110; F = (vx - 62, vy - 92, vx + 62, vy + 82)
        def R(e): return tuple(lerp(a, b, e) for a, b in zip(N, F))
        def E(i): return i / (i + 1.35)
        light = 0.35 + 0.65 * smooth(u / self.dur)
        # light spilling out of the far doorway: onto the floor + a soft bloom
        rgrad(fx, vx, vy, 520, AMBER, 0.45 * light * d, glow=0.7, sy=1.1)
        spill = P([(F[0] + 10, F[3]), (F[2] - 10, F[3]), (N[2] - 140, N[3]), (N[0] + 140, N[3])], True)
        fillp(fx, spill, AMBER, 0.13 * light * d, glow=0.5)
        for k in range(-3, 4): ln(fx, seg(vx + k * 12, F[3], vx + k * 130, N[3]), AMBER, 0.16 * light * d, 1.3, glow=0.3)
        # corridor frames
        for i in range(0, 8):
            x0, y0, x1, y1 = R(E(i)); a = (0.9 - i * 0.08) * d
            ln(fx, rect(x0, y0, x1 - x0, y1 - y0), WHITE if i else AMBER, a * (0.5 if i else 0.9), 2.2 if i == 0 else 1.5, glow=0.4 if i == 0 else 0)
        for (cx_, cy_, n_) in ((N[0], N[1], 0), (N[2], N[1], 1), (N[0], N[3], 2), (N[2], N[3], 3)):
            fcx = F[0] if n_ in (0, 2) else F[2]; fcy = F[1] if n_ in (0, 1) else F[3]
            ln(fx, seg(cx_, cy_, fcx, fcy), WHITE, 0.55 * d, 1.6, glow=0.2)
        # far doorframe (the lit room)
        ln(fx, rect(F[0], F[1], F[2] - F[0], F[3] - F[1]), AMBER, 0.95 * d, 3.2, glow=1.0)
        fillp(fx, rect(F[0], F[1], F[2] - F[0], F[3] - F[1]), AMBER, 0.55 * light * d, glow=1.0)
        # doors on the side walls
        for (i0, i1, side) in ((2, 3.2, 0), (4.2, 5.2, 1)):
            a, b = R(E(i0)), R(E(i1)); x = (lambda r: r[0] if side == 0 else r[2])
            ln(fx, P([(x(a), a[3]), (x(a), a[1] + (a[3] - a[1]) * 0.28), (x(b), b[1] + (b[3] - b[1]) * 0.28), (x(b), b[3])]), WHITE, 0.55 * d, 1.8, glow=0.2)
        # two laughs: concentric arcs out of the doorway, one per voice
        for (tl, off) in ((self.t_me, -34), (self.t_you, 34)):
            e = prog(t, tl, tl + 1.3)
            if 0 < e < 1:
                for k in range(3):
                    ee = clamp(e - k * 0.12)
                    if ee <= 0: continue
                    ln(fx, arc(vx + off, vy, 40 + 340 * ee, 200, 340, 28), AMBER, 0.7 * (1 - ee), 2.4, glow=1.0)
        # dust motes drifting in the light
        for i in range(26):
            r = random.Random(i); x = vx + r.uniform(-1, 1) * 220 * (0.4 + r.random()); y = vy + 40 + ((r.random() * 330 + t * 14 * (0.5 + r.random())) % 330)
            dot(fx, x, y, 1.5 + r.random(), AMBER, 0.5 * light * d, 0.8)
    def tags(self, t): return [("LUX", f"{120 + 380 * smooth((t - self.start) / self.dur):05.1f}"), ("DIST", f"{14.0 - 3 * self.u(t):05.2f}m")]

def build(start, end, words, variant=0): return Hall(start, end, words, variant)
