#!/bin/bash
# film.sh: the measure build (it records sound), then film.py at 4 times the console's resolution into logs/film.
source "$(dirname "$0")/env.sh"
[ -x build-measure/Tomb_Raider_II ] || tools/run/build.sh measure > logs/film-build.txt 2>&1 || { tail -20 logs/film-build.txt; exit 1; }
rm -rf logs/film; IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/film.py "$W/logs/film"
