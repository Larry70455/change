"""Bridge: a corridor of paper doors; a door swings open into warm light on every line."""
from paper.plib import *

class Hall(Scene):
    name = "hall"
    def setup(self):
        self.label = "hallway"; self.lt = [self.line_t(li) for li in self.lines]
    def wall(self, s):   # near (s=0) .. far (s=1) -> (x_left, y_top, y_bot) for the left wall
        return lerp(60, 400, s), lerp(800, 1000, s), lerp(1500, 1250, s)
    def draw(self, fx, t):
        u = t - self.start; vp = (CX, 1125); push = eo3(prog(u, 0, self.dur))
        wl = P([(60, 800), (400, 1000), (400, 1250), (60, 1500)], True); wr = P([(880, 800), (540, 1000), (540, 1250), (880, 1500)], True)
        fill(fx, wl, CORAL, 1, 0.8, 1, False); fill(fx, wr, YELLOW, 1, 0.8, 2, False)
        halftone(fx, wl, INK, (60, 800, 400, 1500), lambda x, y: 0.7 * (1 - (x - 60) / 340), 15, 6, 60, 0.7, False); halftone(fx, wr, CORAL, (540, 800, 880, 1500), lambda x, y: 0.5 * (x - 540) / 340, 15, 6, 120, 0.8, True)
        back = rect(400, 1000, 140, 250); fill(fx, back, PAPERW, 1, 0.6, 3, False); ink(fx, back, INK, 1, 4, 0.8, 3)
        for p_ in (wl, wr): ink(fx, p_, INK, 1, 6, 1.0, 4)
        fl = P([(60, 1500), (400, 1250), (540, 1250), (880, 1500)], True); fill(fx, fl, PAPER, 1, 0.6, 4, False); hatch(fx, fl, (60, 1250, 880, 1500), INK, 90, 28, 2.6, 0.4); ink(fx, fl, INK, 1, 5, 1.0, 5)
        cl = P([(60, 800), (400, 1000), (540, 1000), (880, 800)], True); hatch(fx, cl, (60, 800, 880, 1000), INK, 0, 22, 2.2, 0.25)
        doors = [(0.06, 0.30, -1), (0.12, 0.34, 1), (0.40, 0.58, -1), (0.45, 0.62, 1), (0.66, 0.80, -1), (0.70, 0.84, 1)]
        for i, (s0, s1, side) in enumerate(doors):
            def P3(s, f):    # point on the wall at depth s, height fraction f (0=floor,1=ceiling)
                x, yt, yb = self.wall(s); x = x if side < 0 else 940 - x; return (x, lerp(yb, yt, f))
            a0, a1 = P3(s0, 0.0), P3(s1, 0.0); b0, b1 = P3(s0, 0.86), P3(s1, 0.86)
            quad = P([a0, a1, b1, b0], True)
            li_i = int(i // 2) if i < 4 else int(i // 2); opened = t >= (self.lt[min(i // 2 + (0 if i % 2 == 0 else 0), len(self.lt) - 1)] + (0.0 if i % 2 == 0 else 0.5)) if i < 8 else False
            if i >= 6: opened = False
            piece(fx, quad, INK if not opened else PAPERW, 1, i + 7, 4, 0.8, shadow=None, mul=False, off=(0, 0))
            if opened:
                halftone(fx, quad, YELLOW, (min(a0[0], a1[0]), min(b0[1], b1[1]), max(a0[0], a1[0]), max(a0[1], a1[1])), lambda x, y: 0.7, 10, 4.5, 30, 1.0, False)
            else:
                hn = P3((s0 + s1) / 2, 0.45); dot(fx, hn[0], hn[1], 6, YELLOW); 
        for sd in (-1, 1):   # hanging lamps
            for k in range(3):
                s = 0.2 + 0.28 * k; x, yt, yb = self.wall(s); x = x if sd < 0 else 940 - x
                lx = lerp(x, CX, 0.15 + 0.3 * s * 0.0); ly = lerp(yt + 30, yt + 80, 0.5)
                lit = (k + int(t * 2)) % 3 != 0
                dot(fx, lx, ly + 36, 15, YELLOW if lit else PAPERW); ink(fx, circle(lx, ly + 36, 15), INK, 1, 3, 0.5, k); fx.cm.drawLine(lx, ly - 4, lx, ly + 20, paint(INK, 1, 3, fill=False))
    def tags(self, t): return [("doors", f"{sum(1 for x in self.lt if t >= x)}")]
def build(start, end, words, variant=0): return Hall(start, end, words, variant)
