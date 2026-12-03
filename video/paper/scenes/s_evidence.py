"""Found our picture in a drawer: a case file where the polaroid develops, a magnifier sweeps down the checklist, tags pin on, and KEEP slams across it."""
from paper.plib import *
ITEMS = [("picture", "picture"), ("time", "time"), ("beach", "beach"), ("light", "light")]

class Evidence(Scene):
    name = "evidence"
    def setup(self):
        self.label = "case file"
        self.tt = [self.wt(w, default=self.start + 1.0 + i * 2.4) for i, (w, _) in enumerate(ITEMS)]
        self.t_keep = self.tt[3] + 0.5
    def shake(self, t): return 16 * math.exp(-(t - self.t_keep - 0.1) * 7) if t >= self.t_keep + 0.1 else 0
    def draw(self, fx, t):
        u = t - self.start; b, _ = beat(t); d = spr(u - 0.02, 11, 5)
        fx.cm.save(); fx.cm.translate(CX, 1150); fx.cm.rotate(-1.5 + 0.8 * math.sin(t * 0.8)); fx.cm.scale(max(d, 0.001), max(d, 0.001)); fx.cm.translate(-CX, -1150)
        form = rect(90, 820, 760, 670); piece(fx, form, PAPERW, 1, 3, 5.5, 1.3, shadow=(13, 14), mul=False, off=(0, 0))
        ptxt(fx, "CASE FILE No. 0230", 130, 880, "mono", 26, INK, 0.9, clampsafe=False); fx.cm.drawLine(120, 902, 820, 902, paint(INK, 0.5, 2.5, fill=False))
        fx.cm.drawCircle(760, 1420, 46, paint(CORAL, 0.18, 12, fill=False))      # coffee ring
        # polaroid drops in and develops from blank to colour
        pa = spr(u - 0.25, 10, 5); dev = smooth(prog(u, 0.8, 3.2)); fx.cm.save(); fx.cm.translate(310, 1160); fx.cm.rotate(-5 + 4 * (1 - clamp(pa, 0, 1))); fx.cm.translate(-310, -1160 - 330 * (1 - clamp(pa, 0, 1.05)))
        pol = rect(150, 950, 320, 380); piece(fx, pol, PAPERW, 1, 4, 5, 1.0, shadow=(10, 12), mul=False, off=(0, 0))
        ph = rect(172, 972, 276, 270); fill(fx, ph, INK, 0.12 + 0.0, 0.8, 5, False); fill(fx, ph, YELLOW, dev, 0.8, 5, True); halftone(fx, ph, CORAL, (172, 972, 448, 1242), lambda x, y: (y - 972) / 270 * 0.9, 14, 5.5, 20, dev, True)
        fx.cm.drawCircle(380, 1052 + 8 * (1 - dev), 38, paint(PAPERW, dev)); ink(fx, circle(380, 1052 + 8 * (1 - dev), 38), INK, dev, 3.5, 0.8, 6)
        for j in range(4):
            wv = P([(192 + j * 4, 1190 + j * 16), (230, 1180 + j * 16 + 4 * math.sin(t * 2 + j)), (290, 1196 + j * 16), (350, 1180 + j * 16 + 4 * math.sin(t * 2 + j + 1)), (430, 1196 + j * 16)]); ink(fx, wv, INK, 0.8 * dev, 4, 1.4, j)
        ink(fx, ph, INK, 1, 4, 1.0, 7); ptxt(fx, "us, 2:30", 310, 1306, "serif", 36, INK, 0.9, "c", clampsafe=False); tape(fx, 310, 948, -4, 120, 34)
        fx.cm.restore()
        # checklist; a magnifier sweeps to each item as it is ticked and pins a numbered tag
        last = 0
        for i, (w, lab) in enumerate(ITEMS):
            y = 1010 + i * 100; on = t >= self.tt[i]; a = eo3(prog(t, self.start + 0.5 + i * 0.1, self.start + 0.9 + i * 0.1))
            ink(fx, rect(530, y - 36, 48, 48), INK, a, 4, 1.0, i + 20); ptxt(fx, lab, 600, y, "mono", 32, INK, 0.95 * a, clampsafe=False)
            if on:
                k = eo3(prog(t, self.tt[i], self.tt[i] + 0.2)); chk = P([(538, y - 12), (550, y + 2), (574, y - 42)]); ink(fx, trim(chk, 0, k), CORAL, 1, 9, 1.0, i)
                s = spr(t - self.tt[i] - 0.1, 14, 6)
                fx.cm.save(); fx.cm.translate(790, y - 12); fx.cm.rotate(-8); fx.cm.scale(max(s, 0.001), max(s, 0.001)); piece(fx, P([(-26, -20), (22, -20), (36, 0), (22, 20), (-26, 20)], True), YELLOW, 1, i, 3.5, 0.6, shadow=(4, 5), mul=False, off=(0, 0)); ptxt(fx, str(i + 1), -4, 9, "sans", 26, INK, 1, "c", clampsafe=False); fx.cm.restore()
                last = i
        tgt = [(self.tt[i], 1000 + i * 100) for i in range(4)]
        my = 1040 + 0 * u
        for i in range(4):
            if t >= self.tt[i] - 0.5: my = lerp(my, 1000 + i * 100, 1.0) if True else my
        idx = max([i for i in range(4) if t >= self.tt[i] - 0.4] or [0]); prevy = 1000 + max(idx - 1, 0) * 100; ky = eio(prog(t, self.tt[idx] - 0.4, self.tt[idx])) if idx > 0 else 1.0
        my = lerp(prevy, 1000 + idx * 100, ky) if idx > 0 else 1000 + 0 * 100
        mx = 700 + 20 * math.sin(t * 1.6); fx.cm.save(); fx.cm.translate(mx, my + 8 * math.sin(t * 2.2)); 
        fx.cm.drawCircle(0, 0, 64, paint(PAPERW, 0.35)); fx.cm.drawCircle(0, 0, 64, paint(INK, 1, 10, fill=False)); fx.cm.drawLine(46, 46, 120, 120, paint(INK, 1, 16, fill=False)); fx.cm.drawArc(skia.Rect.MakeXYWH(-46, -46, 92, 92), 200, 60, False, paint(PAPERW, 0.9, 6, fill=False)); fx.cm.restore()
        fx.cm.restore()
        if t >= self.t_keep:
            age = t - self.t_keep; s = 1 + 1.7 * (1 - eo3(age / 0.14)); stamp(fx, "KEEP", 480, 1250, -12, CORAL, 150, eo3(age / 0.1), s)
            ring(fx, 480, 1250, self.t_keep + 0.1, t, 420, CORAL, 0.8, 14); burst(fx, 480, 1250, self.t_keep + 0.1, t, 18, 200, 360, INK, 0.5, 7, 5)
            confetti(fx, 480, 1250, self.t_keep + 0.12, t, 30, 560, 2.2, 4, (CORAL, YELLOW, PAPERW), 820, 14)
    def tags(self, t): return []
def build(start, end, words, variant=0): return Evidence(start, end, words, variant)
