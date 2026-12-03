"""Paper post: stock texture + fibres (multiply), warm vignette, light animated grain, fade to paper."""
import cv2, numpy as np
from paper.plib import PAPER

class Post:
    def __init__(self, w, h):
        self.w, self.h = w, h; rng = np.random.default_rng(5)
        low = cv2.GaussianBlur(rng.normal(0, 1, (h // 4, w // 4)).astype(np.float32), (0, 0), 9); low = cv2.resize(low / (low.std() + 1e-6), (w, h))
        mid = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.4); mid /= (mid.std() + 1e-6)
        tex = 1.0 - 0.006 * low - 0.010 * mid
        fib = np.zeros((h, w), np.float32)
        for _ in range(int(900 * w * h / (1080 * 1920))):
            x, y = int(rng.integers(0, w)), int(rng.integers(0, h)); a = rng.uniform(0, 3.14); L = rng.uniform(6, 22)
            cv2.line(fib, (x, y), (int(x + L * np.cos(a)), int(y + L * np.sin(a))), float(rng.uniform(0.02, 0.06)), 1, cv2.LINE_AA)
        tex = tex - fib
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h * 0.5) / (h * 0.56)) ** 2)
        tex = tex * (1.0 - 0.13 * np.clip((r - 0.45) / 0.8, 0, 1) ** 1.5)
        self.tex = cv2.merge([np.clip(tex * 255, 0, 255).astype(np.uint8)] * 3)
        self.gp, self.gn = [], []
        for _ in range(6):
            g = rng.normal(0, 2.2, (h, w)).astype(np.float32)
            self.gp.append(cv2.merge([np.clip(g, 0, None).astype(np.uint8)] * 3)); self.gn.append(cv2.merge([np.clip(-g, 0, None).astype(np.uint8)] * 3))
        self.paper = np.full((h, w, 3), PAPER[::-1], np.uint8)

    def finish(self, img, frame, fade=1.0):
        img = cv2.multiply(img, self.tex, scale=1 / 255)
        i = (frame // 2) % len(self.gp)                        # grain on twos
        img = cv2.subtract(cv2.add(img, self.gp[i]), self.gn[(i + 3) % len(self.gn)])
        if fade < 0.999:
            f = max(fade, 0.0); img = cv2.addWeighted(img, f, cv2.multiply(self.paper, self.tex, scale=1 / 255), 1 - f, 0)
        return img
