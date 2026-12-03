"""Putting down my phone: it is set on the table, the screen goes dark, a sprout grows - a whole life to live."""
from paper.plib import *

class Drop(Scene):
    name = "drop"
    def setup(self):
        self.label = "unplug"; self.t_ph = self.wt("phone", default=self.start + 2.0); self.t_life = self.wt("life", default=self.start + 5.0)
    def draw(self, fx, t):
        ty = 1400; u = t - self.start
        fx.cm.drawPath(wob(seg(80, ty, 860, ty), 1.6, 3, fx.f, 20), paint(INK, 1, 7, fill=False)); hatch(fx, rect(80, ty + 6, 780, 70), (80, ty, 860, ty + 76), INK, 45, 16, 2.4, 0.35)
        # phone: held up, then lowered onto the table at "phone"
        k = eio(prog(t, self.t_ph - 0.9, self.t_ph + 0.1)); b = 10 * math.sin(prog(t, self.t_ph + 0.1, self.t_ph + 0.6) * 3.14) * (1 - prog(t, self.t_ph + 0.1, self.t_ph + 0.6))
        py_ = lerp(1040, ty - 86, k) - 8 * (1 - k) * math.sin(step12(t) * 3); ang = lerp(-12, 90, k)
        px_ = lerp(250, 300, k)
        fx.cm.save(); fx.cm.translate(px_, py_); fx.cm.rotate(ang)
        ph_ = rrect(-85, -150, 170, 300, 26); piece(fx, ph_, INK, 1, 3, 5.5, 1.2, shadow=(10, 12), mul=False, off=(0, 0))
        lit = 1 - smooth(prog(t, self.t_ph + 0.15, self.t_ph + 0.5)); scr = rrect(-70, -130, 140, 260, 14)
        fill(fx, scr, YELLOW if lit > 0.5 else INK, 1, 0.6, 4, False)
        if lit > 0.5:
            for i in range(4):
                nb = rrect(-58, -112 + i * 56 - 10 * math.sin(step12(t) * 2 + i), 116, 38, 10); fill(fx, nb, CORAL if i % 2 else PAPERW, 1, 0.5, i, False)
        fx.cm.restore()
        if t > self.t_ph + 0.05: burst(fx, px_ + 60, ty - 6, self.t_ph + 0.05, t, 8, 20, 70, INK, 0.3, 4, 2)
        # sprout
        g = prog(t, self.t_life - 0.1, self.t_life + 2.2); x0 = 640
        if g > 0:
            stem = P([(x0, ty), (x0 - 24, ty - 130), (x0 + 20, ty - 260), (x0 - 6, ty - 370)])
            ink(fx, trim(stem, 0, eo3(min(g * 1.5, 1))), INK, 1, 9, 1.4, 4)
            for j, (lx, ly, sd, tt) in enumerate(((x0 - 20, ty - 120, -1, 0.25), (x0 + 12, ty - 230, 1, 0.45), (x0 - 12, ty - 300, -1, 0.6))):
                s = eback(clamp((g - tt) / 0.3)) if g > tt else 0
                if s > 0.02:
                    leaf = xform(P([(0, 0), (sd * 70, -40), (sd * 130, 0), (sd * 70, 28)], True), mat(lx, ly, -12 * sd, s, s)); piece(fx, leaf, CORAL if j % 2 else YELLOW, 1, j + 8, 4.5, 1.0, shadow=(5, 6), mul=False, off=(0, 0))
            if g > 0.8:
                f = eback(clamp((g - 0.8) / 0.2)); cx_, cy_ = x0 - 6, ty - 395
                for p_ in range(8):
                    a = 2 * math.pi * p_ / 8 + step12(t) * 0.1; pet = circle(cx_ + 52 * f * math.cos(a), cy_ + 52 * f * math.sin(a), 30 * f); fill(fx, pet, CORAL, 1, 1.0, p_, True); ink(fx, pet, INK, 1, 3.5, 0.8, p_)
                dot(fx, cx_, cy_, 28 * f, YELLOW); ink(fx, circle(cx_, cy_, 28 * f), INK, 1, 4, 0.8, 22)
    def tags(self, t): return [("screen", "off" if t > self.t_ph + 0.4 else "on")]
def build(start, end, words, variant=0): return Drop(start, end, words, variant)
