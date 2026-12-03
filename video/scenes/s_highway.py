"""Night highway: one-point perspective road, scrolling dashes, headlight streaks."""
from lib import *

class Highway(Scene):
    name = "highway"
    def setup(self):
        self.label = f"HWY {'I-' + str(40 + self.variant * 15)}"
        v = self.variant
        self.vp = [(470, 1010), (560, 1090), (400, 960)][v]
        self.streaks = [(self.rng.uniform(-1, 1), self.rng.random() * 3.0, self.rng.choice([0, 1])) for _ in range(16)]
        self.t_run = self.wt("run", default=self.end - 1)
    def draw(self, fx, t):
        if self.variant == 1: return self.side(fx, t)
        if self.variant == 2: return self.top(fx, t)
        vx, vy = self.vp; u = t - self.start; bot = 1500
        d = eo3(prog(u, 0, 1.0))
        spread = 520
        def P_(s, side):   # point on road edge at depth s (0 = horizon, 1 = near)
            return (vx + side * spread * s, vy + (bot - vy) * s)
        # horizon + distant ridge
        ln(fx, seg(60, vy, 880, vy), WHITE, 0.55 * d, 1.8, glow=0.3)
        ridge = [(60, vy)] + [(60 + i * 50, vy - 18 - 34 * abs(noise1(i * 0.8, self.variant + 3))) for i in range(1, 17)] + [(880, vy)]
        ln(fx, P(ridge), WHITE, 0.25 * d, 1.4, glow=0)
        for side in (-1, 1):
            ln(fx, seg(*P_(0, side), *P_(1, side)), AMBER, 0.95 * d, 3.6, glow=0.8)
            ln(fx, seg(*P_(0, side * 1.28), *P_(1, side * 1.28)), WHITE, 0.3 * d, 1.5, glow=0)
        # scrolling centre dashes + reflector posts
        sp = 0.55
        for i in range(14):
            s0 = ((i + (t * sp * 3) % 1.0) / 14.0)
            s1 = s0 + 0.035
            a = seg(vx, vy + (bot - vy) * s0 ** 2, vx, vy + (bot - vy) * min(s1, 1) ** 2)
            ln(fx, a, WHITE, 0.85 * d * s0 ** 0.4, 1 + 5 * s0, glow=0.5)
            for side in (-1, 1):
                x = vx + side * spread * 1.28 * s0 ** 2; y = vy + (bot - vy) * s0 ** 2
                ln(fx, seg(x, y, x, y - 40 * s0 ** 2 - 2), AMBER, 0.6 * d, 1 + 3 * s0, glow=0.5)
        # headlight streaks
        for (lane, off, kind) in self.streaks:
            s = ((u * 0.55 + off) % 3.0) / 3.0
            if s < 0.03: continue
            sh = s ** 2.2; sl = max(s - 0.16, 0) ** 2.2
            ox = lane * 0.9
            head = (vx + ox * spread * 0.95 * sh, vy + (bot - vy) * sh * 0.96 + 4)
            tail = (vx + ox * spread * 0.95 * sl, vy + (bot - vy) * sl * 0.96 + 4)
            c = WHITE if kind == 0 else AMBER
            ln(fx, P([tail, head]), c, 0.9 * d * min(1, s * 4), 1 + 7 * sh, glow=1.0, gw=3)
            if sh > 0.02: dot(fx, head[0] - 9 * sh, head[1], 1 + 5 * sh, c, 0.9, 1.0); dot(fx, head[0] + 9 * sh, head[1], 1 + 5 * sh, c, 0.9, 1.0)
        # a glow on the horizon that swells on "run"
        k = smooth(prog(t, self.t_run - 0.2, self.t_run + 0.6))
        if self.variant == 2: k = max(k, 0.4)
        rgrad(fx, vx, vy, 420, AMBER, 0.16 + 0.35 * k, glow=0.6, sy=0.28)
    def side(self, fx, t):
        """chorus 2: side view - a wireframe car rolls past telephone poles"""
        u = t - self.start; d = eo3(prog(u, 0, 0.8)); gy = 1330
        for (x, y, ph) in [(80 + i * 83 % 800, 830 + (i * 47) % 120, i) for i in range(18)]: dot(fx, x, y, 1.5, WHITE, 0.3 + 0.3 * math.sin(t * 2 + ph) ** 2, 0.3)
        ln(fx, arc(720, 930, 46, 0, 360, 40), WHITE, 0.55 * d, 2, glow=0.4)       # moon
        ln(fx, P([(60 + i * 40, gy - 90 - 40 * abs(noise1(i * 0.5 + u * 0.05, 4))) for i in range(22)]), WHITE, 0.22 * d, 1.4, glow=0)   # far ridge
        ln(fx, seg(40, gy, 900, gy), AMBER, 0.9 * d, 3, glow=0.7); ln(fx, seg(40, gy + 70, 900, gy + 70), WHITE, 0.3 * d, 1.4, glow=0)
        for i in range(12):
            x = 900 - ((i * 80 + u * 420) % 960); ln(fx, seg(x, gy + 36, x + 44, gy + 36), WHITE, 0.55 * d, 3, glow=0.3)
        pole_x = [900 - ((i * 300 + u * 260) % 1200) for i in range(5)]
        for px in pole_x:
            if -20 < px < 920:
                ln(fx, seg(px, gy, px, gy - 330), WHITE, 0.7 * d, 3, glow=0.2); ln(fx, seg(px - 40, gy - 300, px + 40, gy - 300), WHITE, 0.7 * d, 3, glow=0.2)
        for a, b in zip(sorted(pole_x), sorted(pole_x)[1:]):
            if b - a < 400 and a > -100 and b < 1000:
                p = skia.Path(); p.moveTo(a, gy - 296); p.quadTo((a + b) / 2, gy - 296 + 70, b, gy - 296); ln(fx, p, WHITE, 0.4 * d, 1.4, glow=0)
        bob = 3 * math.sin(t * 17); cx = 430 + 14 * math.sin(t * 0.8)
        body = P([(cx - 140, gy - 30 + bob), (cx - 140, gy - 90 + bob), (cx - 70, gy - 100 + bob), (cx - 20, gy - 160 + bob), (cx + 90, gy - 160 + bob), (cx + 150, gy - 100 + bob), (cx + 200, gy - 90 + bob), (cx + 205, gy - 30 + bob)], True)
        fillp(fx, body, AMBER, 0.08, glow=0.4); ln(fx, body, AMBER, 0.95 * d, 3.4, glow=0.9)
        ln(fx, P([(cx - 8, gy - 98 + bob), (cx + 8, gy - 150 + bob), (cx + 82, gy - 150 + bob), (cx + 124, gy - 98 + bob)], True), WHITE, 0.5 * d, 1.8, glow=0.2)
        for wx in (cx - 70, cx + 130):
            ln(fx, circle(wx, gy - 6, 40), WHITE, 0.9 * d, 3, glow=0.4)
            for q in range(5): a0 = math.radians(q * 72 + u * 700); ln(fx, seg(wx, gy - 6, wx + 34 * math.cos(a0), gy - 6 + 34 * math.sin(a0)), WHITE, 0.5 * d, 1.6, glow=0)
        beam = P([(cx + 205, gy - 70 + bob), (900, gy - 150), (900, gy - 10)], True)
        fillp(fx, beam, AMBER, 0.14 * d, glow=0.7); ln(fx, P([(cx + 205, gy - 70 + bob), (900, gy - 90)]), AMBER, 0.5 * d, 1.5, glow=0.6)
        dot(fx, cx + 205, gy - 70 + bob, 6, WHITE, d, 1.0)
        for i in range(6): dot(fx, cx - 150 - i * 26 - (u * 90 + i * 20) % 20, gy - 40 - i * 4, 6 - i, WHITE, 0.25 * d * (1 - i / 6), 0)   # exhaust
        k = smooth(prog(t, self.t_run - 0.2, self.t_run + 0.6))
        rgrad(fx, 900, gy - 80, 420, AMBER, 0.12 + 0.3 * k, glow=0.6, sy=0.5)

    def top(self, fx, t):
        """final chorus: top-down - one car follows a winding road toward the sunrise"""
        u = t - self.start; d = eo3(prog(u, 0, 0.8))
        road = skia.Path(); road.moveTo(130, 1500); road.cubicTo(860, 1420, 60, 1290, 330, 1140); road.cubicTo(600, 990, 280, 930, 560, 810)
        pm = skia.PathMeasure(road, False); L = pm.getLength()
        def pos(s):
            r = pm.getPosTan(s * L); p, tg = (r[0], r[1]) if len(r) == 2 else (r[1], r[2])
            return (p.x(), p.y(), tg.x(), tg.y())
        left, right = [], []
        for i in range(0, 121):
            x, y, tx, ty = pos(i / 120); nx, ny = -ty, tx
            left.append((x + nx * 52, y + ny * 52)); right.append((x - nx * 52, y - ny * 52))
        e = d
        ln(fx, trim(P(left), 0, e), WHITE, 0.55, 2.4, glow=0.2); ln(fx, trim(P(right), 0, e), WHITE, 0.55, 2.4, glow=0.2)
        dash = skia.Paint(AntiAlias=True); dash.setStyle(skia.Paint.kStroke_Style); dash.setStrokeWidth(4); dash.setColor4f(C4(AMBER, 0.9 * d))
        dash.setPathEffect(skia.DashPathEffect.Make([34, 26], -(u * 90)))
        fx.cm.drawPath(road, dash)
        dg = skia.Paint(AntiAlias=True); dg.setStyle(skia.Paint.kStroke_Style); dg.setStrokeWidth(9); dg.setColor4f(C4(AMBER, 0.45 * d)); dg.setPathEffect(skia.DashPathEffect.Make([34, 26], -(u * 90))); fx.cg.drawPath(road, dg)
        for i in range(0, 120, 6):
            x, y, tx, ty = pos(i / 120); nx, ny = -ty, tx; ln(fx, seg(x + nx * 52, y + ny * 52, x + nx * 66, y + ny * 66), AMBER, 0.55 * d, 2, glow=0.4)
        s = 0.03 + 0.8 * eio(u / self.dur); x, y, tx, ty = pos(s)
        ang = math.atan2(ty, tx)
        for k in range(14):
            xx, yy, _, _ = pos(max(s - k * 0.012, 0)); dot(fx, xx, yy, 3.5 - k * 0.2, AMBER, 0.55 * (1 - k / 14) * d, 0.6)
        cone = P([(x, y), (x + 150 * math.cos(ang - 0.3), y + 150 * math.sin(ang - 0.3)), (x + 150 * math.cos(ang + 0.3), y + 150 * math.sin(ang + 0.3))], True)
        fillp(fx, cone, AMBER, 0.2 * d, glow=0.8)
        body = [(x + 22 * math.cos(ang) - 11 * math.sin(ang) * sx_, y + 22 * math.sin(ang) + 11 * math.cos(ang) * sx_) for sx_ in (1, -1)] + [(x - 22 * math.cos(ang) - 11 * math.sin(ang) * sx_, y - 22 * math.sin(ang) + 11 * math.cos(ang) * sx_) for sx_ in (-1, 1)]
        ln(fx, P(body, True), WHITE, 0.95 * d, 3, glow=0.6); dot(fx, x, y, 4, WHITE, d, 1)
        k = 0.25 + 0.6 * smooth(u / self.dur)
        rgrad(fx, 560, 810, 380, AMBER, 0.45 * k, glow=0.8, sy=0.6); ln(fx, arc(560, 835, 64, 180, 360, 30), AMBER, 0.8 * k, 3, glow=1.0)

    def tags(self, t): return [("SPD", f"{70 + 18 * math.sin(t * .7):05.1f}"), ("ODO", f"{48210 + (t - self.start) * 0.025:08.3f}")]

def build(start, end, words, variant=0): return Highway(start, end, words, variant)
