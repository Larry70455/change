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

BOTTLE = dict(pts=[(-22, -190), (22, -190), (22, -112), (62, -62), (62, 170), (-62, 170), (-62, -62), (-22, -112)], ix=22, ty=-190, fill=(-62, 62, 20, 170), label=(-62, 10, 124, 70))
FLUTE = dict(pts=[(-36, -200), (36, -200), (32, -80), (9, -22), (7, 150), (46, 172), (-46, 172), (-7, 150), (-9, -22), (-32, -80)], ix=36, ty=-200, fill=(-30, 30, -170, -40), label=None)

def vessel(fx, cx, cy, ang, kind, t, seed, a=1.0):
    m = mat(cx, cy, ang); pts = kind["pts"]
    out = xform(P(pts, True), m)
    if kind is BOTTLE:
        fillp(fx, xform(P([(-60, 20), (60, 20), (60, 168), (-60, 168)], True), m), AMBER, 0.28 * a, glow=0.5)
        ln(fx, xform(rect(-62, 28, 124, 60), m), AMBER, 0.55 * a, 1.8, glow=0.4); ln(fx, xform(seg(-40, 52, 40, 52), m), AMBER, 0.6 * a, 1.4, glow=0.3); ln(fx, xform(seg(-40, 68, 18, 68), m), WHITE, 0.4 * a, 1.2, glow=0)
        ln(fx, xform(seg(-24, -170, 24, -170), m), WHITE, 0.5 * a, 1.4, glow=0)
    else:
        fillp(fx, xform(P([(-31, -78), (31, -78), (9, -22), (-9, -22)], True), m), AMBER, 0.25 * a, glow=0.5)
        rr = random.Random(seed)
        for i in range(9):   # bubbles rising in the bowl
            bx = rr.uniform(-18, 18); by = 60 - ((t * 60 * rr.uniform(0.6, 1.2) + rr.uniform(0, 100)) % 130) - 10
            if -78 < by - 60 + 60 < 0 or True:
                yy = -20 - ((t * 55 * rr.uniform(0.6, 1.2) + rr.uniform(0, 100)) % 60)
                x, y = m.mapXY(bx * (0.4 + (yy + 80) / 60 * 0.6), yy).x(), m.mapXY(0, yy).y()
                dot(fx, x, y, 1.8, WHITE, 0.7 * a, 0.5)
    ln(fx, out, WHITE, 0.9 * a, 2.8, glow=0.5)

class Clink(Scene):
    name = "clink"
    def setup(self):
        self.label = "CLINK x2"
        self.t1 = self.wt("good", default=self.start + 1.0); self.t2 = self.wt("truth", default=self.start + 2.4)
    def draw(self, fx, t):
        v = self.variant
        if v == 0: return self.tumblers(fx, t)
        kind = BOTTLE if v == 1 else FLUTE; cy = 1270 if v == 1 else 1240
        near = prog(t, self.t1 - 0.5, self.t1)
        bounce = 0.0
        if self.t1 <= t < self.t2: bounce = math.sin(math.pi * prog(t, self.t1, self.t2 - 0.2)) ** 0.7
        ang = lerp(3, 15, near) - 6 * bounce
        gap = 0.0
        if t < self.t1: gap = 300 * (1 - ei3(prog(t, self.t1 - 0.55, self.t1)))
        else: gap = 70 * bounce
        a_ = math.radians(ang); dd = 2 * (kind["ix"] * math.cos(a_) + abs(kind["ty"]) * math.sin(a_)) + gap
        bob = 4 * math.sin(t * 2)
        vessel(fx, 470 - dd / 2, cy + bob, ang, kind, t, 1); vessel(fx, 470 + dd / 2, cy - bob, -ang, kind, t, 2)
        yc = cy + (kind["ix"] * math.sin(a_) + kind["ty"] * math.cos(a_))
        for (tc, seed) in ((self.t1, 1), (self.t2, 2)):
            if 0 <= t - tc < 0.9:
                sparks(fx, 470, yc, tc, t, n=26 if v == 1 else 34, speed=560, life=0.8, seed=seed + 30 * v)
                ln(fx, circle(470, yc, 20 + 260 * prog(t, tc, tc + 0.5)), AMBER, 0.7 * (1 - prog(t, tc, tc + 0.5)), 2.2, glow=1)
                dot(fx, 470, yc, 14 * (1 - prog(t, tc, tc + 0.2)) + 3, WHITE, 1.0, 1.2)
        ln(fx, seg(130, cy + 190, 810, cy + 190), WHITE, 0.4, 1.6, glow=0)
        if v == 2:
            for i in range(26):   # a confetti of tiny stars on the second clink
                r = random.Random(i); e = t - self.t2 + 0.1
                if e > 0: x = 470 + r.uniform(-300, 300) * min(e, 1.2); y = yc - 40 + r.uniform(-250, 40) * min(e, 1.2) + 120 * e * e; dot(fx, x, y, 2.2, AMBER if i % 2 else WHITE, max(0, 1 - e / 1.6), 1)

    def dist(self, t):
        far, hit = 330, 165
        if t < self.t1 - 0.5: return far
        if t < self.t1: return lerp(far, hit, ei3(prog(t, self.t1 - 0.5, self.t1)))
        if t < self.t2 - 0.35: return hit + 70 * math.sin(math.pi * prog(t, self.t1, self.t2 - 0.35)) ** 0.7
        return hit
    def tumblers(self, fx, t):
        v = 0; cy = 1250
        dd = self.dist(t); lean = 12 + 8 * prog(t, self.start, self.t1)
        near = prog(t, self.t1 - 0.5, self.t1)
        ang = lerp(2, lean, near)
        bob = 5 * math.sin(t * 2); fill = 0.6
        tumbler(fx, 470 - dd / 2, cy + bob, ang, fill); tumbler(fx, 470 + dd / 2, cy - bob, -ang, fill)
        for (tc, seed) in ((self.t1, 1), (self.t2, 2)):
            if 0 <= t - tc < 0.9:
                x, y = 470, cy - 140
                sparks(fx, x, y, tc, t, n=26, speed=560, life=0.8, seed=seed)
                ln(fx, circle(x, y, 20 + 330 * prog(t, tc, tc + 0.5)), AMBER, 0.7 * (1 - prog(t, tc, tc + 0.5)), 2.2, glow=1)
                dot(fx, x, y, 14 * (1 - prog(t, tc, tc + 0.2)) + 3, WHITE, 1.0, 1.2)
        ln(fx, seg(120, cy + 160, 820, cy + 160), WHITE, 0.4, 1.6, glow=0); ln(fx, seg(160, cy + 190, 780, cy + 190), WHITE, 0.18, 1.2, glow=0)
    def tags(self, t): return [("CLINK", f"{int(t >= self.t1) + int(t >= self.t2):d}/2"), ("PROOF", f"{86 - 0.5 * (t - self.start):05.2f}")]

def build(start, end, words, variant=0): return Clink(start, end, words, variant)
