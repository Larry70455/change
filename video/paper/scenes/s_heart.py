"""Getting over you. v0: the heart cracks, bursts into torn shards and flies back together. v1: a heart is embroidered, unravels, and is re-sewn in gold.
v2: a stained-glass mosaic of tumbling shards snaps together with gold seams."""
from paper.plib import *

def rays(fx, cx, cy, t, n=28, r0=300, r1=520, c=INK, a=0.22, spin=0.05):
    for i in range(n):
        ang = 2 * math.pi * i / n + step12(t) * spin; ink(fx, seg(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), cx + (r1 if i % 2 else r1 * 0.82) * math.cos(ang), cy + (r1 if i % 2 else r1 * 0.82) * math.sin(ang)), c, a, 4, 1.2, i)

def backdrop(fx, cx, cy, t, col=YELLOW, r=330, pulse=0.0, dark=False):
    d = circle(cx, cy, r * (1 + 0.04 * pulse))
    if dark:
        fill(fx, d, INK, 0.94, 2.0, 1, False); halftone(fx, d, YELLOW, (cx - r, cy - r, cx + r, cy + r), lambda x, y: 0.12 + 0.55 * (1 - math.hypot(x - cx, y - cy) / r) ** 2, 17, 6, 15, 0.55, False); ink(fx, d, INK, 1, 6, 2, 2); return
    fill(fx, d, col, 0.55, 2.0, 1, True)
    halftone(fx, d, CORAL, (cx - r, cy - r, cx + r, cy + r), lambda x, y: 0.2 + 0.8 * (1 - math.hypot(x - cx, y - cy) / r), 17, 6.5, 15, 0.7); ink(fx, d, INK, 0.7, 4, 2, 2)

def minihearts(fx, t, seed, n=7, c=CORAL):
    rr = random.Random(seed)
    for i in range(n):
        x = rr.uniform(90, 850); sp = rr.uniform(0.07, 0.14); ph = (rr.random() + t * sp) % 1.0; y = 1500 - 720 * ph
        s = rr.uniform(0.35, 0.8) * (1 - 0.4 * ph); x += 26 * math.sin(t * 1.3 + i * 2)
        if abs(x - CX) < 250 and 900 < y < 1420: continue         # keep the hero area clear
        hp = heart_path(0, 0, 3.2 * s * 3); fx.cm.save(); fx.cm.translate(x, y); fx.cm.rotate(14 * math.sin(t * 1.7 + i)); fx.cm.drawPath(hp, paint(c if i % 2 else YELLOW, 0.85 * (1 - ph ** 3))); fx.cm.drawPath(hp, paint(INK, 0.85 * (1 - ph ** 3), 2.6, fill=False)); fx.cm.restore()

