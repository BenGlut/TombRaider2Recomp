#!/bin/bash
# kit_trial.sh play|soak: a new player's first day with the macOS kit of dist/ (FARM.md 4c, rule C80). The zip is unpacked into an empty folder, the
# game is set up from the disc with the two commands the setup window runs, and the kit's own program is played.
#   play  New Game, The Great Wall, a save; a new start, the save loaded
#   soak  30 minutes in The Great Wall with the computer's sound device (volume 0), at a new player's video settings
# Each mode has its own folder (work/trial-<mode>) and port. Reports and pictures: logs/trial-<mode>/.
P="$(cd "$(dirname "$0")/../.." && pwd)"; MODE="${1:-play}"; T="$P/work/trial-$MODE"; OUT="$P/logs/trial-$MODE"
export TR2_PORT=4478; [ "$MODE" = soak ] && export TR2_PORT=4479
Z="$(ls -t "$P"/dist/*macos-arm64.zip 2>/dev/null | head -1)"; [ -n "$Z" ] || { echo "no macOS kit in dist/"; exit 1; }
echo "kit $(basename "$Z") $(shasum -a 256 "$Z" | cut -c1-16)"
rm -rf "$T" "$OUT"; mkdir -p "$T/tools" "$T/kit" "$OUT"; cp -R "$P/tools/run" "$T/tools/"; ln -s "$P/ISO" "$T/ISO"; unzip -q "$Z" -d "$T/kit" || exit 1
. "$T/tools/run/env.sh"                       # W is now the trial's folder
R="$(dirname "$(find "$T/kit" -maxdepth 2 -name game.toml | head -1)")"; CUE="$(ls "$W"/ISO/*.cue | head -1)"
keep() { cp "$W/logs/game.log" "$OUT/" 2>/dev/null; rm -rf "$R/build-recompiler" "$R/psxrecomp/recompiler/build"; }; trap keep EXIT
s=$(date +%s)
( cd "$R" && python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "$CUE" ) > "$OUT/generate.txt" 2>&1 || { tail -20 "$OUT/generate.txt"; exit 1; }
( cd "$R" && python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Tomb_Raider_II ) > "$OUT/build.txt" 2>&1 || { tail -20 "$OUT/build.txt"; exit 1; }
echo "set up in $(($(date +%s) - s)) s, $(du -sh "$R/build-release" | cut -f1)"
LC_ALL=C grep -aq 'histories are unavailable in player builds' "$R/build-release/Tomb_Raider_II" && echo "a player's program" || { echo "FAILED: not a player's program"; exit 1; }
bad=0
run() { n=$1; shift; "$@" > "$OUT/$n.txt" 2>&1; rc=$?; echo "$n: exit $rc"; [ $rc = 0 ] || { bad=1; grep -E "FAIL|Traceback|rror" "$OUT/$n.txt" | head -8; }
  rm -rf "$OUT/$n-pictures"; cp -R "$W/logs/walk" "$OUT/$n-pictures" 2>/dev/null || cp -R "$W/logs/shots" "$OUT/$n-pictures"; return $rc; }
if [ "$MODE" = play ]; then
  run save env PLAYER_VIDEO=1 "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/walk.py" "1500 CROSS 600 START 600 START 600 1200 LEFT 200 CROSS 200 RIGHT 200 CROSS 600 START 900 900 sound UP:120 200 SELECT 200 DOWN 200 CROSS 200 RIGHT 200 CROSS 300 CROSS 300 UP 100 CROSS 300 600 sound"
  grep -h "^cd stat" "$OUT/save.txt"
  LC_ALL=C grep -aq 'BASLUS-00437TOMB2' "$W/saves-test/card1.mcd" && echo "the save is on the card" || { echo "FAILED: no save on the card"; bad=1; }
  run load env PLAYER_VIDEO=1 "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/walk.py" "1500 CROSS 600 START 600 START 600 1200 LEFT 200 CROSS 200 CROSS 300 CROSS 300 CROSS 900 900 sound UP:120 200 1800 sound"
  grep -h "^cd stat" "$OUT/load.txt"
else
  run soak env PLAYER_VIDEO=1 SOUND=real "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/soak.py" "${SOAK_MIN:-30}"
  grep -E "^minute|minutes,|audio at|SOAK|FAIL" "$OUT/soak.txt" | cut -c1-220
fi
exit $bad
