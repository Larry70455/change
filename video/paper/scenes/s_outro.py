"""Outro: the sun is a clock and it keeps running past half past two while it rises over paper hills; clouds drift, birds cross, fireflies float up."""
from paper.plib import *

class Outro(Scene):
    name = "outro"; label = "sunrise"; nomask = True
    def minutes(self, t):
        u = t - self.start; T = 14.0
        return 210 * (1 - (1 - clamp(u / T)) ** 2) if u < T else 210 + 2.5 * (u - T)
    def draw(self, fx, t):
        u = t - self.start; m = self.minutes(t); rise = eio(prog(u, 0, self.dur - 1.5)); sy = lerp(1600, 1090, rise); R = 245; b, _ = beat(t)
        for j in range(3):          # clouds drift behind
            cxx = ((u * (12 + 6 * j) + j * 380) % 1200) - 140; cyy = 850 + 80 * j
            for dxc, dyc, rc in ((0, 0, 50), (52, -18, 62), (110, 0, 48), (52, 14, 46)): dot(fx, cxx + dxc, cyy + dyc, rc, PAPERW, 0.9); fx.cm.drawCircle(cxx + dxc, cyy + dyc, rc, paint(INK, 0.0, 2, fill=False))
        for i in range(30):
            a = math.radians(i * 12 + u * 6); r0 = R + 26; r1 = R + 80 + 40 * (i % 2) + 30 * b
            if sy + r1 * math.sin(a) < 1440: ink(fx, seg(470 + r0 * math.cos(a), sy + r0 * math.sin(a), 470 + r1 * math.cos(a), sy + r1 * math.sin(a)), YELLOW, 0.95 * rise, 9, 1.5, i)
        sun = circle(470, sy, R); fill(fx, sun, YELLOW, 1, 1.6, 2, True); halftone(fx, sun, CORAL, (470 - R, sy - R, 470 + R, sy + R), lambda x, y: 0.15 + 0.85 * (y - (sy - R)) / (2 * R), 15, 6.5, 15, 0.9)
        for i in range(60):
            a = math.radians(i * 6 - 90); r0 = R * (0.82 if i % 5 == 0 else 0.9)
            fx.cm.drawLine(470 + r0 * math.cos(a), sy + r0 * math.sin(a), 470 + R * 0.96 * math.cos(a), sy + R * 0.96 * math.sin(a), paint(INK, 0.9 if i % 5 == 0 else 0.5, 4 if i % 5 == 0 else 2, fill=False))
        mm = 180 + m * 6.0; hh = 75 + m * 0.5
        piece(fx, kite(470, sy, hh, R * 0.5, 26), INK, 1, 3, 4, 0.8, shadow=(6, 7)); piece(fx, kite(470, sy, mm, R * 0.78, 20), CORAL, 1, 4, 4, 0.8, shadow=(6, 7), mul=False)
        dot(fx, 470, sy, 13, INK); ink(fx, sun, INK, 1, 6, 1.5, 2)
        for j in range(6):          # birds
            bx_ = ((u * 60 + j * 190) % 1200) - 100; by_ = 810 + 60 * math.sin(j * 1.7) + 12 * math.sin(u * 2 + j); wing = 14 * math.sin(u * 9 + j * 2)
            ink(fx, P([(bx_ - 20, by_ + wing * 0.5), (bx_, by_ - wing * 0.4), (bx_ + 20, by_ + wing * 0.5)]), INK, 0.85, 4, 0.8, j)
        for j, (cc, h, sd, base_, sc) in enumerate(((CORAL, 130, 3, 1500, 0.05), (INK, 95, 5, 1500, 0.1))):
            pts = [(40, 1500)] + [(40 + 860 * i / 28, base_ - h * (0.5 + 0.5 * noise1(i * 0.33 + sd * 5 + u * sc, sd)) - 20 * j) for i in range(29)] + [(900, 1500)]
            piece(fx, P(pts, True), cc, 1, sd, 5, 1.0, shadow=None, mul=False, off=(0, 0))
            if cc == CORAL: halftone(fx, P(pts, True), INK, (40, 1300, 900, 1500), lambda x, y: 0.6 * (y - 1340) / 160, 15, 5, 45, 0.4, False)
        for q in range(12):         # fireflies rise from the hills
            ph = (u * 0.09 + q * 0.083) % 1.0; fxx = 100 + (q * 173) % 740 + 24 * math.sin(u * 1.2 + q); fyy = 1440 - 360 * ph
            if fyy > 1000: dot(fx, fxx, fyy, 6, YELLOW, 0.95 * (1 - ph ** 2) * (0.5 + 0.5 * math.sin(u * 5 + q)), True)
        tot = 150 + int(m); hr, mi = (tot // 60) % 12 or 12, tot % 60
        tag = rrect(300, 1420, 340, 72, 14); piece(fx, tag, PAPERW, 1, 9, 4.5, 1.0, shadow=(7, 8), mul=False, off=(0, 0))
        ptxt(fx, f"{hr:02d}:{mi:02d} A.M.", 470, 1471, "mono", 44, CORAL, 1.0, "c", clampsafe=False)
    def tags(self, t): return []
def build(start, end, words, variant=0): return Outro(start, end, words, variant)
