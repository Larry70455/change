#!/usr/bin/env python3
"""Checks for the paper edition: safe zone (text rects), word-onset timing, blue audit."""
import sys, random
import numpy as np
import build_p as B
from paper.plib import *
R = B.Renderer(1.0); TL = R.tl; FPS = 30

def safe():
    bad = 0; n = 0
    for t in np.arange(1.0, 176.0, 1.7):
        fx = R.fx; fx.log = []; R.render(int(t * FPS), FPS); n += 1
        for layer, s, x0, y0, x1, y1 in fx.log:
            if layer in ("hud",) and x1 > 940: bad += 1; print("hud", s, x1)
            if x1 > SAFE_R or y1 > SAFE_B or x0 < 20: bad += 1; print("OUT", round(t, 1), layer, s, [round(v) for v in (x0, y0, x1, y1)])
    fx.log = None; print(f"safe zone: {bad} violations over {n} sampled frames")

def onset(n=12, seed=3):
    rnd = random.Random(seed); words = [(li, i) for li, L in TL.lines.items() for i in range(len(L.words))]
    fx = R.fx; ok = 0; offs = []
    for li, i in rnd.sample(words, n):
        L = TL.lines[li]; w = L.words[i]; t0 = w["start"]; sc = TL.scene_at(t0)
        fx.nopanel = True; fx.nocursor = True; fx.mute = {"art", "hud"}
        x0, y0, x1, y1 = [int(v) for v in L.rects[i]]; x0 = max(x0 - 6, 0); y0 = max(y0 - 6, 0)
        first = None
        for df in range(-6, 12):
            f = int(round(t0 * FPS)) + df; t = f / FPS
            fx.begin(t); a, b = TL.win[li]
            if a <= t <= b: L.draw(fx, t, 1.0, hook=sc.word_fx)
            img = fx.image(); reg = img[y0:int(y1) + 8, x0:int(x1) + 6].astype(int)
            if (np.abs(reg - np.array(PAPER[::-1])).sum(-1) > 60).mean() > 0.004: first = df; break
        fx.nopanel = False; fx.nocursor = False; fx.mute = set()
        off = None if first is None else first - (t0 * FPS - round(t0 * FPS)) ; offs.append(first)
        good = first is not None and abs(first) <= 2; ok += good
        print(f"  line {li:2d} '{w['w']}' onset {t0:7.3f}s -> first ink at {first:+d} frames {'ok' if good else 'MISS'}" if first is not None else f"  line {li} '{w['w']}' no ink found")
    print(f"onset: {ok}/{n} within +/-2 frames")

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("safe", "all"): safe()
    if what in ("onset", "all"):
        for sd in (2, 5): onset(12, sd)
