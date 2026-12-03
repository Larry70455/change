"""Door swinging shut (light slit narrows, slam) + a terminal scrolling a long speech."""
from lib import *

SPEECH = ["> cat speech.txt", "", "first i'll say i'm fine.", "then i'll say it's fine.", "then i'll list what you did,", "in order. with dates.",
          "there'll be a pause here.", "a long one. for effect.", "i rehearsed this in the car.", "i rehearsed this in the shower.",
          "i rehearsed it so many times", "i started to believe it.", "you'd stop me around line six,", "and i'd just keep going.",
          "because that's the thing about", "a speech: it never has to", "listen back.", "", "[EOF]  (you were already gone)"]

class Door(Scene):
    name = "door"; label = "DOOR 02"
    def setup(self):
        self.t_leave = self.wt("leave", default=self.start + 2.5)
        self.t_slam = self.t_leave + 0.55
        self.t_speech = self.wt("speech", default=self.start + 4.0)
    def draw(self, fx, t):
        u = t - self.start
        hx, top, bot, wd = 110, 820, 1420, 270     # hinge x, doorway top/bottom, leaf width
        d = eo3(prog(u, 0, 0.8))
        # opening angle: ajar until "leave", then swings shut
        th = lerp(62, 0, ei3(prog(t, self.t_leave - 0.9, self.t_slam))) if t < self.t_slam else 0.0
        th += 3 * math.exp(-(max(t - self.t_slam, 0)) * 6) * math.sin(max(t - self.t_slam, 0) * 40) if t >= self.t_slam else 0
        sh = 7 * math.exp(-(max(t - self.t_slam, 0)) * 7) * math.sin(max(t - self.t_slam, 0) * 55) if t >= self.t_slam else 0
        shake = sh
        fx.cm.save(); fx.cg.save()
        for c in (fx.cm, fx.cg): c.translate(shake, 0)
        # frame
        ln(fx, P([(hx - 22, bot), (hx - 22, top - 22), (hx + wd + 26, top - 22), (hx + wd + 26, bot)]), WHITE, 0.55 * d, 2.4, glow=0.2)
        ln(fx, P([(hx - 6, bot), (hx - 6, top), (hx + wd + 6, top), (hx + wd + 6, bot)]), AMBER, 0.9 * d, 3.2, glow=0.7)
        ln(fx, seg(hx - 60, bot, hx + wd + 80, bot), WHITE, 0.4 * d, 1.6, glow=0)
        r = math.radians(th); fe = hx + wd * math.cos(r); lean = 34 * math.sin(r)
        leaf = [(hx, top), (fe, top - lean), (fe, bot + lean * 0.6), (hx, bot)]
        gap = max(wd - (fe - hx), 0)
        # warm light spilling through the opening, shrinking as the door closes
        if gap > 2:
            op = P([(fe, top - lean), (hx + wd, top), (hx + wd, bot), (fe, bot + lean * 0.6)], True)
            fillp(fx, op, AMBER, 0.20 * d * min(1, gap / 120), glow=0.8)
            for i in range(7):
                yy = top + 60 + i * 80; ln(fx, seg(fe, yy, fe + 260 * min(1, gap / 100), yy + 50 + i * 24), AMBER, 0.20 * min(1, gap / 90), 1.4, glow=0.6)
        ln(fx, P(leaf, True), WHITE, 0.95 * d, 3.2, glow=0.5)
        # leaf panels + knob
        for (a0, a1, b0, b1) in ((0.12, 0.88, 0.07, 0.43), (0.12, 0.88, 0.50, 0.93)):
            def pt(u_, v_): return (lerp(hx, fe, u_), lerp(lerp(top, top - lean, u_), lerp(bot, bot + lean * 0.6, u_), v_))
            ln(fx, P([pt(a0, b0), pt(a1, b0), pt(a1, b1), pt(a0, b1)], True), WHITE, 0.3 * d, 1.5, glow=0)
        kx, ky = lerp(hx, fe, 0.86), lerp(lerp(top, top - lean, .86), lerp(bot, bot + lean * .6, .86), 0.52)
        dot(fx, kx, ky, 8, AMBER, d, 0.9)
        if t >= self.t_slam:
            sparks(fx, fe, (top + bot) / 2, self.t_slam, t, n=18, speed=380, life=0.6, seed=4, gravity=200)
            ln(fx, seg(hx + wd, top, hx + wd, bot), AMBER, 0.9 * (1 - prog(t, self.t_slam, self.t_slam + 0.5)), 5, glow=1.6)
        fx.cm.restore(); fx.cg.restore()
        # terminal with a long speech scrolling
        tx, ty, tw, th_ = 470, 820, 410, 600
        ln(fx, rect(tx, ty, tw, th_), WHITE, 0.4 * d, 1.6, glow=0); ln(fx, seg(tx, ty + 40, tx + tw, ty + 40), WHITE, 0.3 * d, 1.2, glow=0)
        for i, c in enumerate((AMBER, WHITE, WHITE)): dot(fx, tx + 22 + i * 20, ty + 20, 4, c, 0.7 * d, 0.2 if i == 0 else 0)
        txt(fx, "speech.txt — 80x24", tx + tw - 12, ty + 25, "mono", 14, WHITE, 0.4 * d, "r")
        # typing: slow at first, fast during "speech"
        cps = 14 + 90 * smooth(prog(t, self.t_speech - 0.3, self.t_speech + 0.5))
        typed = 0.0
        tt = self.start + 0.4
        if t > tt:
            e1 = min(t, self.t_speech - 0.3)
            typed = 14 * max(e1 - tt, 0) + (14 * 0.0)
            if t > self.t_speech - 0.3:
                x = t - (self.t_speech - 0.3); typed += 14 * x + 76 * (x - 0.8 + 0.8 * math.exp(-x / 0.8 * 0.0)) * 0 + 45 * x + 22 * min(x, 1.0) ** 2
        text = "\\n".join(SPEECH); nch = min(int(typed), len(text)); shown = text[:nch].split("\\n")
        rows = 17
        vis = shown[-rows:]
        for i, s in enumerate(vis):
            last = i == len(vis) - 1
            txt(fx, s + ("█" if last and int(t * 3) % 2 == 0 else ""), tx + 16, ty + 74 + i * 31, "mono", 18, AMBER if s.startswith(">") or s.startswith("[") else WHITE, 0.9, glow=0.3)
    def tags(self, t): return [("ANGLE", f"{max(0, lerp(62, 0, ei3(prog(t, self.t_leave - 0.9, self.t_slam)))):05.1f}"), ("LATCH", "CLOSED" if t >= self.t_slam else "OPEN")]

def build(start, end, words, variant=0): return Door(start, end, words, variant)
