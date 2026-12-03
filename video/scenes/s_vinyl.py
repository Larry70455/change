"""Vinyl record. variant 0: spins up, a single spark ignites at "spark". variant 1: spins then stops cleanly."""
from lib import *

class Vinyl(Scene):
    name = "vinyl"
    def setup(self):
        self.label = "VINYL " + ("SIDE A" if self.variant == 0 else "STOP")
        self.t_spark = self.wt("spark", default=self.start + 1.4)
        ws = [w for w in self.words]
        self.t_stop0 = self.wt("made", default=self.end - 1.2)     # braking begins on "made"
        self.t_stop1 = ws[-1]["end"] if ws else self.end - 0.3     # fully stopped at the end of the line
    def angle(self, t):
        if self.variant == 0:
            u = t - self.start; ramp = 1.2
            return 200 * (u - ramp) + 200 * ramp / 2 if u > ramp else 100 * u * u / ramp
        w = 200.0; u = t - self.start; ts, te = self.t_stop0, self.t_stop1
        if t < ts: return w * u * 0 + w * (t - self.start)
        x = prog(t, ts, te); base = w * (ts - self.start)
        return base + w * (te - ts) * (x - x * x / 2) * 1.0
    def omega(self, t):
        if self.variant == 0: return min(200, 200 * (t - self.start) / 1.2)
        return 200 * (1 - prog(t, self.t_stop0, self.t_stop1))
    def draw(self, fx, t):
        cx, cy, R = 470, 1130, 300 if self.variant == 0 else 285
        tilt = (0.0, 0.0) if self.variant == 0 else (0.75, 0.0)
        def Q(x, y, z=0): return proj(rot3((x, y, z), tilt[0], tilt[1], 0), cx, cy)
        def ring(r, n=90, z=0): return P([Q(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), z) for i in range(n+1)])
        a = self.angle(t); ap = smooth(prog(t, self.start, self.start + 0.5))
        ln(fx, ring(R), AMBER, 0.95*ap, 3.6, glow=0.7); ln(fx, ring(R + 14), WHITE, 0.25*ap, 1.4, glow=0)
        for i in range(14):
            r = R * (0.40 + 0.58 * i / 13); ln(fx, ring(r), WHITE, (0.20 if i % 3 else 0.34)*ap, 1.3, glow=0)
        ln(fx, ring(R * 0.30), AMBER, 0.9*ap, 2.6, glow=0.6)
        # rotating reflections + label tick + notch => reads as spinning
        for k in range(2):
            a0 = a + k * 180
            pts = [Q(R * 0.93 * math.cos(math.radians(a0 + d)), R * 0.93 * math.sin(math.radians(a0 + d))) for d in range(-14, 15, 2)]
            ln(fx, P(pts), WHITE, 0.55*ap, 5, glow=0.5)
            pts = [Q(R * 0.52 * math.cos(math.radians(a0 + 90 + d)), R * 0.52 * math.sin(math.radians(a0 + 90 + d))) for d in range(-10, 11, 2)]
            ln(fx, P(pts), AMBER, 0.45*ap, 3, glow=0.5)
        for i in range(12):
            ang = math.radians(a + i * 30); ln(fx, P([Q(R*.20*math.cos(ang), R*.20*math.sin(ang)), Q(R*.29*math.cos(ang), R*.29*math.sin(ang))]), AMBER, 0.7*ap, 2, glow=0.3)
        dot(fx, *Q(0, 0), 7, AMBER, ap, 0.6)
        # tonearm
        lift = 0.0 if self.variant == 0 else prog(t, self.t_stop1 - 0.5, self.t_stop1 + 0.2)
        ta = lerp(-38, -52, lift) if self.variant else lerp(-70, -38, eo3(prog(t, self.start, self.start + 1.0)))
        tip = Q(R * 0.58 * math.cos(math.radians(ta)), R * 0.58 * math.sin(math.radians(ta)), -10 * lift)
        pivot = (cx + R * 0.95, cy - R * 0.85 + (0 if self.variant == 0 else 60))
        elbow = (pivot[0] - 40, lerp(pivot[1], tip[1], 0.55))
        ln(fx, P([pivot, elbow, tip]), WHITE, 0.85*ap, 4, glow=0.5); dot(fx, *pivot, 14, WHITE, 0.5*ap, 0); ln(fx, circle(*pivot, 22), AMBER, 0.6*ap, 2, glow=0.3)
        if self.variant == 0:
            dt = t - self.t_spark
            if dt < 0: dot(fx, *tip, 3, AMBER, 0.4, 0.3)
            else:
                sparks(fx, tip[0], tip[1], self.t_spark, t, n=26, speed=620, life=0.9, seed=5)
                glw = 1 + 0.15 * math.sin(t * 9)
                dot(fx, tip[0], tip[1], 7 * glw, AMBER, 1.0, 1.4); ln(fx, circle(tip[0], tip[1], 26 + 8 * glw), AMBER, 0.5 * (1 - smooth(dt / 3)) + 0.25, 2, glow=1)
                for i in range(8):
                    ang = math.radians(i * 45 + t * 40); ln(fx, seg(tip[0] + 18*math.cos(ang), tip[1] + 18*math.sin(ang), tip[0] + 44*math.cos(ang), tip[1] + 44*math.sin(ang)), AMBER, 0.6, 2, glow=0.7)
        else:
            stopped = t >= self.t_stop1
            dot(fx, tip[0], tip[1], 5, AMBER, 0.9 if not stopped else 0.5, 0.8)
            if stopped: ln(fx, circle(cx, cy, R * 0.30 + 10 * (1 - smooth((t - self.t_stop1) / 0.4))), AMBER, 0.7 * (1 - smooth((t - self.t_stop1) / 0.4)), 2, glow=1)
    def tags(self, t): return [("RPM", f"{self.omega(t)/6*0.5555:05.2f}"), ("ANG", f"{self.angle(t)%360:06.2f}")]

def build(start, end, words, variant=0): return Vinyl(start, end, words, variant)
