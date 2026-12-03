"""Intro (0 .. first line): the title assembles; wireframe clock draws on; terminal boot readout."""
from lib import *

class Intro(Scene):
    name = "intro"; label = "TITLE"
    def draw(self, fx, t):
        u = t - self.start
        cx, cy, r = AC[0], 1080, 270
        d = eo3(prog(u, 0.6, 5.0))
        # clock face draws on, hands settle to 1:15 right before the first line
        a = smooth(prog(u, 0.3, 1.8))
        ring = circle(cx, cy, r)
        ln(fx, trim(ring, 0, d), AMBER, 0.95, 3.4, glow=0.7)
        ln(fx, trim(circle(cx, cy, r*0.94), 0.0, d), WHITE, 0.3, 1.4, glow=0)
        for i in range(60):
            if i / 60 > d: break
            ang = math.radians(i*6 - 90); maj = i % 5 == 0
            r1 = r*(0.80 if maj else 0.88)
            ln(fx, seg(cx + r1*math.cos(ang), cy + r1*math.sin(ang), cx + r*0.94*math.cos(ang), cy + r*0.94*math.sin(ang)),
               AMBER if maj else WHITE, 0.9 if maj else 0.35, 3 if maj else 1.3, glow=0.4 if maj else 0)
        sp = prog(u, 4.0, 9.8)
        hh = lerp(0, 37.5, eio(sp)) + 360*eo3(prog(u, 4.0, 9.0))
        mm = lerp(0, 90, eio(sp)) + 720*eo3(prog(u, 4.0, 9.0))
        for deg, L, wd, c in ((hh, r*0.5, 7, WHITE), (mm, r*0.78, 4.5, AMBER)):
            ang = math.radians(deg - 90)
            ln(fx, seg(cx, cy, cx + L*math.cos(ang), cy + L*math.sin(ang)), c, 0.95*a, wd, glow=0.8)
        dot(fx, cx, cy, 9, AMBER, a, 0.8)

    def front(self, fx, t):
        u = t - self.start
        # title (serif, centred in the text zone) fades up; mono sub-line types
        ta = smooth(prog(u, 1.2, 3.4)) * (1 - smooth(prog(t, self.end - 0.9, self.end - 0.2)))
        for s, y, size, face, c, al in (("Half", 380, 150, "serif", WHITE, 0.96), ("Past Two", 530, 150, "serif", AMBER, 1.0)):
            f = font(face, size); w = f.measureText(s)
            if "text" in fx.mute: continue
            p = skia.Paint(AntiAlias=True); p.setColor4f(C4(c, ta*al)); fx.cm.drawString(s, 470 - w/2, y, f, p)
            if c == AMBER:
                q = skia.Paint(AntiAlias=True); q.setColor4f(C4(c, ta*0.7)); q.setStyle(skia.Paint.kStrokeAndFill_Style); q.setStrokeWidth(5)
                fx.cg.drawString(s, 470 - w/2, y, f, q)
            if fx.log is not None: fx.log.append(("text", s, 470 - w/2, y - size*.8, 470 + w/2, y + size*.2))
        msg = "> boot --track 01 --clock 01:15"
        n = int(len(msg) * prog(u, 3.0, 6.0))
        txt(fx, msg[:n] + ("_" if int(t*2) % 2 == 0 else " "), 110, 640, "mono", 26, WHITE, 0.6 * (1 - smooth(prog(t, self.end - 0.9, self.end - 0.2))), layer="text")
    def tags(self, t): return [("CLK", f"{int(t*1000)%100000:05d}")]

def build(start, end, words, variant=0): return Intro(start, end, words, variant)
