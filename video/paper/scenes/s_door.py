"""You always were the one to leave / I always had a speech to give: a door swings open and the figure steps through; the other figure speaks in a bubble."""
from paper.plib import *

def figure(fx, x, y, s=1.0, a=1.0, c=INK, lean=0.0, seed=0):
    """paper-doll pictogram (no face)"""
    fx.cm.save(); fx.cm.translate(x, y); fx.cm.rotate(lean); fx.cm.scale(s, s)
    body = P([(-44, 0), (-30, -190), (30, -190), (44, 0)], True); piece(fx, body, c, a, seed, 5, 1.0, shadow=(7, 8), mul=False, off=(0, 0))
    piece(fx, circle(0, -240, 42), c, a, seed + 1, 5, 1.0, shadow=(7, 8), mul=False, off=(0, 0))
    ink(fx, seg(-20, 0, -26, 100), INK, a, 14, 0.8, seed + 2); ink(fx, seg(20, 0, 26, 100), INK, a, 14, 0.8, seed + 3)
    fx.cm.restore()

class Door(Scene):
    name = "door"
    def setup(self):
        self.label = "exit"; self.t_leave = self.wt("leave", default=self.start + 1.8); self.t_speech = self.wt("speech", default=self.start + 5.0)
    def draw(self, fx, t):
        dx0, dy0, dw, dh = 520, 840, 330, 640
        opn = eio(prog(t, self.t_leave - 0.9, self.t_leave + 0.5)); th = opn * math.radians(72)
        frame = rect(dx0 - 18, dy0 - 18, dw + 36, dh + 18); piece(fx, frame, INK, 1, 3, 6, 1.0, shadow=(12, 12), mul=False, off=(0, 0))
        room = rect(dx0, dy0, dw, dh); fill(fx, room, YELLOW if opn > 0.02 else PAPERW, 1, 0.8, 4, False)
        if opn > 0.02:
            halftone(fx, room, CORAL, (dx0, dy0, dx0 + dw, dy0 + dh), lambda x, y: 0.6 * (1 - (y - dy0) / dh), 16, 6, 30, 0.5, True)
            # spill of light across the floor
            fx.cm.drawPath(P([(dx0, dy0 + dh), (dx0 + dw, dy0 + dh), (dx0 + dw - 330 * opn, dy0 + dh + 0), (dx0 - 20, dy0 + dh)], True), paint(YELLOW, 0.0))
            # the leaver: steps through and shrinks into the light
            wk = prog(t, self.t_leave + 0.1, self.t_leave + 1.7)
            if wk < 1: figure(fx, lerp(dx0 + dw * 0.35, dx0 + dw * 0.62, wk) + 0 * math.sin(step12(t) * 8), dy0 + dh - 20 - 40 * wk, lerp(0.95, 0.42, eo3(wk)), 1 - wk ** 3, INK, 3 * math.sin(step12(t) * 10), 6)
        cw = dw * math.cos(th); leaf = P([(dx0, dy0), (dx0 + cw, dy0 + 40 * math.sin(th)), (dx0 + cw, dy0 + dh - 40 * math.sin(th)), (dx0, dy0 + dh)], True)
        piece(fx, leaf, CORAL, 1, 5, 6, 1.0, shadow=(9, 10), mul=False, off=(0, 0))
        if cw > 60:
            panel = P([(dx0 + cw * 0.15, dy0 + dh * 0.1), (dx0 + cw * 0.85, dy0 + dh * 0.1 + 20 * math.sin(th)), (dx0 + cw * 0.85, dy0 + dh * 0.45), (dx0 + cw * 0.15, dy0 + dh * 0.45)], True)
            ink(fx, panel, INK, 0.7, 3.5, 0.8, 6); dot(fx, dx0 + cw * 0.86, dy0 + dh * 0.55, 13, YELLOW); ink(fx, circle(dx0 + cw * 0.86, dy0 + dh * 0.55, 13), INK, 1, 3, 0.5, 7)
        # speaker + bubble
        sp = prog(t, self.start + 0.2, self.start + 0.8); figure(fx, 215, 1450, 0.85 * eo3(sp), 1, CORAL, -3 * math.sin(step12(t) * 2), 9)
        bk = eback(prog(t, self.t_speech - 0.3, self.t_speech + 0.2))
        if bk > 0.01:
            fx.cm.save(); fx.cm.translate(215, 1000); fx.cm.scale(bk, bk); fx.cm.translate(-215, -1000)
            bubble(fx, 60, 860, 320, 190, (140, 100), PAPERW, 1, 12)
            n = int(14 * prog(t, self.t_speech, self.t_speech + 2.4))
            for i in range(3):
                ln_ = clamp(n - i * 5, 0, 5)
                if ln_ > 0: ink(fx, P([(90 + j * 14, 912 + i * 42 + (6 if j % 2 else -6)) for j in range(int(ln_ * 3) + 1)]), INK, 0.85, 5, 1.0, i)
            fx.cm.restore()
    def tags(self, t): return [("door", "OPEN" if t > self.t_leave else "shut")]
def build(start, end, words, variant=0): return Door(start, end, words, variant)
