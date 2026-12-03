#!/usr/bin/env python3
"""Assemble the timeline from timing.json + beats.json, render frames to PNG, mux with ffmpeg.

  python3 build.py --section full            # 1080x1920 @30fps
  python3 build.py --section chorus1 --preview   # 540x960 @15fps
  python3 build.py --cut60                   # the 60s TikTok cut
"""
import argparse, bisect, importlib, json, math, os, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np
from lib import *
import typo, post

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
            try: m = importlib.import_module("scenes." + mod)
            except ModuleNotFoundError as e:
                if mod not in str(e): raise
                m = importlib.import_module("scenes.s_blank")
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
class Renderer:
    def __init__(self, scale):
        self.tl = Timeline(); self.fx = Fx(scale); self.scale = scale
        self.post = post.Post(int(W * scale), int(H * scale))
        self.beats = np.array(BEATS["beats"])

    def draw_world(self, t, sc, nearest_k):
        fx = self.fx
        # faint grid
        if "hud" not in fx.mute:
            for i in range(0, 11):
                x = i * 108 + (t * 2.0) % 108 * 0.0
                ln(fx, seg(x, 0, x, H), WHITE, 0.035, 1.2, glow=0)
            for j in range(0, 17):
                ln(fx, seg(0, j * 120, W, j * 120), WHITE, 0.035, 1.2, glow=0)

    def render(self, frame, fps, fade_in=0.0, t_off=0.0):
        fx = self.fx; t = frame / fps
        sc = self.tl.scene_at(t); u = sc.u(t)
        fx.begin(t)
        self.draw_world(t, sc, 0)
        # ---- art with slow camera: drift / push-in / roll
        zoom, roll, dx, dy = self.cam_params(t, sc)
        mask = "art" not in fx.mute and not getattr(sc, "nomask", False)
        bk, bdim = self.tl.blue_state(t)
        if mask: soft_clip_begin(fx, bk, bdim)
        fx.cam(AC[0], AC[1], zoom, roll, dx, dy)
        if "art" not in fx.mute: sc.draw(fx, t)
        fx.pop()
        if mask: soft_clip_end(fx)
        self.hud(fx, t, sc)
        # ---- text, half-strength camera (parallax)
        fx.cam(*self.text_cam(t))
        for li in self.tl.line_ids:
            a, b = self.tl.win[li]
            if t < a or t > b + 0.01: continue
            f = 1.0 - smooth01((t - (b - 0.16)) / 0.16)
            L = self.tl.lines[li]
            L.draw(fx, t, f, hook=self.tl.scenes[L.scene].word_fx)
            L.draw_prompt(fx, f)
        sc_front = self.tl.scenes[self.tl.lines[self.tl.line_ids[0]].scene] if False else sc
        if "art" not in fx.mute: sc.front(fx, t)
        fx.pop()
        # ---- composite
        main, glow = fx.image()
        img = np.ascontiguousarray(main[..., :3])
        img = self.post.bloom(img, glow)
        # transition: whip/glitch/rgb around each beat-cut
        for k in (sc.k, sc.k + 1):
            if k < len(self.tl.scenes):
                s2 = self.tl.scenes[k]; d = t - s2.start
                if k > 0 and -0.06 < d < 0.32:
                    uu = d / 0.06 if d < 0 else d / 0.32
                    img = self.post.transition(img, uu if d < 0 else uu, s2.kind, s2.strength, frame)
        # tiny RGB flick on key-word onsets
        for li in self.tl.line_ids:
            L = self.tl.lines[li]
            if L.key_i is not None:
                d = t - L.words[L.key_i]["start"]
                if 0 <= d < 0.1: img = self.post.transition(img, d / 0.1, "rgb", 0.16, frame)
        fade = 1.0
        if t > HOLD_END: fade = clamp((DURATION - t) / (DURATION - HOLD_END))
        if fade_in: fade = min(fade, clamp((t - t_off) / fade_in))
        else: fade = min(fade, clamp(t / 0.8))
        return self.post.finish(img, frame, fade)

    def cam_params(self, t, sc):
        u = sc.u(t)
        v = sc.variant if isinstance(sc.variant, int) else {"115": 0, "230a": 0, "230b": 1, "230c": 2}.get(sc.variant, 0)
        zoom = (1.0 + 0.07 * u) if v % 2 == 0 else (1.07 - 0.07 * u)
        roll = (1.3 if v != 1 else -1.3) * math.sin(0.23 * t + sc.k) + (0.8 * u if v == 2 else 0)
        return zoom, roll, 14 * math.sin(0.5 * t + sc.k), 10 * math.sin(0.37 * t + 2 * sc.k)

    def text_cam(self, t):
        """(cx, cy, zoom, roll, dx, dy) of the half-strength text camera"""
        zoom, roll, dx, dy = self.cam_params(t, self.tl.scene_at(t))
        return 470, 440, 1 + 0.5 * (zoom - 1), 0.5 * roll, 0.5 * dx, 0.5 * dy

    def hud(self, fx, t, sc):
        if "hud" in fx.mute: return
        a = 0.4
        txt(fx, "HALF PAST TWO", 70, 118, "mono", 20, WHITE, 0.55)
        txt(fx, f"TRK 01   {int(t//60):02d}:{t%60:05.2f} / 02:57.00", 70, 144, "mono", 16, WHITE, 0.32)
        sec = self.tl.section_at(t)
        txt(fx, f"[{sec}]", 880, 118, "mono", 20, AMBER, 0.75, "r")
        bi = int(np.searchsorted(self.beats, t, side="right"))
        ph = (t - self.beats[max(bi - 1, 0)]) / max(self.beats[min(bi, len(self.beats)-1)] - self.beats[max(bi-1, 0)], 0.1)
        txt(fx, f"{BEATS['bpm']:.1f} BPM   BEAT {bi:03d}", 880, 144, "mono", 16, WHITE, 0.32, "r")
        # timeline bar (inside safe zone) with beat pulse
        x0, x1, y = 70, 880, 1512
        ln(fx, seg(x0, y, x1, y), WHITE, 0.18, 1.5, glow=0)
        ln(fx, seg(x0, y, lerp(x0, x1, t / DURATION), y), AMBER, 0.8, 2.4, glow=0.6)
        for s, n in self.tl.sec_start: ln(fx, seg(lerp(x0, x1, s / DURATION), y - 7, lerp(x0, x1, s / DURATION), y + 7), WHITE, 0.35, 1.4, glow=0)
        dot(fx, lerp(x0, x1, t / DURATION), y, 4 + 3 * (1 - ph) ** 3, AMBER, 0.9, 0.8)
        hud_scene(fx, t, sc, bi)

def smooth01(x): return smooth(x)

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
    tag = f"{a.section}{'_preview' if a.preview else ''}"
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
