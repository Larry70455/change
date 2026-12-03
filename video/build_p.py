#!/usr/bin/env python3
"""PAPER & INK edition. Assemble the timeline from timing.json + beats.json, render frames to PNG, mux with ffmpeg.

  python3 build.py --section full            # 1080x1920 @30fps
  python3 build.py --section chorus1 --preview   # 540x960 @15fps
  python3 build.py --cut60                   # the 60s TikTok cut
"""
import argparse, bisect, importlib, json, math, os, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np
from lib import *
from paper import ptypo as typo, ppost as post
from paper.plib import *
from paper.plib import PFx, _paint

ROOT = Path(__file__).parent
MP3 = ROOT.parent / "audio" / "Half_Past_Two.mp3"
DURATION = 177.0
HOLD_END = 174.7          # final line holds ~2s after the last word, then the picture fades out by DURATION

TIM = json.loads((ROOT / "timing.json").read_text())
BEATS = json.loads((ROOT / "beats.json").read_text())

# key word that glows amber on each line: word or (word, nth occurrence)
KEY = {0: "quarter", 1: "drunk", 2: "spark", 3: "growing", 4: "back", 5: "match", 6: "right", 7: "nights",
       8: "two", 9: "hate", 10: "run", 11: "miracles", 12: "goodbye", 13: "need", 14: "truth", 15: ("over", 1),
       16: "leave", 17: "speech", 18: "phone", 19: "live", 20: "picture", 21: "time", 22: "beach", 23: "light",
       32: "laughs", 33: ("you", 1), 34: "wrong", 35: "love",
       36: "two", 37: "song", 38: "run", 39: "miracles", 40: "goodbye", 41: "different", 42: "truth", 43: ("over", 1),
       44: "two", 45: "new", 46: "good", 47: "over"}
for a, b in ((8, 24), (9, 25), (10, 26), (11, 27), (12, 28), (13, 29), (14, 30), (15, 31)): KEY[b] = KEY[a]
BLUE_LINES = {8: False, 24: False, 36: True}      # line -> dim?   ("blue" is the only blue in the video)
JUKE = {7: "block3d", 8: "block3d", 9: "block3d"}   # "song or two" in 3D block letters

# (module, variant, lines, treatment-or-{line:treatment}, per-line word overrides)
SCENES = [
    ("s_intro", 0, [], "serif", {}),
    ("s_clock", "115", [0, 1], "mono", {}),
    ("s_vinyl", 0, [2, 3], "sans", {}),
    ("s_match", 0, [4, 5], "serif", {}),
    ("s_skyline", 0, [6, 7], "sans", {}),
    ("s_clock", "230a", [8], "sans", {}),                       # chorus 1
    ("s_jukebox", 0, [9], "sans", {9: JUKE}),
    ("s_highway", 0, [10], "mono", {}),
    ("s_hands", 0, [11], "serif", {}),
    ("s_chat", 0, [12, 13], "sans", {}),
    ("s_clink", 0, [14], "mono", {}),
    ("s_heart", 0, [15], "block3d", {}),
    ("s_door", 0, [16, 17], "sans", {}),                        # verse 2
    ("s_drop", 0, [18, 19], "mono", {}),
    ("s_evidence", 0, [20, 21, 22, 23], "serif", {}),
    ("s_clock", "230b", [24], "mono", {}),                      # chorus 2: same scenes, new angle + type
    ("s_jukebox", 1, [25], "serif", {25: JUKE}),
    ("s_highway", 1, [26], "sans", {}),
    ("s_hands", 1, [27], "sans", {}),
    ("s_chat", 1, [28, 29], "mono", {}),
    ("s_clink", 1, [30], "serif", {}),
    ("s_heart", 1, [31], "sans", {}),
    ("s_hall", 0, [32, 33, 34, 35], "serif", {}),               # bridge
    ("s_clock", "230c", [36], "serif", {}),                     # final chorus
    ("s_vinyl", 1, [37], "mono", {}),
    ("s_highway", 2, [38], "serif", {}),
    ("s_hands", 2, [39], "block3d", {}),
    ("s_chat", 2, [40], "sans", {}),
    ("s_skyline", 1, [41], "serif", {}),
    ("s_clink", 2, [42], "mono", {}),
    ("s_heart", 2, [43], "block3d", {}),
    ("s_outro", 0, [44, 45, 46, 47], {44: "sans", 45: "sans", 46: "sans", 47: "serif"}, {}),  # outro
]
SECTION_FIRST = {"verse1": 0, "chorus1": 5, "verse2": 12, "chorus2": 15, "bridge": 22, "final": 23}

