"""Outro: clock hands keep moving past 2:30 while an amber sunrise gradient rises from the bottom."""
from lib import *

class Outro(Scene):
    name = "outro"; label = "SUNRISE"; nomask = True
    def minutes(self, t):
        u = t - self.start; T = 14.0
        # accelerating, then easing: minutes after 02:30
        return 210 * (1 - (1 - clamp(u / T)) ** 2) * 1.0 if u < T else 210 + 2.5 * (u - T)
    def draw(self, fx, t):
        u = t - self.start; m = self.minutes(t)
        rise = eio(prog(u, 0, self.dur - 1.5))
        # sunrise gradient from the bottom edge + horizon sun
        top = lerp(1920, 1000, rise)
        vgrad(fx, 0, top, 1080, 1920 - top, AMBER, 0.0, 0.16 + 0.42 * rise, glow=0.5)
        sy = lerp(1960, 1330, rise)
        for r_, a in ((210, 0.9), (250, 0.5), (300, 0.25)): ln(fx, arc(470, sy, r_, 180, 360, 60), AMBER, a * rise, 3 if a > .8 else 1.8, glow=1.0)
        for i in range(18):
            ang = math.radians(180 + 10 * i + 5); ln(fx, seg(470 + 330 * math.cos(ang), sy + 330 * math.sin(ang), 470 + 470 * math.cos(ang), sy + 470 * math.sin(ang)), AMBER, 0.3 * rise, 1.5, glow=0.4)
        ln(fx, seg(0, sy + 20, 1080, sy + 20), AMBER, 0.5 * rise, 1.6, glow=0.5)
        # clock
        mm = 180 + m * 6.0; hh = 75 + m * 0.5
        draw_clock(fx, AC[0], 1050, 245, hh, mm, a=0.95, tilt=(0.0, 0.0), hot=1.0, numerals=False)
        tot = 150 + int(m)          # minutes after midnight (02:30 = 150)
        hr, mi = (tot // 60) % 12 or 12, tot % 60
        s = f"{hr:02d}:{mi:02d} AM"
        ln(fx, rect(AC[0] - 190, 1330, 380, 84), WHITE, 0.3, 1.5, glow=0)
        txt(fx, s + ("_" if int(t * 2.4) % 2 == 0 else " "), AC[0], 1392, "mono", 54, AMBER, 0.95, "c", glow=0.8)
    def tags(self, t): return [("MIN+", f"{self.minutes(t):06.1f}"), ("SUN", f"{100 * eio(prog(t - self.start, 0, self.dur - 1.5)):05.1f}%")]

def build(start, end, words, variant=0): return Outro(start, end, words, variant)
