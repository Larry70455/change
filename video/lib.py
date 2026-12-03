"""Shared drawing library: palette, easing, glowing line-art helpers, camera, layers, Scene base class."""
import math, random
from pathlib import Path
import numpy as np
import skia

HERE = Path(__file__).parent
W, H = 1080, 1920
AMBER = (255, 138, 42)      # #FF8A2A  the one accent
WHITE = (255, 255, 255)
BLUE = (58, 123, 255)       # #3A7BFF  reserved for the word "blue"
STAMP = (255, 90, 31)       # red-amber stamp
BG = (11, 11, 12)           # #0B0B0C
AC = (470, 1120)            # art centre (below the text block, inside the safe zone)
SAFE_R, SAFE_B = 940, 1540  # nothing right of x=940 or below y=1540 (TikTok UI)

# ---------------------------------------------------------------- maths
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lerp(a, b, u): return a + (b - a) * u
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def eo3(x): x = clamp(x); return 1 - (1 - x) ** 3
def ei3(x): x = clamp(x); return x ** 3
def eio(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x + 2) ** 3 / 2
def eback(x, s=1.9): x = clamp(x) - 1; return x*x*((s+1)*x + s) + 1
def eelastic(x):
    x = clamp(x)
    return x if x in (0, 1) else 2 ** (-9*x) * math.sin((x*9 - .75) * 2*math.pi/3) + 1
def mixc(c1, c2, u): return tuple(lerp(a, b, u) for a, b in zip(c1, c2))
def key(t, pts):
    """piecewise-linear keyframes [(t,v),...] with smoothstep easing between them"""
    if t <= pts[0][0]: return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t < t1: return lerp(v0, v1, smooth((t - t0) / (t1 - t0)))
    return pts[-1][1]

# ---------------------------------------------------------------- fonts
_FACES = {"sans": "ArchivoBlack-Regular.ttf", "mono": "static/JetBrainsMono-Medium.ttf",
          "serif": "static/CormorantGaramond-MediumItalic.ttf", "serifr": "static/CormorantGaramond-Medium.ttf"}
_tf, _fc = {}, {}
def font(face, size):
    k = (face, round(size, 1))
    if k not in _fc:
        if face not in _tf: _tf[face] = skia.Typeface.MakeFromFile(str(HERE / "fonts" / _FACES[face]))
        f = skia.Font(_tf[face], size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias)
        _fc[k] = f
    return _fc[k]

# ---------------------------------------------------------------- layers + camera
class Fx:
    """Two layers: `main` (crisp, full res) and `glow` (1/4 res, blurred later by post.py and added = bloom)."""
    def __init__(self, scale=1.0):
        self.s = scale
        self.sm = skia.Surface(int(W*scale), int(H*scale)); self.cm = self.sm.getCanvas()
        self.sg = skia.Surface(int(W*scale/4), int(H*scale/4)); self.cg = self.sg.getCanvas()
        self.log = None      # debug: list of text rects (set by verify)
        self.mute = set()    # layers to skip when verifying: 'art', 'text', 'hud'
        self.t = 0.0

    def begin(self, t):
        self.t = t
        for c, k in ((self.cm, self.s), (self.cg, self.s/4)):
            c.resetMatrix(); c.scale(k, k)
        self.cm.clear(skia.Color4f(BG[0]/255, BG[1]/255, BG[2]/255, 1)); self.cg.clear(skia.ColorTRANSPARENT)

    def cam(self, cx, cy, zoom=1.0, roll=0.0, dx=0.0, dy=0.0):
        for c in (self.cm, self.cg):
            c.save(); c.translate(cx+dx, cy+dy); c.rotate(roll); c.scale(zoom, zoom); c.translate(-cx, -cy)

    def pop(self):
        self.cm.restore(); self.cg.restore()

    def image(self):
        return self.sm.makeImageSnapshot().toarray(), self.sg.makeImageSnapshot().toarray()

def C4(c, a=1.0): return skia.Color4f(c[0]/255, c[1]/255, c[2]/255, clamp(a))

def _p(c, a, w=None, style="s"):
    p = skia.Paint(AntiAlias=True); p.setColor4f(C4(c, a))
    if style == "s":
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w or 2); p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p

def ln(fx, path, c=AMBER, a=1.0, w=3.0, glow=0.6, gw=2.4):
    """Stroke a path crisp on main and (optionally) fat+dim on the glow layer."""
    if a <= 0.01: return
    fx.cm.drawPath(path, _p(c, a, w))
    if glow > 0: fx.cg.drawPath(path, _p(c, a*glow, w*gw))