KINDS = ["glitch", "whip", "rgb", "whip", "glitch", "rgb"]

def nearest_beat(t):
    b = np.array(BEATS["beats"]); return float(b[np.argmin(abs(b - t))])

def is_down(t): return min(abs(np.array(BEATS["downbeats"]) - t)) < 0.06

class Timeline:
    def __init__(self):
        self.lines = {}
        for li, l in enumerate(TIM):
            for w in l["words"]: w["li"] = li
        first = lambda li: TIM[li]["words"][0]["start"]
        self.cuts = [0.0] + [nearest_beat(first(sc[2][0])) for sc in SCENES[1:]]
        self.cuts_end = self.cuts[1:] + [DURATION]
        self.scenes = []
        for k, (mod, var, lines, treat, ov) in enumerate(SCENES):
            words = [w for li in lines for w in TIM[li]["words"]]
            try: m = importlib.import_module("paper.scenes." + mod)
            except ModuleNotFoundError as e:
                if mod not in str(e): raise
                m = importlib.import_module("paper.scenes.s_blank")
            sc = m.build(self.cuts[k], self.cuts_end[k], words, var)
            sc.k = k; sc.kind = KINDS[k % len(KINDS)]; sc.strength = 1.0 if is_down(self.cuts[k]) else 0.6
            sc.downbeat = is_down(self.cuts[k]); self.scenes.append(sc)
            for li in lines:
                t_ = treat if isinstance(treat, str) else treat[li]
                self.lines[li] = typo.LineText(TIM[li], li, t_, KEY.get(li), ov.get(li),
                                               blue="blue" if li in BLUE_LINES else None, blue_dim=BLUE_LINES.get(li, False))
                self.lines[li].scene = k
        self.line_ids = sorted(self.lines)
        self.starts = self.cuts
        # line visibility windows
        self.win = {}
        for j, li in enumerate(self.line_ids):
            L = self.lines[li]; nxt = self.lines[self.line_ids[j+1]].t0 if j + 1 < len(self.line_ids) else DURATION + 5
            end = min(L.t1 + 0.9, nxt - 0.03); end = max(end, L.t1 + 0.12)
            if li == self.line_ids[-1]: end = DURATION + 1
            self.win[li] = (L.t0, end)
        self.sections = [(0.0, "INTRO")] + [(self.cuts[SECTION_FIRST[n]], n.upper()) for n in SECTION_FIRST if n != "verse1"] + [(self.cuts[SECTION_FIRST["final"]] + 0, "FINAL CHORUS")]
        self.sec_names = {"verse1": "VERSE 1", "chorus1": "CHORUS", "verse2": "VERSE 2", "chorus2": "CHORUS", "bridge": "BRIDGE", "final": "FINAL CHORUS"}
        self.sec_start = [(self.cuts[v], self.sec_names[n]) for n, v in SECTION_FIRST.items()]
        self.sec_start[0] = (0.0, "INTRO / VERSE 1")
        self.sec_start.append((self.cuts[-1] if False else TIM[44]["words"][0]["start"] - 0.2, "OUTRO"))

    def blue_state(self, t):
        """(k, dim): how far the artwork's amber has turned blue. Starts when "blue" is sung, holds through the next two scenes, eases back to amber."""
        k, dim = 0.0, 1.0
        for li, dimmed in BLUE_LINES.items():
            L = self.lines[li]; t_on = L.words[L.blue_i]["start"]; s = L.scene
            t_off = self.cuts[min(s + 3, len(self.cuts) - 1)]
            kk = smooth(prog(t, t_on + 0.05, t_on + 0.5)) * (1 - smooth(prog(t, t_off, t_off + 1.8)))
            if kk > k: k = kk; dim = 0.62 if dimmed else 1.0
        return k, dim

    def scene_at(self, t):
        k = bisect.bisect_right(self.cuts, t) - 1
        return self.scenes[max(k, 0)]

    def section_at(self, t):
        name = ""
        for s, n in self.sec_start:
            if t >= s: name = n
        return name

