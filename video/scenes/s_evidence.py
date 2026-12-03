"""Evidence-style form with a wireframe beach photograph; a red-amber KEEP stamp slams down on the last line."""
from lib import *

FIELDS = [(20, "ITEM", "PHOTOGRAPH (1)"), (20, "FOUND", "DRAWER, BOTTOM LEFT"), (21, "ACTION", "NOT TURNED DOWN"),
          (22, "SUBJECT", "BEACH, GOLDEN HOUR"), (22, "MOOD", "HAPPY"), (23, "LIGHT", "KEEP IN IT")]

class Evidence(Scene):
    name = "evidence"; label = "EXHIBIT 07"
    def setup(self):
        self.t_stamp = self.wt("light", default=self.end - 1.0) + 0.25
    def draw(self, fx, t):
        u = t - self.start; d = eo3(prog(u, 0, 0.9))
        x0, y0, w, h = 90, 800, 760, 680
        ln(fx, rect(x0, y0, w, h), WHITE, 0.6 * d, 2, glow=0.2); ln(fx, rect(x0 + 8, y0 + 8, w - 16, h - 16), WHITE, 0.2 * d, 1.2, glow=0)
        ln(fx, P([(x0, y0 + 64), (x0 + w, y0 + 64)]), AMBER, 0.8 * d, 2.4, glow=0.5)
        txt(fx, "EVIDENCE RECORD", x0 + 22, y0 + 44, "mono", 24, AMBER, 0.95 * d, glow=0.5)
        txt(fx, "CASE 0230-A", x0 + w - 20, y0 + 44, "mono", 20, WHITE, 0.6 * d, "r")
        for i in range(34): ln(fx, seg(x0 + 380 + i * 5.2, y0 + 12, x0 + 380 + i * 5.2, y0 + 12 + (14 if i % 3 else 22)), WHITE, 0.35 * d, 1.2, glow=0)
        # photo with tape
        px, py, pw, ph = x0 + 34, y0 + 108, 350, 300
        fx.cm.save(); fx.cg.save()
        for c in (fx.cm, fx.cg): c.translate(px + pw / 2, py + ph / 2); c.rotate(-2.5); c.translate(-(px + pw / 2), -(py + ph / 2))
        ln(fx, rect(px, py, pw, ph), WHITE, 0.85 * d, 2.2, glow=0.3); ln(fx, rect(px + 14, py + 14, pw - 28, ph - 28), AMBER, 0.55 * d, 1.6, glow=0.3)
        for (tx, ty) in ((px - 12, py - 10), (px + pw - 40, py + ph - 10)): ln(fx, rect(tx, ty, 52, 20), WHITE, 0.35 * d, 1.2, glow=0)
        ix, iy, iw, ih = px + 14, py + 14, pw - 28, ph - 28
        hz = iy + ih * 0.5; pb = eo3(prog(u, 0.6, 2.0))
        fx.cm.save(); fx.cg.save(); clip = rect(ix, iy, iw, ih)
        fx.cm.clipPath(clip); fx.cg.clipPath(clip)
        ln(fx, seg(ix, hz, ix + iw, hz), WHITE, 0.7 * pb, 1.6, glow=0.4)
        for r_ in (46, 62, 80): ln(fx, arc(ix + iw * 0.7, hz, r_, 180, 360, 24), AMBER, 0.7 * pb * (1 - (r_ - 46) / 60), 2, glow=0.9)
        for i in range(12):
            a = math.radians(190 + i * 13); ln(fx, seg(ix + iw * .7 + 96 * math.cos(a), hz + 96 * math.sin(a), ix + iw * .7 + 120 * math.cos(a), hz + 120 * math.sin(a)), AMBER, 0.4 * pb, 1.4, glow=0.4)
        for k in range(6):   # waves
            yy = hz + 16 + k * 17
            pts = [(ix + i * 8, yy + 3 * math.sin(i * 0.5 + t * 1.6 + k)) for i in range(int(iw / 8) + 1)]
            ln(fx, P(pts), WHITE, 0.45 * pb * (1 - k * 0.1), 1.5, glow=0.2)
        for k in range(4): ln(fx, seg(ix, iy + ih - 8 - k * 9, ix + iw, iy + ih - 30 - k * 9), WHITE, 0.2 * pb, 1.2, glow=0)   # sand
        fx.cm.restore(); fx.cg.restore()
        txt(fx, "EXH. A", px + 18, py + ph + 28, "mono", 16, WHITE, 0.6 * d)
        fx.cm.restore(); fx.cg.restore()
        # fields type in as each lyric line is sung
        ty = y0 + 118; fxx = x0 + 410
        for li, k, v in FIELDS:
            t_f = self.line_t(li) if li in self.lines else self.start
            n = int(len(v) * prog(t, t_f + 0.1, t_f + 0.1 + 0.05 * len(v)))
            if t < t_f: ty += 52; continue
            txt(fx, k + ":", fxx, ty, "mono", 17, WHITE, 0.5); txt(fx, v[:n] + ("_" if n < len(v) else ""), fxx, ty + 24, "mono", 22, AMBER if k == "LIGHT" else WHITE, 0.95, glow=0.3 if k == "LIGHT" else 0)
            ty += 56
        # disposition checkboxes
        by = y0 + 470
        txt(fx, "DISPOSITION", x0 + 34, by, "mono", 17, WHITE, 0.55 * d)
        for i, lab in enumerate(("KEEP", "BURN", "FRAME")):
            bx = x0 + 34 + i * 230; ln(fx, rect(bx, by + 18, 30, 30), WHITE, 0.6 * d, 1.8, glow=0); txt(fx, lab, bx + 42, by + 42, "mono", 22, WHITE, 0.85 * d)
            if i == 0 and t > self.t_stamp - 0.05:
                c = prog(t, self.t_stamp - 0.05, self.t_stamp + 0.3)
                ln(fx, trim(P([(bx + 5, by + 34), (bx + 13, by + 44), (bx + 28, by + 20)]), 0, c), AMBER, 1.0, 5, glow=1.0)
        ln(fx, seg(x0 + 34, y0 + 580, x0 + 330, y0 + 580), WHITE, 0.4 * d, 1.4, glow=0); txt(fx, "OFFICER: ______", x0 + 34, y0 + 606, "mono", 16, WHITE, 0.45 * d)
        txt(fx, f"LOGGED 02:30 AM   REF {int(t * 100) % 1000:03d}", x0 + w - 24, y0 + h - 18, "mono", 15, WHITE, 0.4 * d, "r")
    def front(self, fx, t):
        if t < self.t_stamp: return
        e = t - self.t_stamp; sc = 1 + 1.1 * max(0, 1 - e / 0.12) ** 2; a = clamp(e / 0.05)
        shake = 6 * math.exp(-e * 12) * math.sin(e * 70)
        cx, cy = 600 + shake, 1320 + shake * 0.6
        fx.cm.save(); fx.cg.save()
        for c in (fx.cm, fx.cg): c.translate(cx, cy); c.rotate(-12); c.scale(sc, sc)
        box = rrect(-215, -88, 430, 176, 10); box2 = rrect(-203, -76, 406, 152, 6)
        ln(fx, box, STAMP, 0.95 * a, 8, glow=0.9); ln(fx, box2, STAMP, 0.9 * a, 2.5, glow=0.5)
        f = font("sans", 130); w = f.measureText("KEEP")
        p = skia.Paint(AntiAlias=True); p.setColor4f(C4(STAMP, 0.97 * a)); fx.cm.drawString("KEEP", -w / 2, 46, f, p)
        q = skia.Paint(AntiAlias=True); q.setColor4f(C4(STAMP, 0.6 * a)); q.setStyle(skia.Paint.kStrokeAndFill_Style); q.setStrokeWidth(8); fx.cg.drawString("KEEP", -w / 2, 46, f, q)
        if fx.log is not None: fx.log.append(("art", "KEEP", cx - 215, cy - 88, cx + 215, cy + 88))
        fx.cm.restore(); fx.cg.restore()
        ln(fx, circle(cx, cy, 110 + 100 * prog(e, 0, 0.5)), STAMP, 0.5 * (1 - prog(e, 0, 0.5)), 3, glow=1.0)
    def tags(self, t): return [("FIELDS", f"{sum(1 for li, k, v in FIELDS if li in self.lines and t >= self.line_t(li)):02d}/06"), ("STATUS", "KEPT" if t >= self.t_stamp else "PENDING")]

def build(start, end, words, variant=0): return Evidence(start, end, words, variant)
