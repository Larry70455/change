"""Vinyl. v0: a record player - the platter spins up on 'song', the needle drops on 'spark' in a flare. v1: a record rises from its sleeve inside a ring of equalizer bars."""
from paper.plib import *

def disc(fx, cx, cy, r, ang, seed=0, a=1.0, label=CORAL, shadow=(11, 13)):
    piece(fx, circle(cx, cy, r), INK, a, seed, 6, 1.5, shadow=shadow, depth=False)
    for k in (0.93, 0.85, 0.77, 0.69, 0.61, 0.53): fx.cm.drawCircle(cx, cy, r * k, paint(PAPERW, 0.13 * a, 2, fill=False))
    fx.cm.save(); fx.cm.translate(cx, cy); fx.cm.rotate(-ang * 0.0)
    for a0 in (205, 25): fx.cm.translate(-cx, -cy); fx.cm.drawPath(arc(cx, cy, r * 0.86, a0, a0 + 36, 16), paint(PAPERW, 0.5 * a, 7, fill=False)); fx.cm.translate(cx, cy)
    fx.cm.restore()
    fx.cm.save(); fx.cm.translate(cx, cy); fx.cm.rotate(ang); fx.cm.translate(-cx, -cy)
    lab = circle(cx, cy, r * 0.36); fill(fx, lab, label, a, 1.0, seed + 3, False); ink(fx, lab, INK, a, 3.5, 1.0, seed + 4)
    halftone(fx, lab, INK, (cx - r, cy - r, cx + r, cy + r), lambda x, y: 0.5 * (math.hypot(x - cx, y - cy) / (r * 0.36)), 11, 3.4, 30, 0.6 * a, False)
    tri = P([(cx + r * 0.05, cy - r * 0.3), (cx - r * 0.08, cy - r * 0.2), (cx + r * 0.16, cy - r * 0.16)], True); fx.cm.drawPath(tri, paint(PAPERW, a))
    fx.cm.restore(); dot(fx, cx, cy, 8, PAPER, a); ink(fx, circle(cx, cy, 8), INK, a, 2.5, 0.8)