# ------------------------------------------------------------------ one frame
PANELS = [CORAL, YELLOW, PAPERW, CORAL, YELLOW, INK]
class Renderer:
    def __init__(self, scale):
        self.tl = Timeline(); self.fx = PFx(scale); self.scale = scale
        self.post = post.Post(int(W * scale), int(H * scale))
        self.beats = np.array(BEATS["beats"])

    def render(self, frame, fps, fade_in=0.0, t_off=0.0):
        fx = self.fx; t = frame / fps
        sc = self.tl.scene_at(t)
        fx.begin(t)
        zoom, dx, dy = self.cam_params(t, sc)
        mask = "art" not in fx.mute and not getattr(sc, "nomask", False)
        bk, bdim = self.tl.blue_state(t)
        if mask: soft_clip_begin(fx, bk, bdim)
        fx.cam(AC[0], AC[1], zoom, 0, dx, dy)
        if "art" not in fx.mute: sc.draw(fx, t)
        fx.pop()
        if mask: soft_clip_end(fx)
        if not fx.nopanel: self.panel(fx, t, sc)          # torn-paper wipe at every beat cut (under the type)
        self.hud(fx, t, sc)
        for li in self.tl.line_ids:
            a, b = self.tl.win[li]
            if t < a or t > b + 0.01: continue
            f = 1.0 - smooth(clamp((t - (b - 0.16)) / 0.16))
            L = self.tl.lines[li]
            L.draw(fx, t, f, hook=self.tl.scenes[L.scene].word_fx); L.draw_prompt(fx, f)
        if "art" not in fx.mute: sc.front(fx, t)
        img = fx.image()
        fade = 1.0
        if t > HOLD_END: fade = clamp((DURATION - t) / (DURATION - HOLD_END))
        if fade_in: fade = min(fade, clamp((t - t_off) / fade_in))
        else: fade = min(fade, clamp(t / 0.8))
        return self.post.finish(img, frame, fade)

    def cam_params(self, t, sc):
        u = sc.u(t); ts = step12(t)               # camera moves on twos, like an animation stand
        v = sc.variant if isinstance(sc.variant, int) else {"115": 0, "230a": 0, "230b": 1, "230c": 2}.get(sc.variant, 0)
        zoom = (1.0 + 0.045 * u) if v % 2 == 0 else (1.045 - 0.045 * u)
        return zoom, 10 * math.sin(0.5 * ts + sc.k), 7 * math.sin(0.37 * ts + 2 * sc.k)

    def panel(self, fx, t, sc):
        """cut-paper sheet sweeping across at each cut: in over 0.14s, fully covering at the cut, out over 0.26s (drawn under the type)"""
        for k in (sc.k, sc.k + 1):
            if k <= 0 or k >= len(self.tl.scenes): continue
            d = t - self.tl.scenes[k].start
            if not (-0.14 < d < 0.26): continue
            ent = d < 0; c = eio(1 + d / 0.14) if ent else 1 - eio(d / 0.26)
            kind = k % 4; rng = np.random.default_rng(k * 31 + (0 if ent else 1))
            jit = [float(rng.uniform(-20, 20)) for _ in range(30)]
            def shape(ext):
                if kind == 0:
                    e = -60 + ext * (W + 120)
                    if ent: return P([(e + jit[i], -60 + (H + 120) * i / 27) for i in range(28)] + [(-60, H + 60), (-60, -60)], True)
                    e = -60 + (1 - ext) * (W + 120)
                    return P([(e + jit[i], -60 + (H + 120) * i / 27) for i in range(28)] + [(W + 60, H + 60), (W + 60, -60)], True)
                if kind == 1:
                    if ent:
                        e = H + 60 - ext * (H + 120); return P([(-60 + (W + 120) * i / 27, e + jit[i]) for i in range(28)] + [(W + 60, H + 60), (-60, H + 60)], True)
                    e = -60 + ext * (H + 120); return P([(-60 + (W + 120) * i / 27, e + jit[i]) for i in range(28)] + [(W + 60, -60), (-60, -60)], True)
                if kind == 2:
                    r = ext * 1250; return wob(circle(470, 960, r), 10, k, fx.f, 60) if r > 5 else skia.Path()
                p = skia.Path()
                for j in range(8):
                    e = clamp(ext * 1.55 - j * 0.08) if ent else clamp(ext * 1.55 - (7 - j) * 0.08)
                    h = H / 8
                    if ent: p.addRect(skia.Rect.MakeXYWH(-10, j * h - 1, (W + 20) * e, h + 2))
                    else: p.addRect(skia.Rect.MakeXYWH(W + 10 - (W + 20) * e, j * h - 1, (W + 20) * e, h + 2))
                return p
            for ext, cc, edge in ((min(1.0, c * 1.14), PANELS[(k + 2) % len(PANELS)], False), (c, PANELS[k % len(PANELS)], True)):
                if ext <= 0.002: continue
                path = shape(ext); fx.cm.drawPath(path, _paint(cc, 1.0))
                if edge: fx.cm.drawPath(path, _paint(INK, 0.9, 6, fill=False))

    def hud(self, fx, t, sc):
        if "hud" in fx.mute: return
        ptxt(fx, "HALF PAST TWO", 70, 118, "mono", 20, INK, 0.8)
        ptxt(fx, f"track 01  {int(t//60):02d}:{t%60:05.2f} / 02:57", 70, 144, "mono", 16, INK, 0.5)
        sec = self.tl.section_at(t); w = text_w("mono", 20, sec) + 28
        fx.cm.save(); fx.cm.translate(880 - w / 2, 112); fx.cm.rotate(-2.5)
        fx.cm.drawPath(wob(rect(-w / 2, -22, w, 34), 1.0, 5, fx.f), _paint(CORAL, 0.95, 3, fill=False, mul=True)); fx.cm.restore()
        ptxt(fx, sec, 880 - w / 2, 118, "mono", 20, CORAL, 0.95, "c")
        bi = int(np.searchsorted(self.beats, t, side="right"))
        ph = (t - self.beats[max(bi - 1, 0)]) / max(self.beats[min(bi, len(self.beats) - 1)] - self.beats[max(bi - 1, 0)], 0.1)
        ptxt(fx, f"{BEATS['bpm']:.0f} bpm  beat {bi:03d}", 880, 144, "mono", 16, INK, 0.5, "r")
        # progress line with section ticks + a coral pin that pulses on the beat
        x0, x1, y = 70, 880, 1512
        fx.cm.drawLine(x0, y, x1, y, _paint(INK, 0.28, 2, fill=False))
        fx.cm.drawPath(wob(seg(x0, y, lerp(x0, x1, t / DURATION), y), 1.2, 2, fx.f, 20), _paint(INK, 0.9, 3.2, fill=False))
        for s_, n in self.tl.sec_start: fx.cm.drawLine(lerp(x0, x1, s_ / DURATION), y - 8, lerp(x0, x1, s_ / DURATION), y + 8, _paint(INK, 0.5, 2, fill=False))
        dot(fx, lerp(x0, x1, t / DURATION), y, 7 + 4 * (1 - ph) ** 3, CORAL, 1.0); fx.cm.drawCircle(lerp(x0, x1, t / DURATION), y, 7 + 4 * (1 - ph) ** 3, _paint(INK, 1, 2.2, fill=False))
        # registration marks at the corners of the art field
        for rx, ry in ((70, 790), (880, 790), (70, 1490), (880, 1490)):
            fx.cm.drawCircle(rx, ry, 11, _paint(INK, 0.5, 1.6, fill=False)); fx.cm.drawLine(rx - 18, ry, rx + 18, ry, _paint(INK, 0.5, 1.6, fill=False)); fx.cm.drawLine(rx, ry - 18, rx, ry + 18, _paint(INK, 0.5, 1.6, fill=False))
        tags = [("scene", sc.label or sc.name)] + sc.tags(t)
        for i, (k_, v_) in enumerate(tags[:4]):
            col, row = divmod(i, 2)
            ptxt(fx, f"{k_}: {v_}".lower(), 70 if col == 0 else 880, 172 + row * 22, "mono", 15, INK, 0.45, "l" if col == 0 else "r")

