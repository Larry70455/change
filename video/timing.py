#!/usr/bin/env python3
"""STEP 1: lyrics from ID3 -> forced alignment (stable-ts) -> timing.json; librosa -> beats.json."""
import json, re, sys, warnings
warnings.filterwarnings("ignore")
from pathlib import Path
from mutagen.id3 import ID3
HERE = Path(__file__).parent
MP3 = HERE.parent / "audio" / "Half_Past_Two.mp3"

def parse_lyrics():
    t = ID3(str(MP3))
    raw = [t[k].text for k in t if k.startswith("USLT")][0]
    sec, lines = None, []
    for ln in raw.splitlines():
        ln = ln.strip()
        if not ln: continue
        m = re.fullmatch(r"\[(.+)\]", ln)
        if m: sec = m.group(1); continue
        lines.append({"line": ln, "section": sec})
    return lines

def vocals():
    """Isolate vocals with demucs so alignment isn't confused by the band (cached)."""
    import subprocess
    out = HERE/"cache"/"htdemucs"/MP3.stem/"vocals.wav"
    if not out.exists():
        subprocess.run([sys.executable, "-m", "demucs.separate", "-n", "htdemucs", "--two-stems=vocals",
                        "-o", str(HERE/"cache"), str(MP3)], check=True)
    return out

def align(lines, model_name="medium"):
    import stable_whisper
    model = stable_whisper.load_model(model_name)
    text = "\n".join(l["line"] for l in lines)
    res = model.align(str(vocals()), text, language="en", original_split=True,
                      vad=False, suppress_silence=True)
    words = [w for seg in res.segments for w in seg.words]
    want = sum(len(l["line"].split()) for l in lines)
    assert len(words) == want, (len(words), want)
    i = 0
    for l in lines:
        n = len(l["line"].split()); l["words"] = []
        for w in words[i:i+n]:
            l["words"].append({"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
        i += n
    return lines

def repair(lines):
    """Words the aligner collapsed to ~zero length get re-spread over the real vocal-energy span."""
    import librosa, numpy as np
    y, sr = librosa.load(str(vocals()), sr=16000)
    act = librosa.feature.rms(y=y, frame_length=800, hop_length=160)[0] > 0.02
    def seg_end(a, hold=0.25):  # end of the vocal phrase that is active at/after time a
        i = int(a*100); n = len(act)
        while i < n and not act[i]: i += 1
        gap = 0
        while i < n and gap < int(hold*100):
            gap = 0 if act[i] else gap + 1; i += 1
        return (i - gap) / 100
    for l in lines:  # trailing words placed >2s after their predecessor are misaligned: re-spread in the vocal phrase
        ws = l["words"]
        k = next((k for k in range(1, len(ws)) if ws[k]["start"] - ws[k-1]["end"] > 2.0), None)
        if k is not None:
            lo = ws[k-1]["end"]; hi = seg_end(lo); tail = ws[k:]
            wts = [max(len(w["w"]), 2) for w in tail]; cur = lo
            for w, wt in zip(tail, wts):
                w["start"] = round(cur, 3); cur += (hi - lo) * wt / sum(wts); w["end"] = round(cur, 3)
    flat = [(li, w) for li, l in enumerate(lines) for w in l["words"]]
    W = [w for _, w in flat]; L = [li for li, _ in flat]
    i = 0
    while i < len(W):
        if W[i]["end"] - W[i]["start"] >= 0.04: i += 1; continue
        j = i
        while j < len(W) and W[j]["end"] - W[j]["start"] < 0.04: j += 1
        at_line_end = j >= len(W) or L[j] != L[j-1]
        lo = W[i]["start"] if i == 0 else min(max(W[i-1]["end"], W[i-1]["start"]), W[i]["start"])
        if at_line_end:
            hi = seg_end(lo + 0.05)
            if hi - lo < 0.2 * (j - i): hi = lo + 0.3 * (j - i)
        else:
            hi = W[j]["start"]
        if j - i == 1 and not at_line_end: lo = W[i]["start"]
        wts = [max(len(W[k]["w"]), 2) for k in range(i, j)]; cur = lo
        for k, wt in zip(range(i, j), wts):
            W[k]["start"] = round(cur, 3); cur += (hi - lo) * wt / sum(wts); W[k]["end"] = round(cur, 3)
        i = j
    # enforce monotonic starts / no overlap
    for k in range(1, len(W)):
        if W[k]["start"] < W[k-1]["start"] + 0.02: W[k]["start"] = round(W[k-1]["start"] + 0.02, 3)
        if W[k-1]["end"] > W[k]["start"]: W[k-1]["end"] = W[k]["start"]
        if W[k]["end"] <= W[k]["start"]: W[k]["end"] = round(W[k]["start"] + 0.15, 3)
    for k, w in enumerate(W):
        if w["end"] <= w["start"]:
            nxt = W[k+1]["start"] if k + 1 < len(W) else w["start"] + 0.3
            w["end"] = round(min(w["start"] + 0.15, nxt), 3) if nxt > w["start"] else round(w["start"] + 0.02, 3)
    return lines

def beats():
    import librosa, numpy as np
    y, sr = librosa.load(str(MP3), sr=22050)
    tempo, bt = librosa.beat.beat_track(y=y, sr=sr, units="time", trim=False)
    tempo = float(np.atleast_1d(tempo)[0])
    # downbeats: pick the 4-beat phase with greatest onset strength
    env = librosa.onset.onset_strength(y=y, sr=sr)
    fr = librosa.time_to_frames(bt, sr=sr)
    fr = np.clip(fr, 0, len(env)-1)
    st = env[fr]
    ph = int(np.argmax([st[p::4].sum() for p in range(4)]))
    down = [round(float(t), 3) for t in bt[ph::4]]
    return {"bpm": round(tempo, 2), "beats": [round(float(t), 3) for t in bt], "downbeats": down,
            "duration": float(len(y)/sr)}

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "--repair-only":
    L = repair(json.loads((HERE/"timing_raw.json").read_text()))
    (HERE/"timing.json").write_text(json.dumps(L, indent=1, ensure_ascii=False))
elif __name__ == "__main__":
    model = sys.argv[1] if len(sys.argv) > 1 else "medium"
    lines = align(parse_lyrics(), model)
    (HERE/"timing_raw.json").write_text(json.dumps(lines, indent=1, ensure_ascii=False))
    lines = repair(lines)
    (HERE/"timing.json").write_text(json.dumps(lines, indent=1, ensure_ascii=False))
    b = beats(); (HERE/"beats.json").write_text(json.dumps(b))
    print("lines", len(lines), "bpm", b["bpm"], "beats", len(b["beats"]))
