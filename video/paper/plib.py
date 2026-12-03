"""Paper & ink toolkit: risograph-style spot inks on cream stock, wobbling hand-cut shapes, hard offset shadows, halftone, hatching."""
import sys, math, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np
import skia
from lib import (W, H, AC, SAFE_R, SAFE_B, clamp, lerp, prog, smooth, eo3, ei3, eio, eback, eelastic, mixc, key, font, text_w,
                 C4, P, seg, circle, rrect, rect, arc, trim, xform, mat, noise1, Scene, rot3, proj)

PAPER = (246, 239, 224)     # cream stock
PAPERW = (253, 250, 243)    # white paper cut-outs
INK = (26, 26, 42)          # blue-black ink
CORAL = (236, 74, 52)       # spot ink 1: the accent
YELLOW = (250, 194, 58)     # spot ink 2
BLUE = (34, 78, 228)        # spot ink 3: reserved for the word "blue" (and the colour shift after it)
CX, CY = 470, 1150          # art centre

class PFx:
    """Single paper canvas. (cg is a dummy so the scene-level helpers that mirror drawing onto a glow layer stay harmless.)"""
    def __init__(self, scale=1.0):
        self.s = scale
        self.sm = skia.Surface(int(W * scale), int(H * scale)); self.cm = self.sm.getCanvas()
        self.sg = skia.Surface(8, 8); self.cg = self.sg.getCanvas()
        self.log = None; self.mute = set(); self.t = 0.0; self.f = 0; self.nocursor = False; self.nopanel = False
    def begin(self, t):
        self.t = t; self.f = int(t * 12 + 1e-6)          # inks "boil" at 12 fps
        self.cm.resetMatrix(); self.cm.scale(self.s, self.s); self.cm.clear(C4(PAPER))
        self.cg.resetMatrix()
    def cam(self, cx, cy, zoom=1.0, roll=0.0, dx=0.0, dy=0.0):
        self.cm.save(); self.cm.translate(cx + dx, cy + dy); self.cm.rotate(roll); self.cm.scale(zoom, zoom); self.cm.translate(-cx, -cy)
    def pop(self): self.cm.restore()
    def image(self): return np.ascontiguousarray(self.sm.makeImageSnapshot().toarray()[..., :3])

def _paint(c, a=1.0, w=None, fill=True, mul=False):
    p = skia.Paint(AntiAlias=True); p.setColor4f(C4(c, a))
    if not fill:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w or 3); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if mul: p.setBlendMode(skia.BlendMode.kMultiply)
    return p

# ------------------------------------------------------------ wobble
def sample(path, step=14):
    out = []; pm = skia.PathMeasure(path, False)
    while True:
        L = pm.getLength()
        if L > 0:
            n = max(2, int(L / step)); closed = pm.isClosed()
            pts = [pm.getPosTan(L * i / n)[0] for i in range(n + (0 if closed else 1))]
            out.append(([(p.x(), p.y()) for p in pts], closed))
        if not pm.nextContour(): break
    return out

def wob(path, amp=1.8, seed=0, f=0, step=14):
    """hand-drawn jitter of every point, re-rolled each boil frame f"""
    q = skia.Path()
    for pts, closed in sample(path, step):
        pp = [(x + amp * noise1(i * 0.55 + seed * 3.1, f * 2 + 1), y + amp * noise1(i * 0.55 + seed * 3.1 + 40, f * 2 + 2)) for i, (x, y) in enumerate(pts)]
        if len(pp) < 3: q.moveTo(*pp[0]); [q.lineTo(*z) for z in pp[1:]]; continue
        if closed:
            q.moveTo((pp[-1][0] + pp[0][0]) / 2, (pp[-1][1] + pp[0][1]) / 2)
            for i in range(len(pp)):
                a, b = pp[i], pp[(i + 1) % len(pp)]; q.quadTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            q.close()
        else:
            q.moveTo(*pp[0])
            for i in range(1, len(pp) - 1): q.quadTo(pp[i][0], pp[i][1], (pp[i][0] + pp[i + 1][0]) / 2, (pp[i][1] + pp[i + 1][1]) / 2)
            q.lineTo(*pp[-1])
    return q

# ------------------------------------------------------------ drawing primitives
def ink(fx, path, c=INK, a=1.0, w=5.0, amp=1.8, seed=0, step=14):
    """wobbling ink line"""
    if a <= 0.01: return
    fx.cm.drawPath(wob(path, amp, seed, fx.f, step) if amp else path, _paint(c, a, w, fill=False))

def fill(fx, path, c=CORAL, a=1.0, amp=1.4, seed=0, mul=True, off=(0, 0), step=14):
    """flat spot-ink fill; mul=True overprints (multiply) like riso"""
    if a <= 0.01: return
    q = wob(path, amp, seed, fx.f, step) if amp else path
    if off != (0, 0): q = xform(q, mat(off[0], off[1]))
    fx.cm.drawPath(q, _paint(c, a, mul=mul))