# ------------------------------------------------------------------ driver
_R = None; _OUT = None; _FPS = 30; _FADEIN = 0.0; _TOFF = 0.0
def _init(scale, out, fps, fadein, toff):
    global _R, _OUT, _FPS, _FADEIN, _TOFF
    _R = Renderer(scale); _OUT = out; _FPS = fps; _FADEIN = fadein; _TOFF = toff
def _work(f):
    p = _OUT / f"{f:05d}.png"
    if p.exists(): return f
    img = _R.render(f, _FPS, _FADEIN, _TOFF)
    cv2.imwrite(str(p), img, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    return f

def section_range(tl, name):
    c = tl.cuts
    S = SECTION_FIRST
    order = ["verse1", "chorus1", "verse2", "chorus2", "bridge", "final"]
    if name == "full": return 0.0, DURATION
    if name == "cut60": return nearest_beat(DURATION - 60.0), DURATION
    i = order.index(name)
    a = 0.0 if i == 0 else c[S[name]]
    b = DURATION if i == len(order) - 1 else c[S[order[i + 1]]]
    return a, b

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--section", default="full", choices=["verse1", "chorus1", "verse2", "chorus2", "bridge", "final", "full", "cut60"])
    ap.add_argument("--cut60", action="store_true", help="60s TikTok cut: bridge..end, 0.5s audio fade-in")
    ap.add_argument("--preview", action="store_true", help="540x960 @15fps")
    ap.add_argument("--out", default=str(ROOT / "out"))
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--no-mux", action="store_true")
    ap.add_argument("--keep", action="store_true", help="keep PNG frames")
    a = ap.parse_args()
    if a.cut60: a.section = "cut60"
    scale, fps = (0.5, 15) if a.preview else (1.0, 30)
    tl = Timeline(); t0, t1 = section_range(tl, a.section)
    f0, f1 = int(round(t0 * fps)), int(round(t1 * fps))
    tag = f"paper_{a.section}{'_preview' if a.preview else ''}"
    out = Path(a.out); frames = out / f"frames_{tag}"; frames.mkdir(parents=True, exist_ok=True)
    fadein = 0.5 if a.section == "cut60" else 0.0
    print(f"{a.section}: {t0:.2f}s -> {t1:.2f}s  frames {f0}..{f1}  ({scale*W:.0f}x{scale*H:.0f} @ {fps}fps)", flush=True)
    st = time.time()
    with Pool(a.workers, initializer=_init, initargs=(scale, frames, fps, fadein, t0)) as pool:
        for i, _ in enumerate(pool.imap(_work, range(f0, f1), chunksize=2)):
            if i % 60 == 0: print(f"  {i}/{f1-f0}  {time.time()-st:.0f}s", flush=True)
    rt = time.time() - st
    print(f"render time {rt:.1f}s  ({rt/max(f1-f0,1):.2f}s/frame wall)", flush=True)
    if a.no_mux: return
    mp4 = out / f"HalfPastTwo_{tag}.mp4"
    af = f"-af afade=t=in:st=0:d=0.5" if a.section == "cut60" else ""
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-start_number", str(f0), "-i", str(frames / "%05d.png"),
           "-ss", f"{f0/fps:.4f}", "-t", f"{(f1-f0)/fps:.4f}", "-i", str(MP3),
           "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "23" if a.preview else "18", "-preset", "veryfast" if a.preview else "slow",
           "-pix_fmt", "yuv420p", "-r", str(fps), "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-shortest"]
    if a.section == "cut60": cmd[cmd.index("-c:a"):cmd.index("-c:a")] = ["-af", "afade=t=in:st=0:d=0.5"]
    subprocess.run(cmd + [str(mp4)], check=True)
    print("wrote", mp4, flush=True)
    if not a.keep:
        import shutil; shutil.rmtree(frames, ignore_errors=True)

if __name__ == "__main__":
    main()
