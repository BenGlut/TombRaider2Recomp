#!/bin/bash
# hd_miss.sh: which textured draws find no HD picture, in Lara's Home and The Great Wall (hd_miss.py, the measure build, IR 1x is enough)
source "$(dirname "$0")/env.sh"; OUT="${RUN_OUT:-$W/logs}"
[ -f generated/TOMB2.EXE_dispatch.c ] || tools/run/generate.sh > "$OUT/miss-generate.txt" 2>&1 || { tail -20 "$OUT/miss-generate.txt"; exit 1; }
tools/run/build.sh measure > "$OUT/miss-build.txt" 2>&1 || { tail -20 "$OUT/miss-build.txt"; exit 1; }
CUE="$(ls "$W"/ISO/*\(USA\)*.cue | head -1)"
for s in home wall; do
  PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/hd_miss.py $s "$CUE" > "$OUT/miss-$s.log" 2>&1
  grep -E "^count|^level|^miss|^OK|FAIL|Error|error:" "$OUT/miss-$s.log" | head -45 | cut -c1-200
done
