#!/bin/bash
# extra.sh [end]: "end" = only the music and the level end. With the measure build, in one job: the menu's music against the disc, the control screen, the level end and second level, and a
# 5-second take at both resolutions for the README's moving picture (its pictures are turned into JPEG at once: the disk is small).
source "$(dirname "$0")/env.sh"; rc=0
[ -f generated/TOMB2.EXE_dispatch.c ] || tools/run/generate.sh > logs/film-generate.txt 2>&1 || { tail -20 logs/film-generate.txt; exit 1; }
tools/run/build.sh measure > logs/film-build.txt 2>&1 || { tail -20 logs/film-build.txt; exit 1; }
B="tools/run/run.sh build-measure"; rm -rf logs/stills logs/end-shots saves-test
[ "$1" = end ] || rm -rf logs/film-home logs/film-hero logs/control-shots
$B tools/run/music.py > logs/music-run.txt 2>&1 || rc=1; grep -E "identical|FAIL" logs/music-run.txt
if [ "$1" != end ]; then
IR=4x $B tools/run/controls.py > logs/controls.txt 2>&1 || rc=1; cp -R logs/shots logs/control-shots
IR=4x PSX_X_DEBUG_PAUSE=1 TAKE="UP:60 LEFT:20 UP:60 UP+SQUARE:30 UP:40 -:90" $B tools/run/film.py wall "$W/logs/film-hero" > logs/film-hero.txt 2>&1 || rc=1
grep -E "unknown|FAIL|samples" logs/film-hero.txt
for d in frames console; do mkdir -p logs/film-hero/$d-jpg; sips -s format jpeg -s formatOptions 92 logs/film-hero/$d/*.png --out logs/film-hero/$d-jpg >/dev/null 2>&1 && rm -rf logs/film-hero/$d; done
NOCONSOLE=1 IR=4x PSX_X_DEBUG_PAUSE=1 TAKE="-:60 UP:150 LEFT:30 UP:120 UP+SQUARE:40 UP:60 RIGHT:45 UP:150 -:30 LEFT:40 UP:120 -:45" $B tools/run/film.py home "$W/logs/film-home" > logs/film-home.txt 2>&1 || rc=1
grep -E "unknown|FAIL|samples" logs/film-home.txt
mkdir -p logs/film-home/jpg; sips -s format jpeg -s formatOptions 92 logs/film-home/frames/*.png --out logs/film-home/jpg >/dev/null 2>&1 && rm -rf logs/film-home/frames
fi
IR=4x $B tools/run/route_end.py > logs/end.txt 2>&1 || rc=1; grep -E "finish|candidate|moved|press|FAIL|ROUTE" logs/end.txt | head -40; cp -R logs/shots logs/end-shots
exit $rc
