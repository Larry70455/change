"""Intro: a clock inks itself onto the page, hands wind round to 1:15, title types on."""
from paper.plib import *

class Intro(Scene):
    name = "intro"; label = "title"
    def draw(self, fx, t):
        u = t - self.start; cx, cy, r = CX, 1130, 270
        d = eo3(prog(u, 0.5, 4.0))
        ring = circle(cx, cy, r)
        ink(fx, trim(ring, 0, d), PAPERW, 1, 7, 2.0, 1)
        ink(fx, trim(circle(cx, cy, r * 0.9), 0.02, d * 0.98), PAPERW, 0.35, 2.4, 1.4, 2)
        fill(fx, circle(cx, cy, r * d), (52, 42, 92), 0.9, 0, 0, False)
        for i in range(60):
            if i / 60 > d: break
            ang = math.radians(i * 6 - 90); maj = i % 5 == 0
            r1 = r * (0.76 if maj else 0.84)
            ink(fx, seg(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang), cx + r * 0.9 * math.cos(ang), cy + r * 0.9 * math.sin(ang)), PAPERW, 0.9 if maj else 0.4, 5 if maj else 2.4, 1.0, i)
        sp = prog(u, 4.0, 9.8); wind = eo3(prog(u, 4.0, 9.0))
        hh = 37.5 * eio(sp) + 360 * wind; mm = 90 * eio(sp) + 720 * wind
        a = smooth(prog(u, 1.5, 3.0))
        piece(fx, kite(cx, cy, hh, r * 0.5, 26), PAPERW, a, 3, 4, 0.8, shadow=(6, 7))
        piece(fx, kite(cx, cy, mm, r * 0.76, 20), CORAL, a, 4, 4, 0.8, shadow=(6, 7))
        dot(fx, cx, cy, 13, PAPERW, a); dot(fx, cx, cy, 5, INK, a)
        # a crescent moon with craters rising behind the dial, stars twinkling on
        mo = eo3(prog(u, 2.0, 6.5)); bb, _ = beat(t)
        for q in range(26):
            sx = 70 + (q * 157) % 800; sy = 760 + (q * 89) % 330; tw = 0.5 + 0.5 * math.sin(u * 2.6 + q * 1.9)
            star = star_poly(sx, sy, 3 + 4 * (q % 3 == 0), 9 + 7 * (q % 3 == 0), 4, 0.4 * q)
            fx.cm.drawPath(star, paint(PAPERW, 0.85 * tw * mo))
        if mo > 0.01:
            mx, my, mr = cx + 200, cy - 235 - 50 * (1 - mo), 92 * (0.4 + 0.6 * mo)
            for k, ga in ((2.6, 0.10), (1.9, 0.16), (1.4, 0.22)): fx.cm.drawCircle(mx, my, mr * k + 6 * bb, paint(YELLOW, ga * mo))
            disc = circle(mx, my, mr); bite = circle(mx + mr * 0.42, my - mr * 0.12, mr * 0.86)
            cres = skia.Op(disc, bite, skia.PathOp.kDifference_PathOp) or disc
            fill(fx, cres, PAPERW, 1, 1.2, 5, False); ink(fx, cres, PAPERW, 0.9, 3, 1.2, 6)
            for cc_, rr_ in ((-0.62, 0.14), (-0.4, 0.09), (-0.7, -0.25)): dot(fx, mx + mr * cc_ * 0.9, my + mr * rr_ * 2.2, mr * 0.09, YELLOW, 0.45)
    def front(self, fx, t):
        u = t - self.start; ta = smooth(prog(u, 1.0, 2.6)) * (1 - smooth(prog(t, self.end - 0.9, self.end - 0.2)))
        tw = ei3(prog(u, 1.0, 2.0))
        for s, y, size, face, c in (("Half", 330, 150, "serif", PAPERW), ("Past Two", 480, 150, "serif", CORAL)):
            f = font(face, size); w = f.measureText(s)
            if "text" in fx.mute: continue
            p = skia.Paint(AntiAlias=True); p.setColor4f(C4(c, ta)); fx.cm.drawString(s, 470 - w / 2, y + 12 * (1 - ta), f, p)
            if c == CORAL: fx.cm.drawPath(wob(seg(470 - w / 2, y + 28, 470 + w / 2, y + 28), 3, 7, fx.f, 20), _p(PAPERW, 0.9 * ta * tw, 6))
            if fx.log is not None: fx.log.append(("text", s, 470 - w / 2, y - size * .8, 470 + w / 2, y + size * .2))
    def tags(self, t): return [("clock", "01:15")]

def _p(c, a, w): return paint(c, a, w, fill=False)
def build(start, end, words, variant=0): return Intro(start, end, words, variant)
