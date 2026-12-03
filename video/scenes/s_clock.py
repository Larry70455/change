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
            cx, cy, r = lerp(AC[0], 300, k), lerp(1040, 1010, k), lerp(285, 175, k)
            draw_clock(fx, cx, cy, r, h, m, a=lerp(1, 0.55, k), tilt=(0.0, 0.0), hot=1 - 0.4*k)
            self.readout(fx, t, "01:15 AM", 470, 1385)
            if k > 0: self.glass(fx, t, t2, 600, 1090)
        else:
            tilt = {"230a": (0.0, 0.0), "230b": (0.55, -0.45), "230c": (-0.2, 0.35)}[self.mode]
            tilt = (tilt[0] + 0.05*math.sin(t*0.6), tilt[1] + 0.06*math.sin(t*0.45))
            draw_clock(fx, AC[0], 1055, 305, h, m, tilt=tilt, hot=1.0 if self.mode != "230c" else 0.85)
            ts = self.wt("two", li=self.lines[0])
            if t > ts and t < ts + 0.8:
                for i in range(3):
                    ln(fx, circle(AC[0], 1055, 305 + (t - ts) * 420 + i*30), AMBER, 0.5 * (1 - (t - ts)/0.8) / (i+1), 2, glow=1)
            self.readout(fx, t, "02:30 AM" if t >= ts else "01:15 AM", 470, 1425)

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
