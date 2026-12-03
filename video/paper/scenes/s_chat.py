"""Phone chat: a long message is typed and deleted, SEND? hovers. v1 voicemail waveform. v2 a short message folds into a paper plane."""
from paper.plib import *
MSG = ["i should have stopped at goodbye. instead i said every single thing i was ever mad about, plus a few things i made up",
       "i'm fine. i'm totally fine. (i'm mad.)", "take care of yourself. i mean it."]
IN = ["so that's it?", "we're done then.", "bye."]

class Chat(Scene):
    name = "chat"
    def setup(self):
        v = self.variant; self.label = ("chat.log", "voicemail", "sent")[v]; self.msg = MSG[v]
        self.t0 = self.start + 0.5
        self.t_del = self.end - 1.3 if v < 2 else self.end + 9
        self.t_type1 = self.t_del - 0.2 if v < 2 else self.end - 0.9
        if v == 2: self.t_send = self.wt("too", default=self.end - 0.6) + 0.1
    def phone(self, fx, t, px, py, pw, ph, d):
        body = rrect(px, py, pw, ph, 46); piece(fx, body, PAPERW, d, 2, 6.5, 1.3, shadow=(13, 15), mul=False, off=(0, 0))
        scr = rrect(px + 20, py + 22, pw - 40, ph - 44, 30); fill(fx, scr, (226, 218, 240), d, 0.8, 3, False); ink(fx, scr, INK, 0.5 * d, 2.5, 0.8, 4)
        fx.cm.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px + pw / 2 - 40, py + 34, 80, 12), 6, 6), paint(INK, 0.8 * d))
    def draw(self, fx, t):
        v = self.variant; px, py, pw, ph = 270, 800, 400, 690
        if v == 1: return self.voicemail(fx, t)
        d = eo3(prog(t, self.start, self.start + 0.6)); pop = 1.0
        fx.cm.save(); fx.cm.translate(px + pw / 2, py + ph + (1 - spr(t - self.start, 10, 5)) * 420); fx.cm.rotate(1.6 * math.sin(t * 1.3) + (1 - d) * 6); fx.cm.translate(-px - pw / 2, -py - ph)
        self.phone(fx, t, px, py, pw, ph, d)
        ptxt(fx, "‹ HIM", px + 44, py + 100, "mono", 22, INK, 0.9 * d); fx.cm.drawLine(px + 30, py + 118, px + pw - 30, py + 118, paint(INK, 0.3 * d, 2, fill=False))
        ta = self.start + 0.35 if v < 2 else self.start + 0.1; a = eo3(prog(t, ta, ta + 0.35))
        if a > 0:
            s = IN[v]; w = text_w("mono", 21, s) + 40
            piece(fx, rrect(px + 36, py + 136 + 14 * (1 - a), w, 50, 20), PAPERW, a, 5, 3.5, 0.8, shadow=(5, 6), mul=False, off=(0, 0)); ptxt(fx, s, px + 56, py + 170 + 14 * (1 - a), "mono", 21, INK, a)
        # three bouncing dots while 'he' types
        if t < self.t_del and (t - ta) > 0.2 and t < self.t0 + 0.7:
            for q in range(3): dot(fx, px + 70 + q * 22, py + 210 + 5 * math.sin(t * 10 - q), 6, INK, 0.7)
        n = len(self.msg)
        if t < self.t_del: k = int(n * eo3(prog(t, self.t0, self.t_type1))) if v < 2 else int(n * prog(t, self.t0 + 0.5, self.t_type1))
        else: k = int(n * (1 - eio(prog(t, self.t_del, self.t_del + 0.8))))
        s = self.msg[:k]; rows, cur = [], ""
        for wd in s.split(" "):
            if len(cur) + len(wd) + (1 if cur else 0) > 21: rows.append(cur); cur = wd
            else: cur = (cur + " " + wd) if cur else wd
        rows.append(cur); sent = v == 2 and t >= self.t_send
        if s and not (sent and t > self.t_send + 0.45):
            hgt = 30 * len(rows) + 28; by = py + 250; bx = px + pw - 36 - 310
            fx.cm.save()
            if sent:   # the bubble folds up and flies off as a paper plane
                kk = prog(t, self.t_send, self.t_send + 0.45); fx.cm.translate(310 * kk * 1.2, -380 * kk * kk); fx.cm.rotate(-25 * kk); fx.cm.scale(1 - 0.5 * kk, 1 - 0.3 * kk)
            piece(fx, rrect(bx, by, 310, hgt, 20), CORAL, 1, 8, 4.5, 1.0, shadow=(6, 7), mul=False, off=(0, 0))
            for i, r_ in enumerate(rows):
                last = i == len(rows) - 1 and not sent
                ptxt(fx, r_ + ("▌" if last and int(t * 3) % 2 == 0 else ""), bx + 18, by + 36 + 30 * i, "mono", 20, PAPERW, 1.0, clampsafe=False)
            fx.cm.restore()
        sx, sy = px + pw - 36 - 110, py + ph - 108; bob = 7 * math.sin(step12(t) * 4)
        fx.cm.drawPath(wob(rrect(px + 36, sy, pw - 72 - 124, 56, 28), 0.8, 9, fx.f), paint(INK, 0.45 * d, 2.4, fill=False))
        if not sent:
            pill = rrect(sx, sy, 110, 56, 28); piece(fx, pill, YELLOW, d, 10, 4.5, 1.0, shadow=(5, 6), mul=False, off=(0, 0))
            ptxt(fx, "SEND?", sx + 55, sy + 36, "mono", 21, INK, d, "c", clampsafe=False)
            ptxt(fx, "▼", sx + 55, sy - 16 + bob, "mono", 26, CORAL, 0.95 * d, "c", clampsafe=False)
        else:
            e = eo3(prog(t, self.t_send, self.t_send + 0.3)); piece(fx, rrect(sx, sy, 110, 56, 28), INK, 1, 11, 4, 0.8, shadow=None, mul=False, off=(0, 0)); ptxt(fx, "SENT", sx + 55, sy + 36, "mono", 21, PAPERW, 1, "c", clampsafe=False)
            ptxt(fx, "delivered", px + pw - 44, py + 250 + 30 * len(rows) + 56, "mono", 17, INK, 0.7 * e, "r", clampsafe=False)
        fx.cm.restore()
        if sent:
            burst(fx, sx + 55, sy + 28, self.t_send, t, 12, 60, 150, CORAL, 0.4, 5, 2)
            pk = prog(t, self.t_send + 0.3, self.t_send + 2.6)       # the folded message flies off as a paper plane along an arc with a dotted trail
            if 0 < pk < 1:
                def pos(q): return (lerp(520, 1000, q), lerp(1000, 760, q) - 260 * math.sin(q * math.pi) * (1 - q * 0.3))
                for q in range(14):
                    qq = max(pk - q * 0.03, 0); x_, y_ = pos(qq); dot(fx, x_ - 10, y_ + 6, 5 * (1 - q / 14), INK, 0.7 * (1 - q / 14))
                x_, y_ = pos(pk); xn, yn = pos(min(pk + 0.02, 1)); ang = math.degrees(math.atan2(yn - y_, xn - x_))
                fx.cm.save(); fx.cm.translate(x_, y_); fx.cm.rotate(ang); piece(fx, P([(40, 0), (-44, -26), (-20, 0), (-44, 26)], True), PAPERW, 1, 4, 3.5, 0.6, shadow=(6, 8), mul=False, off=(0, 0)); fx.cm.drawLine(-20, 0, 40, 0, paint(INK, 0.6, 2.5, fill=False)); fx.cm.restore()
    def voicemail(self, fx, t):
        px, py, pw, ph = 270, 800, 400, 690; u = t - self.start; d = eo3(prog(u, 0, 0.6))
        self.phone(fx, t, px, py, pw, ph, d)
        ptxt(fx, "VOICEMAIL", px + pw / 2, py + 108, "mono", 26, INK, d, "c", clampsafe=False); ptxt(fx, "HIM · 02:30 a.m.", px + pw / 2, py + 140, "mono", 17, INK, 0.6 * d, "c", clampsafe=False)
        n = 22; bx0 = px + 56; bw = (pw - 112) / n; cy = py + 350; t_del = self.end - 1.2; rec = prog(t, self.start + 0.4, t_del - 0.2)
        for i in range(n):
            vis = i / n < rec
            env = 0.35 + 0.65 * abs(noise1(i * 0.45, 5)); amp = 118 * env * (0.75 + 0.25 * math.sin(step12(t) * 9 + i)) if vis else 4
            if t > t_del: amp *= 1 - eio(prog(t, t_del + (n - i) * 0.02, t_del + (n - i) * 0.02 + 0.5))
            x = bx0 + i * bw + bw / 2
            fx.cm.drawLine(x, cy - max(amp, 3), x, cy + max(amp, 3), paint(CORAL if vis else INK, 1 if vis else 0.25, bw * 0.62, fill=False))
        ptxt(fx, f"0:{int(47 * min(rec, 1)):02d} / 0:47", px + pw / 2, cy + 190, "mono", 26, INK, 0.9 * d, "c", clampsafe=False)
        if t < t_del:
            piece(fx, circle(px + pw / 2, py + ph - 120, 42), CORAL, d, 14, 4.5, 1.0, shadow=(5, 6), mul=False, off=(0, 0))
            fx.cm.drawPath(P([(px + pw / 2 - 11, py + ph - 138), (px + pw / 2 - 11, py + ph - 102), (px + pw / 2 + 19, py + ph - 120)], True), paint(PAPERW))
        else:
            bob = 6 * math.sin(step12(t) * 4); e = prog(t, t_del, t_del + 0.9); pill = rrect(px + pw / 2 - 100, py + ph - 150 + bob, 200, 56, 28)
            piece(fx, pill, YELLOW, 1, 15, 4.5, 1.0, shadow=(5, 6), mul=False, off=(0, 0)); ptxt(fx, "DELETE?", px + pw / 2, py + ph - 112 + bob, "mono", 24, INK, 1, "c", clampsafe=False)
            ink(fx, trim(pill, 0, e), CORAL, 0.95, 6, 1.0, 16)
    def tags(self, t): return [("draft", f"{max(0, min(len(self.msg), int(len(self.msg) * prog(t, self.t0, self.end)))):03d}ch")]
def build(start, end, words, variant=0): return Chat(start, end, words, variant)
