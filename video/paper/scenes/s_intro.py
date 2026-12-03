"""Intro: a clock inks itself onto the page, hands wind round to 1:15, title types on."""
from paper.plib import *

class Intro(Scene):
    name = "intro"; label = "title"
    def draw(self, fx, t):
        u = t - self.start; cx, cy, r = CX, 1130, 270
        d = eo3(prog(u, 0.5, 4.0))
        ring = circle(cx, cy, r)
        ink(fx, trim(ring, 0, d), INK, 1, 7, 2.0, 1)
        ink(fx, trim(circle(cx, cy, r * 0.9), 0.02, d * 0.98), INK, 0.35, 2.4, 1.4, 2)
        fill(fx, circle(cx, cy, r * d), PAPERW, 0.0, 0, 0, False)
        for i in range(60):
            if i / 60 > d: break
            ang = math.radians(i * 6 - 90); maj = i % 5 == 0
            r1 = r * (0.76 if maj else 0.84)
            ink(fx, seg(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang), cx + r * 0.9 * math.cos(ang), cy + r * 0.9 * math.sin(ang)), INK, 0.9 if maj else 0.4, 5 if maj else 2.4, 1.0, i)
        sp = prog(u, 4.0, 9.8); wind = eo3(prog(u, 4.0, 9.0))
        hh = 37.5 * eio(sp) + 360 * wind; mm = 90 * eio(sp) + 720 * wind
        a = smooth(prog(u, 1.5, 3.0))
        piece(fx, kite(cx, cy, hh, r * 0.5, 26), INK, a, 3, 4, 0.8, shadow=(6, 7))
        piece(fx, kite(cx, cy, mm, r * 0.76, 20), CORAL, a, 4, 4, 0.8, shadow=(6, 7))
        dot(fx, cx, cy, 13, INK, a); dot(fx, cx, cy, 5, PAPERW, a)
        # a coral half-moon rising behind the dial
        mo = eo3(prog(u, 3.0, 7.0))
        if mo > 0.01:
            m = circle(cx + 175, cy - 205 - 40 * (1 - mo), 78 * mo)
            fill(fx, m, YELLOW, 0.9, 1.6, 5, True); ink(fx, m, INK, 0.9, 4, 1.5, 6)
    def front(self, fx, t):
        u = t - self.start; ta = smooth(prog(u, 1.0, 2.6)) * (1 - smooth(prog(t, self.end - 0.9, self.end - 0.2)))
        tw = ei3(prog(u, 1.0, 2.0))
        for s, y, size, face, c in (("Half", 330, 150, "serif", INK), ("Past Two", 480, 150, "serif", CORAL)):
            f = font(face, size); w = f.measureText(s)
            if "text" in fx.mute: continue
            p = skia.Paint(AntiAlias=True); p.setColor4f(C4(c, ta)); fx.cm.drawString(s, 470 - w / 2, y + 12 * (1 - ta), f, p)
            if c == CORAL: fx.cm.drawPath(wob(seg(470 - w / 2, y + 28, 470 + w / 2, y + 28), 3, 7, fx.f, 20), _p(INK, 0.9 * ta * tw, 6))
            if fx.log is not None: fx.log.append(("text", s, 470 - w / 2, y - size * .8, 470 + w / 2, y + size * .2))
        msg = "> track 01 / 1:15 a.m."
        n = int(len(msg) * prog(u, 3.0, 6.0))
        ptxt(fx, msg[:n] + ("_" if int(t * 2) % 2 == 0 else " "), 110, 600, "mono", 26, INK, 0.7 * (1 - smooth(prog(t, self.end - 0.9, self.end - 0.2))), layer="text")
    def tags(self, t): return [("clock", "01:15")]

def _p(c, a, w): return paint(c, a, w, fill=False)
def build(start, end, words, variant=0): return Intro(start, end, words, variant)
