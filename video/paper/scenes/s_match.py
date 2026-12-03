"""Match: struck on the box, the flame blooms, the stick burns down and chars while smoke curls and embers drift."""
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
        self.label = "strike"; self.t_s = self.wt("match", default=self.start + 3.0) - 0.25
    def shake(self, t): return 6 * math.exp(-(t - self.t_s) * 9) if t >= self.t_s else 0
    def draw(self, fx, t):
        u = t - self.start; bx, by = 520, 1345; b, _ = beat(t)
        g = smooth(prog(t, self.t_s + 0.05, self.t_s + 0.7))
        # warm halo behind the flame (halftone rings that breathe)
        hx0, hy0 = 400, 1130
        if g > 0.01:
            for j, rr in enumerate((330, 250, 170)):
                c = circle(hx0, hy0 - 120, rr * (1 + 0.03 * math.sin(t * 5 + j) + 0.05 * b) * g); fill(fx, c, YELLOW, 0.22 + 0.1 * j, 0, 0, True)
        # years go by: a wall calendar sheds a page every beat-ish while we wait for the strike
        cal = rect(110, 880, 300, 330); k_c = spr(u - 0.05, 10, 5); fx.cm.save(); fx.cm.translate(260, 1210); fx.cm.scale(max(k_c, 0.001), max(k_c, 0.001)); fx.cm.translate(-260, -1210)
        piece(fx, cal, PAPERW, 1, 21, 5, 1.0, shadow=(11, 12), mul=False, off=(0, 0)); fx.cm.drawRect(skia.Rect.MakeXYWH(110, 880, 300, 74), paint(CORAL, 1)); ink(fx, rect(110, 880, 300, 74), INK, 1, 4, 1.0, 22)
        for sx in (170, 350): dot(fx, sx, 880, 9, INK)
        pg = (u * 2.2); idx = int(pg); fr = pg - idx; yr = 2013 + idx
        ptxt(fx, str(yr + 1), 260, 940, "sans", 40, PAPERW, 1.0, "c", clampsafe=False); ptxt(fx, "1", 260, 1120, "sans", 130, INK, 0.9, "c", clampsafe=False)
        fx.cm.save(); fx.cm.translate(260, 1210); fx.cm.rotate(-24 * eo3(fr)); fx.cm.translate(0 + 120 * eo3(fr), -420 * eo3(fr) * eo3(fr)); fx.cm.translate(-260, -1210)
        if t < self.t_s + 0.5:
            pgp = rect(110, 954, 300, 256); fx.cm.drawPath(pgp, paint(PAPERW, 1 - fr * 0.9)); fx.cm.drawPath(wob(pgp, 1.5, idx, fx.f), paint(INK, 1 - fr * 0.9, 3.5, fill=False))
            ptxt(fx, str(yr), 260, 1120, "sans", 130, INK, 0.9 * (1 - fr * 0.9), "c", clampsafe=False)
        fx.cm.restore(); fx.cm.restore()
        # matchbox
        box = rect(bx, by, 340, 150); k = spr(u, 10, 5); fx.cm.save(); fx.cm.translate(bx + 170, by + 150); fx.cm.scale(1, max(k, 0.001)); fx.cm.translate(-bx - 170, -by - 150)
        piece(fx, box, CORAL, 1, 5, 6, 1.5, shadow=(10, 12), mul=False); band = rect(bx, by + 40, 340, 54); fill(fx, band, INK, 0.92, 1.2, 6, False)
        for i in range(0, 340, 11): fx.cm.drawLine(bx + i, by + 46, bx + i + 5, by + 90, paint(PAPERW, 0.35, 1.6, fill=False))
        fx.cm.restore(); ptxt(fx, "SAFETY MATCHES", bx + 170, by + 133, "mono", 18, PAPERW, 0.95 * k, "c", clampsafe=False)
        # the match slides along the band, then lifts upright
        kk = prog(t, self.t_s - 0.45, self.t_s); k2 = eo3(prog(t, self.t_s, self.t_s + 0.7))
        hx = lerp(lerp(810, 640, eo3(kk)), 520 + 0 * 400, k2) if False else lerp(lerp(810, 640, eo3(kk)), 560, k2); hy = lerp(lerp(1130 + 6 * math.sin(u * 5) * (1 - kk), by + 66, eo3(kk)), 1130, k2)
        ang = lerp(lerp(48, 64, kk), -8, k2); L = 340
        burn = clamp(prog(t, self.t_s + 1.0, self.end - 0.6)) * 0.5 * L * k2
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); dx_, dy_ = -sa, ca      # stick direction (head -> tail)
        fx_, fy_ = hx + dx_ * burn, hy + dy_ * burn                                                 # the flame follows the burn point
        tx, ty = hx + dx_ * L, hy + dy_ * L
        stick = P([(fx_ - 9 * ca, fy_ - 9 * sa), (fx_ + 9 * ca, fy_ + 9 * sa), (tx + 9 * ca, ty + 9 * sa), (tx - 9 * ca, ty - 9 * sa)], True)
        piece(fx, stick, YELLOW, 1, 14, 4.5, 1.0, shadow=(7, 8), mul=False, off=(2, 2))
        if burn > 3:      # charred section
            ch = P([(hx - 9 * ca, hy - 9 * sa), (hx + 9 * ca, hy + 9 * sa), (fx_ + 9 * ca, fy_ + 9 * sa), (fx_ - 9 * ca, fy_ - 9 * sa)], True); fill(fx, ch, INK, 1, 1.4, 3, False)
        else: piece(fx, circle(hx, hy, 20), CORAL, 1, 15, 4.5, 1.0, shadow=(5, 6), mul=False, off=(0, 0))
        if 0 <= t - self.t_s < 0.5:
            for i in range(14):
                a = i * 0.45 + 0.2; s0 = t - self.t_s; px = 640 - 120 * a * s0 * 3; py = by + 60 + 50 * math.sin(i * 5) * s0
                ink(fx, seg(px, py, px - 30 * a, py + 14), YELLOW if i % 2 else CORAL, 1 - s0 / 0.5, 6, 1.0, i)
        if g > 0.01:
            fh = 320 * g * (1 + 0.08 * noise1(fx.f * 1.7, 3) + 0.08 * b) * (1 - 0.15 * burn / (0.5 * L)); sw = 16 * noise1(fx.f * 0.9, 8)
            flame(fx, fx_, fy_ - 14, fh, 66 * (0.4 + 0.6 * g), sw, 9)
            for i in range(9):          # embers
                ph = ((t * 0.6 + i * 0.31) % 1.0); ex = fx_ + 50 * math.sin(i * 2.1 + ph * 4) + sw; ey = fy_ - fh * 0.7 - 300 * ph
                dot(fx, ex, ey, 6 * (1 - ph) + 1.5, YELLOW if i % 2 else CORAL, 0.9 * g * (1 - ph), True)
            for i in range(4):          # smoke curls rising past the flame
                ph = ((t * 0.28 + i * 0.25) % 1.0); pts = [(fx_ + 28 * math.sin(ph * 7 + i + j * 0.9), fy_ - fh - 30 - ph * 280 - j * 38) for j in range(6)]
                ink(fx, P(pts), INK, 0.35 * (1 - ph) * g, 6, 2.0, i)
    def tags(self, t): return []
def build(start, end, words, variant=0): return Match(start, end, words, variant)
