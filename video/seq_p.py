#!/usr/bin/env python3
"""time-lapse strip of one scene: python3 seq_p.py out.png scene_k n [--w=0.5] -> n frames across the scene"""
import sys, cv2, numpy as np
import build_p as B
a = [x for x in sys.argv[1:] if not x.startswith("--")]; out, k, n = a[0], int(a[1]), int(a[2])
R = B.Renderer(0.5); s = R.tl.scenes[k]; ims = []
t0 = s.start; t1 = min(s.end, s.start + float(next((x[4:] for x in sys.argv if x.startswith("--d=")), 99)))
for i in range(n):
    t = t0 + (t1 - t0) * (i + 0.5) / n
    im = R.render(int(t * 30), 30)[370:780]; im = cv2.resize(im, (360, 273)); cv2.putText(im, f"{t - s.start:.1f}", (6, 266), 0, 0.5, (0, 0, 255), 1); ims.append(im)
rows = [np.hstack(ims[i:i + 4]) for i in range(0, n, 4)]
cv2.imwrite(out, np.vstack([r if r.shape[1] == rows[0].shape[1] else np.hstack([r, np.zeros((273, rows[0].shape[1] - r.shape[1], 3), np.uint8)]) for r in rows]))
