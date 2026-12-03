"""City skyline line-art; windows flicker on. variant 1: dawn version (sun rising behind it)."""
from lib import *

class Skyline(Scene):
    name = "skyline"
    def setup(self):
        r = self.rng; self.label = "CITY " + ("NIGHT" if self.variant == 0 else "DAWN")
        x, self.b = 80, []
        while x < 840:
            w = r.randint(44, 78); h = r.randint(150, 400) if len(self.b) % 4 != 2 else r.randint(300, 470)
            self.b.append((x, w, h)); x += w + r.randint(0, 10)
        self.base = 1450
        self.win = []
        for bi, (x, w, h) in enumerate(self.b):
            for cx in range(int((w - 10) // 16)):
                for cy in range(int((h - 20) // 24)):
                    if r.random() < 0.62:
                        t_on = self.start + 0.3 + (self.dur * 0.85) * (r.random() ** 0.75)
                        self.win.append((x + 8 + cx * 16, self.base - h + 14 + cy * 24, t_on, r.random()))
        self.stars = [(r.randint(70, 880), r.randint(800, 930), r.random() * 6) for _ in range(34)]
    def draw(self, fx, t):
        v = self.variant
        if v == 1:   # dawn: sun rising behind the skyline
            e = eio(prog(t, self.start, self.end)); sy = lerp(1560, 1250, e)
            for r_ in (170, 210, 270): ln(fx, arc(470, sy, r_, 180, 360), AMBER, 0.55 * (1 - (r_ - 170) / 160), 2.4, glow=1.0)
            for i in range(14):
                ang = math.radians(180 + 13 * i + 6); ln(fx, seg(470 + 300 * math.cos(ang), sy + 300 * math.sin(ang), 470 + 420 * math.cos(ang), sy + 420 * math.sin(ang)), AMBER, 0.22, 1.5, glow=0.3)
        for (x, y, ph) in self.stars:
            a = 0.25 + 0.35 * (0.5 + 0.5 * math.sin(t * 2 + ph)); dot(fx, x, y, 1.6, WHITE, a * (0.5 if v else 1), 0.3)
        # outline
        pts = [(60, self.base)]
        for x, w, h in self.b: pts += [(x, self.base - h), (x + w, self.base - h)]
        pts += [(880, self.base)]
        d = eo3(prog(t, self.start, self.start + 1.2))
        ln(fx, trim(P(pts), 0, d), AMBER, 0.95, 3.2, glow=0.7)
        ln(fx, seg(40, self.base, 900, self.base), WHITE, 0.45 * d, 1.6, glow=0)
        tall = max(self.b, key=lambda b: b[2]); ax = tall[0] + tall[1] / 2
        ln(fx, seg(ax, self.base - tall[2], ax, self.base - tall[2] - 70), WHITE, 0.7 * d, 2, glow=0.3)
        dot(fx, ax, self.base - tall[2] - 74, 4.5, AMBER, 0.9 if int(t * 1.6) % 2 == 0 else 0.15, 1.0)
        # windows (one batched path per brightness)
        lit, dim = skia.Path(), skia.Path(); n = 0
        for (x, y, t_on, r) in self.win:
            if t < t_on: continue
            age = t - t_on
            if age < 0.35 and int(age * 24 + r * 9) % 3 == 0: continue      # flicker while igniting
            (lit if r < 0.7 else dim).addRect(skia.Rect.MakeXYWH(x, y, 8, 11)); n += 1
        fillp(fx, lit, AMBER, 0.95, glow=0.9); fillp(fx, dim, mixc(AMBER, WHITE, 0.55), 0.8, glow=0.5)
        self.n_on = n
        for x, w, h in self.b: ln(fx, rect(x, self.base - h, w, h), WHITE, 0.12 * d, 1.2, glow=0)
    def tags(self, t):
        return [("WIN", f"{sum(1 for w in self.win if t >= w[2]):04d}/{len(self.win):04d}"), ("POWER", f"{12.4 + 0.02 * (t - self.start) * 40:06.2f}MW")]

def build(start, end, words, variant=0): return Skyline(start, end, words, variant)
