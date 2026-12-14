#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
out="${1:-$HOME/Music/Millbrae, 2.02}"
mkdir -p "$out"
work="$(mktemp -d "${TMPDIR:-/tmp}/millbrae.XXXXXXXX")"
trap 'rm -rf -- "$work"' EXIT
export MILLBRAE_WORK="$work" MILLBRAE_OUT="$out"
uv venv "$work/venv" --python 3.12
source "$work/venv/bin/activate"
uv pip install numpy==2.5.5 scipy==1.18.1 pillow==13.0.0
clang++ -O3 -ffast-math -std=c++17 -dynamiclib water.cpp -o "$work/water.dylib"
python music.py
python scene.py
python album.py
python release.py
ffmpeg -loglevel error -xerror -i "$work/Millbrae, 2.02.mp4" -f null -
mv "$work/Millbrae, 2.02.mp4" "$out/"
