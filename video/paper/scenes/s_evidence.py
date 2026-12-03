"""Found our picture in a drawer: a case file - polaroid, checklist ticks on each key word, KEEP stamped across it."""
from paper.plib import *
ITEMS = [("picture", "picture"), ("time", "time"), ("beach", "beach"), ("light", "light")]

class Evidence(Scene):
    name = "evidence"
    def setup(self):
        self.label = "case file"
        self.tt = [self.wt(w, default=self.start + 1.0 + i * 2.4) for i, (w, _) in enumerate(ITEMS)]
        self.t_keep = self.tt[3] + 0.5
    def draw(self, fx, t):
        u = t - self.start; d = eback(prog(u, 0, 0.5))
        fx.cm.save(); fx.cm.translate(CX, 1150); fx.cm.rotate(-1.5); fx.cm.scale(d, d); fx.cm.translate(-CX, -1150)
        form = rect(90, 820, 760, 670); piece(fx, form, PAPERW, 1, 3, 5.5, 1.3, shadow=(13, 14), mul=False, off=(0, 0))
        ptxt(fx, "CASE FILE No. 0230", 130, 880, "mono", 26, INK, 0.9, clampsafe=False); fx.cm.drawLine(120, 902, 820, 902, paint(INK, 0.5, 2.5, fill=False))
        # polaroid
        pa = prog(u, 0.2, 0.7); fx.cm.save(); fx.cm.translate(310, 1160); fx.cm.rotate(-5 + 4 * (1 - eo3(pa))); fx.cm.translate(-310, -1160 + 40 * (1 - eo3(pa)))
        pol = rect(150, 950, 320, 380); piece(fx, pol, PAPERW, pa, 4, 5, 1.0, shadow=(10, 12), mul=False, off=(0, 0))
        ph = rect(172, 972, 276, 270); fill(fx, ph, YELLOW, pa, 0.8, 5, True); halftone(fx, ph, CORAL, (172, 972, 448, 1242), lambda x, y: (y - 972) / 270 * 0.9, 14, 5.5, 20, pa, True)
        fx.cm.drawCircle(380, 1052, 38, paint(PAPERW, pa)); ink(fx, circle(380, 1052, 38), INK, pa, 3.5, 0.8, 6)
        for j in range(4): ink(fx, P([(172 + 20 + j * 4, 1190 + j * 14 + 0), (230, 1180 + j * 14), (290, 1196 + j * 14), (350, 1180 + j * 14), (430, 1196 + j * 14)]), INK, 0.8 * pa, 4, 1.4, j)
        ink(fx, ph, INK, pa, 4, 1.0, 7); ptxt(fx, "us, 2:30", 310, 1306, "serif", 36, INK, 0.9 * pa, "c", clampsafe=False)
        tape(fx, 310, 948, -4, 120, 34); fx.cm.restore()
        # checklist
        for i, (w, lab) in enumerate(ITEMS):
            y = 1010 + i * 100; on = t >= self.tt[i]; a = eo3(prog(t, self.start + 0.5 + i * 0.1, self.start + 0.9 + i * 0.1))
            box = rect(530, y - 36, 48, 48); ink(fx, box, INK, a, 4, 1.0, i + 20)
            ptxt(fx, lab, 600, y, "mono", 32, INK, 0.95 * a, clampsafe=False)
            if on:
                k = eo3(prog(t, self.tt[i], self.tt[i] + 0.2)); chk = P([(538, y - 12), (550, y + 2), (574, y - 42)])
                ink(fx, trim(chk, 0, k), CORAL, 1, 9, 1.0, i)
        fx.cm.restore()
        if t >= self.t_keep:
            age = t - self.t_keep; s = 1 + 1.6 * (1 - eo3(age / 0.14)); stamp(fx, "KEEP", 480, 1250, -12, CORAL, 150, eo3(age / 0.1), s)
            burst(fx, 480, 1250, self.t_keep + 0.1, t, 16, 200, 340, INK, 0.45, 6, 5)
    def tags(self, t): return [("kept", f"{sum(1 for x in self.tt if t >= x)}/4")]
def build(start, end, words, variant=0): return Evidence(start, end, words, variant)
