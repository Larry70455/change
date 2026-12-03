"""Vinyl: v0 the needle drops and a spark flares; v1 the record slides out of its sleeve and spins down."""
from paper.plib import *

def disc(fx, cx, cy, r, ang, seed=0, a=1.0, label=CORAL):
    piece(fx, circle(cx, cy, r), INK, a, seed, 6, 1.5, shadow=(11, 13))
    for k in (0.9, 0.8, 0.7, 0.6, 0.5):
        fx.cm.drawCircle(cx, cy, r * k, paint(PAPERW, 0.16 * a, 2, fill=False))
    for a0 in (205, 25): fx.cm.drawPath(arc(cx, cy, r * 0.84, a0, a0 + 38, 16), paint(PAPERW, 0.5 * a, 6, fill=False))
    lab = circle(cx, cy, r * 0.36); fill(fx, lab, label, a, 1.0, seed + 3, False); ink(fx, lab, INK, a, 3.5, 1.0, seed + 4)
    halftone(fx, lab, INK, (cx - r, cy - r, cx + r, cy + r), lambda x, y: 0.4 * (math.hypot(x - cx, y - cy) / (r * 0.36)), 12, 3.5, 30, 0.55 * a, False)
    na = math.radians(ang); nx, ny = cx + r * 0.27 * math.cos(na), cy + r * 0.27 * math.sin(na)
    dot(fx, nx, ny, 7, PAPERW, a); dot(fx, cx, cy, 8, PAPER, a); ink(fx, circle(cx, cy, 8), INK, a, 2.5, 0.8)

class Vinyl(Scene):
    name = "vinyl"
    def setup(self):
        self.label = "record " + str(self.variant)
        self.t_spark = self.wt("spark", default=self.start + 1.6)
    def draw(self, fx, t):
        if self.variant == 1: return self.sleeve(fx, t)
        cx, cy, r = CX - 40, 1170, 250
        # sleeve peeking behind
        sl = rect(cx - 40, cy - 10, 330, 330); fx.cm.save(); fx.cm.translate(60, 70); fx.cm.rotate(-9)
        piece(fx, xform(sl, mat(0, 0)), CORAL, 1, 8, 5, 1.4, shadow=(9, 10), mul=False); halftone(fx, xform(sl, mat(0, 0)), INK, (cx - 40, cy - 10, cx + 290, cy + 320), lambda x, y: (y - cy) / 330, 15, 5, 45, 0.45, False)
        fx.cm.restore()
        ang = step12(t) * 190
        disc(fx, cx, cy, r, ang, 1)
        # tonearm: parked off the record, swings in and lands on the downbeat of "spark"
        k = eo3(prog(t, self.t_spark - 0.6, self.t_spark)) if t < self.t_spark + 5 else 1
        pivot = (800, 880); rest = (835, 1330); target = (cx + 120, cy - 150)
        tip = (lerp(rest[0], target[0], k), lerp(rest[1], target[1], k)) if k < 1 else (target[0] + 2 * noise1(t * 3, 1), target[1] + 1.5 * noise1(t * 4, 2))
        ink(fx, P([pivot, (pivot[0] - 5, (pivot[1] + tip[1]) / 2), tip]), INK, 1, 14, 1.0, 5)
        piece(fx, circle(*pivot, 38), PAPERW, 1, 6, 5, 1.0, shadow=(6, 7), mul=False, off=(0, 0)); dot(fx, pivot[0], pivot[1], 10, INK)
        hd = xform(rrect(-16, -8, 44, 24, 6), mat(tip[0], tip[1], 35)); piece(fx, hd, CORAL, 1, 7, 4, 0.8, shadow=(5, 6))
        # spark: a yellow star-burst flares at the needle
        age = t - self.t_spark
        if 0 <= age < 0.7:
            s = eo3(age / 0.18) * (1 - smooth((age - 0.3) / 0.4)); st = star_poly(target[0], target[1], 40 * s, 120 * s, 9, step12(t) * 1.1)
            fill(fx, st, YELLOW, 0.95, 2, 3, True); ink(fx, st, INK, 0.9 * (1 - age / 0.7), 4, 2, 4)
            burst(fx, target[0], target[1], self.t_spark, t, 12, 60, 190, INK, 0.5, 5, 3)
    def sleeve(self, fx, t):
        u = t - self.start; cx = CX
        rise = eo3(prog(u, 0.0, 1.1)); cy = lerp(1380, 1120, rise)
        spd = 190 * (1 - smooth(prog(u, 0.8, self.dur - 0.3)))
        self.acc = getattr(self, "acc", 0)
        ang = (step12(t) - self.start) * 190 * (1 - 0.5 * smooth(prog(u, 0.8, self.dur - 0.3))) * (1 - smooth(prog(u, 0.8, self.dur - 0.3)) * 0.8)
        sl = rect(cx - 230, 1230, 460, 260)
        fx.cm.save(); fx.cm.translate(cx, 1360); fx.cm.rotate(-3); fx.cm.translate(-cx, -1360)
        disc(fx, cx, cy, 235, ang, 2, 1.0, YELLOW)
        piece(fx, sl, CORAL, 1, 12, 6, 1.4, shadow=(10, 12)); halftone(fx, sl, INK, (cx - 230, 1230, cx + 230, 1490), lambda x, y: 0.25 + 0.7 * (y - 1230) / 260, 14, 5, 45, 0.5, False)
        ptxt(fx, "side B", cx - 205, 1275, "mono", 24, INK, 0.9, clampsafe=False); ptxt(fx, "02:30", cx + 205, 1470, "mono", 28, PAPERW, 0.95, "r", clampsafe=False)
        fx.cm.restore()
    def tags(self, t): return [("rpm", "33.3")]
def build(start, end, words, variant=0): return Vinyl(start, end, words, variant)