def piece(fx, path, c=CORAL, a=1.0, seed=0, w=5.0, amp=1.5, shadow=(9, 11), mul=False, off=(3, 3), outline=True, step=14):
    """a cut-paper piece: hard offset shadow, mis-registered colour fill, ink outline"""
    if a <= 0.01: return
    if shadow: fill(fx, xform(path, mat(*shadow)), INK, 0.16 * a, amp, seed, False)
    fill(fx, path, c, a, amp, seed, mul, off, step)
    if outline: ink(fx, path, INK, a, w, amp, seed, step)

def halftone(fx, clip, c, box, fn, spacing=15, rmax=6.5, ang=30, a=1.0, mul=True):
    """dots whose size follows fn(x,y)->0..1 inside `clip`; box=(x0,y0,x1,y1)"""
    x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; R = math.hypot(x1 - x0, y1 - y0) / 2
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); n = int(R / spacing) + 1
    cv = fx.cm; cv.save()
    if clip is not None: cv.clipPath(clip, skia.ClipOp.kIntersect, True)
    p = _paint(c, a, mul=mul)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            u, v = i * spacing, j * spacing; x = cx + u * ca - v * sa; y = cy + u * sa + v * ca
            if x < x0 - 8 or x > x1 + 8 or y < y0 - 8 or y > y1 + 8: continue
            r = rmax * clamp(fn(x, y))
            if r > 0.6: cv.drawCircle(x, y, r, p)
    cv.restore()

def hatch(fx, clip, box, c=INK, ang=45, gap=14, w=2.2, a=0.55, jitter=1.2):
    x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; R = math.hypot(x1 - x0, y1 - y0) / 2
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); cv = fx.cm; cv.save()
    if clip is not None: cv.clipPath(clip, skia.ClipOp.kIntersect, True)
    p = _paint(c, a, w, fill=False); k = int(R / gap) + 1
    for i in range(-k, k + 1):
        o = i * gap + jitter * noise1(i * .8, fx.f)
        cv.drawLine(cx - R * ca - o * sa, cy - R * sa + o * ca, cx + R * ca - o * sa, cy + R * sa + o * ca, p)
    cv.restore()

def dot(fx, x, y, r, c=INK, a=1.0, mul=False):
    fx.cm.drawCircle(x, y, r, _paint(c, a, mul=mul))

def ptxt(fx, s, x, y, face="mono", size=22, c=INK, a=0.6, align="l", layer="hud", clampsafe=True):
    if layer in fx.mute or a <= 0.01: return
    f = font(face, size); w = f.measureText(s)
    if align == "r": x -= w
    elif align == "c": x -= w / 2
    if clampsafe: x = min(x, SAFE_R - 24 - w); y = min(y, SAFE_B - 40); x = max(x, 24)
    if fx.log is not None: fx.log.append((layer, s, x, y - size * 0.8, x + w, y + size * 0.2))
    fx.cm.drawString(s, x, y, f, _paint(c, a))

def rot_about(cv_fn, fx, cx, cy, ang):
    fx.cm.save(); fx.cm.translate(cx, cy); fx.cm.rotate(ang); fx.cm.translate(-cx, -cy); cv_fn(); fx.cm.restore()

def burst(fx, x, y, t0, t, n=14, r0=40, r1=150, c=INK, life=0.5, w=5, seed=1, amp=1.0):
    """comic impact: radiating ticks that fly out then vanish (stepped to 12 fps)"""
    age = (int(t * 12) / 12) - t0
    if age < 0 or age > life: return
    rr = random.Random(seed); k = eo3(age / life)
    for i in range(n):
        a = 2 * math.pi * i / n + rr.uniform(-.12, .12); d0 = lerp(r0, r1, k * 0.55) * rr.uniform(.85, 1.1); d1 = lerp(r0, r1, k) * rr.uniform(.9, 1.15)
        ink(fx, seg(x + d0 * math.cos(a), y + d0 * math.sin(a), x + d1 * math.cos(a), y + d1 * math.sin(a)), c, 1 - k ** 2, w, amp=amp, seed=i)

def tape(fx, x, y, ang=-8, w=120, h=38, a=0.85):
    fx.cm.save(); fx.cm.translate(x, y); fx.cm.rotate(ang)
    fx.cm.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), _paint(YELLOW, a * 0.85, mul=True))
    for k in range(-3, 4):
        fx.cm.drawLine(-w / 2, -h / 2 + 1, -w / 2 + (k % 2) * 3, h / 2 - 1, _paint(INK, 0.0, 1, fill=False))
    fx.cm.restore()

def stamp(fx, s, cx, cy, ang=-8, c=CORAL, size=70, a=1.0, scale=1.0):
    if a <= 0.01: return
    f = font("sans", size); w = f.measureText(s); fx.cm.save(); fx.cm.translate(cx, cy); fx.cm.rotate(ang); fx.cm.scale(scale, scale)
    bx = rrect(-w / 2 - 28, -size * 0.86, w + 56, size * 1.32, 10)
    fx.cm.drawPath(wob(bx, 1.2, 3, fx.f), _paint(c, a, 9, fill=False, mul=True)); fx.cm.drawPath(wob(rrect(-w / 2 - 14, -size * 0.72, w + 28, size * 1.04, 6), 1.0, 4, fx.f), _paint(c, a, 3, fill=False, mul=True))
    fx.cm.drawString(s, -w / 2, size * 0.3, f, _paint(c, a, mul=True)); fx.cm.restore()
    if fx.log is not None: fx.log.append(("art", s, cx - w / 2, cy - size, cx + w / 2, cy + size * .5))

