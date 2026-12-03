"""Clocks, four ways. 115: ticking minutes, quarter wedge fills, woozy double vision on 'drunk'. 230a: the hands spin and slam to half past with a ring.
230b: slot-machine digits land with squash. 230c: an alarm clock hops and rattles."""
from paper.plib import *

def ghost_hand(fx, cx, cy, deg, L, wd, c, a):
    fx.cm.drawPath(kite(cx, cy, deg, L, wd), paint(c, a))

class Clock(Scene):
    name = "clock"
    def setup(self):
        self.label = "clock " + str(self.variant)
        self.t_two = self.wt("two", default=self.start + 1.0); self.t_drunk = self.wt("drunk", default=self.start + 4.0)
    def shake(self, t):
        v = self.variant
        if v == "230a": return 12 * math.exp(-(t - self.t_two) * 7) if t >= self.t_two else 0
        if v == "230b": return 7 * math.exp(-(t - (self.start + 1.2)) * 8) if t >= self.start + 1.2 else 0
        return 0
    def draw(self, fx, t):
        v = self.variant
        if v == "115": self.q115(fx, t)
        elif v == "230a": self.snap(fx, t)
        elif v == "230b": self.slots(fx, t)
        else: self.alarm(fx, t)

    def q115(self, fx, t):
        u = t - self.start; cx, cy, r = CX, 1135, 270; b, _ = beat(t)
        k = spr(u - 0.05, 12, 5.5); sway = 0.0; ghost = 0.0
        dk = t - self.t_drunk
        if dk > 0: sway = 7 * math.sin(dk * 4.2) * smooth(dk / 0.5) * (1 - 0.25 * smooth(dk / 6)); ghost = smooth(dk / 0.6) * (0.5 + 0.5 * math.sin(dk * 3))
        s = clamp(15 * prog(u, 0.7, 3.4), 0, 15); mn = int(s); fr = s - mn
        mm = 6 * mn + 6 * clamp(eback(fr, 2.6), 0, 1.25) if s < 15 else 90.0 + 0.6 * math.sin((t - self.start) * 22) * math.exp(-(t - self.start - 3.4) * 4)
        hh = 30 + mm / 12; ss = (u * 360 * 1.0) % 360
        fx.cm.save(); fx.cm.translate(cx, cy + 20); fx.cm.rotate(sway); fx.cm.scale(max(k, 0.001) * (1 + 0.025 * b), max(k, 0.001) * (1 + 0.025 * b)); fx.cm.translate(-cx, -cy - 20)
        if ghost > 0.02:
            for sd in (-1, 1):
                fx.cm.save(); fx.cm.translate(sd * 26 * ghost, 0); clock_face(fx, cx, cy, r, hh, mm, 0.28 * ghost, 3 + sd, nums=False); fx.cm.restore()
        wedge = P([(cx, cy)] + [(cx + r * 0.88 * math.cos(math.radians(-90 + mm * i / 24)), cy + r * 0.88 * math.sin(math.radians(-90 + mm * i / 24))) for i in range(25)], True)
        clock_face(fx, cx, cy, r, hh, mm, 1.0, 1, ss=ss, nums=True)
        if mm > 2: halftone(fx, wedge, CORAL, (cx - r, cy - r, cx + r, cy + r), lambda x, y: 0.55 + 0.4 * math.sin(0.02 * x + t * 2), 14, 6, 15, 0.9)
        fx.cm.restore()
        if s >= 15:
            ring(fx, cx, cy, self.start + 3.4, t, 380, CORAL, 0.8, 10)
            ptxt(fx, "1:15", cx, cy + r + 100, "sans", 76, INK, 0.92 * clamp(spr(t - self.start - 3.4, 14, 6)), "c", clampsafe=False)
        for j in range(8):          # little wooziness stars orbit above the clock once it is "drunk"
            if ghost > 0.05: sparkle(fx, cx + 190 * math.cos(dk * 2.2 + j * 0.78), cy - r - 40 + 30 * math.sin(dk * 2.2 + j * 0.78), 14 + 5 * math.sin(t * 7 + j), YELLOW if j % 2 else CORAL, ghost, t)
    def snap(self, fx, t):
        u = t - self.start; cx, cy, r = CX, 1140, 285; b, _ = beat(t)
        p = prog(t, self.start + 0.05, self.t_two + 0.12); e = eo3(p)
        mm = 180 + 1080 * (1 - e); hh = 75 + 90 * (1 - e); settle = max(0.0, t - (self.t_two + 0.12))
        # sunburst behind
        rays_c = YELLOW
        for i in range(24):
            a_ = math.radians(i * 15 + t * 12); r0 = r + 30; r1 = r + 90 + 60 * (i % 2) + 40 * b
            ink(fx, seg(CX + r0 * math.cos(a_), cy + r0 * math.sin(a_), CX + r1 * math.cos(a_), cy + r1 * math.sin(a_)), rays_c, 0.95 * smooth(p), 10, 1.5, i)
        pu = 1 + 0.05 * b + 0.07 * math.exp(-settle * 6) * math.sin(settle * 40)
        fx.cm.save(); fx.cm.translate(cx, cy); fx.cm.scale(pu, pu); fx.cm.translate(-cx, -cy)
        if p < 1:                       # motion trails while the hands whirl
            for q in range(1, 7): ghost_hand(fx, cx, cy, mm + q * 22 * (1 - p), r * 0.76, 20, CORAL, 0.28 - q * 0.04)
        halfp = P([(cx, cy)] + [(cx + r * 0.88 * math.cos(math.radians(90 - 180 * smooth(p) * i / 30)), cy + r * 0.88 * math.sin(math.radians(90 - 180 * smooth(p) * i / 30))) for i in range(31)], True)
        clock_face(fx, cx, cy, r, hh, mm, 1.0, 11, ss=None if p < 1 else (u * 540) % 360)
        if p > 0.05: hatch(fx, halfp, (cx - r, cy - r, cx + r, cy + r), CORAL, 55, 16, 4, 0.55)
        fx.cm.restore()
        ring(fx, cx, cy, self.t_two + 0.12, t, 430, CORAL, 0.7, 12); burst(fx, cx, cy, self.t_two + 0.12, t, 20, r, r + 190, INK, 0.5, 7, 5)
        if t >= self.t_two + 0.12:
            for j in range(10): sparkle(fx, cx + 330 * math.cos(j * 0.63 + t * 0.6), cy + 330 * math.sin(j * 0.63 + t * 0.6) * 0.85, 16 + 8 * math.sin(t * 6 + j), YELLOW if j % 2 else PAPERW, 0.9 * smooth(settle / 0.2), t * 2)
    def slots(self, fx, t):
        u = t - self.start; cx, cy = CX, 1150; b, _ = beat(t); self.t_land = self.start + 0.5
        for j in range(18):         # rotating sunburst
            a_ = math.radians(j * 20 + t * 14); ink(fx, seg(cx + 270 * math.cos(a_), cy + 270 * math.sin(a_) * 0.9, cx + (380 + 40 * (j % 2) + 30 * b) * math.cos(a_), cy + (380 + 40 * (j % 2)) * math.sin(a_) * 0.9), YELLOW if j % 2 else CORAL, 0.9, 9, 1.4, j)
        cards = [(-250, 0), (-95, 2), (95, 3), (250, 0)]
        for ci, (ox, digit) in enumerate(cards):
            w_, h_ = 140, 230; settle = self.start + 0.5 + ci * 0.28; sq = t - settle
            sy = 1.0 - 0.16 * math.exp(-max(sq, 0) * 9) * math.cos(max(sq, 0) * 30) if sq > 0 else 1.0
            fx.cm.save(); fx.cm.translate(cx + ox, cy + h_ / 2); fx.cm.scale(1 + (1 - sy) * 0.4, sy); fx.cm.translate(-cx - ox, -cy - h_ / 2)
            x, y = cx + ox - w_ / 2, cy - h_ / 2; card = rrect(x, y, w_, h_, 20)
            piece(fx, card, PAPERW, 1, 20 + ci, 5, 1.2, shadow=(9, 11), mul=False, off=(0, 0))
            fx.cm.save(); fx.cm.clipPath(card, skia.ClipOp.kIntersect, True)
            k = prog(t, self.start, settle); pos = (1 - eio(k)) * (26 + ci * 7) + digit; base = math.floor(pos)
            for j in (-1, 0, 1, 2):
                n = (base + j) % 10; yy = cy + (pos - base - j) * 190
                ptxt(fx, str(n), cx + ox, yy + 52, "sans", 150, CORAL if ci in (1, 2) else INK, 0.95, "c", clampsafe=False)
            fx.cm.restore(); fx.cm.drawLine(x + 4, cy, x + w_ - 4, cy, paint(INK, 0.55, 3, fill=False))
            fx.cm.restore()
            if 0 <= sq < 0.35: burst(fx, cx + ox, cy - 120, settle, t, 8, 20, 80, INK, 0.3, 5, ci)
        for dy in (-34, 34): dot(fx, cx, cy + dy, 11, INK if int(t * 2) % 2 == 0 else CORAL, 1)
        if t > self.start + 1.5:
            sw = spr(t - self.start - 1.5, 12, 5); fx.cm.save(); fx.cm.translate(cx + 80, cy + 200); fx.cm.rotate(-6 * sw); fx.cm.scale(max(sw, 0.001), max(sw, 0.001)); fx.cm.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-70, -34, 140, 60), 10, 10), paint(INK, 1)); fx.cm.restore(); ptxt(fx, "A.M.", cx + 80, cy + 212, "mono", 36, PAPERW, sw, "c", clampsafe=False)
        confetti(fx, cx, cy - 60, self.start + 1.4, t, 30, 620, 2.2, 7, (CORAL, YELLOW, PAPERW), 850, 15)
    def alarm(self, fx, t):
        u = t - self.start; cx, cy0, r = CX, 1170, 215; b, _ = beat(t)
        hop = abs(math.sin(u * 7.0)) * 34 * smooth(u / 0.4); sq = 1 - 0.07 * (1 - abs(math.sin(u * 7.0))) * smooth(u / 0.4)
        cy = cy0 - hop
        jx = 8 * noise1(fx.f * 2.3, 1) * smooth(u / 0.3); jy = 4 * noise1(fx.f * 1.9, 7) * smooth(u / 0.3)
        fx.cm.save(); fx.cm.translate(jx, jy); fx.cm.translate(cx, cy0 + r + 78); fx.cm.scale(1 / sq, sq); fx.cm.translate(-cx, -cy0 - r - 78)
        for sd in (-1, 1):
            bell = circle(cx + sd * 138, cy - r + 8, 66); bell = skia.Op(bell, rect(cx + sd * 138 - 80, cy - r + 8, 160, 90), skia.PathOp.kDifference_PathOp) or bell
            fx.cm.save(); fx.cm.translate(cx + sd * 138, cy - r + 40); fx.cm.rotate(sd * 8 * math.sin(u * 40)); fx.cm.translate(-cx - sd * 138, -cy + r - 40)
            piece(fx, bell, YELLOW, 1, 31 + sd, 5, 1.2, shadow=(7, 8), mul=False, off=(3, 2)); fx.cm.restore()
            ink(fx, seg(cx + sd * 90, cy + r - 20, cx + sd * 160, cy0 + r + 78), INK, 1, 14, 1.0, 5)
        hx = 22 * math.sin(u * 40); ink(fx, seg(cx + hx - 20, cy - r - 70, cx + hx + 20, cy - r - 70), INK, 1, 8, 1.0, 3); ink(fx, seg(cx + hx, cy - r - 70, cx, cy - r + 6), INK, 1, 8, 1.0, 4)
        piece(fx, circle(cx, cy, r), CORAL, 1, 40, 6, 1.5, shadow=(11, 13), mul=False, off=(0, 0))
        clock_face(fx, cx, cy, r * 0.8, 75, 180, 1.0, 50, nums=False, ss=(u * 720) % 360)
        fx.cm.restore()
        for sd in (-1, 1):
            for k in range(4):
                ph = ((u * 2.6 + k * 0.25) % 1.0); rr = 270 + 90 * ph; al = 1 - ph
                a0, a1 = (-38, 38) if sd > 0 else (142, 218)
                ink(fx, arc(cx, cy, rr, a0, a1), INK if k % 2 else CORAL, al, 6 - 3 * ph, 1.5, k + sd)
        if u > 0.2:
            for j in range(3):
                ph = ((u * 1.4 + j / 3) % 1.0); ptxt(fx, "RING!" if j % 2 == 0 else "BRRR", cx + (-1) ** j * (300 + 20 * j), cy - 150 - 160 * ph, "sans", 40, INK, 0.9 * (1 - ph), "c", clampsafe=False)
    def tags(self, t): return []
def build(start, end, words, variant=0): return Clock(start, end, words, variant)
