"""Kinetic type engine. One LineText per lyric line; words reveal at their vocal onset (timing.json)."""
import math
from lib import *

BOX_X0, BOX_X1 = 100, 860        # text column: right edge 870 < safe 940
BOX_CY, BOX_H = 470, 490        # text block sits in the upper third (y 160..720)

TREAT = {   # face, sizes to try (largest first), line-height, upper-case, wrap width
    "sans":    dict(face="sans",  sizes=range(112, 52, -4), lh=1.10, upper=True,  maxw=740),
    "block3d": dict(face="sans",  sizes=range(136, 60, -4), lh=1.22, upper=True,  maxw=720),
    "mono":    dict(face="mono",  sizes=range(58, 28, -2),  lh=1.55, upper=False, maxw=740),
    "serif":   dict(face="serif", sizes=range(124, 50, -4), lh=1.12, upper=False, maxw=740),
}

def norm(w): return w.lower().strip(",.:;!?\"'“”")

def _rows(widths, space, maxw):
    rows, cur, x = [], [], 0.0
    for i, w in enumerate(widths):
        add = w if not cur else space + w
        if cur and x + add > maxw: rows.append(cur); cur, x = [i], w
        else: cur.append(i); x += add
    if cur: rows.append(cur)
    return rows

class LineText:
    def __init__(self, line, li, treat="sans", key=None, overrides=None, blue=None, blue_dim=False):
        self.line, self.li, self.treat = line, li, treat
        self.words = line["words"]
        self.key = key            # (word, nth) or word
        self.over = overrides or {}   # word index -> treatment name for that word
        self.blue, self.blue_dim = blue, blue_dim
        self.key_i = self._find(self.key) if key else None
        self.blue_i = self._find(blue) if blue else None
        self._layout()
        self.t0 = self.words[0]["start"]; self.t1 = self.words[-1]["end"]

    def _find(self, spec):
        word, nth = (spec, 0) if isinstance(spec, str) else spec
        k = 0
        for i, w in enumerate(self.words):
            if norm(w["w"]) == word:
                if k == nth: return i
                k += 1
        return None

    def _tok(self, i):
        tr = TREAT[self.over.get(i, self.treat)]
        s = self.words[i]["w"]
        return s.upper() if tr["upper"] else s

    def _layout(self):
        T = TREAT[self.treat]
        n = len(self.words)
        for size in T["sizes"]:
            fonts = [font(TREAT[self.over.get(i, self.treat)]["face"], size) for i in range(n)]
            toks = [self._tok(i) for i in range(n)]
            widths = [fonts[i].measureText(toks[i]) for i in range(n)]
            space = max(max(f.measureText(" ") for f in fonts), size * 0.26) * (1.0 if self.treat != "block3d" else 1.3)
            if self.over: space = max(space, size * 0.34)
            maxw = T["maxw"] - (50 if self.treat == "mono" else 0)
            rows = _rows(widths, space, maxw)
            # balance: shrink the wrap width while the row count stays the same
            for mw in range(int(maxw), 200, -12):
                r2 = _rows(widths, space, mw)
                if len(r2) != len(rows): break
                rows = r2
            if len(rows) * size * T["lh"] <= BOX_H: break
        self.size, self.fonts, self.toks, self.widths = size, fonts, toks, widths
        total = len(rows) * size * T["lh"]; top = BOX_CY - total / 2
        self.items = [None] * n
        cx = (BOX_X0 + BOX_X1) / 2 + (0 if self.treat != "block3d" else -14)
        for r, idxs in enumerate(rows):
            rw = sum(widths[i] for i in idxs) + space * (len(idxs) - 1)
            x = BOX_X0 + 56 if self.treat == "mono" else cx - rw / 2
            y = top + r * size * T["lh"] + size * 0.88
            for i in idxs:
                self.items[i] = dict(x=x, y=y, w=widths[i], row=r)
                x += widths[i] + space
        self.nrows = len(rows)
        self.rows = rows
        self.rects = [(it["x"], it["y"] - size * .8, it["x"] + it["w"], it["y"] + size * .2) for it in self.items]

    # ------------------------------------------------------------ drawing
    def color(self, i, age, dur):
        """(rgb, alpha, glow) for word i at `age` seconds after its onset."""
        w = self.words[i]
        if i == self.blue_i:
            hold, span = self.blue_timing(dur)
            u = smooth((age - hold) / span)
            base = BLUE if not self.blue_dim else mixc(BG, BLUE, 0.62)
            return mixc(base, AMBER, u), 1.0, 0.95 * (0.55 if self.blue_dim else 1.0) * (1 - 0.3*u)
        if i == self.key_i: return AMBER, 1.0, 1.0
        a = lerp(1.0, 0.82, smooth((age - dur) / 0.6))
        c = mixc(WHITE, (225, 225, 228), smooth(age / 0.4))
        return c, a, 0.30 * math.exp(-age * 6.0)

    def blue_timing(self, dur):
        """seconds blue is held (from onset), and the length of the blue -> amber cross-fade"""
        return (dur + (0.5 if self.blue_dim else 0.9), 0.9 if self.blue_dim else 1.4)

    def draw(self, fx, t, fade=1.0, hook=None, bar=0.0):
        if "text" in fx.mute or fade <= 0.003: return
        lastvis = -1
        for i, w in enumerate(self.words):
            age = t - w["start"]
            if age >= 0: lastvis = i
        for i, w in enumerate(self.words):
            age = t - w["start"]
            if age < 0: continue
            it = self.items[i]; tr = self.over.get(i, self.treat); size = self.size
            dur = max(w["end"] - w["start"], 0.12)
            col, a, gl = self.color(i, age, dur)
            ai = clamp(age / (0.05 if tr != "serif" else 0.09))
            pop = 1 - eo3(age / (0.17 if tr != "serif" else 0.5))
            sc = 1 + (0.30 if tr in ("sans", "block3d") else 0.06 if tr == "mono" else 0.0) * pop
            dy = -(0.10 * size if tr != "serif" else 0.16 * size) * pop
            dx, rot, am = 0.0, 0.0, 1.0
            if hook:
                h = hook(self.li, i, w, t)
                if h: dx, dy2, rot, am, sc2 = h.get("dx", 0), h.get("dy", 0), h.get("rot", 0), h.get("a", 1), h.get("s", 1); dy += dy2; sc *= sc2
            a = a * ai * fade * am
            if a <= 0.004: continue
            s = self.toks[i]; f = self.fonts[i]
            if tr == "mono":   # typed in over ~0.12s
                nch = max(1, math.ceil(len(s) * clamp(age / 0.12)))
                s = s[:nch]
            cx = it["x"] + it["w"] / 2 + dx; cy = it["y"] - size * 0.3 + dy
            if fx.log is not None:
                fx.log.append(("text", self.words[i]["w"], it["x"], it["y"] - size*.8, it["x"] + it["w"], it["y"] + size*.2))
            for cv, glow in ((fx.cm, False), (fx.cg, True)):
                ga = gl * a * (1.0 if tr != "serif" else 0.8)
                if glow and ga < 0.03: continue
                cv.save(); cv.translate(cx, cy); cv.rotate(rot); cv.scale(sc, sc)
                if tr == "block3d" and not glow: self._block(cv, s, f, it["w"], size, col, a, t, i)
                else:
                    pp = skia.Paint(AntiAlias=True); pp.setColor4f(C4(col, ga if glow else a))
                    if glow:   # fatter halo: draw text + stroke
                        pp.setStyle(skia.Paint.kStrokeAndFill_Style); pp.setStrokeWidth(size * 0.05)
                    cv.drawString(s, -it["w"] / 2, size * 0.3, f, pp)
                cv.restore()
        if TREAT[self.treat] is TREAT["mono"] and lastvis >= 0 and "text" not in fx.mute and not getattr(fx, "nocursor", False):
            self._cursor(fx, t, lastvis, fade)

    def _block(self, cv, s, f, w, size, col, a, t, i):
        """Extruded 3D block letters: stacked dark-amber slices + lit face + bevel stroke."""
        n = max(10, int(size * 0.13)); sk = 0.05 * math.sin(t * 0.8 + i)
        cv.skew(sk, 0)
        for k in range(n, 0, -1):
            u = k / n
            pp = skia.Paint(AntiAlias=True); pp.setColor4f(C4(mixc((150, 78, 22), (60, 30, 8), u), a))
            cv.drawString(s, -w / 2 + k * 0.55, size * 0.3 + k * 0.85, f, pp)
        face = skia.Paint(AntiAlias=True); face.setColor4f(C4(col if col != WHITE else (250, 246, 238), a))
        cv.drawString(s, -w / 2, size * 0.3, f, face)
        bev = skia.Paint(AntiAlias=True); bev.setStyle(skia.Paint.kStroke_Style); bev.setStrokeWidth(max(2.0, size * 0.025))
        bev.setColor4f(C4(mixc(col, WHITE, 0.55), a * 0.9)); bev.setStrokeJoin(skia.Paint.kRound_Join)
        cv.save(); cv.translate(-1.2, -1.2); cv.drawString(s, -w / 2, size * 0.3, f, bev); cv.restore()
        sh = skia.Paint(AntiAlias=True); sh.setStyle(skia.Paint.kStroke_Style); sh.setStrokeWidth(1.4)
        sh.setColor4f(C4((40, 20, 6), a * 0.8)); cv.drawString(s, -w / 2 + 1, size * 0.3 + 1, f, sh)

    def _cursor(self, fx, t, i, fade):
        it = self.items[i]; w = self.words[i]; age = t - w["start"]
        on = age < 0.35 or int(t * 2.4) % 2 == 0
        if not on: return
        x = it["x"] + it["w"] + self.size * 0.15; y = it["y"] - self.size * 0.82
        if i + 1 < len(self.words) and self.items[i + 1]["row"] != it["row"]:
            pass   # cursor stays at end of the row of the last revealed word
        r = skia.Rect.MakeXYWH(x, y, self.size * 0.55, self.size * 0.95)
        fx.cm.drawRect(r, _pp(AMBER, 0.95 * fade)); fx.cg.drawRect(r, _pp(AMBER, 0.8 * fade))
        # prompt on the first row
        if fx.log is not None: fx.log.append(("text", "cursor", x, y, x + self.size * .55, y + self.size * .95))

    def draw_prompt(self, fx, fade):
        if self.treat != "mono": return
        for r, idxs in enumerate(self.rows):
            if self.words[idxs[0]]["start"] > fx.t: continue
            f = font("mono", self.size)
            txt(fx, ">" if r == 0 else " ", BOX_X0 + 6, self.items[idxs[0]]["y"], "mono", self.size, AMBER, 0.8 * fade, layer="text", clampsafe=False)

def _pp(c, a):
    p = skia.Paint(AntiAlias=True); p.setColor4f(C4(c, a)); return p
