"""You always were the one to leave / I always had a speech to give: the door bangs open, light floods the floor, a figure strides out into it while the speaker gestures and rants in a bubble."""
from paper.plib import *

def figure(fx, x, y, s=1.0, a=1.0, c=INK, walk=0.0, arm=0.0, seed=0, lean=0.0):
    """paper-doll pictogram (no face) with a walk cycle"""
    fx.cm.save(); fx.cm.translate(x, y); fx.cm.rotate(lean); fx.cm.scale(s, s)
    sw = math.sin(walk); 
    for sd, ph in ((-1, 1), (1, -1)): ink(fx, P([(sd * 18, -4), (sd * 18 + ph * sw * 46, 54), (sd * 18 + ph * sw * 24, 112)]), INK, a, 16, 0.6, seed + sd)
    body = P([(-44, 0), (-30, -190), (30, -190), (44, 0)], True); piece(fx, body, c, a, seed, 5, 1.0, shadow=(7, 8), mul=False, off=(0, 0))
    for sd in (-1, 1): ink(fx, P([(sd * 36, -170), (sd * 62 - sd * arm * 20, -90 + sd * sw * 12 - arm * 70), (sd * 70 + sd * arm * 10, -26 - arm * 110)]), c, a, 15, 0.6, seed + 4 + sd)
    piece(fx, circle(0, -240, 42), c, a, seed + 1, 5, 1.0, shadow=(7, 8), mul=False, off=(0, 0))
    fx.cm.restore()

class Door(Scene):
    name = "door"
    def setup(self):
        self.label = "exit"; self.t_leave = self.wt("leave", default=self.start + 1.8); self.t_speech = self.wt("speech", default=self.start + 5.0)
    def shake(self, t): return 14 * math.exp(-(t - self.t_leave) * 8) if t >= self.t_leave else 0
    def draw(self, fx, t):
        u = t - self.start; dx0, dy0, dw, dh = 530, 830, 320, 640; b, _ = beat(t)
        # ground shadow + floor
        fx.cm.drawLine(50, dy0 + dh, 900, dy0 + dh, paint(INK, 1, 6, fill=False))
        opn = spr(t - (self.t_leave - 0.1), 9, 4.0) if t > self.t_leave - 0.1 else 0.0; opn = clamp(opn, 0, 1.1) * 1.0; th = opn * math.radians(76)
        # light fan floods from the doorway
        if opn > 0.02:
            for q in range(13):
                a = math.radians(-70 + q * 11 + 4 * math.sin(t * 2 + q)); ln_ = 380 + 90 * (q % 2) + 40 * b
                ink(fx, seg(dx0 + dw * 0.5, dy0 + dh * 0.6, dx0 + dw * 0.5 + ln_ * math.sin(a) * 1.5 - 60, dy0 + dh * 0.6 - ln_ * math.cos(a) * 0.35), YELLOW, 0.85 * min(opn, 1), 10, 2.0, q)
            fx.cm.drawPath(P([(dx0, dy0 + dh), (dx0 + dw, dy0 + dh), (dx0 - 220, 1495), (dx0 - 560, 1495)], True), paint(YELLOW, 0.5 * min(opn, 1), mul=True))
        frame = rect(dx0 - 20, dy0 - 20, dw + 40, dh + 20); piece(fx, frame, INK, 1, 3, 6, 1.0, shadow=(12, 12), mul=False, off=(0, 0))
        room = rect(dx0, dy0, dw, dh); fill(fx, room, YELLOW if opn > 0.02 else PAPERW, 1, 0.8, 4, False)
        if opn > 0.02: halftone(fx, room, CORAL, (dx0, dy0, dx0 + dw, dy0 + dh), lambda x, y: 0.6 * (1 - (y - dy0) / dh), 16, 6, 30, 0.55, True)
        # the leaver strides out toward the light then shrinks away
        wk = prog(t, self.t_leave + 0.15, self.t_leave + 2.3)
        if 0 < wk < 1: figure(fx, lerp(dx0 + dw * 0.4, dx0 + dw * 0.55, wk) - 0 * wk, dy0 + dh - 4 - 24 * wk, lerp(1.0, 0.45, eo3(wk)), 1 - wk ** 3, INK, wk * 28, 0.2, 6)
        cw = dw * math.cos(th); leaf = P([(dx0, dy0), (dx0 + cw, dy0 + 46 * math.sin(th)), (dx0 + cw, dy0 + dh - 46 * math.sin(th)), (dx0, dy0 + dh)], True)
        jig = 0 if t > self.t_leave - 0.1 else 2.2 * math.sin(u * 40) * smooth(prog(t, self.t_leave - 0.9, self.t_leave - 0.3))    # the knob rattles before it opens
        fx.cm.save(); fx.cm.translate(jig, 0); piece(fx, leaf, CORAL, 1, 5, 6, 1.0, shadow=(9, 10), mul=False, off=(0, 0))
        if cw > 60:
            panel = P([(dx0 + cw * 0.15, dy0 + dh * 0.1), (dx0 + cw * 0.85, dy0 + dh * 0.1 + 22 * math.sin(th)), (dx0 + cw * 0.85, dy0 + dh * 0.45), (dx0 + cw * 0.15, dy0 + dh * 0.45)], True); ink(fx, panel, INK, 0.7, 3.5, 0.8, 6)
            dot(fx, dx0 + cw * 0.86, dy0 + dh * 0.55, 13, YELLOW); ink(fx, circle(dx0 + cw * 0.86, dy0 + dh * 0.55, 13), INK, 1, 3, 0.5, 7)
        fx.cm.restore()
        ring(fx, dx0 + 40, dy0 + dh * 0.5, self.t_leave - 0.05, t, 300, INK, 0.5, 8)
        # speaker: gestures while ranting; bubble fills with scribbled "speech"
        sp = spr(t - self.start - 0.1, 11, 5); rant = smooth(prog(t, self.t_speech - 0.5, self.t_speech))
        figure(fx, 215, 1450, 0.88 * max(sp, 0.001), 1, CORAL, 0.0, 0.6 * rant * (0.5 + 0.5 * math.sin(t * 7)), 9, -3 * math.sin(t * 1.5))
        bk = spr(t - (self.t_speech - 0.35), 13, 5)
        if bk > 0.01:
            fx.cm.save(); fx.cm.translate(215, 1060); fx.cm.scale(bk, bk); fx.cm.rotate(-2 * math.sin(t * 3)); fx.cm.translate(-215, -1060)
            bubble(fx, 40, 840, 350, 220, (150, 120), PAPERW, 1, 12)
            n = prog(t, self.t_speech, self.t_speech + 3.0)
            for i in range(4):
                m = clamp(n * 4 - i, 0, 1)
                if m > 0: ink(fx, P([(70 + j * 12, 898 + i * 42 + (7 if j % 2 else -7) * (1 if (j + i) % 3 else 0)) for j in range(int(m * 24) + 1)]), INK, 0.88, 5, 1.0, i)
            for q in range(3): ptxt(fx, "!", 330 + q * 22, 872 + 8 * math.sin(t * 8 + q), "sans", 40, CORAL, 0.9 * rant, clampsafe=False)
            fx.cm.restore()
        for q in range(14):       # dust motes in the light
            ph = (t * 0.12 + q * 0.071) % 1.0
            if opn > 0.1: dot(fx, dx0 + 60 + 260 * ((q * 37) % 10) / 10 + 20 * math.sin(t + q), dy0 + 560 - 440 * ph, 3.5, PAPERW, 0.8 * (1 - ph))
    def tags(self, t): return []
def build(start, end, words, variant=0): return Door(start, end, words, variant)
