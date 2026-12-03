"""Clocks. 115: the quarter-past wedge fills. 230a: wall clock snaps to half past. 230b: slot-machine digits. 230c: rattling alarm clock."""
from paper.plib import *

class Clock(Scene):
    name = "clock"
    def setup(self):
        self.label = "clock " + str(self.variant)
        self.t_two = self.wt("two", default=self.start + 1.0)
    def draw(self, fx, t):
        v = self.variant
        if v == "115": self.q115(fx, t)
        elif v == "230a": self.snap(fx, t)
        elif v == "230b": self.slots(fx, t)
        else: self.alarm(fx, t)

    def q115(self, fx, t):
        u = t - self.start; cx, cy, r = CX, 1150, 275
        sweep = eio(prog(u, 0.2, min(self.dur - 0.3, 3.0)))
        mm = 90 * sweep; hh = 30 + 7.5 * sweep
        # the quarter after one: a coral halftone wedge from 12 to the minute hand
        w = P([(cx, cy)] + [(cx + r * 0.88 * math.cos(math.radians(-90 + 90 * sweep * i / 24)), cy + r * 0.88 * math.sin(math.radians(-90 + 90 * sweep * i / 24))) for i in range(25)], True)
        fx.cm.save(); clock_face(fx, cx, cy, r, hh, mm, 1.0, 1, nums=True); fx.cm.restore()
        if sweep > 0.02: halftone(fx, w, CORAL, (cx - r, cy - r, cx + r, cy + r), lambda x, y: 0.55 + 0.4 * math.sin(0.02 * x), 14, 6, 15, 0.9)
        ptxt(fx, "1:15", cx, cy + r + 90, "sans", 64, INK, 0.9 * smooth(prog(u, 1, 2)), "c", clampsafe=False)
    def snap(self, fx, t):
        u = t - self.start; cx, cy, r = CX, 1140, 285
        tk = eo3(prog(t, self.start, self.t_two + 0.3))
        mm = 180 * tk; hh = 75 * tk
        for i in range(int(12 * (1 - 0) )):
            pass
        shake = 6 * (1 - smooth(prog(t, self.t_two + 0.25, self.t_two + 0.9))) * (1 if t > self.t_two - 0.1 else 0)
        fx.cm.save(); fx.cm.translate(shake * noise1(fx.f * 1.3, 4), shake * noise1(fx.f * 1.7, 9))
        # "half": the bottom half of the dial shades in as the minute hand swings past 6
        halfp = P([(cx, cy)] + [(cx + r * 0.88 * math.cos(math.radians(90 - 180 * min(tk, 1) * i / 30 * 1.0)), cy + r * 0.88 * math.sin(math.radians(90 - 180 * min(tk, 1) * i / 30))) for i in range(31)], True)
        clock_face(fx, cx, cy, r, hh, mm, 1.0, 11, ss=(step12(t) * 90) % 360 if tk >= 1 else None)
        if tk > 0.02: hatch(fx, halfp, (cx - r, cy - r, cx + r, cy + r), CORAL, 55, 16, 4, 0.55)
        fx.cm.restore()
        burst(fx, cx, cy, self.t_two + 0.25, t, 16, r * 0.98, r * 1.3, CORAL, 0.45, 6, 5)
    def slots(self, fx, t):
        u = t - self.start; cx, cy = CX, 1150
        cards = [(-250, 0), (-95, 2), (95, 3), (250, 0)]
        for ci, (ox, digit) in enumerate(cards):
            w_, h_ = 140, 230; x, y = cx + ox - w_ / 2, cy - h_ / 2
            settle = self.start + 0.5 + ci * 0.28
            card = rrect(x, y, w_, h_, 20); piece(fx, card, PAPERW, 1, 20 + ci, 5, 1.2, shadow=(9, 11), mul=False, off=(0, 0))
            fx.cm.save(); fx.cm.clipPath(card, skia.ClipOp.kIntersect, True)
            k = prog(t, self.start, settle)
            pos = (1 - eio(k)) * (24 + ci * 6) + digit      # rolls down onto the digit
            base = math.floor(pos)
            for j in (-1, 0, 1, 2):
                n = (base + j) % 10; yy = cy + (pos - base - j) * 190 + 0 + 0
                ptxt(fx, str(n), cx + ox, yy + 52, "sans", 150, CORAL if ci in (1, 2) else INK, 0.95, "c", clampsafe=False)
            fx.cm.restore()
            fx.cm.drawLine(x + 4, cy, x + w_ - 4, cy, paint(INK, 0.55, 3, fill=False))
        for dy in (-34, 34): dot(fx, cx, cy + dy, 11, INK if int(t * 2) % 2 == 0 else CORAL, 1)
        ptxt(fx, "A.M.", cx + 80, cy + 190, "mono", 34, INK, 0.7, "c", clampsafe=False)
        if t > self.t_two: burst(fx, cx, cy, self.t_two, t, 12, 150, 330, YELLOW, 0.4, 7, 2)
    def alarm(self, fx, t):
        u = t - self.start; cx, cy, r = CX, 1170, 215
        rl = 1.0 if t > self.start + 0.4 else 0.0
        jx = 7 * noise1(fx.f * 2.3, 1) * rl; jy = 4 * noise1(fx.f * 1.9, 7) * rl
        fx.cm.save(); fx.cm.translate(jx, jy)
        for sd in (-1, 1):                                   # bells + legs
            bell = circle(cx + sd * 138, cy - r + 8, 66); bell = skia.Op(bell, rect(cx + sd * 138 - 80, cy - r + 8, 160, 90), skia.PathOp.kDifference_PathOp) or bell
            piece(fx, bell, YELLOW, 1, 31 + sd, 5, 1.2, shadow=(7, 8), mul=False, off=(3, 2))
            ink(fx, seg(cx + sd * 90, cy + r - 20, cx + sd * 160, cy + r + 78), INK, 1, 14, 1.0, 5)
        hammer = seg(cx - 20, cy - r - 62, cx + 20, cy - r - 62)
        ink(fx, hammer, INK, 1, 8, 1.0, 3); ink(fx, seg(cx, cy - r - 62, cx, cy - r + 6), INK, 1, 8, 1.0, 4)
        piece(fx, circle(cx, cy, r), CORAL, 1, 40, 6, 1.5, shadow=(11, 13), mul=False, off=(0, 0))
        clock_face(fx, cx, cy, r * 0.8, 75, 180, 1.0, 50, nums=False)
        fx.cm.restore()
        for sd in (-1, 1):                                   # ring! ring! arcs
            for k in range(3):
                ph = ((t * 3 + k * 0.33) % 1.0)
                rr = 260 + 70 * ph; al = 1 - ph
                ink(fx, arc(cx, cy, rr, -40 + (0 if sd > 0 else 100) + 0, 40 + (0 if sd > 0 else 100)) if sd > 0 else arc(cx, cy, rr, 140, 220), INK, al * rl, 5, 1.5, k + sd)
    def tags(self, t): return [("time", "02:30")] if self.variant != "115" else [("time", "01:15")]

def build(start, end, words, variant=0): return Clock(start, end, words, variant)
