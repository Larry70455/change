#!/usr/bin/env bash
# Usage: ./render.sh [--section verse1|chorus1|verse2|chorus2|bridge|final|full] [--preview] [--cut60] [--keep] [--workers N]
# Pipeline: timing.py (once) -> build.py (Skia frames -> PNG) -> ffmpeg (libx264 crf18 yuv420p, AAC 320k, faststart)
set -euo pipefail
cd "$(dirname "$0")"
[ -f timing.json ] && [ -f beats.json ] || python3 timing.py medium     # forced alignment + beat tracking
exec python3 build.py "$@"
