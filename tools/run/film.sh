#!/bin/bash
# film.sh: the measure build (it records sound), then in one job the music, the level end and both takes at 4 times the console's resolution.
# EVERY=30: the takes keep one picture in 30 (a look at the moves). Results in logs/: music.txt, shots, stills, film-wall, film-home.
source "$(dirname "$0")/env.sh"; rc=0
[ -f generated/TOMB2.EXE_dispatch.c ] || tools/run/generate.sh > logs/film-generate.txt 2>&1 || { tail -20 logs/film-generate.txt; exit 1; }
tools/run/build.sh measure > logs/film-build.txt 2>&1 || { tail -20 logs/film-build.txt; exit 1; }
B="tools/run/run.sh build-measure"; rm -rf logs/film-wall logs/film-home logs/stills logs/end-shots saves-test
$B tools/run/music.py > logs/music-run.txt 2>&1 || rc=1; grep -E "likeness|FAIL" logs/music-run.txt
IR=4x $B tools/run/route_end.py > logs/end.txt 2>&1 || rc=1; grep -E "turn|FAIL|ROUTE" logs/end.txt; cp -R logs/shots logs/end-shots
for s in wall home; do IR=4x PSX_X_DEBUG_PAUSE=1 $B tools/run/film.py $s "$W/logs/film-$s" > logs/film-$s.txt 2>&1 || rc=1; grep -E "unknown|FAIL|samples" logs/film-$s.txt; done
exit $rc
