"""Match: struck on the box, flame grows from layered cut paper."""
from paper.plib import *

def flame(fx, x, y, h, w, sway, seed=0, a=1.0):
    def drop(hh, ww, sw):
        p = skia.Path(); p.moveTo(x, y); p.cubicTo(x - ww, y - hh * 0.25, x - ww * 0.5 + sw * 0.3, y - hh * 0.7, x + sw, y - hh)
        p.cubicTo(x + ww * 0.5 + sw * 0.3, y - hh * 0.7, x + ww, y - hh * 0.25, x, y); p.close(); return p
    fill(fx, drop(h, w, sway), CORAL, a, 2.4, seed, True); ink(fx, drop(h, w, sway), INK, a, 4.5, 2.4, seed)
    fill(fx, drop(h * 0.72, w * 0.66, sway * 0.7), YELLOW, a, 2.0, seed + 1, True)
    fill(fx, drop(h * 0.36, w * 0.36, sway * 0.4), PAPERW, a, 1.6, seed + 2, False)

class Match(Scene):
    name = "match"
    def setup(self):
        self.label = "strike"; self.t_s = self.wt("match", default=self.start + 3.0) - 0.2
    def draw(self, fx, t):
        # matchbox
        bx, by = 540, 1330
        box = rect(bx, by, 330, 150); piece(fx, box, CORAL, 1, 5, 6, 1.5, shadow=(10, 12), mul=False)
        band = rect(bx, by + 40, 330, 52); fill(fx, band, INK, 0.9, 1.2, 6, False)
        for i in range(0, 330, 11): fx.cm.drawLine(bx + i, by + 44, bx + i + 5, by + 88, paint(PAPERW, 0.35, 1.6, fill=False))
        ptxt(fx, "SAFETY MATCHES", bx + 165, by + 130, "mono", 18, PAPERW, 0.95, "c", clampsafe=False)
        # the match: slides along the striking band at t_s, then stands in the hand
        k = prog(t, self.t_s - 0.35, self.t_s); k2 = eo3(prog(t, self.t_s, self.t_s + 0.6))
        hx = lerp(lerp(790, 640, eo3(k)), 400, k2); hy = lerp(lerp(1130, by + 66, eo3(k)), 1130, k2)
        ang = lerp(lerp(48, 62, k), -8, k2)
        L = 360; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        tx, ty = hx - L * sa, hy + L * ca        # stick extends from the head
        stick = P([(hx - 9 * ca, hy - 9 * sa), (hx + 9 * ca, hy + 9 * sa), (tx + 9 * ca, ty + 9 * sa), (tx - 9 * ca, ty - 9 * sa)], True)
        piece(fx, stick, YELLOW, 1, 14, 4.5, 1.0, shadow=(7, 8), mul=False, off=(2, 2))
        piece(fx, circle(hx, hy, 20), CORAL, 1, 15, 4.5, 1.0, shadow=(5, 6), mul=False, off=(0, 0))
        if k >= 1 and k2 < 0.2: pass
        if 0 <= t - self.t_s < 0.5:
            for i in range(10):                      # strike sparks scratch along the band
                a = (i * 0.6 + 0.2); s0 = t - self.t_s
                px = 600 - 80 * a * s0 * 3; py = by + 60 + 40 * math.sin(i * 5) * s0
                ink(fx, seg(px, py, px - 24 * a, py + 12), YELLOW, 1 - s0 / 0.5, 5, 1.0, i)
        g = smooth(prog(t, self.t_s + 0.05, self.t_s + 0.8))
        if g > 0.01:
            fh = 300 * g * (1 + 0.07 * noise1(fx.f * 1.7, 3)); sw = 14 * noise1(fx.f * 0.9, 8)
            flame(fx, hx, hy - 14, fh, 62 * (0.4 + 0.6 * g), sw, 9)
            for i in range(7):                      # embers drifting up on twos
                ph = ((step12(t) * 0.55 + i * 0.37) % 1.0); ex = hx + 40 * math.sin(i * 2.1 + ph * 3) + sw; ey = hy - fh * 0.6 - 260 * ph
                dot(fx, ex, ey, 6 * (1 - ph) + 1.5, YELLOW if i % 2 else CORAL, 0.9 * g * (1 - ph), True)
    def tags(self, t): return [("flame", "LIT" if t > self.t_s else "—")]
def build(start, end, words, variant=0): return Match(start, end, words, variant)
