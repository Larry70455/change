"""Found our picture in a drawer: a dresser drawer pulls open, a photo slides out, floats up and grows to centre; each lyric word adds to the picture; KEEP slams across it."""
from paper.plib import *
ITEMS = ["picture", "time", "beach", "light"]

class Evidence(Scene):
    name = "evidence"
    def setup(self):
        self.label = "drawer"
        self.tt = [self.wt(w, default=self.start + 3.2 + i * 2.2) for i, w in enumerate(ITEMS)]
        self.pe = max(self.start + 2.4, min(self.tt[0] - 0.1, self.start + 3.6))
        self.t_keep = min(self.tt[3] + 0.05, self.end - 1.3); self.tm = min(self.tt[3] - 0.6, self.t_keep - 1.4)
    def shake(self, t): return 15 * math.exp(-(t - self.t_keep - 0.1) * 7) if t >= self.t_keep + 0.1 else 0
    def draw(self, fx, t):
        u = t - self.start; b, _ = beat(t); pe = self.pe
        pr = eio(prog(t, self.start + 1.3, pe)); cab_out = eio(prog(t, self.start + 1.9, pe + 0.4))
        # --- dresser: body, dark slit, drawer front that pulls open
        d = spr(u - 0.02, 11, 5); cy_off = 260 * cab_out
        fx.cm.save(); fx.cm.translate(CX, 1320 + cy_off); fx.cm.scale(max(d, 0.001), max(d, 0.001)); fx.cm.translate(-CX, -1320)
        body = rrect(130, 1180, 680, 330, 20); piece(fx, body, (84, 58, 140), 1, 2, 5.5, 1.2, shadow=(12, 14), mul=False, off=(0, 0))
        slit = rrect(162, 1206, 616, 96, 10); fill(fx, slit, INK, 1, 0.6, 3, False); fx.cm.drawRect(skia.Rect.MakeXYWH(172, 1214, 596, 14), paint(YELLOW, 0.35 * smooth(prog(u, 0.7, 1.3))))
        self.slot = (470, 1310)
        # photo rises from the slit (drawn before the drawer front so the front hides its lower edge)
        self.photo(fx, t, pr, u)
        pull = spr(u - 0.7, 8, 4.5) if u > 0.7 else 0.0
        dy = 78 * clamp(pull, 0, 1.15)
        front = rrect(150 - 6 * pull, 1296 + dy, 640 + 12 * pull, 190, 14); piece(fx, front, (118, 82, 190), 1, 4, 5, 1.0, shadow=(8, 10), mul=False, off=(0, 0))
        fx.cm.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(190, 1320 + dy, 560, 142), 8, 8), paint(INK, 0.25, 3, fill=False))
        hx = 470 + 8 * math.sin(u * 14) * math.exp(-(u - 0.7) * 2) * (u > 0.7); hy = 1392 + dy
        piece(fx, rrect(hx - 70, hy - 14, 140, 28, 14), PAPERW, 1, 6, 3.5, 0.6, shadow=(4, 6), mul=False, off=(0, 0))
        fx.cm.restore()
        if t >= self.t_keep:
            age = t - self.t_keep; s = 1 + 1.7 * (1 - eo3(age / 0.14)); stamp(fx, "KEEP", 470, 1170, -12, CORAL, 170, eo3(age / 0.1), s)
            ring(fx, 470, 1170, self.t_keep + 0.1, t, 440, CORAL, 0.8, 14); burst(fx, 470, 1170, self.t_keep + 0.1, t, 18, 200, 380, PAPERW, 0.6, 7, 5)
            confetti(fx, 470, 1170, self.t_keep + 0.12, t, 34, 560, 2.2, 4, (CORAL, YELLOW, PAPERW), 820, 14)
    def photo(self, fx, t, pr, u):
        if pr <= 0.001: return
        sc = lerp(0.52, 1.08, pr); px = lerp(470, 470 + 6 * math.sin(t * 1.1), pr); py = lerp(1420, 1120 - 6 * math.sin(t * 1.4), pr)
        # photo is drawn in drawer-local space which is translated; cancel the cabinet offset so it floats free
        co = 260 * eio(prog(t, self.start + 1.9, self.pe + 0.4)); py -= co * pr
        fx.cm.save(); fx.cm.translate(px, py); fx.cm.rotate(lerp(-9, 1.5 * math.sin(t * 0.9), pr)); fx.cm.scale(sc, sc)
        frame = rect(-200, -270, 400, 500); piece(fx, frame, PAPERW, 1, 8, 5, 1.0, shadow=(12, 14), mul=False, off=(0, 0))
        pic = rect(-172, -242, 344, 344); fx.cm.save(); fx.cm.clipRect(skia.Rect.MakeLTRB(-172, -242, 172, 102))
        dev = smooth(prog(t, self.tt[0], self.tt[0] + 1.2))
        fx.cm.drawRect(skia.Rect.MakeLTRB(-172, -242, 172, 102), paint((196, 190, 212), 1))
        if dev > 0.01:
            sky = skia.Rect.MakeLTRB(-172, -242, 172, -40); fx.cm.drawRect(sky, paint((54, 34, 110), dev))
            fx.cm.drawRect(skia.Rect.MakeLTRB(-172, -140, 172, -40), paint(YELLOW, 0.35 * dev))
            for q in range(14): fx.cm.drawCircle(-160 + (q * 53) % 320, -230 + (q * 37) % 110, 2.5 + (q % 3), paint(PAPERW, dev * (0.5 + 0.5 * math.sin(t * 3 + q))))
            # sea: waves sweep in on "beach"
            wv = smooth(prog(t, self.tt[2] - 0.2, self.tt[2] + 0.8))
            fx.cm.drawRect(skia.Rect.MakeLTRB(-172, -40, 172, 102), paint((90, 50, 170), dev))
            for j in range(5):
                yy = -30 + j * 20 + 4 * math.sin(t * 2 + j)
                if wv > 0.01: ink(fx, P([(-172 + 28 * k, yy + 6 * math.sin(t * 2.4 + k * 0.9 + j)) for k in range(13)]), PAPERW, 0.7 * wv, 3.2, 0.8, j)
            sand = P([(-172, 40), (-60, 28), (60, 46), (172, 34), (172, 102), (-172, 102)], True); fx.cm.drawPath(sand, paint((160, 44, 86), dev))
            for sx_, sh_ in ((-42, 1.0), (10, 0.9)):
                hx_ = sx_; hy_ = 4 - 52 * sh_; fx.cm.drawCircle(hx_, hy_, 12 * sh_, paint(INK, dev))
                fx.cm.drawPath(P([(hx_ - 8 * sh_, hy_ + 12 * sh_), (hx_ + 8 * sh_, hy_ + 12 * sh_), (hx_ + 17 * sh_, 40), (hx_ - 17 * sh_, 40)], True), paint(INK, dev))
            ink(fx, seg(-28, 4, -6, 6), INK, dev, 6, 0.5, 4)
            # moon + glow on "light"
            ml = spr(t - self.tm, 9, 4.5) if t >= self.tm else 0.0; ml = clamp(ml, 0, 1.2)
            if ml > 0.01:
                for k, ga in ((60, 0.14), (44, 0.2), (30, 0.3)): fx.cm.drawCircle(86, -152, k * ml, paint(PAPERW, ga * dev))
                fx.cm.drawCircle(86, -152, 22 * ml, paint(PAPERW, dev))
                refl = ((t - self.tm) * 0.6) % 1.0
                for j in range(4): fx.cm.drawLine(86 - 18 * (1 - j / 4), -34 + j * 17, 86 + 18 * (1 - j / 4), -34 + j * 17, paint(PAPERW, 0.7 * ml, 3.5, fill=False))
        # developing flash on "picture"
        fl = math.exp(-(t - self.tt[0]) * 6) if t >= self.tt[0] else 0.0
        fx.cm.drawRect(skia.Rect.MakeLTRB(-172, -242, 172, 102), paint(PAPERW, 0.9 * fl))
        fx.cm.restore(); ink(fx, pic, INK, 1, 4, 1.0, 9)
        # caption + date stamp on "time"
        ptxt(fx, "us, at the beach", 0, 170, "serif", 32, INK, 0.9 * dev, "c", clampsafe=False)
        if t >= self.tt[1]:
            e = spr(t - self.tt[1], 12, 5); fx.cm.save(); fx.cm.translate(110, 200); fx.cm.rotate(-6); fx.cm.scale(max(e, 0.001), max(e, 0.001))
            ptxt(fx, "02:30", 0, 0, "mono", 38, CORAL, 1.0, "c", clampsafe=False); fx.cm.drawLine(-50, 10, 50, 10, paint(CORAL, 0.9, 3, fill=False)); fx.cm.restore()
            ring(fx, 110, 195, self.tt[1], t, 120, CORAL, 0.5, 6)
        tape(fx, 0, -268, -3, 130, 34)
        fx.cm.restore()
        if pr > 0.7:
            for q in range(10):
                ph = (t * 0.5 + q * 0.1) % 1.0; a = q * 2.4; fx.cm.drawCircle(470 + 330 * math.cos(a) * (0.6 + ph * 0.5), 1120 + 340 * math.sin(a) * (0.6 + ph * 0.5), 3, paint(PAPERW, 0.6 * (1 - ph) * pr))
    def tags(self, t): return []
def build(start, end, words, variant=0): return Evidence(start, end, words, variant)
