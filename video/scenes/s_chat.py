"""Phone chat UI: a long message is typed then deleted, SEND? hovers. variant 2: short message gets sent."""
from lib import *

MSG = ["i should have stopped at goodbye. instead i said every single thing i was ever mad about, plus a few things i made up"
       , "i'm fine. i'm totally fine. (i'm mad.)", "take care of yourself. i mean it."]
IN = ["so that's it?", "we're done then.", "bye."]

class Chat(Scene):
    name = "chat"
    def setup(self):
        v = self.variant; self.label = "CHAT.LOG"; self.msg = MSG[v]
        self.t0 = self.start + 0.5
        self.t_del = self.end - 1.3 if v < 2 else self.end + 9
        self.t_type1 = self.t_del - 0.2 if v < 2 else self.end - 0.9
        if v == 2: self.t_send = self.wt("too", default=self.end - 0.6) + 0.1
    def draw(self, fx, t):
        v = self.variant; px, py, pw, ph = 280, 800, 380, 690
        if v == 1: return self.voicemail(fx, t)
        fx.cm.save(); fx.cg.save()
        if v == 1:
            for c in (fx.cm, fx.cg): c.translate(470, 1145); c.rotate(-6); c.translate(-470, -1145)
        d = eo3(prog(t, self.start, self.start + 0.7))
        ln(fx, rrect(px, py, pw, ph, 44), AMBER, 0.95 * d, 3.6, glow=0.8); ln(fx, rrect(px + 12, py + 12, pw - 24, ph - 24, 34), WHITE, 0.22 * d, 1.4, glow=0)
        ln(fx, rrect(px + pw / 2 - 40, py + 20, 80, 14, 7), WHITE, 0.4 * d, 1.5, glow=0)
        txt(fx, "02:30", px + 36, py + 62, "mono", 17, WHITE, 0.6 * d); txt(fx, "LTE ▮▮▮", px + pw - 30, py + 62, "mono", 15, WHITE, 0.4 * d, "r")
        ln(fx, seg(px + 12, py + 84, px + pw - 12, py + 84), WHITE, 0.25 * d, 1.2, glow=0)
        txt(fx, "‹ HIM", px + 34, py + 112, "mono", 20, WHITE, 0.7 * d)
        # incoming bubble
        ta = self.start + 0.35 if v < 2 else self.start + 0.1
        a = eo3(prog(t, ta, ta + 0.4))
        if a > 0:
            s = IN[v]; w = text_w("mono", 20, s) + 34
            ln(fx, rrect(px + 30, py + 136 + 14 * (1 - a), w, 44, 18), WHITE, 0.75 * a, 2, glow=0.2)
            txt(fx, s, px + 47, py + 166 + 14 * (1 - a), "mono", 20, WHITE, 0.9 * a)
        # composing area: outgoing draft bubble (amber), typed char-by-char, then deleted
        n = len(self.msg)
        if t < self.t_del: k = int(n * eo3(prog(t, self.t0, self.t_type1)) ** 1.0) if v < 2 else int(n * prog(t, self.t0 + 0.5, self.t_type1))
        else: k = int(n * (1 - eio(prog(t, self.t_del, self.t_del + 0.8))))
        s = self.msg[:k]
        # word-wrap to 21 chars
        rows, cur = [], ""
        for wd in s.split(" "):
            if len(cur) + len(wd) + (1 if cur else 0) > 21: rows.append(cur); cur = wd
            else: cur = (cur + " " + wd) if cur else wd
        rows.append(cur)
        sent = v == 2 and t >= self.t_send
        if s:
            hgt = 30 * len(rows) + 22; by = py + 400 + (0 if not sent else -10)
            bx = px + pw - 30 - 300
            ln(fx, rrect(bx, by, 300, hgt, 20), AMBER, 0.95 if not sent else 1.0, 2.6, glow=0.7)
            if sent: fillp(fx, rrect(bx, by, 300, hgt, 20), AMBER, 0.22, glow=0.5)
            for i, r_ in enumerate(rows):
                last = i == len(rows) - 1 and not sent
                txt(fx, r_ + ("▌" if last and int(t * 3) % 2 == 0 else ""), bx + 16, by + 31 + 30 * i, "mono", 20, WHITE, 0.95)
        # compose bar + SEND?
        ln(fx, rrect(px + 24, py + ph - 96, pw - 48 - 92, 52, 26), WHITE, 0.4 * d, 1.5, glow=0)
        sx, sy = px + pw - 24 - 78, py + ph - 96
        bob = 6 * math.sin(t * 4)
        if not sent:
            ring = 0.5 + 0.5 * math.sin(t * 5)
            ln(fx, rrect(sx, sy, 78, 52, 26), AMBER, 0.95 * d, 2.8, glow=0.7); ln(fx, rrect(sx - 6, sy - 6, 90, 64, 30), AMBER, 0.2 + 0.35 * ring, 1.4, glow=1.0)
            txt(fx, "SEND?", sx + 39, sy + 33, "mono", 19, AMBER, 1.0 * d, "c", glow=0.8)
            if k > 0 or v < 2:
                txt(fx, "▼", sx + 39, sy - 14 + bob, "mono", 20, AMBER, 0.9 * d, "c", glow=0.6)
        else:
            e = eo3(prog(t, self.t_send, self.t_send + 0.3))
            fillp(fx, rrect(sx, sy, 78, 52, 26), AMBER, 0.9, glow=0.9); txt(fx, "SENT", sx + 39, sy + 33, "mono", 19, BG, 1, "c")
            txt(fx, "DELIVERED", px + pw - 40, py + 400 + 30 * len(rows) + 56, "mono", 15, WHITE, 0.6 * e, "r")
            ln(fx, circle(sx + 39, sy + 26, 30 + 200 * (t - self.t_send)), AMBER, 0.6 * (1 - prog(t, self.t_send, self.t_send + 0.6)), 2, glow=1)
        fx.cm.restore(); fx.cg.restore()
    def voicemail(self, fx, t):
        """chorus 2: a voicemail waveform records itself, then DELETE? hovers and the wave collapses"""
        px, py, pw, ph = 280, 800, 380, 690; u = t - self.start; d = eo3(prog(u, 0, 0.7))
        fx.cm.save(); fx.cg.save()
        for c in (fx.cm, fx.cg): c.translate(470, 1145); c.rotate(-5); c.translate(-470, -1145)
        ln(fx, rrect(px, py, pw, ph, 44), AMBER, 0.95 * d, 3.6, glow=0.8); ln(fx, rrect(px + 12, py + 12, pw - 24, ph - 24, 34), WHITE, 0.22 * d, 1.4, glow=0)
        txt(fx, "VOICEMAIL", px + pw / 2, py + 84, "mono", 22, WHITE, 0.8 * d, "c"); txt(fx, "HIM  ·  02:30 AM", px + pw / 2, py + 114, "mono", 16, WHITE, 0.5 * d, "c")
        n = 30; bx0 = px + 38; bw = (pw - 76) / n; cy = py + 330
        t_del = self.end - 1.2; rec = prog(t, self.start + 0.4, t_del - 0.2)
        for i in range(n):
            vis = i / n < rec
            env = 0.35 + 0.65 * abs(noise1(i * 0.45, 5)) ; amp = 120 * env * (0.8 + 0.2 * math.sin(t * 9 + i)) if vis else 3
            if t > t_del: amp *= 1 - eio(prog(t, t_del + (n - i) * 0.015, t_del + (n - i) * 0.015 + 0.5))
            x = bx0 + i * bw + bw / 2; col = AMBER if vis else WHITE
            ln(fx, seg(x, cy - max(amp, 2), x, cy + max(amp, 2)), col, (0.95 if vis else 0.25) * d, bw * 0.55, glow=0.7 if vis else 0)
        ln(fx, seg(bx0, cy, bx0 + n * bw, cy), WHITE, 0.2 * d, 1.2, glow=0)
        sec = int(47 * min(rec, 1)); txt(fx, f"0:{sec:02d} / 0:47", px + pw / 2, cy + 190, "mono", 24, AMBER, 0.95 * d, "c", glow=0.5)
        ln(fx, seg(bx0 + rec * n * bw, cy - 150, bx0 + rec * n * bw, cy + 150), WHITE, 0.6 * d, 2, glow=0.5)
        if t < t_del:
            ln(fx, circle(px + pw / 2, py + ph - 130, 38), AMBER, 0.9 * d, 3, glow=0.6)
            ln(fx, P([(px + pw / 2 - 11, py + ph - 146), (px + pw / 2 - 11, py + ph - 114), (px + pw / 2 + 17, py + ph - 130)], True), AMBER, 0.9 * d, 3, glow=0.4)
        else:
            e = prog(t, t_del, t_del + 0.9); bob = 5 * math.sin(t * 4)
            pill = rrect(px + pw / 2 - 90, py + ph - 156 + bob, 180, 52, 26)
            ln(fx, pill, AMBER, 1.0, 2.8, glow=1.0); txt(fx, "DELETE?", px + pw / 2, py + ph - 122 + bob, "mono", 22, AMBER, 1.0, "c", glow=0.8)
            ln(fx, trim(pill, 0, e), STAMP, 0.95, 5, glow=1.0)
        fx.cm.restore(); fx.cg.restore()

    def tags(self, t): return [("DRAFT", f"{max(0, min(len(self.msg), int(len(self.msg) * prog(t, self.t0, self.end)))):03d}ch"), ("SEND", "ARMED")]

def build(start, end, words, variant=0): return Chat(start, end, words, variant)
