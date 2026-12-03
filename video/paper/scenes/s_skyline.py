"""Skyline: paper buildings pop up one by one. v0 night with a moon; v1 dawn with the sun rising behind."""
from paper.plib import *

class Skyline(Scene):
    name = "skyline"
    def setup(self):
        self.label = "city " + ("night" if self.variant == 0 else "dawn")
        r = random.Random(7 + self.variant); self.b = []; x = 60
        while x < 840:
            w = r.randint(76, 120); self.b.append((x, w, r.randint(170, 430), r.random())); x += w + r.randint(-6, 8)
    def draw(self, fx, t):
        u = t - self.start; v = self.variant; base = 1480
        if v == 0:
            moon = circle(690, 930, 85); k = eo3(prog(u, 0.1, 1.0))
            fx.cm.save(); fx.cm.translate(0, (1 - k) * 160)
            fill(fx, moon, YELLOW, 1, 1.5, 3, True); ink(fx, moon, INK, 1, 4.5, 1.5, 3)
            for (mx, my, mr) in ((668, 905, 17), (712, 950, 12), (690, 975, 8)): ink(fx, circle(mx, my, mr), INK, 0.5, 2.5, 1.0, mx)
            fx.cm.restore()
            for i in range(14):
                sx = 90 + (i * 197) % 780; sy = 820 + (i * 83) % 260
                if int(t * 4 + i) % 3 == 0: continue
                ink(fx, seg(sx - 9, sy, sx + 9, sy), INK, 0.8, 3, 0.5, i); ink(fx, seg(sx, sy - 9, sx, sy + 9), INK, 0.8, 3, 0.5, i + 20)
        else:
            rise = eio(prog(u, 0.0, self.dur - 0.5)); sy = lerp(1560, 1130, rise)
            for i in range(14):
                a = math.radians(180 + i * 180 / 13); ln_ = 330 + 40 * (i % 2)
                ink(fx, seg(470 + 190 * math.cos(a), sy + 190 * math.sin(a), 470 + ln_ * math.cos(a), sy + ln_ * math.sin(a)), YELLOW, 0.95, 8, 2, i)
            sun = circle(470, sy, 175); fill(fx, sun, YELLOW, 1, 1.5, 4, True); ink(fx, sun, INK, 1, 5, 1.5, 4)
            halftone(fx, sun, CORAL, (290, sy - 175, 650, sy + 175), lambda x, y: (y - (sy - 175)) / 350, 15, 6.5, 20, 0.85)
        for i, (x, w, h, rnd) in enumerate(self.b):
            k = eelastic(prog(u, 0.15 + 0.07 * i, 0.6 + 0.07 * i)); hh = h * k
            col = INK if (i % 3 != 1 or v == 1 and i % 2 == 0) else CORAL
            if v == 1: col = CORAL if i % 2 else INK
            body = rect(x, base - hh, w, hh)
            if hh < 2: continue
            piece(fx, body, col, 1, i, 5, 1.3, shadow=(8, 9), mul=False, off=(0, 0))
            if col == CORAL: hatch(fx, body, (x, base - hh, x + w, base), INK, 55, 14, 2.2, 0.35)
            cols = max(2, int(w / 30)); rows = int((hh - 24) / 40)
            for rr in range(rows):
                for cc in range(cols):
                    wx = x + 12 + cc * ((w - 24) / cols); wy = base - hh + 18 + rr * 40
                    on = noise1(rr * 1.7 + cc * 3.1 + i * 5.3, int(t * 1.2 + i)) > (0.15 if v == 0 else 0.7)
                    if hh < h * 0.95: on = False
                    wr = rect(wx, wy, (w - 24) / cols - 10, 22)
                    if on: fill(fx, wr, YELLOW if col == INK else PAPERW, 1, 0.5, rr + cc, False)
                    else: ink(fx, wr, PAPERW if col == INK else INK, 0.35, 1.8, 0.6, rr + cc)
        fx.cm.drawLine(50, base, 890, base, paint(INK, 1, 6, fill=False))
    def tags(self, t): return [("lights", f"{int(40 + 30 * math.sin(t)):02d}")]
def build(start, end, words, variant=0): return Skyline(start, end, words, variant)