def soft_clip_begin(fx, k=0.0, dim=1.0):
    p = None
    if k > 0.002:
        f = 1 - (1 - dim) * k
        p = skia.Paint(); p.setColorFilter(skia.ColorFilters.Matrix([1 - k, 0, k, 0, 0,  0, 1, 0, 0, 0,  k, 0, 1 - k, 0, 0,  0, 0, 0, f, 0]))
    fx.cm.saveLayer(None, p)

def soft_clip_end(fx, x0=40, x1=900, y0=775, y1=1535, fade=40):
    cv = fx.cm
    for vertical in (True, False):
        lo, hi = (y0, y1) if vertical else (x0, x1); f = fade / (hi - lo)
        pts = [(0, lo), (0, hi)] if vertical else [(lo, 0), (hi, 0)]
        p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear(pts, [skia.Color4f(0, 0, 0, a) for a in (0, 1, 1, 0)], [0, f, 1 - f, 1])); p.setBlendMode(skia.BlendMode.kDstIn)
        cv.drawRect(skia.Rect.MakeLTRB(-50, -50, W + 50, H + 50), p)
    cv.restore()

def step12(t): return int(t * 12 + 1e-6) / 12.0     # time quantised to the boil rate (animate "on twos")

# ------------------------------------------------------------ shared shapes
def kite(cx, cy, deg, L, wd, tail=0.16):
    """tapered clock-hand polygon, pointing `deg` clockwise from 12"""
    pts = [(-wd / 2, 0), (0, -L), (wd / 2, 0), (0, L * tail)]
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
    return P([(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts], True)

def star_poly(cx, cy, r0, r1, n=10, rot=0.0):
    return P([(cx + (r1 if i % 2 == 0 else r0) * math.cos(rot + math.pi * i / n * 2 / 2 * 1.0 - math.pi / 2 + i * 0), cy + (r1 if i % 2 == 0 else r0) * math.sin(rot + math.pi * i / n - math.pi / 2)) for i in range(2 * n)] , True) if False else \
        P([(cx + (r1 if i % 2 == 0 else r0) * math.cos(rot + math.pi * i / n - math.pi / 2), cy + (r1 if i % 2 == 0 else r0) * math.sin(rot + math.pi * i / n - math.pi / 2)) for i in range(2 * n)], True)

def clock_face(fx, cx, cy, r, hh, mm, a=1.0, seed=0, ss=None, nums=True, col_min=None):
    """cut-paper wall clock. hh/mm = clockwise degrees from 12."""
    face = circle(cx, cy, r)
    piece(fx, face, PAPERW, a, seed, 6, 1.6, mul=False, off=(0, 0))
    ink(fx, circle(cx, cy, r * 0.9), INK, 0.25 * a, 2, 1.2, seed + 1)
    for i in range(60):
        ang = math.radians(i * 6 - 90); maj = i % 5 == 0
        r1 = r * (0.78 if maj else 0.85); r2 = r * 0.9
        fx.cm.drawPath(seg(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang), cx + r2 * math.cos(ang), cy + r2 * math.sin(ang)), _paint(INK, (0.9 if maj else 0.4) * a, 4 if maj else 2, fill=False))
    if nums:
        for n_ in (12, 3, 6, 9):
            ang = math.radians(n_ * 30 - 90)
            ptxt(fx, str(n_), cx + r * 0.63 * math.cos(ang), cy + r * 0.63 * math.sin(ang) + 11, "sans", 34, INK, 0.85 * a, "c", clampsafe=False)
    piece(fx, kite(cx, cy, hh, r * 0.5, 26), INK, a, seed + 2, 4, 0.8, shadow=(6, 7))
    piece(fx, kite(cx, cy, mm, r * 0.76, 20), col_min or CORAL, a, seed + 3, 4, 0.8, shadow=(6, 7), mul=False)
    if ss is not None: fx.cm.drawPath(kite(cx, cy, ss, r * 0.82, 4, 0.2), _paint(INK, 0.8 * a))
    dot(fx, cx, cy, 13, INK, a); dot(fx, cx, cy, 5, PAPERW, a)

def bubble(fx, x, y, w, h, tail=(0, 0), c=PAPERW, a=1.0, seed=0, r=26, ink_c=INK):
    """speech bubble with a tail pointing to (x+tail[0], y+h+tail[1])"""
    p = rrect(x, y, w, h, r); tx = x + w * 0.3
    t = P([(tx, y + h - 2), (x + tail[0], y + h + tail[1]), (tx + 40, y + h - 2)], True)
    u = skia.Op(p, t, skia.PathOp.kUnion_PathOp) or p
    piece(fx, u, c, a, seed, 4.5, 1.2, shadow=(7, 8), mul=False, off=(0, 0))
    return u
paint = _paint
