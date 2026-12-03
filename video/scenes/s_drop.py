"""Phone set down: falls, flips face-down; the screen glow cuts out."""
from lib import *

def rr_pts(w, h, r, n=7):
    pts = []
    for (cx, cy, a0) in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a), 0))
    return pts

class Drop(Scene):
    name = "drop"; label = "PHONE 0230"
    def setup(self):
        self.t0 = self.wt("putting", default=self.start + 0.5); self.t_land = self.wt("phone", default=self.start + 2.3) + 0.35
    def pos(self, t):
        """(y offset above ground, flip angle deg)"""
        if t < self.t0: return -400, 0.0
        e = prog(t, self.t0, self.t_land)
        y = -400 * (1 - ei3(e) ) if t < self.t_land else -40 * abs(math.sin((t - self.t_land) * 9)) * math.exp(-(t - self.t_land) * 7)
        ph = 90.0 * (prog(t, self.t0 + 0.2, self.t_land) ** 2.2)
        return y, ph
    def draw(self, fx, t):
        cx, gy = 470, 1360
        y, ph = self.pos(t)
        cam = 0.62
        def Q(p, dz=0):
            x, yy, z = p[0] * 1.3, p[1] * 1.3, p[2]; x2, y2, z2 = rot3((x, yy, z), math.radians(ph), 0, 0)
            return proj(rot3((x, y2 + y, z2 + dz), cam, 0, 0), cx, gy - 150, 1300)
        d = eo3(prog(t, self.start, self.start + 0.5))
        # ground grid in perspective
        for i in range(-6, 7): ln(fx, P([proj(rot3((i * 110, 0, -300), cam, 0, 0), cx, gy - 150, 1300), proj(rot3((i * 110, 0, 500), cam, 0, 0), cx, gy - 150, 1300)]), WHITE, 0.14 * d, 1.2, glow=0)
        for k in range(8): ln(fx, P([proj(rot3((-700, 0, -300 + k * 120), cam, 0, 0), cx, gy - 150, 1300), proj(rot3((700, 0, -300 + k * 120), cam, 0, 0), cx, gy - 150, 1300)]), WHITE, 0.14 * d, 1.2, glow=0)
        body = [Q(p) for p in rr_pts(210, 400, 38)]
        faceup = ph < 90 and (math.cos(math.radians(ph)) > 0.0)
        glow_on = 1.0 if t < self.t_land + 0.05 else (1.0 if int((t - self.t_land) * 30) % 4 == 0 and t < self.t_land + 0.3 else 0.0)
        ln(fx, P(body, True), AMBER, 0.95 * d, 3.6, glow=0.8)
        inner = [Q(p) for p in rr_pts(180, 366, 26)]
        if math.cos(math.radians(ph)) > 0.05:
            ln(fx, P(inner, True), WHITE, 0.4, 1.4, glow=0)
            fillp(fx, P(inner, True), AMBER, 0.28 * glow_on * math.cos(math.radians(ph)), glow=0.9)
            for i, s in enumerate(("02:30", "AM", "1 missed call")):
                pass
            c = Q((0, -90, 0)); txt(fx, "02:30", c[0], c[1], "mono", int(46 * math.cos(math.radians(ph)) + 10), AMBER, 0.95 * glow_on * math.cos(math.radians(ph)), "c", glow=0.8, clampsafe=False)
        else:   # back plate: camera bump + ring
            ln(fx, P(inner, True), WHITE, 0.25, 1.3, glow=0)
            for (bx, by) in ((-48, -140), (-48, -88), (4, -114)):
                ln(fx, P([Q((bx + 30 * math.cos(a / 8 * 6.283), by + 30 * math.sin(a / 8 * 6.283), 0)) for a in range(9)]), WHITE, 0.55, 1.6, glow=0.2)
            ln(fx, P([Q((30 * math.cos(a / 24 * 6.283), 60 + 30 * math.sin(a / 24 * 6.283), 0)) for a in range(25)]), AMBER, 0.45, 1.6, glow=0.3)
        if self.t_land <= t < self.t_land + 0.8:
            sparks(fx, cx, gy - 140, self.t_land, t, n=20, speed=330, life=0.7, seed=8, gravity=250)
            ln(fx, circle(cx, gy - 140, 30 + 360 * prog(t, self.t_land, self.t_land + 0.6)), WHITE, 0.4 * (1 - prog(t, self.t_land, self.t_land + 0.6)), 2, glow=0.8)
        # screen-glow light spilling onto the ground until it cuts out
        rgrad(fx, cx, gy - 120, 300, AMBER, 0.28 * glow_on * (1 if t < self.t_land + 0.05 else 0), glow=0.6, sy=0.35)
        if t >= self.t_land + 0.3: txt(fx, "SCREEN OFF", cx, gy + 110, "mono", 20, WHITE, 0.55 * prog(t, self.t_land + 0.3, self.t_land + 0.7), "c")
    def tags(self, t):
        y, ph = self.pos(t); return [("FLIP", f"{ph:05.1f}"), ("ALT", f"{-y:06.1f}"), ("SCR", "ON" if t < self.t_land + 0.05 else "OFF")]

def build(start, end, words, variant=0): return Drop(start, end, words, variant)
