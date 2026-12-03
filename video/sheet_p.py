#!/usr/bin/env python3
"""contact strip of scene mid-points: python3 sheet_p.py out.png k1 k2 ... [--frac=0.5]"""
import sys, cv2, numpy as np
import build_p as B
a = [x for x in sys.argv[1:] if not x.startswith("--")]; fr = 0.5
for x in sys.argv:
    if x.startswith("--frac="): fr = float(x[7:])
R = B.Renderer(0.5); ims = []
for k in map(int, a[1:]):
    s = R.tl.scenes[k]; t = s.start + fr * (s.end - s.start) if k else 8.0
    im = cv2.resize(R.render(int(t * 30), 30), (324, 576)); cv2.putText(im, f"#{k} {t:.1f}s", (6, 570), 0, 0.5, (0, 0, 255), 1); ims.append(im)
cv2.imwrite(a[0], np.hstack(ims))
