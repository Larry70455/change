"""Jukebox line-art with a spinning record in its window. Neon tubes pulse; a selector button lights on 'song'."""
from lib import *

class Jukebox(Scene):
    name = "jukebox"
    def setup(self):
        self.label = "JUKEBOX B-" + ("07" if self.variant == 0 else "12")
        self.t_press = self.wt("song", default=self.start + 2.5)
    def draw(self, fx, t):
        if self.variant == 1: return self.carousel(fx, t)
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
    def carousel(self, fx, t):
        """chorus 2: not the cabinet - a robotic arm picks a record from the rack and carries it to the turntable"""
        u = t - self.start; d = eo3(prog(u, 0, 0.8)); n = 9; rx0, rx1, ry0, dy = 130, 350, 860, 56
        tp = self.t_press; k = 5
        slot_y = lambda i: ry0 + i * dy
        ln(fx, rect(rx0 - 20, ry0 - 38, rx1 - rx0 + 40, n * dy + 18), WHITE, 0.4 * d, 1.6, glow=0)
        picked = t >= tp - 0.1
        for i in range(n):
            y = slot_y(i); ln(fx, seg(rx0, y + 24, rx1, y + 24), WHITE, 0.25 * d, 1.2, glow=0)
            txt(fx, f"B-{i+1:02d}", rx0 - 8, y + 18, "mono", 14, WHITE, 0.5 * d, "r", clampsafe=False)
            if i == k and picked: continue
            ln(fx, rect(rx0 + 6, y + 8, rx1 - rx0 - 12, 12), AMBER if i == k else WHITE, (0.9 if i == k else 0.5) * d, 2, glow=0.5 if i == k else 0)
        # rail + carriage
        rail = 420; ln(fx, seg(rail, ry0 - 40, rail, ry0 + n * dy + 10), WHITE, 0.45 * d, 2, glow=0)
        cy = lerp(ry0 - 10, slot_y(k) + 14, eio(prog(t, self.start + 0.4, tp - 0.35)))
        if t > tp + 1.0: cy = lerp(slot_y(k) + 14, 1190, eio(prog(t, tp + 1.0, tp + 1.9)))
        ln(fx, rect(rail - 14, cy - 16, 28, 32), AMBER, 0.95 * d, 3, glow=0.8)
        ext = 80 * eio(prog(t, tp - 0.4, tp)) * (1 - eio(prog(t, tp + 0.7, tp + 1.0)))
        gx = rail - 14 - ext
        ln(fx, seg(rail - 14, cy, gx, cy), AMBER, 0.9 * d, 3, glow=0.6)
        # the record: leaves the rack edge-on, flips flat as it lands on the turntable
        tt = (640, 1330)
        if picked:
            m = eio(prog(t, tp + 0.9, tp + 1.9)); px = lerp(rx0 + 120 - 90 * eio(prog(t, tp - 0.1, tp + 0.5)), tt[0], m); py = lerp(slot_y(k) + 14, tt[1], m)
            ry = lerp(6, 62, m); rr = lerp(110, 150, m)
            ov = skia.Path(); ov.addOval(skia.Rect.MakeLTRB(px - rr, py - ry, px + rr, py + ry))
            ln(fx, ov, AMBER, 0.95, 3, glow=0.8)
        # turntable platter
        spin = max(0, t - (tp + 1.9)) * 260
        pl = skia.Path(); pl.addOval(skia.Rect.MakeLTRB(tt[0] - 190, tt[1] - 78, tt[0] + 190, tt[1] + 78)); ln(fx, pl, WHITE, 0.45 * d, 1.8, glow=0)
        pl2 = skia.Path(); pl2.addOval(skia.Rect.MakeLTRB(tt[0] - 200, tt[1] - 86 + 14, tt[0] + 200, tt[1] + 86 + 14)); ln(fx, pl2, WHITE, 0.18 * d, 1.2, glow=0)
        if t >= tp + 1.9:
            for rr in (60, 90, 120, 148):
                o = skia.Path(); o.addOval(skia.Rect.MakeLTRB(tt[0] - rr, tt[1] - rr * 0.41, tt[0] + rr, tt[1] + rr * 0.41)); ln(fx, o, WHITE, 0.3, 1.2, glow=0)
            for q in range(2):
                a0 = math.radians(spin + q * 180); pts = [(tt[0] + 130 * math.cos(a0 + e / 8), tt[1] + 130 * 0.41 * math.sin(a0 + e / 8)) for e in range(-3, 4)]
                ln(fx, P(pts), WHITE, 0.7, 5, glow=0.6)
            ln(fx, seg(tt[0] + 150, tt[1] - 120, tt[0] + 20, tt[1] - 6), WHITE, 0.8, 3, glow=0.4)
            sparks(fx, tt[0] + 20, tt[1] - 6, tp + 1.9, t, n=14, speed=300, life=0.8, seed=3)
        txt(fx, "PICK B-07  >  DECK 1", 470, 1480, "mono", 18, AMBER, 0.8 * d, "c")

    def tags(self, t): return [("SEL", "B-07" if self.variant == 0 else "B-12"), ("CRD", f"{3 - int(t >= self.t_press):02d}"), ("VOL", f"{7 + int(2 * math.sin(t * 3)):02d}")]

def build(start, end, words, variant=0): return Jukebox(start, end, words, variant)
