#!/usr/bin/env python3
"""render stills of the paper edition: python3 still_p.py [--preview] t1 t2 ..."""
import sys, cv2
import build_p as B
a = [x for x in sys.argv[1:] if not x.startswith("--")]; prev = "--preview" in sys.argv
R = B.Renderer(0.5 if prev else 1.0)
for t in map(float, a):
    img = R.render(int(round(t * 30)), 30); cv2.imwrite(f"out/pstill_{t:07.2f}.png", img); print(f"out/pstill_{t:07.2f}.png")
