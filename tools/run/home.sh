#!/bin/bash
# home.sh: with the measure build, the 15-second take in Lara's Home at 4x (its pictures turned into JPEG at once).
source "$(dirname "$0")/env.sh"
[ -f generated/TOMB2.EXE_dispatch.c ] || tools/run/generate.sh > logs/film-generate.txt 2>&1 || { tail -20 logs/film-generate.txt; exit 1; }
tools/run/build.sh measure > logs/film-build.txt 2>&1 || { tail -20 logs/film-build.txt; exit 1; }
rm -rf logs/film-home saves-test
NOCONSOLE=1 IR=4x PSX_X_DEBUG_PAUSE=1 TAKE="-:60 UP:150 LEFT:30 UP:120 UP+SQUARE:40 UP:60 RIGHT:45 UP:150 -:30 LEFT:40 UP:120 -:45" \
  tools/run/run.sh build-measure tools/run/film.py home "$W/logs/film-home" > logs/film-home.txt 2>&1; rc=$?
grep -E "unknown|FAIL|samples" logs/film-home.txt
mkdir -p logs/film-home/jpg; sips -s format jpeg -s formatOptions 92 logs/film-home/frames/*.png --out logs/film-home/jpg >/dev/null 2>&1 && rm -rf logs/film-home/frames
exit $rc
