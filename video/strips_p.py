#!/usr/bin/env python3
"""compact time-lapse rows, one per scene: python3 strips_p.py out.png k1 k2 ... [--n=8]"""
import sys, cv2, numpy as np
import build_p as B
a = [x for x in sys.argv[1:] if not x.startswith("--")]; n = int(next((x[4:] for x in sys.argv if x.startswith("--n=")), 8))
R = B.Renderer(0.5); rows = []
for k in map(int, a[1:]):
    s = R.tl.scenes[k]; ims = []
    for i in range(n):
        t = s.start + (s.end - s.start) * (i + 0.5) / n
        im = cv2.resize(R.render(int(t * 30), 30)[380:780], (210, 160)); cv2.putText(im, f"#{k} {t - s.start:.1f}", (4, 154), 0, 0.45, (0, 0, 255), 1); ims.append(im)
    rows.append(np.hstack(ims))
cv2.imwrite(a[0], np.vstack(rows))
