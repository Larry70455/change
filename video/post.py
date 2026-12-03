"""Post: bloom from the glow layer, vignette, animated film grain, beat-cut transitions (glitch / RGB split / whip)."""
import cv2
import numpy as np

class Post:
    def __init__(self, w, h):
        self.w, self.h = w, h
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w/2) / (w/2)) ** 2 + ((yy - h*0.48) / (h*0.55)) ** 2)
        v = 1.0 - 0.62 * np.clip((r - 0.35) / 0.85, 0, 1) ** 1.6          # soft vignette
        self.vig = cv2.merge([(v * 255).astype(np.uint8)] * 3)
        rng = np.random.default_rng(11); self.gp, self.gn = [], []
        for _ in range(8):                                               # subtle animated grain bank
            g = rng.normal(0, 3.4, (h, w)).astype(np.float32)
            self.gp.append(cv2.merge([np.clip(g, 0, None).astype(np.uint8)] * 3))
            self.gn.append(cv2.merge([np.clip(-g, 0, None).astype(np.uint8)] * 3))

    def bloom(self, img, glow):
        al = cv2.merge([glow[..., 3]] * 3)
        g = cv2.multiply(glow[..., :3], al, scale=1/255)     # toarray() is un-premultiplied
        b = cv2.addWeighted(cv2.GaussianBlur(g, (0, 0), 2.0), 1.35, cv2.GaussianBlur(g, (0, 0), 6.5), 1.25, 0)
        up = cv2.resize(b, (self.w, self.h), interpolation=cv2.INTER_LINEAR)
        return cv2.add(img, up)

    def transition(self, img, u, kind, k, frame):
        """u in [-1,1] around the cut (neg = before). k = strength."""
        env = (smooth01(u + 1) ** 2) if u < 0 else (1 - u) ** 2
        env *= k
        if env < 0.02: return img
        rng = np.random.default_rng(frame * 7 + 1)
        if kind == "whip":
            L = int(150 * env) | 1
            img = cv2.blur(img, (max(L, 3), 1))
            sh = float((-1 if u < 0 else 1) * 220 * env * (1 - abs(u)))
            img = cv2.warpAffine(img, np.float32([[1, 0, sh], [0, 1, 0]]), (self.w, self.h), borderMode=cv2.BORDER_REPLICATE)
        if kind in ("rgb", "glitch", "whip"):
            d = int((38 if kind == "rgb" else 16) * env)
            if d:   # warm ghost copies (amber / red) added on top: an RGB-split look that can never produce blue
                g1 = cv2.multiply(np.roll(img, -d, axis=1), (0.05, 0.38, 1.0, 0), scale=1.0)
                g2 = cv2.multiply(np.roll(img, d, axis=1), (0.05, 0.62, 0.9, 0), scale=1.0)
                img = cv2.addWeighted(cv2.add(img, g1), 0.85, g2, 0.55, 0)
        if kind == "glitch":
            h = self.h
            for _ in range(int(4 + 12 * env)):
                y = int(rng.integers(0, h - 10)); hh = int(rng.integers(6, 90)); dx = int(rng.integers(-130, 130) * env)
                img[y:y+hh] = np.roll(img[y:y+hh], dx, axis=1)
                if rng.random() < .3: img[y:y+hh] = cv2.add(img[y:y+hh], (6, 18, 40, 0))
        return img

    def finish(self, img, frame, fade=1.0):
        img = cv2.multiply(img, self.vig, scale=1/255)
        i = frame % len(self.gp)
        img = cv2.add(img, self.gp[i]); img = cv2.subtract(img, self.gn[(i + 3) % len(self.gn)])
        if fade < 0.999: img = cv2.convertScaleAbs(img, alpha=max(fade, 0))
        return img

def smooth01(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