def fillp(fx, path, c=AMBER, a=0.2, glow=0.0):
    if a <= 0.005: return
    fx.cm.drawPath(path, _p(c, a, style="f"))
    if glow > 0: fx.cg.drawPath(path, _p(c, a*glow, style="f"))

def P(pts, close=False):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p

def seg(x1, y1, x2, y2): return P([(x1, y1), (x2, y2)])
def circle(cx, cy, r): p = skia.Path(); p.addCircle(cx, cy, r); return p
def rrect(x, y, w, h, r): p = skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r); return p
def rect(x, y, w, h): p = skia.Path(); p.addRect(skia.Rect.MakeXYWH(x, y, w, h)); return p
def arc(cx, cy, r, a0, a1, n=48):
    return P([(cx + r*math.cos(math.radians(a0 + (a1-a0)*i/n)), cy + r*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)])

def trim(path, f0, f1):
    """Portion f0..f1 (0..1) of a path's length - the 'draw-on' effect."""
    f0, f1 = clamp(f0), clamp(f1)
    if f1 <= f0: return skia.Path()
    pm = skia.PathMeasure(path, False); out = skia.Path()
    while True:
        L = pm.getLength()
        pm.getSegment(L*f0, L*f1, out, True)
        if not pm.nextContour(): break
    return out

def xform(path, m):
    q = skia.Path(path); q.transform(m); return q

def mat(tx=0, ty=0, rot=0, sx=1, sy=None, px=0, py=0):
    """rotate/scale about (px,py), then translate"""
    sy = sx if sy is None else sy
    m = skia.Matrix(); m.setTranslate(tx, ty)
    m.preTranslate(px, py); m.preRotate(rot); m.preScale(sx, sy); m.preTranslate(-px, -py)
    return m

def vgrad(fx, x, y, w, h, c, a_top, a_bot, glow=0.0):
    sh = skia.GradientShader.MakeLinear([(0, y), (0, y+h)], [C4(c, a_top), C4(c, a_bot)])
    p = skia.Paint(AntiAlias=True); p.setShader(sh)
    fx.cm.drawRect(skia.Rect.MakeXYWH(x, y, w, h), p)
    if glow:
        sh = skia.GradientShader.MakeLinear([(0, y), (0, y+h)], [C4(c, a_top*glow), C4(c, a_bot*glow)])
        q = skia.Paint(AntiAlias=True); q.setShader(sh); fx.cg.drawRect(skia.Rect.MakeXYWH(x, y, w, h), q)

def text_w(face, size, s): return font(face, size).measureText(s)

def txt(fx, s, x, y, face="mono", size=22, c=WHITE, a=0.45, align="l", glow=0.0, layer="hud", clampsafe=True):
    """Small label. Clamped into the safe zone."""
    if layer in fx.mute or a <= 0.01: return
    f = font(face, size); w = f.measureText(s)
    if align == "r": x -= w
    elif align == "c": x -= w/2
    if clampsafe:
        x = min(x, SAFE_R - 24 - w); y = min(y, SAFE_B - 40); x = max(x, 24)
    if fx.log is not None: fx.log.append((layer, s, x, y - size*0.8, x + w, y + size*0.2))
    fx.cm.drawString(s, x, y, f, _p(c, a, style="f"))
    if glow: fx.cg.drawString(s, x, y, f, _p(c, a*glow, style="f"))

def dot(fx, x, y, r, c=AMBER, a=1.0, glow=1.0):
    fx.cm.drawCircle(x, y, r, _p(c, a, style="f"))
    if glow: fx.cg.drawCircle(x, y, r*2.6, _p(c, a*glow, style="f"))

# ---------------------------------------------------------------- 3D helpers
def rot3(p, rx=0.0, ry=0.0, rz=0.0):
    x, y, z = p
    cy, sy = math.cos(ry), math.sin(ry); x, z = x*cy + z*sy, -x*sy + z*cy
    cx, sx = math.cos(rx), math.sin(rx); y, z = y*cx - z*sx, y*sx + z*cx
    cz, sz = math.cos(rz), math.sin(rz); x, y = x*cz - y*sz, x*sz + y*cz
    return (x, y, z)

def proj(p, cx=0.0, cy=0.0, f=1100.0):
    x, y, z = p; k = f / (f + z)
    return (cx + x*k, cy + y*k)

