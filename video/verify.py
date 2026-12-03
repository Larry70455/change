#!/usr/bin/env python3
"""STEP 5 verification.  python3 verify.py contact | safe | onset | all"""
import math, random, sys, json
import cv2, numpy as np
import build
from lib import *

R = build.Renderer(1.0)
TL = R.tl; FPS = 30
OUT = build.ROOT / "out"; OUT.mkdir(exist_ok=True)
lines_out = []
def say(s): print(s, flush=True); lines_out.append(s)

def frame(t, mute=(), nocursor=False):
    R.fx.nocursor = nocursor; R.fx.mute = set(mute); img = R.render(int(round(t * FPS)), FPS); R.fx.mute = set(); return img

def luma(img): return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

def scene_probe_time(k):
    sc = TL.scenes[k]
    if not sc.lines: return 7.0
    L = TL.lines[sc.lines[-1]]
    return min(max(L.t1 - 0.05, sc.start + 0.6), sc.end - 0.2)

# ------------------------------------------------------------------ contact sheet
def contact():
    tiles = []
    for k, sc in enumerate(TL.scenes):
        t = scene_probe_time(k); img = frame(t)
        g = img.copy()
        cv2.line(g, (0, 1540), (1080, 1540), (60, 60, 255), 3); cv2.line(g, (940, 0), (940, 1920), (60, 60, 255), 3)
        g = cv2.resize(g, (270, 480), interpolation=cv2.INTER_AREA)
        cv2.putText(g, f"{k:02d} {sc.name} {sc.variant} t={t:.1f}", (6, 468), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (200, 200, 200), 1, cv2.LINE_AA)
        tiles.append(g)
    while len(tiles) % 8: tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]
    sheet = np.vstack(rows); cv2.imwrite(str(OUT / "contact_sheet.png"), sheet)
    for i, r in enumerate(rows): cv2.imwrite(str(OUT / f"contact_sheet_{i}.png"), r)
    say(f"contact sheet: {len(TL.scenes)} scenes -> {OUT/'contact_sheet.png'}  (red lines = TikTok safe zone: x=940, y=1540)")

# ------------------------------------------------------------------ safe zone + overlap
def in_transition(t): return any(-0.08 < t - sc.start < 0.36 for sc in TL.scenes[1:])
def falling(t):  # the first "over" of chorus 1/2 deliberately falls out of frame
    return any(sc.name == "heart" and sc.variant != 2 and sc.start < t < sc.end and 0 < t - sc.wt("over", li=sc.lines[0], default=1e9) < 2.2 for sc in TL.scenes)

def safe():
    bad_text, bad_hud, bad_art, overlap = [], [], [], []
    exempt = []
    n = 0
    ts = [i * 0.5 for i in range(1, 354)] + [scene_probe_time(k) for k in range(len(TL.scenes))]
    for t in ts:
        text = luma(frame(t, ("art", "hud"))); hud = luma(frame(t, ("art", "text"))); art = luma(frame(t, ("hud", "text")))
        n += 1
        for name, L, lst, thr in (("text", text, bad_text, 70), ("hud", hud, bad_hud, 70)):
            right = (L[:, 941:] > thr).sum(); bottom = (L[1541:, :] > thr).sum()
            if right > 15 or bottom > 15:
                if name == "text" and (in_transition(t) or falling(t)): exempt.append(round(t, 2))
                elif in_transition(t): exempt.append(round(t, 2))
                else: lst.append((round(t, 2), int(right), int(bottom)))
        # art may glow/spark but should not put *text*; report art right/bottom for information only
        tm = cv2.dilate((text > 90).astype(np.uint8), np.ones((9, 9), np.uint8)); am = (art > 90)
        ov = int((tm.astype(bool) & am).sum())
        ys, xs = np.where(text > 90)
        if ov > 400:
            if in_transition(t) or falling(t): exempt.append(round(t, 2))
            else: overlap.append((round(t, 2), ov))
    say(f"safe-zone check on {n} frames (every 0.5s + one per scene), text layer and HUD layer separately:")
    say(f"  text pixels in forbidden zone (x>940 or y>1540): {len(bad_text)} frames  {bad_text[:6]}")
    say(f"  HUD  pixels in forbidden zone: {len(bad_hud)} frames  {bad_hud[:6]}")
    say(f"  text/line-art overlap (>400px of bright art under text): {len(overlap)} frames  {overlap[:12]}")
    say(f"  (exempt by design: {sorted(set(exempt))} = beat-cut glitch/whip frames and the falling OVER)")
    return overlap

