"""Outro: the sun rises over paper hills; the clock keeps going past half past two."""
from paper.plib import *

class Outro(Scene):
    name = "outro"; label = "sunrise"; nomask = True
    def minutes(self, t):
        u = t - self.start; T = 14.0
        return 210 * (1 - (1 - clamp(u / T)) ** 2) if u < T else 210 + 2.5 * (u - T)
    def draw(self, fx, t):
        u = t - self.start; m = self.minutes(t); rise = eio(prog(u, 0, self.dur - 1.5)); sy = lerp(1560, 1115, rise); R = 245
        for i in range(24):
            a = math.radians(i * 15 + step12(t) * 0.6); r0 = R + 24; r1 = R + 70 + 36 * (i % 2)
            if sy + r1 * math.sin(a) < 1450: ink(fx, seg(470 + r0 * math.cos(a), sy + r0 * math.sin(a), 470 + r1 * math.cos(a), sy + r1 * math.sin(a)), YELLOW, 0.95 * rise, 9, 1.5, i)
        sun = circle(470, sy, R); fill(fx, sun, YELLOW, 1, 1.6, 2, True); halftone(fx, sun, CORAL, (470 - R, sy - R, 470 + R, sy + R), lambda x, y: 0.15 + 0.85 * (y - (sy - R)) / (2 * R), 15, 6.5, 15, 0.9)
        # the sun is a clock: tick marks + hands, running on
        for i in range(60):
            a = math.radians(i * 6 - 90); r0 = R * (0.82 if i % 5 == 0 else 0.9)
            fx.cm.drawLine(470 + r0 * math.cos(a), sy + r0 * math.sin(a), 470 + R * 0.96 * math.cos(a), sy + R * 0.96 * math.sin(a), paint(INK, 0.9 if i % 5 == 0 else 0.5, 4 if i % 5 == 0 else 2, fill=False))
        mm = 180 + m * 6.0; hh = 75 + m * 0.5
        piece(fx, kite(470, sy, hh, R * 0.5, 26), INK, 1, 3, 4, 0.8, shadow=(6, 7)); piece(fx, kite(470, sy, mm, R * 0.78, 20), CORAL, 1, 4, 4, 0.8, shadow=(6, 7), mul=False)
        dot(fx, 470, sy, 13, INK); ink(fx, sun, INK, 1, 6, 1.5, 2)
        # hills in front
        for j, (cc, h, sd, base_) in enumerate(((CORAL, 130, 3, 1500), (INK, 95, 5, 1500))):
            pts = [(40, 1500)] + [(40 + 860 * i / 28, base_ - h * (0.5 + 0.5 * noise1(i * 0.33 + sd * 5, sd)) - 20 * j) for i in range(29)] + [(900, 1500)]
            piece(fx, P(pts, True), cc, 1, sd, 5, 1.0, shadow=(0, -8) if False else None, mul=False, off=(0, 0))
            if cc == CORAL: halftone(fx, P(pts, True), INK, (40, 1300, 900, 1500), lambda x, y: 0.6 * (y - 1340) / 160, 15, 5, 45, 0.4, False)
        tot = 150 + int(m); hr, mi = (tot // 60) % 12 or 12, tot % 60
        tag = rrect(300, 1420, 340, 72, 14); piece(fx, tag, PAPERW, 1, 9, 4.5, 1.0, shadow=(7, 8), mul=False, off=(0, 0))
        ptxt(fx, f"{hr:02d}:{mi:02d} A.M.", 470, 1471, "mono", 44, CORAL, 1.0, "c", clampsafe=False)
    def tags(self, t): return [("min+", f"{self.minutes(t):06.1f}")]
def build(start, end, words, variant=0): return Outro(start, end, words, variant)