class Vinyl(Scene):
    name = "vinyl"
    def setup(self):
        self.label = "record " + str(self.variant)
        self.t_song = self.wt("song", default=self.start + 0.8); self.t_spark = self.wt("spark", default=self.start + 1.8)
    def shake(self, t): return 7 * math.exp(-(t - self.t_spark) * 9) if (self.variant == 0 and t >= self.t_spark) else 0
    def draw(self, fx, t): (self.player, self.sleeve)[self.variant](fx, t)

    def player(self, fx, t):
        u = t - self.start; cx, cy, r = CX - 25, 1115, 235; b, _ = beat(t)
        # plinth
        pl = rrect(80, 1215, 780, 270, 34); k = spr(u - 0.0, 10, 5); fx.cm.save(); fx.cm.translate(CX, 1485); fx.cm.scale(1, max(k, 0.001)); fx.cm.translate(-CX, -1485)
        piece(fx, pl, CORAL, 1, 3, 6.5, 1.2, shadow=(13, 15), mul=False, off=(0, 0)); hatch(fx, pl, (80, 1215, 860, 1485), INK, 60, 16, 2.4, 0.22)
        for kx, kc in ((150, YELLOW), (235, PAPERW)): piece(fx, circle(kx, 1420, 32), kc, 1, int(kx), 4.5, 0.8, shadow=(4, 5), mul=False, off=(0, 0)); ink(fx, seg(kx, 1420, kx + 14 * math.cos(t + kx), 1420 - 14 * math.sin(t + kx)), INK, 1, 4, 0.5, 1)
        on = t >= self.t_song; dot(fx, 330, 1420, 11, YELLOW if (on and int(t * 3) % 2 == 0) or not on else PAPERW); ink(fx, circle(330, 1420, 11), INK, 1, 3, 0.5, 2)
        sl = rrect(430, 1405, 300, 30, 15); fx.cm.drawPath(sl, paint(INK, 0.8)); dot(fx, 430 + 300 * (0.5 + 0.35 * math.sin(t * 0.7)), 1420, 17, PAPERW); ink(fx, circle(430 + 300 * (0.5 + 0.35 * math.sin(t * 0.7)), 1420, 17), INK, 1, 3, 0.5, 3)
        fx.cm.restore()
        spin = 380 * (eo3(prog(t, self.t_song, self.t_song + 1.4)) * 1.0) ; self.ang = getattr(self, "ang", 0)
        ang = spin * (t - self.t_song) * 0.6 if t > self.t_song else 0.0
        sc = 1 + 0.018 * b * (1 if t > self.t_spark else 0)
        fx.cm.save(); fx.cm.translate(cx, cy); fx.cm.scale(sc, sc); fx.cm.translate(-cx, -cy)
        disc(fx, cx, cy, r, ang, 1)
        fx.cm.restore()
        # radial equalizer bars burst from the record once the needle is down
        if t > self.t_spark:
            e = smooth((t - self.t_spark) / 0.5)
            for i in range(40):
                a_ = 2 * math.pi * i / 40 + t * 0.25; h = (14 + 46 * abs(noise1(i * 0.7 + t * 5, 3)) + 40 * b) * e
                ink(fx, seg(cx + (r + 24) * math.cos(a_), cy + (r + 24) * math.sin(a_), cx + (r + 24 + h) * math.cos(a_), cy + (r + 24 + h) * math.sin(a_)), CORAL if i % 2 else YELLOW, 0.95, 9, 1.0, i)
        # tonearm: parked, then sweeps over and the needle drops on "spark"
        kk = eio(prog(t, self.t_spark - 0.8, self.t_spark - 0.05)); pivot = (805, 1290); rest = (790, 1000); target = (cx + 125, cy - 150)
        tip = (lerp(rest[0], target[0], kk) , lerp(rest[1], target[1], kk) + (-26 * math.sin(kk * math.pi) if kk < 1 else 0))
        if t > self.t_spark: tip = (target[0] + 1.6 * noise1(t * 3, 1), target[1] + 1.2 * noise1(t * 4, 2))
        ink(fx, P([pivot, (pivot[0] + 14, (pivot[1] + tip[1]) / 2 + 40), tip]), INK, 1, 15, 1.0, 5)
        piece(fx, circle(*pivot, 40), PAPERW, 1, 6, 5, 1.0, shadow=(6, 7), mul=False, off=(0, 0)); dot(fx, pivot[0], pivot[1], 11, INK)
        piece(fx, xform(rrect(-16, -8, 46, 26, 6), mat(tip[0], tip[1], 35)), CORAL, 1, 7, 4, 0.8, shadow=(5, 6), mul=False, off=(0, 0))
        age = t - self.t_spark
        if 0 <= age < 0.8:
            s = eo3(age / 0.16) * (1 - smooth((age - 0.28) / 0.5)); st = star_poly(target[0], target[1], 44 * s, 140 * s, 9, age * 3)
            fill(fx, st, YELLOW, 0.95, 2, 3, True); ink(fx, st, INK, 0.9 * (1 - age / 0.8), 4, 2, 4)
        ring(fx, target[0], target[1], self.t_spark, t, 260, YELLOW, 0.6, 9); burst(fx, target[0], target[1], self.t_spark, t, 14, 60, 210, INK, 0.5, 6, 3)
        if t > self.t_spark + 0.2:     # music notes float out
            for i in range(7):
                ph = ((t - self.t_spark) * 0.35 + i * 0.14) % 1.0; nx = 120 + (i * 131) % 700 + 30 * math.sin(t * 2 + i); ny = 1010 - 260 * ph
                if ny > 790: note(fx, nx, ny, 1.2 - 0.5 * ph, 1 - ph ** 2, INK if i % 2 else CORAL)
    def sleeve(self, fx, t):
        u = t - self.start; cx = CX; b, _ = beat(t)
        rise = spr(u - 0.1, 8, 4.0); cy = lerp(1400, 1105, clamp(rise, 0, 1.15)); r = 215
        ang = u * 260 * (1 - 0.35 * smooth(u / self.dur))
        # equalizer ring (full circle of bars) that grows with the song
        for i in range(60):
            a_ = 2 * math.pi * i / 60 + u * 0.3; h = (16 + 56 * abs(noise1(i * 0.5 + t * 4.5, 2)) + 50 * b) * smooth((u - 0.7) / 0.6)
            ink(fx, seg(cx + (r + 28) * math.cos(a_), cy + (r + 28) * math.sin(a_), cx + (r + 28 + h) * math.cos(a_), cy + (r + 28 + h) * math.sin(a_)), CORAL if i % 3 else YELLOW, 0.95, 9, 1.0, i)
        sw = 3 * math.sin(u * 2.1)
        fx.cm.save(); fx.cm.translate(cx, 1360); fx.cm.rotate(-3 + sw); fx.cm.translate(-cx, -1360)
        disc(fx, cx, cy, r, ang, 2, 1.0, YELLOW)
        sl = rect(cx - 235, 1235, 470, 255)
        piece(fx, sl, CORAL, 1, 12, 6, 1.4, shadow=(10, 12)); halftone(fx, sl, INK, (cx - 235, 1235, cx + 235, 1490), lambda x, y: 0.25 + 0.7 * (y - 1235) / 255, 14, 5, 45, 0.5, False)
        ptxt(fx, "side B", cx - 210, 1282, "mono", 24, INK, 0.9, clampsafe=False); ptxt(fx, "Half Past Two", cx + 210, 1465, "serif", 40, PAPERW, 0.95, "r", clampsafe=False)
        fx.cm.restore()
        for i in range(6):   # notes orbit
            ph = u * 0.5 + i / 6; nx = cx + 380 * math.cos(ph * 2 * math.pi); ny = 1130 + 60 * math.sin(ph * 2 * math.pi) - 50 * math.sin(u * 2 + i)
            if 60 < nx < 880: note(fx, nx, ny, 1.0, 0.95, INK if i % 2 else CORAL)
        burst(fx, cx, cy, self.start + 0.1 + 0.5, t, 12, 250, 400, INK, 0.5, 6, 1)
def note(fx, x, y, s=1.0, a=1.0, c=INK):
    dot(fx, x, y, 11 * s, c, a); ink(fx, seg(x + 10 * s, y, x + 10 * s, y - 52 * s), c, a, 4 * s, 0.6, 3)
    ink(fx, P([(x + 10 * s, y - 52 * s), (x + 30 * s, y - 40 * s), (x + 24 * s, y - 24 * s)]), c, a, 4 * s, 0.6, 4)
def build(start, end, words, variant=0): return Vinyl(start, end, words, variant)