# ---------------------------------------------------------------- scene base
class Scene:
    """build(start, end, words, variant) -> Scene. `words` = this scene's words [{w,start,end,li}]."""
    name = "scene"
    def __init__(self, start, end, words, variant=0):
        self.start, self.end, self.words, self.variant = start, end, words, variant
        self.rng = random.Random(hash((self.name, variant, round(start, 2))) & 0xffff)
        self.lines = sorted({w["li"] for w in words})
        self.setup()

    def setup(self): pass
    def draw(self, fx, t): pass            # art, world space (camera applied)
    def front(self, fx, t): pass           # drawn over text (stamps, SEND?)
    def word_fx(self, li, wi, w, t): return None   # per-word kinetic override for the type engine
    def tags(self, t): return []           # small HUD readouts [(label, value)]
    label = ""

    # lookups ---------------------------------------------------------------
    def wt(self, text, nth=0, li=None, default=None):
        """onset time of the nth occurrence of a word (punctuation-insensitive)"""
        k = 0
        for w in self.words:
            if li is not None and w["li"] != li: continue
            if w["w"].lower().strip(",.:;!?") == text.lower():
                if k == nth: return w["start"]
                k += 1
        return self.start if default is None else default

    def line_t(self, li, end=False):
        ws = [w for w in self.words if w["li"] == li]
        return ws[-1]["end"] if end else ws[0]["start"]

    @property
    def dur(self): return self.end - self.start
    def u(self, t): return clamp((t - self.start) / max(self.dur, 1e-3))

def hud_scene(fx, t, sc, beat_n):
    """Per-scene HUD in the margins: crosshair at art centre, grid ticks, tiny labels, numeric readouts."""
    if "hud" in fx.mute: return
    x0, y0 = AC
    a = 0.22
    # crosshair
    for (ax, ay, bx, by) in ((x0-34, y0, x0-10, y0), (x0+10, y0, x0+34, y0), (x0, y0-34, x0, y0-10), (x0, y0+10, x0, y0+34)):
        ln(fx, seg(ax, ay, bx, by), WHITE, a, 1.4, glow=0)
    # corner brackets of the art field
    L, T, R, B = 70, 780, 880, 1500
    for cx, cy, sx, sy in ((L, T, 1, 1), (R, T, -1, 1), (L, B, 1, -1), (R, B, -1, -1)):
        ln(fx, P([(cx, cy + 34*sy), (cx, cy), (cx + 34*sx, cy)]), WHITE, 0.3, 1.6, glow=0)
    # scene readouts live in the header (never over the artwork)
    tags = [("SCN", sc.label or sc.name.upper()), ("T", f"{t:07.3f}s")] + sc.tags(t)
    for i, (k, v) in enumerate(tags[:6]):
        col, row = divmod(i, 2)
        txt(fx, f"{k} {v}", 70 if col == 0 else 880, 172 + row * 22, "mono", 15, WHITE, 0.34, "l" if col == 0 else "r") if col < 2 else None
        if col == 1: pass
    txt(fx, "+", L + 6, T + 62, "mono", 18, AMBER, 0.5)

def soft_clip_begin(fx, k=0.0, dim=1.0):
    """Open the art layer. k (0..1) cross-fades the layer's amber to blue (R/B swap: #FF8A2A -> #2A8AFF ~ #3A7BFF); dim scales brightness."""
    p = None
    if k > 0.002:
        r = (1 - k) * 1.0; b = k * 1.0
        mat20 = [r + 0, 0, b, 0, 0,    0, 1, 0, 0, 0,    b, 0, r, 0, 0,    0, 0, 0, 1, 0]
        if dim != 1.0:
            f = 1 - (1 - dim) * k
            mat20 = [mat20[0] * f, 0, mat20[2] * f, 0, 0, 0, f, 0, 0, 0, mat20[10] * f, 0, mat20[12] * f, 0, 0, 0, 0, 0, 1, 0]
        p = skia.Paint(); p.setColorFilter(skia.ColorFilters.Matrix(mat20))
    fx.cm.saveLayer(None, p); fx.cg.saveLayer(None, p)

def soft_clip_end(fx, x0=40, x1=900, y0=775, y1=1535, fade=46):
    """Fade the art out toward the edges of the art field so nothing hard-clips or spills into the type zone."""
    for cv in (fx.cm, fx.cg):
        for vertical in (True, False):
            lo, hi = (y0, y1) if vertical else (x0, x1)
            f = fade / (hi - lo); cols = [skia.Color4f(0, 0, 0, a) for a in (0, 1, 1, 0)]
            pts = [(0, lo), (0, hi)] if vertical else [(lo, 0), (hi, 0)]
            p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear(pts, cols, [0, f, 1 - f, 1])); p.setBlendMode(skia.BlendMode.kDstIn)
            cv.drawRect(skia.Rect.MakeLTRB(-50, -50, W + 50, H + 50), p)
        cv.restore()

