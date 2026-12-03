"""A match strikes; the flame is line-art."""
from lib import *

def flame(fx, x, y, s, t, a=1.0, seed=0):
    """layered teardrop flames, base at (x,y), height ~ 250*s"""
    if s <= 0.01: return
    for k, (hk, wk, c, al, wd) in enumerate(((1.0, 1.0, AMBER, 0.95, 3.4), (0.72, 0.68, AMBER, 0.75, 2.4), (0.45, 0.4, WHITE, 0.85, 2.0))):
        h = 290 * s * hk * (1 + 0.06 * noise1(t * 7 + k, seed)); w = 70 * s * wk
        sway = 16 * s * noise1(t * 4.5 + k * 2, seed + 1) * hk; tipx = x + sway
        p = skia.Path(); p.moveTo(x, y)
        p.cubicTo(x - w * 1.25, y - h * 0.25, x - w * 0.55, y - h * 0.68, tipx, y - h)
        p.cubicTo(x + w * 0.7, y - h * 0.62, x + w * 1.25, y - h * 0.27, x, y)
        fillp(fx, p, c, 0.10 * a, glow=0.6); ln(fx, p, c, al * a, wd, glow=0.9)

class Match(Scene):
    name = "match"; label = "MATCH"
    def setup(self):
        self.t_sweep0 = self.wt("came", default=self.start + 0.6)
        self.t_sweep1 = self.wt("back", default=self.start + 1.4) + 0.12
        self.t_flame = self.wt("flame", default=self.start + 3)
    def head(self, t):
        if t < self.t_sweep0: return (520, 1330)
        if t < self.t_sweep1:
            x = lerp(520, 800, eio(prog(t, self.t_sweep0, self.t_sweep1))); return (x, 1385 - 6 * math.sin(t * 40))
        e = eo3(prog(t, self.t_sweep1, self.t_sweep1 + 0.9)); return (lerp(800, 540, e), lerp(1385, 1150, e))
    def draw(self, fx, t):
        # matchbook striker (lower right) with hatch texture
        sx0, sy0, sw, sh = 610, 1340, 260, 120
        ln(fx, rect(sx0, sy0, sw, sh), WHITE, 0.45, 2, glow=0); ln(fx, rect(sx0 + 10, sy0 + 40, sw - 20, 50), AMBER, 0.45, 1.5, glow=0.2)
        for i in range(0, sw - 20, 9): ln(fx, seg(sx0 + 10 + i, sy0 + 40, sx0 + 4 + i, sy0 + 90), AMBER, 0.2, 1.2, glow=0)
        txt(fx, "STRIKE ON BOX", sx0 + sw - 8, sy0 - 12, "mono", 15, WHITE, 0.4, "r")
        hx, hy = self.head(t)
        tilt = math.radians(20 if t > self.t_sweep1 else 48 - 20 * prog(t, self.start, self.t_sweep0 + 0.01))
        tail = (hx - 410 * math.sin(tilt), hy + 410 * math.cos(tilt))
        d = (tail[0] - hx, tail[1] - hy); L = math.hypot(*d); n = (-d[1] / L, d[0] / L)
        burn = prog(t, self.t_flame, self.end) * 0.35
        for off in (-7, 7): ln(fx, seg(hx + n[0] * off, hy + n[1] * off, tail[0] + n[0] * off, tail[1] + n[1] * off), WHITE, 0.75, 2, glow=0.2)
        ln(fx, seg(tail[0] - 7 * n[0], tail[1] - 7 * n[1], tail[0] + 7 * n[0], tail[1] + 7 * n[1]), WHITE, 0.6, 2, glow=0)
        # head
        dot(fx, hx, hy, 12, AMBER if t < self.t_sweep1 else mixc(AMBER, WHITE, 0.4), 1.0, 0.8)
        if self.t_sweep0 < t < self.t_sweep1 + 0.1:
            for i in range(3):
                ang2 = random.Random(int(t * 60) + i).uniform(-1.2, 1.2); ln(fx, seg(hx, hy, hx + 60 * math.cos(ang2 - 1.57) + 40, hy + 60 * math.sin(ang2 - 1.57)), AMBER, 0.8, 2, glow=1)
        if t > self.t_sweep1 + 0.05:
            ig = smooth(prog(t, self.t_sweep1 + 0.05, self.t_flame + 0.6))
            s = 0.3 + 0.7 * ig
            flame(fx, hx, hy - 8, s * (0.7 + 0.3 * smooth(prog(t, self.t_flame, self.t_flame + 0.5))), t)
            sparks(fx, hx, hy - 60, self.t_flame, t, n=22, speed=420, life=1.0, seed=9, gravity=-120)
            ln(fx, circle(hx, hy - 90, 40 + 520 * prog(t, self.t_flame, self.t_flame + 0.7)), AMBER, 0.55 * (1 - prog(t, self.t_flame, self.t_flame + 0.7)), 2, glow=1)
    def tags(self, t): return [("TEMP", f"{20 + 1000 * smooth(prog(t, self.t_sweep1, self.t_flame + 0.6)):06.1f}C"), ("FUEL", f"{1 - 0.4 * prog(t, self.t_flame, self.end):.2f}")]

def build(start, end, words, variant=0): return Match(start, end, words, variant)