# ------------------------------------------------------------------ word onset
def onset(n=10, seed=2):
    orig = R.post.transition; R.post.transition = lambda img, *a, **k: img   # cuts/flicks displace pixels by design; measure the reveal itself
    rnd = random.Random(seed)
    words = [(li, wi) for li, l in enumerate(TIM) for wi in range(len(l["words"]))]
    sel = rnd.sample(words, n); ok = 0; rows = []
    for li, wi in sel:
        w = TIM[li]["words"][wi]; L = TL.lines[li]
        x0, y0, x1, y1 = L.rects[wi]
        f_exp = int(round(w["start"] * FPS)); first = None; base = None
        inks = {}
        saved = dict(TL.win); TL.win = {k: ((1e9, -1e9) if k != li else v) for k, v in saved.items()}
        for f in range(f_exp - 8, f_exp + 9):
            t = f / FPS; img = frame(t, ("art", "hud"), nocursor=True)
            cx, cy, z, roll, dx, dy = R.text_cam(t)
            m = np.array([[1, 0, 0], [0, 1, 0]], np.float32)
            c = math.cos(math.radians(roll)) * z; s = math.sin(math.radians(roll)) * z
            pts = []
            for (px, py) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                qx, qy = px - cx, py - cy; pts.append((cx + dx + c * qx - s * qy, cy + dy + s * qx + c * qy))
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            bx0, bx1, by0, by1 = int(min(xs)) - 4, int(max(xs)) + 4, int(min(ys)) - 4, int(max(ys)) + 4
            g = luma(img)[max(by0, 0):by1, max(bx0, 0):bx1]
            inks[f] = int((g > 70).sum())
        TL.win = saved
        base = inks[f_exp - 8]; inks = {f: v - base for f, v in inks.items()}
        final = max(inks.values()); thr = max(12, min(60, 0.1 * final))
        for f in sorted(inks):
            if inks[f] >= thr and (f - 1 not in inks or inks[f - 1] < thr): first = f; break
        d = None if first is None else first - f_exp
        good = d is not None and abs(d) <= 2; ok += good
        say(f"  line {li:2d} word {wi} {w['w']!r:12} onset {w['start']:.3f}s = frame {f_exp}   first visible frame {first}   delta {d}  {'OK' if good else 'FAIL'}")
    R.post.transition = orig
    say(f"onset spot-check (seed {seed}): {ok}/{n} within +/-2 frames   [beat-cut whip/glitch and key-word RGB flick disabled during measurement]")

def bluecheck():
    """'blue' (#3A7BFF) must be the only blue in the video: find blue-dominant pixels in frames where the word is not on screen."""
    tl = build.Timeline(); sing = []
    for li in build.BLUE_LINES:
        L = tl.lines[li]; t_on = L.words[L.blue_i]["start"]
        sing.append((t_on, tl.cuts[min(L.scene + 3, len(tl.cuts) - 1)] + 1.9))
    hits, onscreen = [], 0
    for i in range(0, 5310, 6):
        t = i / FPS; img = frame(t).astype(int)
        m = (img[..., 0] > img[..., 2] + 45) & (img[..., 0] > img[..., 1] + 25) & (img[..., 0] > 80)
        n = int(m.sum()); wordon = any(a - 0.1 <= t <= b for a, b in sing)
        if wordon: onscreen += 1
        elif n > 25: hits.append((round(t, 2), n))
    say(f"blue audit (every 6th frame, {5310//6} frames): stray blue-dominant pixels in {len(hits)} frames outside the blue-shift windows {hits[:8]}; the word itself is blue on {onscreen} sampled frames")

TIM = build.TIM
if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("contact", "all"): contact()
    if what in ("safe", "all"): safe()
    if what in ("blue", "all"): bluecheck()
    if what in ("onset", "all"):
        for sd in (2, 5, 9): onset(10, sd)
    (OUT / "verify_report.txt").write_text("\n".join(lines_out))
