"""Jukebox. v0: arched cabinet with chasing bulbs and a spinning disc. v1: a carousel of records."""
from paper.plib import *

def note(fx, x, y, s=1.0, a=1.0, c=INK):
    dot(fx, x, y, 11 * s, c, a); ink(fx, seg(x + 10 * s, y, x + 10 * s, y - 52 * s), c, a, 4 * s, 0.6, 3)
    ink(fx, P([(x + 10 * s, y - 52 * s), (x + 30 * s, y - 40 * s), (x + 24 * s, y - 24 * s)]), c, a, 4 * s, 0.6, 4)

class Jukebox(Scene):
    name = "jukebox"
    def setup(self):
        self.label = "jukebox " + str(self.variant); self.t_in = self.wt("song", default=self.start + 0.8)
    def draw(self, fx, t):
        if self.variant == 1: return self.carousel(fx, t)
        u = t - self.start; x0, x1, y0, y1 = 220, 720, 830, 1490; rr = 250; cxj = (x0 + x1) / 2
        pop = eback(prog(u, 0, 0.5)); fx.cm.save(); fx.cm.translate(cxj, y1); fx.cm.scale(1, 0.6 + 0.4 * pop); fx.cm.translate(-cxj, -y1)
        body = P([(x0, y1), (x0, y0 + rr)] + [(cxj + rr * math.cos(math.radians(180 + 180 * i / 40)), y0 + rr + rr * math.sin(math.radians(180 + 180 * i / 40))) for i in range(41)] + [(x1, y0 + rr), (x1, y1)], True)
        piece(fx, body, CORAL, 1, 3, 7, 1.6, shadow=(14, 14), mul=False, off=(0, 0))
        halftone(fx, body, INK, (x0, y0, x1, y1), lambda x, y: 0.55 * ((x - x0) / (x1 - x0)) ** 2, 16, 5, 45, 0.5, False)
        win = P([(x0 + 50, y0 + 520), (x0 + 50, y0 + rr)] + [(cxj + (rr - 50) * math.cos(math.radians(180 + 180 * i / 40)), y0 + rr + (rr - 50) * math.sin(math.radians(180 + 180 * i / 40))) for i in range(41)] + [(x1 - 50, y0 + rr), (x1 - 50, y0 + 520)], True)
        piece(fx, win, PAPERW, 1, 4, 5, 1.2, shadow=None, mul=False, off=(0, 0))
        # spinning disc in the window
        dcx, dcy, dr = cxj, y0 + 330, 120
        dot(fx, dcx, dcy, dr, INK); fx.cm.drawCircle(dcx, dcy, dr * 0.62, paint(PAPERW, 0.25, 2, fill=False)); dot(fx, dcx, dcy, 42, YELLOW)
        a = step12(t) * 210; dot(fx, dcx + 70 * math.cos(math.radians(a)), dcy + 70 * math.sin(math.radians(a)), 7, PAPERW)
        # chasing bulbs along the arch
        for i in range(17):
            ang = math.radians(180 + 180 * i / 16); bx_ = cxj + (rr + 3) * math.cos(ang) * 0.93; by_ = y0 + rr + (rr + 3) * math.sin(ang) * 0.93
            on = (i + int(t * 6)) % 3 == 0
            dot(fx, bx_, by_, 11, YELLOW if on else PAPERW, 1); ink(fx, circle(bx_, by_, 11), INK, 1, 3, 0.5, i)
        # lower panel: grille, coin slot, buttons
        gr = rrect(x0 + 50, y0 + 530, x1 - x0 - 100, 80, 16); piece(fx, gr, INK, 1, 5, 4, 1, shadow=None, mul=False, off=(0, 0)); hatch(fx, gr, (x0, y0 + 530, x1, y0 + 610), PAPERW, 90, 14, 3, 0.45)
        for i in range(4): piece(fx, circle(x0 + 110 + i * 100, y0 + 636, 22), PAPERW if i != (int(t * 2) % 4) else YELLOW, 1, 7 + i, 4, 0.8, shadow=(4, 5), mul=False, off=(0, 0))
        fx.cm.restore()
        if u > 0.5:   # notes float up out of the cabinet on twos
            for i in range(6):
                ph = (step12(t) * 0.32 + i * 0.19) % 1.0; nx = 130 + (i * 137) % 640 if i % 2 else 760 + 10 * i; ny = 1280 - 480 * ph
                if nx < 880: note(fx, nx, ny, 1.1 - 0.4 * ph, 1 - ph ** 2, INK if i % 2 else CORAL)
    def carousel(self, fx, t):
        u = t - self.start; n = 6; spin = step12(t) * 0.55; cx, cy = CX, 1170
        items = []
        for i in range(n):
            a = spin + 2 * math.pi * i / n; z = math.sin(a)       # z: 1 = front
            items.append((z, cx + 310 * math.cos(a), cy + 110 * z, 0.62 + 0.38 * (z + 1) / 2, i))
        for z, x, y, s, i in sorted(items):
            r = 150 * s
            piece(fx, circle(x, y, r), INK, 1, i * 3, 5, 1.3, shadow=(8, 10), mul=False)
            lab = circle(x, y, r * 0.38); fill(fx, lab, [CORAL, YELLOW, PAPERW][i % 3], 1, 1, i, False); ink(fx, lab, INK, 1, 3, 0.8, i)
            fx.cm.drawCircle(x, y, r * 0.78, paint(PAPERW, 0.2, 2, fill=False)); dot(fx, x, y, 5, INK)
        ptxt(fx, "NOW PLAYING", cx, cy + 300, "mono", 30, INK, 0.9, "c", clampsafe=False)
        for i in range(5): fx.cm.drawLine(cx - 120 + i * 60, cy + 340, cx - 120 + i * 60, cy + 340 - 40 * abs(math.sin(step12(t) * 3 + i)) - 8, paint(CORAL, 1, 12, fill=False))
    def tags(self, t): return [("coins", "1")]
def build(start, end, words, variant=0): return Jukebox(start, end, words, variant)
