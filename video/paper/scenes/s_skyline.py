"""Skyline: paper buildings pop up in layers. v0 night: moon, twinkling stars, a plane, a shooting star, cars crawling by. v1 dawn: rays turn, birds cross, windows go dark."""
from paper.plib import *

class Skyline(Scene):
    name = "skyline"
    def setup(self):
        self.label = "city " + ("night" if self.variant == 0 else "dawn")
        r = random.Random(7 + self.variant); self.lay = []
        for layer, (n0, hmin, hmax, wmin, wmax) in enumerate(((0, 120, 300, 70, 110), (1, 170, 440, 76, 120))):
            b = []; x = 40 if layer else 10
            while x < 880:
                w = r.randint(wmin, wmax); h = r.randint(hmin, hmax); b.append(dict(x=x, w=w, h=h, win=[(r.random(), r.random()) for _ in range(40)], col=r.random())); x += w + r.randint(-8, 6)
            self.lay.append(b)
        self.t_n = self.wt("nights", default=self.start + 3.0)
    def draw(self, fx, t):
        u = t - self.start; v = self.variant; base = 1480; b, bi = beat(t)
        if v == 0:
            k = spr(u - 0.1, 9, 4.5); my = lerp(1100, 930, clamp(k, 0, 1.1))
            moon = circle(700, my, 88); fill(fx, moon, YELLOW, 1, 1.5, 3, True); ink(fx, moon, INK, 1, 4.5, 1.5, 3)
            cut = circle(730, my - 14, 74); hl = skia.Op(moon, cut, skia.PathOp.kDifference_PathOp)
            if hl: fill(fx, hl, CORAL, 0.6, 1.0, 5, True)
            for (mx, my2, mr) in ((668, my - 20, 14), (704, my + 28, 10)): ink(fx, circle(mx, my2, mr), INK, 0.5, 2.5, 1.0, int(mx))
            for i in range(18):
                sx = 80 + (i * 197) % 790; sy = 815 + (i * 83) % 270; ph = (t * 1.3 + i * 0.37) % 1.0
                sparkle(fx, sx, sy, 5 + 9 * abs(math.sin(ph * math.pi)), INK, 0.8, i)
            pl = ((u * 160) % 1500) - 300; fx.cm.save(); fx.cm.translate(pl, 960 + 20 * math.sin(u)); fx.cm.drawPath(P([(-34, 0), (34, -9), (34, 9)], True), paint(INK, 0.9)); dot(fx, -34, 0, 4.5, CORAL if int(t * 3) % 2 else PAPERW); fx.cm.restore()
            ss = prog(t, self.t_n - 0.15, self.t_n + 0.7)
            if 0 < ss < 1: ink(fx, seg(160 + 660 * ss, 830 + 150 * ss, 160 + 660 * ss - 150 * (1 - ss * 0.2), 830 + 150 * ss - 40 * (1 - ss * 0.2)), YELLOW, 1 - ss ** 3, 9, 1.0, 4); ink(fx, seg(160 + 660 * ss, 830 + 150 * ss, 160 + 660 * ss - 70, 830 + 150 * ss - 18), INK, 1 - ss ** 3, 4, 1.0, 5)
        else:
            rise = eio(prog(u, 0.0, self.dur - 0.5)); sy = lerp(1580, 1120, rise); R = 175
            for i in range(18):
                a = math.radians(180 + i * 180 / 17 + 5 * math.sin(t * 0.7)); ln_ = 340 + 45 * (i % 2) + 30 * b
                ink(fx, seg(470 + 195 * math.cos(a), sy + 195 * math.sin(a), 470 + ln_ * math.cos(a), sy + ln_ * math.sin(a)), YELLOW, 0.95, 9, 2, i)
            sun = circle(470, sy, R); fill(fx, sun, YELLOW, 1, 1.5, 4, True); ink(fx, sun, INK, 1, 5, 1.5, 4)
            halftone(fx, sun, CORAL, (290, sy - R, 650, sy + R), lambda x, y: (y - (sy - R)) / (2 * R), 15, 6.5, 20, 0.85)
            for j in range(5):      # birds cross
                bx_ = ((u * 90 + j * 180) % 1100) - 100; by_ = 880 + 70 * math.sin(j * 2.1) + 14 * math.sin(u * 3 + j); wing = 16 * math.sin(u * 9 + j)
                ink(fx, P([(bx_ - 22, by_ + wing * 0.5), (bx_, by_ - wing * 0.4), (bx_ + 22, by_ + wing * 0.5)]), INK, 0.9, 4, 0.8, j)
        for j in range(3):          # clouds drift
            cxx = ((u * (14 + 6 * j) + j * 330) % 1100) - 120; cyy = 840 + 60 * j; col = PAPERW if v else PAPERW
            for dxc, dyc, rc in ((0, 0, 44), (46, -16, 54), (96, 0, 42), (46, 12, 40)): dot(fx, cxx + dxc, cyy + dyc, rc, col, 0.92 if v == 1 else 0.55)
        for li, layer in enumerate(self.lay):
            for i, bd in enumerate(layer):
                k = eelastic(prog(u, 0.12 + 0.05 * i + 0.25 * li, 0.7 + 0.05 * i + 0.25 * li)); hh = bd["h"] * k
                if hh < 3: continue
                x, w = bd["x"], bd["w"]; body = rect(x, base - hh, w, hh)
                if li == 0:     # distant layer: pale with hatching
                    fill(fx, body, PAPERW, 1, 1.0, i, False); hatch(fx, body, (x, base - hh, x + w, base), INK, 70, 9, 1.8, 0.25, 0.8); ink(fx, body, INK, 0.7, 3.5, 1.0, i); continue
                col = INK if (bd["col"] > 0.35 or v == 0) else CORAL
                if v == 1: col = CORAL if i % 2 else INK
                piece(fx, body, col, 1, i + 20, 5, 1.2, shadow=(8, 9), mul=False, off=(0, 0))
                if col == CORAL: hatch(fx, body, (x, base - hh, x + w, base), INK, 55, 14, 2.2, 0.3)
                cols = max(2, int(w / 30)); rows = int((hh - 24) / 40)
                for rr in range(rows):
                    for cc in range(cols):
                        wx = x + 12 + cc * ((w - 24) / cols); wy = base - hh + 18 + rr * 40
                        pr = bd["win"][(rr * cols + cc) % 40]
                        if v == 0: on = (math.sin(t * (0.5 + pr[0]) + pr[1] * 9) > 0.1) or ((bi + rr + cc + i) % 11 == 0 and b > 0.3)
                        else: on = math.sin(t * 0.6 + pr[1] * 9) > 0.9 - 0.7 * (1 - rise)
                        if hh < bd["h"] * 0.95: on = False
                        wr = rect(wx, wy, (w - 24) / cols - 10, 22)
                        if on: fill(fx, wr, YELLOW if col == INK else PAPERW, 1, 0.5, rr + cc, False)
                        else: ink(fx, wr, PAPERW if col == INK else INK, 0.35, 1.8, 0.6, rr + cc)
        fx.cm.drawLine(30, base, 910, base, paint(INK, 1, 6, fill=False))
        for i in range(3):          # cars crawl along the road
            cx_ = ((u * (70 + 30 * i) + i * 300) % 1000) - 60; piece(fx, rrect(cx_, base + 12, 54, 20, 7), CORAL if i % 2 else YELLOW, 1, i, 3, 0.6, shadow=None, mul=False, off=(0, 0)); dot(fx, cx_ + 52, base + 22, 4, PAPERW)
    def tags(self, t): return []
def build(start, end, words, variant=0): return Skyline(start, end, words, variant)
