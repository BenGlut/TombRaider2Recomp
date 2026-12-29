#!/bin/bash
# take.sh: the site's film take (rule C24): the program with the debug tools (the sound dump needs them), the HD pack in it, take.py and take_wall.py.
# The pictures and the sound stay in hero/take-<version>/; the log, take.txt and a sheet of the pictures come back ($RUN_OUT, rule C99).
source "$(dirname "$0")/env.sh"; T="$W/hero/take-$(cat VERSION)"; rm -rf "$T"; mkdir -p "$T"; OUT="${RUN_OUT:-$W/logs}"; rc=0
[ -f generated/TOMB2.EXE_dispatch.c ] || tools/run/generate.sh > "$OUT/take-generate.txt" 2>&1 || { tail -20 "$OUT/take-generate.txt"; exit 1; }
tools/run/build.sh measure > "$OUT/take-build.txt" 2>&1 || { tail -20 "$OUT/take-build.txt"; exit 1; }
P=build-measure/mods/texture-packs/SLUS-00437-dualpass
A="$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424"; [ -d "$A" ] || A="$HOME/.cache/tr2-hd"
"$PY" tools/assets/tr2_hdpack.py ISO/*\(USA\)*.cue --out "$P" --ai "$A" > "$OUT/take-hdpack.txt" 2>&1 || { tail -20 "$OUT/take-hdpack.txt"; exit 1; }
printf 'format_version = 2\n\n[[package]]\nid = "tr2.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "tr2.hd-textures"\nid = "hd-textures"\nenabled = true\n' > build-measure/mods/state.toml
for s in take take_wall; do
  IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/$s.py "$T" > "$OUT/$s.log" 2>&1 || rc=1
  grep -E "OK|FAIL|take|still|sound|music|Lara at|audible|unknown" "$OUT/$s.log" | grep -v "loaded cd" | cut -c1-240
done
rm -f build-measure/mods/state.toml
# 16:9: the middle three quarters of the height, at the width the television's 4:3 gives it (1280 x 720), nothing stretched
F='crop=iw:720:0:(ih-720)/2,scale=1280:720:flags=lanczos'
for d in hd original stills; do
  for f in "$T/$d"/*.png; do [ -f "$f" ] && ffmpeg -nostdin -loglevel error -y -i "$f" -vf "$F" "$f.169.png" && mv "$f.169.png" "$f" || rc=1; done
done
cp "$T/take.txt" "$OUT/" 2>/dev/null
[ -f "$T/hd/f0449.png" ] && "$PY" tools/run/sheet.py "$OUT/sheet-hd.png" "$T"/hd/f0[0-4][0-9]0.png
[ -f "$T/original/f0449.png" ] && "$PY" tools/run/sheet.py "$OUT/sheet-original.png" "$T"/original/f0[0-4][0-9]0.png
ls "$T"/stills/*.png >/dev/null 2>&1 && "$PY" tools/run/sheet.py "$OUT/sheet-stills.png" "$T"/stills/*.png
du -sh "$T"; exit $rc
