"""Broken heart reassembles. variants 0/1: shards fly in; the first "over" tilts and falls out of frame. variant 2: whole, kintsugi cracks."""
from lib import *

def heart(n=120, S=14.0):
    pts = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        pts.append((16 * math.sin(a) ** 3 * S, -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) * S))
    return P(pts, True)

class Heart(Scene):
    name = "heart"
    def setup(self):
        v = self.variant; self.label = "HEART " + ("REPAIR" if v < 2 else "KINTSUGI")
        r = random.Random(7 + v)
        self.heart = heart(S=[13.5, 12.5, 14.5][v])
        # crack = jagged polyline from the notch to the tip; wedges around the centre give 8 shards
        cx, cy = 0, -20
        angs = sorted(r.uniform(0, 360) for _ in range(1)) + []
        self.n = 8; base = [i * 360 / self.n + r.uniform(-14, 14) for i in range(self.n)]
        self.shards = []
        for i in range(self.n):
            a0, a1 = math.radians(base[i]), math.radians(base[(i + 1) % self.n] + (360 if i == self.n - 1 else 0))
            R = 600
            w = P([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos((a0 + a1) / 2), cy + R * math.sin((a0 + a1) / 2)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], True)
            sh = skia.Op(w, self.heart, skia.PathOp.kIntersect_PathOp)
            am = (a0 + a1) / 2
            self.shards.append((sh, math.cos(am), math.sin(am), r.uniform(-50, 50), r.uniform(0, 0.35)))
        self.t_a = self.wt("getting", default=self.start + 0.5)
        self.t_you = self.wt("you", default=self.start + 3)
        self.assembled = self.t_you - 0.1
    def p(self, t):
        v = self.variant
        if v == 2: return 0.35 * (1 - eo3(prog(t, self.start, self.wt("over", default=self.start + 1.5))))
        return 1 - eio(prog(t, self.t_a, self.assembled))
    def draw(self, fx, t):
        if self.variant == 1: return self.strings(fx, t)
        v = self.variant; cx, cy = 470, 1130 + 0 * v
        tilt = [0.0, 0.0, 0.0][v]
        p = self.p(t); pulse = 1 + 0.03 * math.sin(t * 6) * (1 - p)
        for i, (sh, ux, uy, rot, lag) in enumerate(self.shards):
            pp = clamp(p * (1 + lag) - lag * 0.4 if p > 0 else 0)
            m = mat(cx + ux * 230 * pp * (1 if v != 1 else -1), cy + uy * 190 * pp + 60 * pp * pp, rot * pp * (1 if v != 1 else -1), pulse, pulse, 0, -20)
            q = xform(sh, m)
            fillp(fx, q, AMBER, 0.10, glow=0.5)
            ln(fx, q, AMBER, 0.95, 3.2 if p > 0.02 else 3.6, glow=0.8)
        # cracks: faint after repair; glowing gold for the final version
        done = 1 - p
        crack_a = (0.20 if v < 2 else 0.75) * (0.5 + 0.5 * done)
        if p < 0.03:
            for (sh, ux, uy, rot, lag) in self.shards:
                ln(fx, xform(sh, mat(cx, cy, 0, pulse, pulse, 0, -20)), AMBER if v == 2 else WHITE, crack_a, 4.0 if v == 2 else 1.4, glow=1.2 if v == 2 else 0)
        # reassembly flash on "you"
        if v < 2:
            e = prog(t, self.assembled, self.assembled + 0.8)
            if 0 < e < 1:
                ln(fx, xform(self.heart, mat(cx, cy, 0, 1 + 0.5 * e, 1 + 0.5 * e, 0, -20)), AMBER, 0.7 * (1 - e), 3, glow=1.5)
                sparks(fx, cx, cy - 20, self.assembled, t, n=22, speed=420, life=0.8, seed=11 + v)
        else:
            ln(fx, xform(self.heart, mat(cx, cy, 0, 1.0 + 0.04 * (1 - done), 1.0 + 0.04 * (1 - done), 0, -20)), WHITE, 0.4, 1.5, glow=0.2)
        # scan ring around it
        ln(fx, arc(cx, cy - 10, 290 + 12 * math.sin(t * 2), t * 50, t * 50 + 70, 20), WHITE, 0.3, 1.5, glow=0.2)
    def strings(self, fx, t):
        """chorus 2: a heart made of thread - a tangled scribble that pulls itself into a string-art heart"""
        n = 84; cx, cy = 470, 1150; S = 15.0
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            pts.append((cx + 16 * math.sin(a) ** 3 * S, cy - 20 - (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) * S))
        r = random.Random(33); off = [(r.uniform(-260, 260), r.uniform(-240, 240)) for _ in range(n)]
        p = self.p(t); e = p * p * (3 - 2 * p)
        pos = [(x + ox * e + 18 * math.sin(t * 3 + i) * e, y + oy * e + 18 * math.cos(t * 2.6 + i) * e) for i, ((x, y), (ox, oy)) in enumerate(zip(pts, off))]
        d = eo3(prog(t, self.start, self.start + 0.8))
        k = 21
        for i in range(n):
            a, b = pos[i], pos[(i + k) % n]
            ln(fx, seg(a[0], a[1], b[0], b[1]), AMBER if i % 4 == 0 else WHITE, (0.3 if i % 4 == 0 else 0.16) * d * (1 - 0.55 * e), 1.3, glow=(0.3 if i % 4 == 0 else 0) * (1 - e))
        ln(fx, P(pos + [pos[0]]), AMBER, 0.95 * d * (1 - 0.35 * e), 3.0, glow=0.9 * (1 - 0.75 * e))
        for i in range(0, n, 3): dot(fx, pos[i][0], pos[i][1], 3.2, WHITE, 0.9 * d * (0.5 + 0.5 * math.sin(t * 4 + i) ** 2), 0.8)
        done = prog(t, self.assembled, self.assembled + 0.8)
        if 0 < done < 1:
            ln(fx, circle(cx, cy - 20, 230 + 260 * done), AMBER, 0.6 * (1 - done), 2.6, glow=1.2); sparks(fx, cx, cy - 20, self.assembled, t, n=24, speed=460, life=0.8, seed=21)
        if done >= 1:
            pulse = 0.5 + 0.5 * math.sin(t * 3); ln(fx, P(pos + [pos[0]]), AMBER, 0.25 + 0.25 * pulse, 6, glow=1.2)

    def word_fx(self, li, wi, w, t):
        if self.variant == 2 or wi != 2: return None
        a = prog(t, w["start"], w["start"] + 0.5); tau = max(t - (w["start"] + 0.5), 0)
        return dict(rot=22 * smooth(a) + 20 * min(tau, 0.8), dy=1500 * tau * tau, dx=60 * tau)
    def tags(self, t): return [("SHARDS", f"{sum(1 for s in self.shards if self.p(t) < 0.05)}/{self.n}"), ("INTEGRITY", f"{100 * (1 - self.p(t)):05.1f}%")]

def build(start, end, words, variant=0): return Heart(start, end, words, variant)
