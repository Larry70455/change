"""Wireframe clock. variants: '115' (1:15 + terminal readout + tipping glass), '230a/b/c' (hands snap to 2:30)."""
from lib import *

class ClockScene(Scene):
    name = "clock"
    def setup(self):
        self.mode = str(self.variant)
        self.label = "CLK " + ("01:15" if self.mode == "115" else "02:30")

    # ---- hand angles
    def hands(self, t):
        if self.mode == "115":
            u = t - self.start
            s = eo3(prog(u, 0, 0.9))
            return 37.5 * s + 360*(1 - s)*2*0, 90 * s + 720 * (1 - s), s
        ts = self.wt("two", li=self.lines[0])      # hands snap on "two"
        if t < ts:   # drifting at 1:15 until the snap
            return 37.5 + (t - self.start) * 0.4, 90 + (t - self.start) * 4.8, 0.0
        e = eelastic(prog(t, ts, ts + 0.55))
        h0, m0 = 37.5 + (ts - self.start) * 0.4, 90 + (ts - self.start) * 4.8
        return lerp(h0, 75.0, e), lerp(m0, 180.0, e), 1.0

    def draw(self, fx, t):
        h, m, s = self.hands(t)
        u = t - self.start
        if self.mode == "115":
            # line 1: clock; line 2: glass tips
            t2 = self.line_t(self.lines[1]) if len(self.lines) > 1 else self.end
            k = smooth(prog(t, t2 - 0.1, t2 + 0.5))
            cx, cy, r = lerp(AC[0], 300, k), lerp(1090, 1050, k), lerp(280, 175, k)
            draw_clock(fx, cx, cy, r, h, m, a=lerp(1, 0.55, k), tilt=(0.0, 0.0), hot=1 - 0.4*k)
            self.readout(fx, t, "01:15 AM", 470, 1385)
            if k > 0: self.glass(fx, t, t2, 600, 1090)
        else:
            if self.mode == "230b": return self.digital(fx, t)
            tilt = {"230a": (0.0, 0.0), "230b": (0.55, -0.45), "230c": (-0.2, 0.35)}[self.mode]
            tilt = (tilt[0] + 0.05*math.sin(t*0.6), tilt[1] + 0.06*math.sin(t*0.45))
            draw_clock(fx, AC[0], 1095, 285, h, m, tilt=tilt, hot=1.0 if self.mode != "230c" else 0.85)
            ts = self.wt("two", li=self.lines[0])
            if t > ts and t < ts + 0.8:
                for i in range(3):
                    ln(fx, circle(AC[0], 1095, 285 + (t - ts) * 330 + i*26), AMBER, 0.5 * (1 - (t - ts)/0.8) / (i+1), 2, glow=1)
            self.readout(fx, t, "02:30 AM" if t >= ts else "01:15 AM", 470, 1425)

    SEG = {"0": "abcdef", "1": "bc", "2": "abdeg", "3": "abcdg", "4": "bcfg", "5": "acdfg", "6": "acdefg", "7": "abc", "8": "abcdefg", "9": "abcfg"}

    def seg_path(self, s, x, y, w, h, th):
        hh = h / 2
        def hz(yy): return P([(x + th * .9, yy + th / 2), (x + th * 1.4, yy), (x + w - th * 1.4, yy), (x + w - th * .9, yy + th / 2), (x + w - th * 1.4, yy + th), (x + th * 1.4, yy + th)], True)
        def vt(xx, y0): return P([(xx + th / 2, y0 + th * .9), (xx + th, y0 + th * 1.4), (xx + th, y0 + hh - th * 1.4), (xx + th / 2, y0 + hh - th * .9), (xx, y0 + hh - th * 1.4), (xx, y0 + th * 1.4)], True)
        return {"a": hz(y), "g": hz(y + hh - th / 2), "d": hz(y + h - th), "f": vt(x, y), "b": vt(x + w - th, y), "e": vt(x, y + hh), "c": vt(x + w - th, y + hh)}[s]

    def digital(self, fx, t):
        """chorus 2: a big 7-segment readout + minute ruler instead of an analog dial"""
        ts = self.wt("two", li=self.lines[0]); u = t - self.start
        flick = ts <= t < ts + 0.28
        shown = "0230" if (t >= ts and not (flick and int(t * 40) % 2)) else "0115"
        d = eo3(prog(u, 0, 0.6)); dw, dh, th, gap = 128, 250, 24, 26
        x0 = 142; y0 = 880
        xs = [x0, x0 + dw + gap, x0 + 2 * (dw + gap) + 50, x0 + 3 * (dw + gap) + 50]
        fresh = prog(t, ts, ts + 0.6)
        for ch, x in zip(shown, xs):
            on = self.SEG[ch]
            for sname in "abcdefg":
                pth = self.seg_path(sname, x, y0, dw, dh, th)
                if sname in on:
                    hot = mixc(WHITE, AMBER, smooth(fresh)) if t >= ts else AMBER
                    fillp(fx, pth, hot, 0.9 * d, glow=0.9); ln(fx, pth, hot, 0.9 * d, 1.6, glow=0.5)
                else: fillp(fx, pth, WHITE, 0.05 * d)
        if int(t * 1.6) % 2 == 0 or t < ts:
            for yy in (y0 + dh * .3, y0 + dh * .7): dot(fx, x0 + 2 * dw + gap * 1.6 + 25, yy, 9, AMBER, 0.95 * d, 1.0)
        txt(fx, "AM", x0 + 3 * (dw + gap) + 50 + dw - 4, y0 + dh + 44, "mono", 30, AMBER, 0.9 * d, "r", glow=0.6)
        txt(fx, "ALARM 02:30 ●", x0, y0 + dh + 44, "mono", 22, WHITE, 0.55 * d)
        # minute ruler with a playhead that snaps from 15 to 30
        ry = 1300; ln(fx, seg(100, ry, 840, ry), WHITE, 0.5 * d, 1.8, glow=0)
        for i in range(0, 61):
            xx = lerp(100, 840, i / 60); big = i % 15 == 0
            ln(fx, seg(xx, ry, xx, ry + (26 if big else 12 if i % 5 == 0 else 6)), AMBER if big else WHITE, (0.9 if big else 0.4) * d, 2 if big else 1.2, glow=0.4 if big else 0)
            if big: txt(fx, str(i), xx, ry + 58, "mono", 20, WHITE, 0.6 * d, "c")
        pos = 15 + 15 * eelastic(prog(t, ts, ts + 0.6)) if t >= ts else 15 + (t - self.start) * 0.12
        px = lerp(100, 840, pos / 60)
        ln(fx, P([(px - 14, ry - 34), (px + 14, ry - 34), (px, ry - 6)], True), AMBER, 1.0 * d, 2.4, glow=1.0); fillp(fx, P([(px - 14, ry - 34), (px + 14, ry - 34), (px, ry - 6)], True), AMBER, 0.6 * d, glow=0.8)
        if 0 <= t - ts < 0.8:
            for i in range(3): ln(fx, rect(x0 - 10 - i * 14 * (t - ts) * 4, y0 - 10 - i * 14 * (t - ts) * 4, 4 * (dw + gap) + 70 + i * 28 * (t - ts) * 4, dh + 20 + i * 28 * (t - ts) * 4), AMBER, 0.4 * (1 - (t - ts) / 0.8) / (i + 1), 2, glow=1)

    def readout(self, fx, t, s, x, y):
        """terminal readout panel with blinking cursor"""
        w, h = 400, 92
        ln(fx, rect(x - w/2, y - 62, w, h), WHITE, 0.3, 1.6, glow=0)
        ln(fx, P([(x - w/2, y - 62), (x - w/2 + 18, y - 62)]), AMBER, 0.9, 3, glow=0.6)
        f = font("mono", 58)
        n = len(s) if self.mode != "115" else int(len(s) * prog(t - self.start, 0.9, 1.6))
        cur = "_" if int(t * 2.4) % 2 == 0 else " "
        if self.mode != "115" and s.startswith("02") and t - self.wt("two", li=self.lines[0]) < 0.12: cur = "_"
        txt(fx, s[:n] + cur, x, y, "mono", 58, AMBER, 0.95, "c", glow=0.8)
        txt(fx, "TERM://CLOCK0", x - w/2 + 8, y - 70, "mono", 14, WHITE, 0.35)

    def glass(self, fx, t, t0, gx, gy):
        ang = lerp(0, 72, eio(prog(t, t0 + 0.2, t0 + 2.1)))
        w0, w1, hh = 78, 62, 150
        pts = [(-w0, -hh), (w0, -hh), (w1, hh*0.9), (-w1, hh*0.9)]
        m = mat(gx, gy, ang, 1.0, 1.0)
        outline = xform(P(pts, True), m); inner = xform(P([(-w0+8, -hh+12), (w0-8, -hh+12), (w1-8, hh*0.9-8), (-w1+8, hh*0.9-8)], True), m)
        # liquid: world-horizontal level, clipped to the glass interior
        level = gy + hh*0.9 - 100 + 70*prog(ang, 0, 72) * 1.0
        fx.cm.save(); fx.cm.clipPath(inner, doAntiAlias=True)
        p = skia.Paint(AntiAlias=True); p.setColor4f(C4(AMBER, 0.28)); fx.cm.drawRect(skia.Rect.MakeLTRB(0, level, 1080, 2000), p)
        fx.cm.restore()
        fx.cg.save(); fx.cg.clipPath(inner, doAntiAlias=True)
        p = skia.Paint(AntiAlias=True); p.setColor4f(C4(AMBER, 0.25)); fx.cg.drawRect(skia.Rect.MakeLTRB(0, level, 1080, 2000), p)
        fx.cg.restore()
        ln(fx, outline, WHITE, 0.85, 2.6, glow=0.5); ln(fx, inner, WHITE, 0.3, 1.4, glow=0)
        ln(fx, seg(gx - 300, level, gx + 250, level), AMBER, 0.35, 1.2, glow=0)
        # drops spilling over the lip once tipped
        if ang > 25:
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); lip = (gx + w0*ca + hh*sa, gy + w0*sa - hh*ca)
            for i in range(6):
                dt = (t - t0 - 0.9 - i*0.17) % 1.0
                if dt < 0 or t < t0 + 0.9: continue
                dot(fx, lip[0] + 8 + i*5, lip[1] + 520*dt*dt + 6, 4 - 2*dt, AMBER, 0.9 * (1 - dt), 0.8)
    def tags(self, t):
        h, m, s = self.hands(t)
        return [("H", f"{h%360:06.2f}"), ("M", f"{m%360:06.2f}"), ("BAC", f"{0.08 + 0.01*math.sin(t):.3f}") if self.mode == "115" else ("DRIFT", f"{(t-self.start)*0.4:05.2f}")]

def build(start, end, words, variant=0): return ClockScene(start, end, words, variant)
