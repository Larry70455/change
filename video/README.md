# Half Past Two — kinetic-typography lyric video

Vertical 1080x1920 @ 30fps. One pipeline: Python + Skia (CPU) -> PNG frames -> ffmpeg.

    ./render.sh --section full                # full video  -> out/HalfPastTwo_full.mp4
    ./render.sh --section chorus1 --preview   # 540x960 @ 15fps, fast iteration
    ./render.sh --cut60                       # 60s TikTok cut, 0.5s audio fade-in
    python3 verify.py all                     # contact sheet, safe-zone, text/art overlap, blue audit, word-onset check
    python3 still.py 52.3 [--preview]         # single frame -> out/still_*.png

Sections: verse1, chorus1, verse2, chorus2, bridge, final, full (+ `--cut60`).

- `timing.py`  ID3 lyrics -> demucs vocal stem -> stable-ts forced alignment -> `timing.json`; librosa -> `beats.json`
- `build.py`   timeline (scene cuts snap to the nearest beat; transitions: glitch / RGB split / whip), camera, HUD, render, mux
- `scenes/`    one module per scene, `build(start, end, words, variant)`
- `typo.py`    type engine: sans / terminal mono / extruded 3D block / serif; words reveal at vocal onset
- `post.py`    bloom, vignette, animated grain, transitions
- `fonts/`     Archivo Black, JetBrains Mono, Cormorant Garamond (all SIL OFL; licences alongside)
