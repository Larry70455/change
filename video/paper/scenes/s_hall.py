"""Bridge: a slow dolly down a corridor of paper doors; a door swings open into warm light on every line, lamps flicker, dust drifts."""
from paper.plib import *

class Hall(Scene):
    name = "hall"
    def setup(self):
        self.label = "hallway"; self.lt = [self.line_t(li) for li in self.lines]
    def wall(self, s): return lerp(60, 400, s), lerp(800, 1000, s), lerp(1500, 1250, s)
    def draw(self, fx, t):
        u = t - self.start; b, _ = beat(t)
        push = 1 + 0.16 * eio(prog(u, 0, self.dur)); fx.cm.save(); fx.cm.translate(CX, 1125); fx.cm.scale(push, push); fx.cm.translate(-CX, -1125)
        wl = P([(60, 800), (400, 1000), (400, 1250), (60, 1500)], True); wr = P([(880, 800), (540, 1000), (540, 1250), (880, 1500)], True)
        fill(fx, wl, CORAL, 1, 0.8, 1, False); fill(fx, wr, YELLOW, 1, 0.8, 2, False)
        halftone(fx, wl, INK, (60, 800, 400, 1500), lambda x, y: 0.7 * (1 - (x - 60) / 340), 15, 6, 60, 0.7, False); halftone(fx, wr, CORAL, (540, 800, 880, 1500), lambda x, y: 0.5 * (x - 540) / 340, 15, 6, 120, 0.8, True)
        back = rect(400, 1000, 140, 250); fill(fx, back, PAPERW, 1, 0.6, 3, False); ink(fx, back, INK, 1, 4, 0.8, 3)
        for q in range(10): a = math.radians(q * 36 + t * 20); ink(fx, seg(470 + 40 * math.cos(a), 1125 + 40 * math.sin(a), 470 + 90 * math.cos(a), 1125 + 90 * math.sin(a)), YELLOW, 0.8, 5, 0.8, q)
        for p_ in (wl, wr): ink(fx, p_, INK, 1, 6, 1.0, 4)
        fl = P([(60, 1500), (400, 1250), (540, 1250), (880, 1500)], True); fill(fx, fl, PAPER, 1, 0.6, 4, False)
        for q in range(-8, 10):        # floor boards scroll toward the camera
            ph = ((q * 0.2 + u * 0.35) % 1.0); y = lerp(1250, 1500, ph ** 1.8); xl = lerp(400, 60, ph ** 1.8); xr = lerp(540, 880, ph ** 1.8); fx.cm.drawLine(xl, y, xr, y, paint(INK, 0.3, 2.4, fill=False))
        for q in range(-5, 6): fx.cm.drawLine(470 + q * 24, 1250, 470 + q * 150, 1500, paint(INK, 0.22, 2, fill=False))
        ink(fx, fl, INK, 1, 5, 1.0, 5)
        cl = P([(60, 800), (400, 1000), (540, 1000), (880, 800)], True); hatch(fx, cl, (60, 800, 880, 1000), INK, 0, 22, 2.2, 0.25)
        doors = [(0.06, 0.30, -1, 0), (0.12, 0.34, 1, 1), (0.40, 0.58, -1, 2), (0.45, 0.62, 1, 3), (0.66, 0.80, -1, 1), (0.70, 0.84, 1, 2)]
        for i, (s0, s1, side, li_) in enumerate(doors):
            def P3(s, f): x, yt, yb = self.wall(s); x = x if side < 0 else 940 - x; return (x, lerp(yb, yt, f))
            a0, a1 = P3(s0, 0.0), P3(s1, 0.0); b0, b1 = P3(s0, 0.86), P3(s1, 0.86)
            to = self.lt[min(li_, len(self.lt) - 1)] + (0.0 if i % 2 == 0 else 0.35); op = spr(t - to, 9, 4.5) if (t >= to and i < 4) else 0.0; opc = clamp(op, 0, 1.0)
            # open door = bright doorway, with the leaf swung back toward the wall
            quad = P([a0, a1, b1, b0], True); piece(fx, quad, INK if opc < 0.02 else PAPERW, 1, i + 7, 4, 0.8, shadow=None, mul=False, off=(0, 0))
            if opc > 0.02:
                halftone(fx, quad, YELLOW, (min(a0[0], a1[0]), min(b0[1], b1[1]), max(a0[0], a1[0]), max(a0[1], a1[1])), lambda x, y: 0.75, 10, 4.5, 30, 1.0, False)
                lf = P([a0, (lerp(a0[0], a1[0], 0.35 * opc), lerp(a0[1], a1[1], 0.35 * opc) - 4 * opc), (lerp(b0[0], b1[0], 0.35 * opc), lerp(b0[1], b1[1], 0.35 * opc) + 8 * opc), b0], True)
                piece(fx, lf, CORAL if side < 0 else INK, 1, i + 20, 3.5, 0.6, shadow=None, mul=False, off=(0, 0))
                mx, my = (a0[0] + a1[0]) / 2, (a0[1] + b0[1]) / 2; ring(fx, mx, my, to, t, 110, YELLOW, 0.5, 6)
                for q in range(4): ink(fx, seg(mx, my, mx + (-1 if side < 0 else 1) * (60 + 40 * q) * opc, my + 24 * (q - 1.5) * opc * 0.8), YELLOW, 0.55, 5, 0.8, q + i)
            else: hn = P3((s0 + s1) / 2, 0.45); dot(fx, hn[0], hn[1], 6, YELLOW)
        for sd in (-1, 1):   # lamps flicker
            for k in range(3):
                s = 0.2 + 0.28 * k; x, yt, yb = self.wall(s); x = x if sd < 0 else 940 - x; ly = yt + 55
                lit = math.sin(t * (3 + k) + sd * 2 + k * 5) > -0.55 or int(t * 12) % 7 != 0
                if lit: dot(fx, x + sd * 0 + (70 if sd < 0 else -70) * s * 0, ly + 36, 26 + 6 * b, YELLOW, 0.4)
                dot(fx, x, ly + 36, 15, YELLOW if lit else PAPERW); ink(fx, circle(x, ly + 36, 15), INK, 1, 3, 0.5, k); fx.cm.drawLine(x, ly - 4, x, ly + 20, paint(INK, 1, 3, fill=False))
        for q in range(16): dot(fx, 140 + (q * 211) % 640 + 18 * math.sin(t * 0.8 + q), 820 + ((q * 97 + t * 25) % 640), 3, INK, 0.3)
        fx.cm.restore()
    def tags(self, t): return []
def build(start, end, words, variant=0): return Hall(start, end, words, variant)
