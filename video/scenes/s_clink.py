"""Two wireframe tumblers clink (twice); sparks."""
from lib import *

def tumbler(fx, cx, cy, ang, fill=0.6, a=1.0):
    w0, w1, h = 82, 64, 150
    m = mat(cx, cy, ang)
    outline = xform(P([(-w0, -h), (w0, -h), (w1, h), (-w1, h)], True), m)
    inner = xform(P([(-w0 + 9, -h + 12), (w0 - 9, -h + 12), (w1 - 9, h - 10), (-w1 + 9, h - 10)], True), m)
    lvl = lerp(h - 10, -h + 12, fill)
    liq = xform(P([(-(w1 + (w0 - w1) * (1 - (lvl + h) / (2 * h))) + 9, lvl), ((w1 + (w0 - w1) * (1 - (lvl + h) / (2 * h))) - 9, lvl), (w1 - 9, h - 10), (-w1 + 9, h - 10)], True), m)
    fillp(fx, liq, AMBER, 0.30 * a, glow=0.5)
    ln(fx, outline, WHITE, 0.9 * a, 2.8, glow=0.5); ln(fx, inner, WHITE, 0.28 * a, 1.3, glow=0)
    ln(fx, xform(seg(-(w1 + 14), lvl, w1 + 14, lvl), m), AMBER, 0.6 * a, 1.6, glow=0.6)
    ln(fx, xform(P([(-w0 + 16, -h + 26), (-w1 + 16, h - 30)]), m), WHITE, 0.25 * a, 5, glow=0.2)   # glass highlight

class Clink(Scene):
    name = "clink"
    def setup(self):
        self.label = "CLINK x2"
        self.t1 = self.wt("good", default=self.start + 1.0); self.t2 = self.wt("truth", default=self.start + 2.4)
    def dist(self, t):
        # distance between glass centres: far -> contact -> bounce -> contact
        far, hit = 330, 165
        if t < self.t1 - 0.5: return far
        if t < self.t1: return lerp(far, hit, ei3(prog(t, self.t1 - 0.5, self.t1)))
        if t < self.t2 - 0.35: return hit + 70 * math.sin(math.pi * prog(t, self.t1, self.t2 - 0.35)) ** 0.7
        return lerp(hit + 0, hit, 1) if t >= self.t2 else lerp(hit, hit, 1)
    def draw(self, fx, t):
        v = self.variant; cy = [1250, 1210, 1280][v]
        dd = self.dist(t); lean = 12 + 8 * prog(t, self.start, self.t1) * (1 if v == 0 else 0.5)
        near = prog(t, self.t1 - 0.5, self.t1)
        ang = lerp(2, lean, near) * (1 if v != 2 else 0.6)
        bob = 5 * math.sin(t * 2)
        fill = [0.6, 0.5, 0.7][v]
        tumbler(fx, 470 - dd / 2, cy + bob, ang, fill); tumbler(fx, 470 + dd / 2, cy - bob, -ang, fill)
        # contact flash + sparks
        for (tc, seed) in ((self.t1, 1), (self.t2, 2)):
            if 0 <= t - tc < 0.9:
                x, y = 470, cy - 150 + 10
                sparks(fx, x, y, tc, t, n=26, speed=560, life=0.8, seed=seed + 30 * v)
                ln(fx, circle(x, y, 20 + 330 * prog(t, tc, tc + 0.5)), AMBER, 0.7 * (1 - prog(t, tc, tc + 0.5)), 2.2, glow=1)
                dot(fx, x, y, 14 * (1 - prog(t, tc, tc + 0.2)) + 3, WHITE, 1.0, 1.2)
        ln(fx, seg(120, cy + 160, 820, cy + 160), WHITE, 0.4, 1.6, glow=0)     # bar top
        ln(fx, seg(160, cy + 190, 780, cy + 190), WHITE, 0.18, 1.2, glow=0)
    def tags(self, t): return [("CLINK", f"{int(t >= self.t1) + int(t >= self.t2):d}/2"), ("PROOF", f"{86 - 0.5 * (t - self.start):05.2f}")]

def build(start, end, words, variant=0): return Clink(start, end, words, variant)
