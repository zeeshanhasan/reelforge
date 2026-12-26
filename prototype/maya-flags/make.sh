#!/bin/zsh
# Make one Maya flag reel: cut the clip and voice the new lines, then render.
#   ./maya-flags/make.sh            -> maya-flags/reel.json
#   ./maya-flags/make.sh reel-3     -> maya-flags/reel-3.json
#   ./maya-flags/make.sh all        -> every reel*.json in this folder
# Run ./setup.sh once first, and put the raw clips in prototype/clips/.
set -euo pipefail
cd "${0:A:h}/.."
PY=.venv/bin/python
[[ -x $PY ]] || { echo "Run ./setup.sh first."; exit 1; }

if [[ "${1:-reel}" == all ]]; then names=(maya-flags/reel*.json(:t:r)); else names=("${1:-reel}"); fi
for name in $names; do
  reel=maya-flags/${name%.json}.json
  [[ -f $reel ]] || { echo "No such reel file: $reel"; exit 1; }
  echo "== $reel"
  echo "1/2 Cut clip, voice, word timings"
  $PY maya-flags/build.py $reel 2>/dev/null | grep -E "frames|^Missing" || { $PY maya-flags/build.py $reel; exit 1; }
  echo "2/2 Render"
  $PY render.py $reel 2>&1 | grep -E "bound|rendered"
  $PY maya-flags/file_reel.py $reel
done