class Heart(Scene):
    name = "heart"
    def setup(self):
        v = self.variant; self.label = ("shatter", "sewn", "mosaic")[v]; self.cx, self.cy = CX, 1135
        self.t_over = self.wt("over", default=self.start + 1.6); self.t_you = self.wt("you", default=self.start + 3.5)
        self.hp = heart_path(self.cx, self.cy, 16.0)
        rr = random.Random(11 + v * 7)
        n = (9, 0, 12)[v]
        if n:
            self.sh = [Shard(p, c, 5 + i * 3) for i, (p, c) in enumerate(shards(self.hp, n, 21 + v * 13))]
            self.vec = []
            for i, s_ in enumerate(self.sh):
                dx, dy = s_.c[0] - self.cx, s_.c[1] - (self.cy + 40); L = math.hypot(dx, dy) or 1
                self.vec.append(dict(nx=dx / L, ny=dy / L, D=rr.uniform(105, 185), rot=rr.uniform(-55, 55), spin=rr.uniform(1.2, 2.6), ph=rr.uniform(0, 6.28),
                                     sx=rr.uniform(170, 760), sy=rr.uniform(900, 1400), srot=rr.uniform(-180, 180)))
        self.t_re = min(max(self.t_over + 1.8, self.t_you - 0.5), self.end - 3.4)
        N = len(getattr(self, "sh", []))
        self.t_done = (self.t_re + 0.07 * N + 0.8) if v == 0 else (max(self.t_over, self.start + 2.0) - 0.9 + 0.07 * N + 0.75)
    def word_fx(self, li, wi, w, t):
        if self.variant == 2 or wi != 2: return None
        a = prog(t, w["start"], w["start"] + 0.5); tau = max(t - (w["start"] + 0.5), 0)
        return dict(rot=22 * smooth(a) + 20 * min(tau, 0.8), dy=1500 * tau * tau, dx=60 * tau)
    def shake(self, t):
        if self.variant == 0: return 16 * math.exp(-(t - self.t_over) * 7) if t >= self.t_over else (3 * prog(t, self.t_over - 0.6, self.t_over))
        if self.variant == 2: return 5 * math.exp(-(t - self.t_done) * 8) if t >= self.t_done else 0
        return 12 * math.exp(-(t - self.t_over) * 7) if t >= self.t_over else 0
    def draw(self, fx, t): (self.shatter, self.sewn, self.mosaic)[self.variant](fx, t)

    # ------------------------------------------------------------------ v0
    def shatter(self, fx, t):
        u = t - self.start; cx, cy = self.cx, self.cy; to = self.t_over; tre = self.t_re
        b, _ = beat(t); done = tre + 0.07 * len(self.sh) + 0.8; self.t_done = done
        backdrop(fx, cx, cy + 10, t, YELLOW, 330, b); rays(fx, cx, cy + 40, t, 28, 345, 470)
        minihearts(fx, t, 3)
        pop = spr(u - 0.05, 12, 5.0); pulse = 1 + 0.05 * b + (0.04 * b if t > done else 0)
        sc = max(pop, 0.001) * pulse
        if t < to:
            jit = 4.5 * prog(t, to - 0.7, to) * noise1(fx.f * 2.1, 5)
            fx.cm.save(); fx.cm.translate(jit, 0.6 * jit); fx.cm.translate(cx, cy + 130); fx.cm.scale(sc, sc * (1 + 0.02 * jit / 4)); fx.cm.translate(-cx, -cy - 130)
            # draw the heart as its (still joined) shards so the crack lines are the real seams
            piece(fx, self.hp, CORAL, 1, 3, 6, 1.2, shadow=(11, 13), mul=False, off=(0, 0))
            halftone(fx, self.hp, INK, (cx - 280, cy - 220, cx + 280, cy + 300), lambda x, y: 0.5 * (y - cy + 220) / 520 + 0.1, 16, 5, 45, 0.45, False)
            k = prog(t, to - 0.7, to)
            for i, s_ in enumerate(self.sh):
                fx.cm.drawPath(trim(s_.rim, 0, clamp(k * 1.6 - 0.04 * i)), paint(INK, 1, 7, fill=False))
            fx.cm.restore()
        else:
            tau = t - to; burst_k = eo3(tau / 0.45)
            for i, (s_, v_) in enumerate(zip(self.sh, self.vec)):
                rk = eback(clamp((t - tre - 0.07 * i) / 0.8), 1.35)
                ox = v_["nx"] * v_["D"] * burst_k + 18 * math.sin(tau * 1.2 + v_["ph"]) ; oy = v_["ny"] * v_["D"] * burst_k + 24 * math.sin(tau * 0.9 + v_["ph"] * 1.3) - 6 * min(tau, 2.0)
                rot = v_["rot"] * burst_k + 8 * math.sin(tau * 0.8 + v_["ph"]); fl = 1 - 0.28 * abs(math.sin(tau * v_["spin"] + v_["ph"]))
                ox, oy, rot = ox * (1 - rk), oy * (1 - rk), rot * (1 - rk); fl = lerp(fl, 1, clamp(rk))
                if tau < 0.35 and tau > 0:       # speed lines trail each shard
                    ink(fx, seg(s_.c[0] + ox - v_["nx"] * 60, s_.c[1] + oy - v_["ny"] * 60, s_.c[0] + ox, s_.c[1] + oy), INK, 1 - tau / 0.35, 5, 1.0, i)
                m = mat(ox, oy, rot, fl, 1, s_.c[0], s_.c[1]); s_.draw(fx, CORAL, 1.0, m, (9, 11), True, INK)
                snap = tre + 0.07 * i + 0.72
                if 0 <= t - snap < 0.3: ring(fx, s_.c[0], s_.c[1], snap, t, 90, YELLOW, 0.3, 5)
            ring(fx, cx, cy + 20, to, t, 330, INK, 0.7, 8); ring(fx, cx, cy + 20, to + 0.08, t, 230, YELLOW, 0.6, 12)
            burst(fx, cx, cy + 20, to, t, 18, 80, 260, INK, 0.55, 6, 3)
            age = t - to
            if age < 0.3: sparkle(fx, cx, cy + 20, 190 * eo3(age / 0.12) * (1 - age / 0.3), YELLOW, 1, 0.3)
        if t >= done:
            ta = t - done
            for sd, (ang, yy) in enumerate(((-22, -50), (19, 60))):
                s = spr(ta - 0.1 * sd, 16, 6); fx.cm.save(); fx.cm.translate(cx, cy + 40 + yy); fx.cm.rotate(ang); fx.cm.scale(max(s, 0.001), max(s, 0.001))
                fx.cm.drawRect(skia.Rect.MakeXYWH(-105, -26, 210, 52), paint(YELLOW, 0.95)); fx.cm.drawRect(skia.Rect.MakeXYWH(-105, -26, 210, 52), paint(INK, 0.9, 3, fill=False))
                for q in range(-3, 4): fx.cm.drawLine(q * 28, -26, q * 28 + 8, 26, paint(INK, 0.12, 2, fill=False))
                fx.cm.restore()
            ring(fx, cx, cy + 20, done, t, 360, YELLOW, 0.8, 14); confetti(fx, cx, cy + 40, done, t, 40, 620, 2.6, 4, (CORAL, YELLOW, PAPERW, INK), 900, 16, True)
            for j in range(6): sparkle(fx, cx + 250 * math.cos(j * 1.05 + t), cy + 120 + 250 * math.sin(j * 1.05 + t) * 0.8, 20 + 10 * math.sin(t * 6 + j), YELLOW, 0.95, t)

    # ------------------------------------------------------------------ v1
    def sewn(self, fx, t):
        u = t - self.start; cx, cy = self.cx, 1150; to = self.t_over; D = self.dur
        ss = self.start + 0.3; se = min(to - 0.3, ss + 1.1); tre = to + 1.6; re_end = max(tre + 3.0, self.start + 0.62 * D); self.t_done = re_end + 2.0; done = self.t_done
        b, _ = beat(t)
        k = spr(u - 0.05, 11, 5); sc = max(k, 0.001) * (1 + 0.02 * b if t > done else 1); tilt = -2.2 + 1.4 * math.sin(t * 0.7) + 0.8 * math.sin(t * 1.9)
        fx.cm.save(); fx.cm.translate(CX, 1150); fx.cm.rotate(tilt); fx.cm.scale(sc, sc); fx.cm.translate(-CX, -1150)
        pts = []; x0, y0, x1, y1 = 150, 830, 790, 1470; step = 22
        for i in range(0, 641, step): pts.append((x0 + i, y0 + (7 if (i // step) % 2 else -7)))
        for i in range(0, 641, step): pts.append((x1 + (7 if (i // step) % 2 else -7), y0 + i))
        for i in range(0, 641, step): pts.append((x1 - i, y1 + (7 if (i // step) % 2 else -7)))
        for i in range(0, 641, step): pts.append((x0 + (7 if (i // step) % 2 else -7), y1 - i))
        patch = P(pts, True); piece(fx, patch, PAPERW, 1, 3, 5, 0.6, shadow=(13, 15), mul=False, off=(0, 0))
        hatch(fx, patch, (x0, y0, x1, y1), INK, 45, 15, 1.6, 0.07, 0.4); hatch(fx, patch, (x0, y0, x1, y1), INK, -45, 15, 1.6, 0.07, 0.4)
        bp = paint(INK, 0.55, 3, fill=False); bp.setPathEffect(skia.DashPathEffect.Make([14, 10], 0)); fx.cm.drawPath(rrect(x0 + 30, y0 + 30, 580, 580, 24), bp)
        hp = heart_path(cx, cy + 6, 13.0); pm = skia.PathMeasure(hp, False); L = pm.getLength(); N = 70
        stitches = []
        for i in range(N):
            p_, tg = pm.getPosTan(L * (i + 0.5) / N); stitches.append((p_.x(), p_.y(), tg.x(), tg.y()))
        def stitch(x, y, tx, ty, c, ln_=13, w=7.5, al=1.0):
            fx.cm.drawLine(x - tx * ln_, y - ty * ln_, x + tx * ln_, y + ty * ln_, paint(INK, al, w + 4.5, fill=False)); fx.cm.drawLine(x - tx * ln_, y - ty * ln_, x + tx * ln_, y + ty * ln_, paint(c, al, w, fill=False))
        # coral outline zips on, then is unpicked in a ripple on "over"
        unpick = None
        for i, (x, y, tx, ty) in enumerate(stitches):
            ts_ = ss + (se - ss) * i / N; tu = to + 0.022 * i
            if t < ts_: continue
            if t >= tu:
                tau = t - tu
                if tau > 1.5: continue
                rr = random.Random(i); x += rr.uniform(-240, 240) * tau; y += rr.uniform(-560, -180) * tau + 800 * tau * tau
                ang = math.atan2(ty, tx) + tau * rr.uniform(-9, 9); stitch(x, y, math.cos(ang), math.sin(ang), CORAL, 13, 7.5, 1 - smooth(tau / 1.5)); unpick = (x, y) if unpick is None or tau < 0.05 else unpick; continue
            stitch(x, y, tx, ty, CORAL)
        if to <= t < to + 1.7:    # one taut thread whips away to the spool while the stitches pop
            idx = min(int((t - to) / 0.022), N - 1); px_, py_ = stitches[idx][0], stitches[idx][1]
            fx.cm.drawPath(wob(seg(px_, py_, 790, 870), 3.0 * (1 - (t - to) / 1.7), 4, fx.f, 20), paint(CORAL, 1 - smooth((t - to) / 1.7), 4.5, fill=False))
        # gold rebuild: thread outline, then satin fill rises (coral/yellow lines), decorations stitch in around it
        rk = prog(t, tre, re_end); fk = eio(prog(t, re_end, re_end + 2.0))
        for i, (x, y, tx, ty) in enumerate(stitches):
            if t >= tre + (re_end - tre) * i / N: stitch(x, y, tx, ty, YELLOW, 14, 10)
        if fk > 0.01:
            fx.cm.save(); fx.cm.clipPath(hp, skia.ClipOp.kIntersect, True); fx.cm.clipRect(skia.Rect.MakeLTRB(0, 1500 - (1500 - 880) * fk, 1080, 1500), skia.ClipOp.kIntersect, True)
            for j in range(-30, 60): fx.cm.drawLine(cx - 320 + j * 14, 880, cx - 80 + j * 14, 1500, paint(CORAL if j % 2 else YELLOW, 0.95, 7, fill=False))
            fx.cm.restore()
        deco = ((220, 905, 0), (722, 905, 1), (200, 1160, 2), (742, 1165, 0), (255, 1415, 1), (690, 1415, 2), (470, 1428, 0), (470, 884, 1))
        for j, (dx_, dy_, kind) in enumerate(deco):
            td = tre + 0.7 + (re_end + 1.0 - tre - 0.7) * j / len(deco); sd = spr(t - td, 15, 6)
            if sd <= 0: continue
            fx.cm.save(); fx.cm.translate(dx_, dy_); fx.cm.rotate(12 * math.sin(t * 1.3 + j)); fx.cm.scale(sd, sd)
            sp = star_poly(0, 0, 11, 28, 5) if kind == 0 else heart_path(0, 0, 1.5) if kind == 1 else circle(0, 0, 14)
            fx.cm.drawPath(sp, paint(INK, 1, 11, fill=False)); fx.cm.drawPath(sp, paint(YELLOW if kind != 1 else CORAL, 1, 6.5, fill=False)); fx.cm.restore()
            if 0 <= t - td < 0.3: sparkle(fx, dx_, dy_, 26 * (1 - (t - td) / 0.3), PAPERW, 1, t * 3)
        # needle follows the sewing; hovers (and rocks) otherwise
        sewing = (ss <= t <= se) or (tre <= t <= re_end)
        if sewing:
            kk = prog(t, ss, se) if t <= se else prog(t, tre, re_end); idx = min(int(kk * N), N - 1); nx_, ny_ = stitches[idx][0], stitches[idx][1]
        else: nx_, ny_ = 640 + 20 * math.sin(t * 1.5), 930 + 14 * math.sin(t * 2.3)
        stab = 9 * abs(math.sin(step12(t) * 5.5)) if sewing else 0; gold = t >= tre
        nd = xform(P([(0, -95), (5, 0), (0, 70), (-5, 0)], True), mat(nx_ + 26, ny_ - 26 - stab, 40)); fill(fx, nd, INK, 1, 0.3, 4, False); dot(fx, nx_ + 52, ny_ - 54 - stab, 4, PAPERW)
        spool = (800, 850); tc = YELLOW if gold else CORAL
        fx.cm.drawPath(wob(P([(nx_ + 52, ny_ - 54 - stab), ((nx_ + spool[0]) / 2 + 10, min(ny_, spool[1]) - 70 + 40 * math.sin(t * 2)), spool]), 1.6, 6, fx.f, 20), paint(INK, 1, 7.5, fill=False)); fx.cm.drawPath(wob(P([(nx_ + 52, ny_ - 54 - stab), ((nx_ + spool[0]) / 2 + 10, min(ny_, spool[1]) - 70 + 40 * math.sin(t * 2)), spool]), 1.6, 6, fx.f, 20), paint(tc, 1, 4.5, fill=False))
        piece(fx, rrect(spool[0] - 26, spool[1] - 36, 52, 72, 8), tc, 1, 9, 4, 0.8, shadow=(5, 6), mul=False, off=(0, 0))
        for q in range(-2, 3): fx.cm.drawLine(spool[0] - 26, spool[1] + q * 12 + (sewing and 4 * math.sin(t * 9) or 0), spool[0] + 26, spool[1] + q * 12, paint(INK, 0.4, 2, fill=False))
        fx.cm.restore()
        ring(fx, cx, cy + 80, to, t, 340, CORAL, 0.7, 9); burst(fx, cx, cy + 80, to, t, 14, 90, 260, INK, 0.5, 6, 2)
        if t >= done:
            ring(fx, cx, cy + 40, done, t, 400, YELLOW, 0.8, 14)
            for j in range(9): sparkle(fx, cx + 230 * math.cos(j * 0.7 + t * 0.8), cy + 60 + 210 * math.sin(j * 0.7 + t * 0.8), 18 + 12 * math.sin(t * 5 + j), YELLOW, 0.95 * smooth((t - done) / 0.3), t * 2)
            for k_ in range(0, 4): confetti(fx, cx + 120 * (-1) ** k_, cy + 60, done + 2.0 * k_, t, 24, 540, 2.2, 9 + k_, (YELLOW, CORAL, PAPERW), 800, 15, True)

    # ------------------------------------------------------------------ v2
    def mosaic(self, fx, t):
        u = t - self.start; cx, cy = self.cx, self.cy; N = len(self.sh); to = max(self.t_over, self.start + 2.0)
        conv = to - 0.9; self.t_done = conv + 0.07 * N + 0.75; done = self.t_done; b, _ = beat(t)
        backdrop(fx, cx, cy + 10, t, YELLOW, 340, b if t > done else 0, True); rays(fx, cx, cy + 40, t, 32, 350, 490, YELLOW, 0.8, 0.08) if t > conv else None
        DK = (150, 38, 30); cols = [CORAL, YELLOW, PAPERW, DK, CORAL, YELLOW, PAPERW, CORAL, DK, YELLOW, CORAL, PAPERW]
        for i, (s_, v_) in enumerate(zip(self.sh, self.vec)):
            ar = eback(clamp((t - conv - 0.07 * i) / 0.75), 1.5); ent = spr(u - 0.02 * i, 9, 4)
            fx_ = v_["sx"] + 40 * math.sin(u * 0.7 + v_["ph"]) ; fy_ = v_["sy"] + 34 * math.cos(u * 0.6 + v_["ph"])
            tx_ = lerp(fx_ - s_.c[0], 0, ar); ty_ = lerp(fy_ - s_.c[1], 0, ar); rot = lerp(v_["srot"] + 30 * math.sin(u * 0.5 + v_["ph"]), 0, ar)
            flip = lerp(0.35 + 0.65 * abs(math.cos(u * v_["spin"] * 0.8 + v_["ph"])), 1, clamp(ar))
            pulse = 1 + (0.05 * b if t > done else 0); a_ = clamp(ent) if t < conv else 1.0
            m = mat(tx_, ty_, rot, flip * pulse, pulse, s_.c[0], s_.c[1]) if t < done else mat(0, 0, 0, pulse, pulse, cx, cy + 130)
            s_.draw(fx, cols[i % len(cols)], a_, m, (9, 11), True, INK if cols[i % len(cols)] != DK else PAPERW)
            sn = conv + 0.07 * i + 0.7
            if 0 <= t - sn < 0.35: burst(fx, s_.c[0], s_.c[1], sn, t, 8, 20, 70, YELLOW, 0.35, 5, i); ring(fx, s_.c[0], s_.c[1], sn, t, 80, INK, 0.3, 4)
        if t >= done - 0.3:
            k = prog(t, done - 0.3, done + 1.3)
            fx.cm.save(); pu = 1 + 0.05 * b; fx.cm.translate(cx, cy + 130); fx.cm.scale(pu, pu); fx.cm.translate(-cx, -cy - 130)
            for i, s_ in enumerate(self.sh):
                for w_, c, a in ((13, INK, 1.0), (8, YELLOW, 1.0)): fx.cm.drawPath(trim(s_.rim, 0, clamp(k * 1.5 - 0.05 * i)), paint(c, a, w_, fill=False))
            fx.cm.restore()
            pm = skia.PathMeasure(self.hp, False); L = pm.getLength()
            for j in range(3):                      # three glints run around the outline
                p_, _t = pm.getPosTan((L * ((t - done) * 0.18 + j / 3)) % L); sparkle(fx, p_.x(), p_.y() + 0, 26 + 10 * math.sin(t * 8 + j), PAPERW, 1, t * 2)
        if t >= done:
            ring(fx, cx, cy + 40, done, t, 420, YELLOW, 0.9, 16); ring(fx, cx, cy + 40, done + 0.12, t, 300, INK, 0.7, 7)
            confetti(fx, cx, cy - 20, done, t, 44, 700, 3.0, 12, (CORAL, YELLOW, PAPERW, INK), 900, 17, True)
        if t > done:
            for k_ in range(1, 4): confetti(fx, cx + 160 * (-1) ** k_, cy + 90, done + 2.2 * k_, t, 26, 560, 2.3, 20 + k_, (CORAL, YELLOW, PAPERW), 850, 15, True); ring(fx, cx, cy + 40, done + 2.2 * k_, t, 300, YELLOW, 0.7, 9)
            minihearts(fx, t, 5, 6, CORAL)
def build(start, end, words, variant=0): return Heart(start, end, words, variant)
