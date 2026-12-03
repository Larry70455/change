"""Putting down my phone: it buzzes with notifications, is set on the table and goes dark, and a garden grows - a whole life to live."""
from paper.plib import *

class Drop(Scene):
    name = "drop"
    def setup(self):
        self.label = "unplug"; self.t_ph = self.wt("phone", default=self.start + 2.0); self.t_life = self.wt("life", default=self.start + 5.0)
    def shake(self, t): return 5 * math.exp(-(t - self.t_ph - 0.55) * 9) if t >= self.t_ph + 0.55 else 0
    def draw(self, fx, t):
        ty = 1400; u = t - self.start; b, _ = beat(t)
        # sun rises behind the table as life begins
        sk = eio(prog(t, self.t_life - 0.4, self.t_life + 2.5)); sy = lerp(1500, 1010, sk)
        if sk > 0.01:
            for q in range(18): a = math.radians(q * 20 + t * 10); ink(fx, seg(700 + 100 * math.cos(a), sy + 100 * math.sin(a), 700 + (150 + 40 * (q % 2)) * math.cos(a), sy + (150 + 40 * (q % 2)) * math.sin(a)), YELLOW, 0.95, 8, 1.4, q)
            dot(fx, 700, sy, 92, YELLOW, 1, True); ink(fx, circle(700, sy, 92), INK, 1, 4.5, 1.5, 5)
        fx.cm.drawLine(50, ty, 900, ty, paint(INK, 1, 7, fill=False)); hatch(fx, rect(50, ty + 6, 850, 80), (50, ty, 900, ty + 86), INK, 45, 16, 2.4, 0.35)
        # phone: buzzing in the air, then set down at "phone"
        k = eio(prog(t, self.t_ph - 0.7, self.t_ph + 0.25)); land = max(0.0, t - (self.t_ph + 0.25))
        buzz = 0 if t > self.t_ph - 0.5 else 5 * math.sin(u * 55)
        py_ = lerp(1030 + 14 * math.sin(u * 2.4), ty - 86, k) + 14 * math.exp(-land * 9) * -abs(math.cos(land * 18)) * (1 if land > 0 else 0); ang = lerp(-10 + 4 * math.sin(u * 2), 90, k); px_ = lerp(250, 300, k)
        fx.cm.save(); fx.cm.translate(px_ + buzz, py_); fx.cm.rotate(ang)
        piece(fx, rrect(-85, -150, 170, 300, 26), INK, 1, 3, 5.5, 1.2, shadow=(10, 12), mul=False, off=(0, 0))
        lit = 1 - smooth(prog(t, self.t_ph + 0.25, self.t_ph + 0.6)); scr = rrect(-70, -130, 140, 260, 14)
        fill(fx, scr, YELLOW if lit > 0.5 else INK, 1, 0.6, 4, False)
        if lit > 0.5:
            for i in range(4): fill(fx, rrect(-58, -112 + i * 56 - 8 * math.sin(u * 3 + i), 116, 38, 10), CORAL if i % 2 else PAPERW, 1, 0.5, i, False)
        else: fx.cm.drawLine(-40, -110, 10, -60, paint(PAPERW, 0.25, 8, fill=False))
        fx.cm.restore()
        if t < self.t_ph + 0.3:      # notifications pop out of the phone (and are left behind)
            for q in range(6):
                ph = ((u * 0.9 + q * 0.17) % 1.0); nx = px_ + 120 * math.cos(q * 1.05) * ph + (60 if q % 2 else -60) * ph; ny = py_ - 150 - 190 * ph - 10 * q
                al = (1 - ph ** 2) * (1 - smooth(prog(t, self.t_ph - 0.3, self.t_ph + 0.2)))
                if al > 0.02: piece(fx, circle(nx, ny, 26 * (0.6 + ph * 0.5)), CORAL if q % 2 else YELLOW, al, q + 3, 3.5, 0.8, shadow=None, mul=False, off=(0, 0)); ptxt(fx, "!", nx, ny + 10, "sans", 30, PAPERW if q % 2 else INK, al, "c", clampsafe=False)
        if t > self.t_ph + 0.25: burst(fx, px_ + 70, ty - 6, self.t_ph + 0.25, t, 10, 20, 90, INK, 0.35, 4, 2)
        # a garden grows
        g = prog(t, self.t_life - 0.1, self.t_life + 2.6)
        for fi, (x0, hgt, ph0, c1) in enumerate(((640, 390, 0.0, CORAL), (760, 270, 0.18, YELLOW), (540, 210, 0.3, CORAL), (840, 150, 0.45, YELLOW))):
            gg = clamp((g - ph0) / 0.55)
            if gg <= 0: continue
            sway = 12 * math.sin(t * 1.4 + fi) * gg; stem = P([(x0, ty), (x0 - 24 + sway * 0.3, ty - hgt * 0.35), (x0 + 20 + sway * 0.6, ty - hgt * 0.7), (x0 - 6 + sway, ty - hgt)])
            ink(fx, trim(stem, 0, eo3(gg)), INK, 1, 9 - fi, 1.4, 4 + fi)
            for j, (fr, sd) in enumerate(((0.3, -1), (0.5, 1), (0.68, -1))):
                s = spr(t - (self.t_life + 0.3 + ph0 * 3 + fr * 1.2), 13, 6)
                if s > 0.02: lx = x0 + sway * fr; ly = ty - hgt * fr; leaf = xform(P([(0, 0), (sd * 62, -34), (sd * 112, 0), (sd * 62, 26)], True), mat(lx, ly, -12 * sd, s * hgt / 390 * 1.2, s * hgt / 390 * 1.2)); piece(fx, leaf, CORAL if j % 2 else YELLOW, 1, j + 8 + fi, 4.5, 1.0, shadow=(5, 6), mul=False, off=(0, 0))
            if gg > 0.85:
                f = spr(t - (self.t_life + 1.5 + ph0 * 2.2), 12, 5); cx_, cy_ = x0 - 6 + sway, ty - hgt; R = hgt / 390
                for p_ in range(8):
                    a = 2 * math.pi * p_ / 8 + t * 0.2; pet = circle(cx_ + 52 * R * f * math.cos(a), cy_ + 52 * R * f * math.sin(a), 30 * R * f); fill(fx, pet, c1, 1, 1.0, p_, True); ink(fx, pet, INK, 1, 3.5, 0.8, p_)
                dot(fx, cx_, cy_, 28 * R * max(f, 0.001), YELLOW if c1 == CORAL else CORAL); ink(fx, circle(cx_, cy_, 28 * R * max(f, 0.001)), INK, 1, 4, 0.8, 22)
                if 0 < t - (self.t_life + 1.5 + ph0 * 2.2) < 0.4: ring(fx, cx_, cy_, self.t_life + 1.5 + ph0 * 2.2, t, 120, c1, 0.4, 6)
        for q in range(3):        # butterflies
            if g > 0.6: bx_ = 560 + 260 * math.sin(t * 0.7 + q * 2) + q * 40; by_ = 1010 + 120 * math.sin(t * 1.1 + q) - 60 * q; wing = abs(math.sin(t * 12 + q)); fx.cm.save(); fx.cm.translate(bx_, by_); fx.cm.scale(wing * 0.8 + 0.25, 1); fx.cm.drawCircle(-10, -4, 12, paint(CORAL if q % 2 else YELLOW, 0.95)); fx.cm.drawCircle(10, -4, 12, paint(CORAL if q % 2 else YELLOW, 0.95)); fx.cm.drawCircle(-8, 8, 8, paint(INK, 0.8)); fx.cm.drawCircle(8, 8, 8, paint(INK, 0.8)); fx.cm.restore()
    def tags(self, t): return []
def build(start, end, words, variant=0): return Drop(start, end, words, variant)