# ---------------------------------------------------------------- reusable line-art
def draw_clock(fx, cx, cy, r, hour_deg, min_deg, a=1.0, tilt=(0.0, 0.0), sec_deg=None, hot=1.0, numerals=True, ticks=60):
    """Wireframe clock. Angles are clockwise from 12. tilt=(rx,ry) rotates the whole dial in 3D."""
    rx, ry = tilt
    def Q(x, y, z=0.0): return proj(rot3((x, y, z), rx, ry, 0), cx, cy)
    def ring(rr, z=0.0, n=72): return P([Q(rr*math.cos(2*math.pi*i/n), rr*math.sin(2*math.pi*i/n), z) for i in range(n+1)])
    ln(fx, ring(r), AMBER, a*0.95, 3.4, glow=0.7*hot); ln(fx, ring(r*0.94), WHITE, a*0.35, 1.5, glow=0)
    ln(fx, ring(r, 36), AMBER, a*0.35, 1.8, glow=0.3*hot)   # back rim for depth
    for i in range(ticks):
        ang = math.radians(i * 360/ticks - 90); major = i % (ticks//12) == 0
        r1 = r*(0.80 if major else 0.88); r2 = r*0.94
        ln(fx, P([Q(r1*math.cos(ang), r1*math.sin(ang)), Q(r2*math.cos(ang), r2*math.sin(ang))]),
           AMBER if major else WHITE, a*(0.9 if major else 0.38), 3 if major else 1.4, glow=0.4*hot if major else 0)
    if numerals:
        for n in (12, 3, 6, 9):
            ang = math.radians(n*30 - 90); x, y = Q(r*0.67*math.cos(ang), r*0.67*math.sin(ang))
            txt(fx, str(n), x, y + 9, "mono", 26, WHITE, a*0.6, "c", clampsafe=False)
    def hand(deg, L, wd, c, al):
        ang = math.radians(deg - 90); tip = Q(L*math.cos(ang), L*math.sin(ang), -8)
        tail = Q(-0.14*L*math.cos(ang), -0.14*L*math.sin(ang), -8)
        ln(fx, P([tail, tip]), c, al, wd, glow=0.8*hot)
        dot(fx, tip[0], tip[1], wd*0.9, c, al*0.9, glow=0.6*hot)
    hand(hour_deg, r*0.50, 7, WHITE, a*0.95)
    hand(min_deg, r*0.78, 4.5, AMBER, a)
    if sec_deg is not None: hand(sec_deg, r*0.84, 1.8, WHITE, a*0.5)
    ctr = Q(0, 0, -8); dot(fx, ctr[0], ctr[1], 9, AMBER, a, 0.8*hot)

def sparks(fx, x, y, t0, t, n=18, speed=520, life=0.7, seed=3, c=AMBER, w=2.6, gravity=380):
    """Burst of short glowing streaks radiating from (x,y) starting at t0."""
    age = t - t0
    if age < 0 or age > life: return
    rr = random.Random(seed)
    for _ in range(n):
        ang = rr.uniform(0, 2*math.pi); v = speed * rr.uniform(0.35, 1.0); l = rr.uniform(0.04, 0.1)
        def pos(a): return (x + v*math.cos(ang)*a, y + v*math.sin(ang)*a + gravity*a*a*0.5)
        p0, p1 = pos(max(age - l, 0)), pos(age)
        al = (1 - age/life) ** 1.4
        ln(fx, P([p0, p1]), mixc(AMBER, WHITE, 0.5 if rr.random() < .4 else 0) if c == AMBER else c, al, w, glow=1.0)

def noise1(x, seed=0):
    """cheap smooth value noise in [-1,1]"""
    i = math.floor(x); f = x - i
    def h(k): return math.sin((k + seed*17.13) * 127.1) * 43758.5453 % 1 * 2 - 1
    return lerp(h(i), h(i+1), smooth(f))

def rgrad(fx, cx, cy, r, c, a, glow=0.0, sy=1.0):
    """soft radial light (no hard edges); sy squashes it vertically"""
    for cv, k in ((fx.cm, 1.0), (fx.cg, glow)):
        if k <= 0: continue
        sh = skia.GradientShader.MakeRadial((cx, cy), r, [C4(c, a * k), C4(c, 0)])
        p = skia.Paint(AntiAlias=True); p.setShader(sh)
        cv.save(); cv.translate(cx, cy); cv.scale(1, sy); cv.translate(-cx, -cy)
        cv.drawCircle(cx, cy, r, p); cv.restore()
