"""Jukebox. v0: a coin drops in, a mechanical arm swings a record onto the turntable, bulbs chase, speakers thump. v1: a spinning carousel of records under a bulb-lit marquee."""
from paper.plib import *
from paper.scenes.s_vinyl import disc, note

def bulb_ring(fx, pts, t, rate=6):
    for i, (x, y) in enumerate(pts):
        on = (i + int(t * rate)) % 3 == 0; dot(fx, x, y, 11, YELLOW if on else PAPERW, 1); ink(fx, circle(x, y, 11), INK, 1, 3, 0.5, i)
        if on: ring(fx, x, y, int(t * rate) / rate, t, 22, YELLOW, 0.2, 3)

class Jukebox(Scene):
    name = "jukebox"
    def setup(self):
        self.label = "jukebox " + str(self.variant); self.t_in = self.wt("song", default=self.start + 0.8)
    def draw(self, fx, t): (self.cab, self.carousel)[self.variant](fx, t)
    def cab(self, fx, t):
        u = t - self.start; x0, x1, y0, y1 = 200, 740, 820, 1490; rr = 270; cxj = (x0 + x1) / 2; b, _ = beat(t)
        pop = spr(u - 0.0, 10, 4.5); fx.cm.save(); fx.cm.translate(cxj, y1); fx.cm.scale(1 + 0.02 * b, max(pop, 0.001) * (1 + 0.02 * b)); fx.cm.translate(-cxj, -y1)
        body = P([(x0, y1), (x0, y0 + rr)] + [(cxj + rr * math.cos(math.radians(180 + 180 * i / 40)), y0 + rr + rr * math.sin(math.radians(180 + 180 * i / 40))) for i in range(41)] + [(x1, y0 + rr), (x1, y1)], True)
        piece(fx, body, CORAL, 1, 3, 7, 1.6, shadow=(14, 14), mul=False, off=(0, 0))
        halftone(fx, body, INK, (x0, y0, x1, y1), lambda x, y: 0.5 * ((x - x0) / (x1 - x0)) ** 2, 16, 5, 45, 0.5, False)
        win = P([(x0 + 50, y0 + 520), (x0 + 50, y0 + rr)] + [(cxj + (rr - 50) * math.cos(math.radians(180 + 180 * i / 40)), y0 + rr + (rr - 50) * math.sin(math.radians(180 + 180 * i / 40))) for i in range(41)] + [(x1 - 50, y0 + rr), (x1 - 50, y0 + 520)], True)
        piece(fx, win, PAPERW, 1, 4, 5, 1.2, shadow=None, mul=False, off=(0, 0))
        dcx, dcy, dr = cxj, y0 + 340, 125
        # the arm swaps records: a spare disc swings from the rack onto the turntable
        sw = eio(prog(t, self.start + 0.4, self.t_in + 0.4))
        for s_ in range(3): disc(fx, x0 + 85 + 0 * s_, y0 + 440 + 18 * s_ - 0, 60, 0, 30 + s_, 1.0, [YELLOW, PAPERW, CORAL][s_], shadow=None) if s_ < 3 - (1 if sw > 0.6 else 0) else None
        px = lerp(x0 + 85, dcx, sw); py = lerp(y0 + 440, dcy, sw) - 70 * math.sin(sw * math.pi)
        ang = (t - self.t_in) * 340 if t > self.t_in else 0.0
        if sw > 0: disc(fx, px, py, lerp(60, dr, sw), ang, 3, 1.0, YELLOW, shadow=None)
        ink(fx, P([(x0 + 70, y0 + 330), (lerp(x0 + 70, px, 0.5) , y0 + 300 - 40 * math.sin(sw * math.pi)), (px, py - 28)]), INK, 0.9, 8, 0.8, 4)
        # speakers thump
        for sx in (x0 + 38, x1 - 38):
            pass
        for sx in (x0 + 120, x1 - 120):
            sp = 1 + 0.14 * b; dot(fx, sx, y0 + 590, 44 * sp, INK); fx.cm.drawCircle(sx, y0 + 590, 26 * sp, paint(PAPERW, 0.35, 3, fill=False)); dot(fx, sx, y0 + 590, 10 * sp, CORAL)
        gr = rrect(cxj - 70, y0 + 560, 140, 70, 12); piece(fx, gr, INK, 1, 5, 4, 1, shadow=None, mul=False, off=(0, 0)); hatch(fx, gr, (cxj - 70, y0 + 560, cxj + 70, y0 + 630), PAPERW, 90, 12, 3, 0.45)
        # chasing bulbs around the arch
        bulb_ring(fx, [(cxj + (rr + 2) * math.cos(math.radians(180 + 180 * i / 18)) * 0.94, y0 + rr + (rr + 2) * math.sin(math.radians(180 + 180 * i / 18)) * 0.94) for i in range(19)], t, 7)
        for i in range(4): piece(fx, circle(x0 + 90 + i * 120, y0 + 640, 20), PAPERW if i != (int(t * 3) % 4) else YELLOW, 1, 7 + i, 4, 0.8, shadow=(4, 5), mul=False, off=(0, 0))
        fx.cm.restore()
        # coin drops into the slot, sparkle
        cy_ = lerp(790, 1050, eio(prog(t, self.start + 0.1, self.start + 0.5)))
        if t < self.start + 0.6: dot(fx, 820 + 0, cy_, 24, YELLOW); ink(fx, circle(820, cy_, 24), INK, 1, 4, 0.8, 5)
        if t > self.t_in:
            for i in range(8):
                ph = ((t - self.t_in) * 0.4 + i * 0.125) % 1.0; nx = 110 + (i * 131) % 720 + 20 * math.sin(t * 2 + i); ny = 1220 - 420 * ph
                if 800 < ny and (nx < 190 or nx > 750): note(fx, nx, ny, 1.2 - 0.5 * ph, 1 - ph ** 2, INK if i % 2 else CORAL)
        sparkle(fx, 820, 1050, 30 * max(0, 1 - (t - self.start - 0.5) / 0.4), YELLOW, 1, t * 4) if self.start + 0.5 < t < self.start + 0.9 else None
    def carousel(self, fx, t):
        u = t - self.start; n = 6; cx, cy = CX, 1180; b, _ = beat(t)
        spd = 0.9 + 0.5 * b; self.ph = getattr(self, "ph", 0.0); spin = u * 1.1 + 0.18 * math.sin(u * 2.2)
        # stage spotlight cones + marquee
        for sd in (-1, 1): fx.cm.drawPath(P([(cx + sd * 120, 830), (cx + sd * 40, 830), (cx + sd * 270, 1380), (cx + sd * 440, 1380)], True), paint(YELLOW, 0.32, mul=True))
        mq = rrect(120, 830, 700, 110, 22); piece(fx, mq, INK, 1, 3, 6, 1.0, shadow=(10, 12), mul=False, off=(0, 0))
        msg = "  A SONG OR TWO  *  "; w_ = text_w("sans", 52, msg); off = (u * 130) % w_
        fx.cm.save(); fx.cm.clipRect(skia.Rect.MakeXYWH(135, 840, 670, 90), skia.ClipOp.kIntersect, True)
        for q in range(-1, 4): ptxt(fx, msg, 135 - off + q * w_, 905, "sans", 52, YELLOW, 1.0, clampsafe=False)
        fx.cm.restore()
        for i in range(28): dot(fx, 130 + 680 * i / 27, 830 if i % 2 else 940, 5, YELLOW if (i + int(t * 7)) % 2 else PAPERW)
        items = []
        for i in range(n):
            a = spin + 2 * math.pi * i / n; z = math.sin(a); items.append((z, cx + 320 * math.cos(a), cy + 100 * z, 0.62 + 0.38 * (z + 1) / 2, i))
        piece(fx, rrect(110, 1330, 720, 40, 20), INK, 1, 4, 5, 1.0, shadow=(8, 9), mul=False, off=(0, 0))
        for z, x, y, s, i in sorted(items):
            disc(fx, x, y, 140 * s, u * 300 * (1 if i % 2 else -1), i * 3, 1.0, [CORAL, YELLOW, PAPERW][i % 3], shadow=(8, 10))
        for i in range(9): fx.cm.drawLine(cx - 240 + i * 60, 1470, cx - 240 + i * 60, 1470 - 20 - 70 * abs(noise1(i * 0.6 + t * 5, 4)) - 40 * b, paint(CORAL if i % 2 else YELLOW, 1, 14, fill=False))
    def tags(self, t): return []
def build(start, end, words, variant=0): return Jukebox(start, end, words, variant)
