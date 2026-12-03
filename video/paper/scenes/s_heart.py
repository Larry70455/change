"""Getting over: v0 a paper heart tears in two and is taped; v1 laced back together with stitches; v2 cracks filled with gold (yellow) glue."""
from paper.plib import *

def heart_path(cx, cy, s=17.0, n=90):
    pts = []
    for i in range(n):
        th = 2 * math.pi * i / n
        x = 16 * math.sin(th) ** 3; y = 13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th) - math.cos(4 * th)
        pts.append((cx + s * x, cy - s * y))
    return P(pts, True)

def crack(cx, cy, s=17.0):
    top = (cx, cy - s * 5.2); tip = (cx, cy + s * 17)
    pts = [top]; n = 8
    for i in range(1, n): pts.append((cx + (-1) ** i * 30 * (1 if i % 3 else -0.6), lerp(top[1], tip[1], i / n)))
    pts.append(tip); return pts

class Heart(Scene):
    name = "heart"
    def setup(self):
        self.label = ("torn", "laced", "gold")[self.variant]; self.cx, self.cy = CX, 1150
        self.t_over = self.wt("over", default=self.start + 1.2)
        self.hp = heart_path(self.cx, self.cy); self.ck = crack(self.cx, self.cy)
        L = P([(-300, -300)] + self.ck + [(-300, 900)], True); R = P([(1500, -300)] + self.ck + [(1500, 900)], True)
        self.L = skia.Op(self.hp, xform(L, mat(0, 0)), skia.PathOp.kIntersect_PathOp); self.R = skia.Op(self.hp, xform(R, mat(0, 0)), skia.PathOp.kIntersect_PathOp)
    def word_fx(self, li, wi, w, t):
        if self.variant == 2 or wi != 2: return None
        a = prog(t, w["start"], w["start"] + 0.5); tau = max(t - (w["start"] + 0.5), 0)
        return dict(rot=22 * smooth(a) + 20 * min(tau, 0.8), dy=1500 * tau * tau, dx=60 * tau)
    def draw(self, fx, t): (self.torn, self.laced, self.gold)[self.variant](fx, t)

    def halves(self, fx, gap, rot, c=CORAL):
        for sd, pth in ((-1, self.L), (1, self.R)):
            q = xform(pth, mat(sd * gap, abs(gap) * 0.1, sd * rot, 1, 1, self.cx, self.cy + 150))
            piece(fx, q, c, 1, 3 + sd, 6, 1.4, shadow=(11, 12), mul=False, off=(0, 0))
            halftone(fx, q, INK, (self.cx - 300, self.cy - 230, self.cx + 300, self.cy + 320), lambda x, y: 0.55 * (1 - (x - self.cx) * sd / 280) * 0.5 + 0.1, 16, 5, 45, 0.45, False)
    def torn(self, fx, t):
        u = t - self.start
        k = smooth(prog(t, self.t_over - 0.1, self.t_over + 0.5)) * (1 - smooth(prog(t, self.t_over + 1.6, self.t_over + 2.6)))
        pop = eback(prog(u, 0, 0.5)); fx.cm.save(); fx.cm.translate(self.cx, self.cy + 150); fx.cm.scale(pop, pop); fx.cm.translate(-self.cx, -self.cy - 150)
        self.halves(fx, 46 * k + 3 * math.sin(step12(t) * 9) * (k > 0.05), 9 * k)
        if k > 0.05:
            for i in range(6):                            # falling scraps
                ph = (t - self.t_over) * 0.9 + i * 0.13; sx = self.cx - 120 + i * 48
                if 0 < ph < 1.2: fill(fx, xform(P([(0, 0), (22, 6), (8, 24)], True), mat(sx + 20 * ph, 1000 + 520 * ph * ph, 220 * ph)), CORAL, 1 - ph / 1.2, 1.0, i, False)
        tp = smooth(prog(t, self.t_over + 1.9, self.t_over + 2.4))
        if tp > 0.01:
            for ang, yy in ((-24, -34), (22, 52)):
                fx.cm.save(); fx.cm.translate(self.cx, self.cy + 20 + yy); fx.cm.rotate(ang); fx.cm.scale(tp, 1)
                fx.cm.drawRect(skia.Rect.MakeXYWH(-95, -22, 190, 44), paint(YELLOW, 0.9, mul=True)); fx.cm.drawRect(skia.Rect.MakeXYWH(-95, -22, 190, 44), paint(INK, 0.8, 2.5, fill=False)); fx.cm.restore()
        fx.cm.restore()
        burst(fx, self.cx, self.cy + 20, self.t_over + 0.05, t, 12, 70, 200, INK, 0.45, 6, 4)
    def laced(self, fx, t):
        u = t - self.start; n = 9
        stitched = prog(t, self.start + 0.5, self.end - 1.3) * n
        gap = 62 * (1 - eio(stitched / n)) + 4
        self.halves(fx, gap / 2, 2.0 * (1 - stitched / n))
        ck = self.ck
        for i in range(min(int(stitched) + 1, n)):
            a = ck[min(i + 0, len(ck) - 1)]; b = ck[min(i + 1, len(ck) - 1)]
            ax = a[0] - gap / 2 - 22; bx = b[0] + gap / 2 + 22
            k = eo3(stitched - i) if i == int(stitched) else 1
            ink(fx, seg(ax, a[1], lerp(ax, bx, k), lerp(a[1], b[1], k)), PAPERW, 1, 6, 0.8, i); ink(fx, seg(ax, a[1], lerp(ax, bx, k), lerp(a[1], b[1], k)), INK, 1, 2.6, 0.8, i)
        ink(fx, arc(self.cx + 230, self.cy + 280, 60, 200, 330, 20), INK, 0.7, 4, 1.5, 5)    # thread tail
        needle = xform(P([(0, -70), (6, 0), (0, 70), (-6, 0)], True), mat(self.cx + 245 + 20 * math.sin(step12(t) * 5), self.cy + 270, 35)); fill(fx, needle, INK, 1, 0.5, 4, False)
    def gold(self, fx, t):
        u = t - self.start; pop = eback(prog(u, 0, 0.5))
        fx.cm.save(); fx.cm.translate(self.cx, self.cy + 150); fx.cm.scale(pop, pop); fx.cm.translate(-self.cx, -self.cy - 150)
        piece(fx, self.hp, CORAL, 1, 3, 6.5, 1.5, shadow=(13, 14), mul=False, off=(0, 0))
        halftone(fx, self.hp, INK, (self.cx - 300, self.cy - 230, self.cx + 300, self.cy + 320), lambda x, y: 0.5 * (y - self.cy + 230) / 550, 16, 5, 45, 0.5, False)
        cr = [self.ck, [(self.cx - 6, self.cy + 20), (self.cx - 150, self.cy - 40), (self.cx - 250, self.cy - 20)], [(self.cx + 12, self.cy + 90), (self.cx + 140, self.cy + 40), (self.cx + 240, self.cy + 70)], [(self.cx - 10, self.cy + 180), (self.cx - 110, self.cy + 250)]]
        k = prog(t, self.start + 0.4, self.end - 1.0) * 1.4
        for j, pts in enumerate(cr):
            kk = clamp(k - j * 0.18); pth = P(pts)
            for w_, c, a in ((16, INK, 0.9), (10, YELLOW, 1.0)): fx.cm.drawPath(wob(trim(pth, 0, kk), 1.2, j, fx.f, 16), paint(c, a, w_, fill=False))
        fx.cm.restore()
        for j in range(5):
            tt = self.start + 1.0 + j * 0.45; ph = (t - tt) / 0.5
            if 0 <= ph < 1: ink(fx, seg(self.cx - 30 + 140 * j - 200, self.cy - 20 - 40 * j + 40, self.cx - 30 + 140 * j - 200, self.cy - 20 - 40 * j - 20 + 40), YELLOW, 1 - ph, 5, 0.5, j)
    def tags(self, t): return [("repair", f"{int(100 * prog(t, self.start, self.end)):03d}%")]
def build(start, end, words, variant=0): return Heart(start, end, words, variant)
