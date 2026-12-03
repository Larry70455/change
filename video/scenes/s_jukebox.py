"""Jukebox line-art with a spinning record in its window. Neon tubes pulse; a selector button lights on 'song'."""
from lib import *

class Jukebox(Scene):
    name = "jukebox"
    def setup(self):
        self.label = "JUKEBOX B-" + ("07" if self.variant == 0 else "12")
        self.t_press = self.wt("song", default=self.start + 2.5)
    def draw(self, fx, t):
        u = t - self.start
        fx.cm.save(); fx.cg.save()
        if self.variant == 1:
            for c in (fx.cm, fx.cg): c.translate(470, 0); c.scale(-1, 1); c.translate(-470, 0)
        x0, x1, yb, ya = 250, 690, 1485, 1010
        body = skia.Path(); body.moveTo(x0, yb); body.lineTo(x0, ya); body.arcTo(skia.Rect.MakeLTRB(x0, ya - 220, x1, ya + 220), 180, 180, False); body.lineTo(x1, yb); body.close()
        d = eo3(prog(u, 0, 1.4))
        pulse = 0.75 + 0.25 * math.sin(t * 5)
        ln(fx, trim(body, 0, d), AMBER, 0.95, 4, glow=0.9 * pulse)
        inner = skia.Path(); inner.moveTo(x0 + 22, yb - 22); inner.lineTo(x0 + 22, ya); inner.arcTo(skia.Rect.MakeLTRB(x0 + 22, ya - 198, x1 - 22, ya + 198), 180, 180, False); inner.lineTo(x1 - 22, yb - 22); inner.close()
        ln(fx, trim(inner, 0, d), WHITE, 0.35, 1.6, glow=0)
        # neon tubes along the sides, flowing dashes
        for sx in (x0 + 8, x1 - 8):
            for k in range(10):
                yy = (yb - 40) - ((k * 48 + t * 90) % 480)
                ln(fx, seg(sx, yy, sx, yy - 26), AMBER, 0.8 * d * (0.4 + 0.6 * (1 - (yb - yy) / 480)), 3, glow=0.8)
        # window with spinning record
        rc = (470, 1070); R = 128
        ln(fx, circle(*rc, R + 18), WHITE, 0.4 * d, 1.6, glow=0)
        ang = u * 200
        for i in range(8): ln(fx, circle(*rc, R * (0.38 + 0.08 * i)), WHITE, 0.3 * d, 1.2, glow=0)
        ln(fx, circle(*rc, R), AMBER, 0.95 * d, 3, glow=0.7); ln(fx, circle(*rc, R * 0.32), AMBER, 0.9 * d, 2.4, glow=0.5)
        for k in range(2):
            a0 = ang + 180 * k; ln(fx, arc(rc[0], rc[1], R * 0.88, a0 - 16, a0 + 16, 12), WHITE, 0.6 * d, 5, glow=0.5)
        dot(fx, rc[0] + R * 0.2 * math.cos(math.radians(ang)), rc[1] + R * 0.2 * math.sin(math.radians(ang)), 4, AMBER, d, 0.6)
        # display strip + buttons
        ln(fx, rect(300, 1240, 340, 42), WHITE, 0.45 * d, 1.5, glow=0)
        txt(fx, f"NOW PLAYING  B-07   {int(u//60):02d}:{u%60:04.1f}", 312, 1268, "mono", 17, AMBER, 0.85 * d) if self.variant == 0 else None
        for i in range(6):
            bx = 300 + i * 58; on = (i == 3 and t >= self.t_press)
            ln(fx, rrect(bx, 1300, 44, 30, 6), AMBER if on else WHITE, 0.95 if on else 0.4 * d, 2, glow=0.9 if on else 0)
            if on: fillp(fx, rrect(bx, 1300, 44, 30, 6), AMBER, 0.55 * (1 - 0.3 * prog(t, self.t_press, self.t_press + 0.3)), glow=1.0)
        for r_ in range(5): ln(fx, seg(290, 1370 + r_ * 20, 650, 1370 + r_ * 20), WHITE, 0.28 * d, 1.4, glow=0)
        fx.cm.restore(); fx.cg.restore()
        if self.variant == 0: pass
        else: txt(fx, f"NOW PLAYING  B-12   {int(u//60):02d}:{u%60:04.1f}", 700, 1268, "mono", 17, AMBER, 0.8 * d, "r") if False else None
    def tags(self, t): return [("SEL", "B-07" if self.variant == 0 else "B-12"), ("CRD", f"{3 - int(t >= self.t_press):02d}"), ("VOL", f"{7 + int(2 * math.sin(t * 3)):02d}")]

def build(start, end, words, variant=0): return Jukebox(start, end, words, variant)
