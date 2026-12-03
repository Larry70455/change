"""Night highway: one-point perspective road, scrolling dashes, headlight streaks."""
from lib import *

class Highway(Scene):
    name = "highway"
    def setup(self):
        self.label = f"HWY {'I-' + str(40 + self.variant * 15)}"
        v = self.variant
        self.vp = [(470, 1010), (560, 1090), (400, 960)][v]
        self.streaks = [(self.rng.uniform(-1, 1), self.rng.random() * 3.0, self.rng.choice([0, 1])) for _ in range(16)]
        self.t_run = self.wt("run", default=self.end - 1)
    def draw(self, fx, t):
        vx, vy = self.vp; u = t - self.start; bot = 1500
        d = eo3(prog(u, 0, 1.0))
        spread = 520
        def P_(s, side):   # point on road edge at depth s (0 = horizon, 1 = near)
            return (vx + side * spread * s, vy + (bot - vy) * s)
        # horizon + distant ridge
        ln(fx, seg(60, vy, 880, vy), WHITE, 0.55 * d, 1.8, glow=0.3)
        ridge = [(60, vy)] + [(60 + i * 50, vy - 18 - 34 * abs(noise1(i * 0.8, self.variant + 3))) for i in range(1, 17)] + [(880, vy)]
        ln(fx, P(ridge), WHITE, 0.25 * d, 1.4, glow=0)
        for side in (-1, 1):
            ln(fx, seg(*P_(0, side), *P_(1, side)), AMBER, 0.95 * d, 3.6, glow=0.8)
            ln(fx, seg(*P_(0, side * 1.28), *P_(1, side * 1.28)), WHITE, 0.3 * d, 1.5, glow=0)
        # scrolling centre dashes + reflector posts
        sp = 0.55
        for i in range(14):
            s0 = ((i + (t * sp * 3) % 1.0) / 14.0)
            s1 = s0 + 0.035
            a = seg(vx, vy + (bot - vy) * s0 ** 2, vx, vy + (bot - vy) * min(s1, 1) ** 2)
            ln(fx, a, WHITE, 0.85 * d * s0 ** 0.4, 1 + 5 * s0, glow=0.5)
            for side in (-1, 1):
                x = vx + side * spread * 1.28 * s0 ** 2; y = vy + (bot - vy) * s0 ** 2
                ln(fx, seg(x, y, x, y - 40 * s0 ** 2 - 2), AMBER, 0.6 * d, 1 + 3 * s0, glow=0.5)
        # headlight streaks
        for (lane, off, kind) in self.streaks:
            s = ((u * 0.55 + off) % 3.0) / 3.0
            if s < 0.03: continue
            sh = s ** 2.2; sl = max(s - 0.16, 0) ** 2.2
            ox = lane * 0.9
            head = (vx + ox * spread * 0.95 * sh, vy + (bot - vy) * sh * 0.96 + 4)
            tail = (vx + ox * spread * 0.95 * sl, vy + (bot - vy) * sl * 0.96 + 4)
            c = WHITE if kind == 0 else AMBER
            ln(fx, P([tail, head]), c, 0.9 * d * min(1, s * 4), 1 + 7 * sh, glow=1.0, gw=3)
            if sh > 0.02: dot(fx, head[0] - 9 * sh, head[1], 1 + 5 * sh, c, 0.9, 1.0); dot(fx, head[0] + 9 * sh, head[1], 1 + 5 * sh, c, 0.9, 1.0)
        # a glow on the horizon that swells on "run"
        k = smooth(prog(t, self.t_run - 0.2, self.t_run + 0.6))
        if self.variant == 2: k = max(k, 0.4)
        rgrad(fx, vx, vy, 420, AMBER, 0.16 + 0.35 * k, glow=0.6, sy=0.28)
    def tags(self, t): return [("SPD", f"{70 + 18 * math.sin(t * .7):05.1f}"), ("ODO", f"{48210 + (t - self.start) * 0.025:08.3f}")]

def build(start, end, words, variant=0): return Highway(start, end, words, variant)
