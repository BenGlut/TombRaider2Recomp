#!/bin/bash
# kit_trial.sh play|soak|update: a new player's first day with the macOS kit of dist/ (FARM.md 4c, rule C80). The zip is unpacked into an empty folder, the
# game is set up from the disc with the two commands the setup window runs, and the kit's own program is played.
#   play  New Game, The Great Wall, a save; a new start, the save loaded; HD switched on, the pack made by the launcher's Play
#   update  the kit of dist-old/ installed, a save, settings and HD made; the kit of dist/ unzipped over it: the setup asks to rebuild, the player's
#           files stay, the old save loads, and HD is counted before and after on the same route (rules C53, C78)
#   soak  20 minutes of play in The Great Wall, HD on, with the computer's sound device (volume 0), at a new player's video settings
# Each mode has its own folder (work/trial-<mode>) and port. Reports and pictures: logs/trial-<mode>/.
P="$(cd "$(dirname "$0")/../.." && pwd)"; MODE="${1:-play}"; T="$P/work/trial-$MODE"; OUT="$P/logs/trial-$MODE"
export TR2_PORT=4478; [ "$MODE" = soak ] && export TR2_PORT=4479
[ "$MODE" = update ] && export TR2_PORT=4480
Z="$(ls -t "$P"/dist/*macos-arm64.zip 2>/dev/null | head -1)"; [ -n "$Z" ] || { echo "no macOS kit in dist/"; exit 1; }
echo "kit $(basename "$Z") $(shasum -a 256 "$Z" | cut -c1-16)"
rm -rf "$T" "$OUT"; mkdir -p "$T/tools" "$T/kit" "$OUT"; cp -R "$P/tools/run" "$T/tools/"; ln -s "$P/ISO" "$T/ISO"; unzip -q "$Z" -d "$T/kit" || exit 1
. "$T/tools/run/env.sh"                       # W is now the trial's folder
NEW="$Z"; if [ "$MODE" = update ]; then Z="$(ls -t "$P"/dist-old/*macos-arm64.zip 2>/dev/null | head -1)"; [ -n "$Z" ] || { echo "no old kit in dist-old/"; exit 1; }; rm -rf "$T/kit"; mkdir "$T/kit"; unzip -q "$Z" -d "$T/kit" || exit 1; echo "old kit $(basename "$Z")"; fi
bad=0
R="$(dirname "$(find "$T/kit" -maxdepth 2 -name game.toml | head -1)")"; CUE="$(ls "$W"/ISO/*.cue | head -1)"
keep() { cp "$W/logs/game.log" "$OUT/" 2>/dev/null; rm -rf "$R/build-recompiler" "$R/psxrecomp/recompiler/build"; }; trap keep EXIT
setup() {
s=$(date +%s)
( cd "$R" && python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "$CUE" ) > "$OUT/generate.txt" 2>&1 || { tail -20 "$OUT/generate.txt"; exit 1; }
( cd "$R" && python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Tomb_Raider_II ) > "$OUT/build.txt" 2>&1 || { tail -20 "$OUT/build.txt"; exit 1; }
echo "set up in $(($(date +%s) - s)) s, $(du -sh "$R/build-release" | cut -f1), version $(cat "$R/build-release/psx_game_version.txt")"
}
setup
LC_ALL=C grep -aq 'histories are unavailable in player builds' "$R/build-release/Tomb_Raider_II" && echo "a player's program" || { echo "FAILED: not a player's program"; exit 1; }
hd_on() {   # the upscaler this computer has (a player's Play downloads it) and the switch, as the launcher writes it
  A="$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424"; C="$R/build-release/mods/cache/tr2-hd/realesrgan-ncnn-vulkan-20220424"
  [ -d "$A" ] && mkdir -p "$C" && cp -R "$A/." "$C/"
  printf 'format_version = 2\n\n[[package]]\nid = "tr2.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "tr2.hd-textures"\nid = "hd-textures"\nenabled = true\n' > "$R/build-release/mods/state.toml"
}
run() { n=$1; shift; "$@" > "$OUT/$n.txt" 2>&1; rc=$?; echo "$n: exit $rc"; [ $rc = 0 ] || { bad=1; grep -E "FAIL|Traceback|rror" "$OUT/$n.txt" | head -8; }
  rm -rf "$OUT/$n-pictures"; cp -R "$W/logs/walk" "$OUT/$n-pictures" 2>/dev/null || cp -R "$W/logs/shots" "$OUT/$n-pictures"; return $rc; }
if [ "$MODE" = update ]; then           # the public kit with a save, settings and HD; the new kit over it (rules C53, C78)
  ROUTE_SAVE="1500 CROSS 600 START 600 START 600 1200 LEFT 200 CROSS 200 RIGHT 200 CROSS 600 START 900 900 sound UP:120 200 SELECT 200 DOWN 200 CROSS 200 RIGHT 200 CROSS 300 CROSS 300 UP 100 CROSS 300 600 sound"
  ROUTE_LOAD="1500 CROSS 600 START 600 START 600 1200 LEFT 200 CROSS 200 CROSS 300 CROSS 300 CROSS 900 900 sound UP:120 200 600 sound"
  hd_count() { run "$1" env PLAYER_VIDEO=1 LNG_SCRIPT="wait:60;view:mods;wait:120;play" "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/hd_check.py"
    echo "$1: $(grep -h '^applied_draws' "$OUT/$1.txt") | pack: $(head -1 "$R/build-release/mods/texture-packs/SLUS-00437-dualpass/status.txt")"; }
  run save env PLAYER_VIDEO=1 "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/walk.py" "$ROUTE_SAVE"
  LC_ALL=C grep -aq 'BASLUS-00437TOMB2' "$W/saves-test/card1.mcd" || { echo "FAILED: the old program made no save"; bad=1; }
  hd_on; hd_count hd-before
  mkdir -p "$R/build-release/saves"; cp "$W/saves-test/card1.mcd" "$R/build-release/saves/card1.mcd"
  [ -f "$R/build-release/settings.toml" ] || printf '[audio]\nvolume = 70\n' > "$R/build-release/settings.toml"
  mine() { ( cd "$R/build-release" && shasum saves/card1.mcd settings.toml mods/state.toml ); }; mine > "$OUT/mine.before"
  unzip -qo "$NEW" -d "$T/kit" || exit 1
  root() {                                                   # the program the player opens, for 20 s
    ( cd "$R" && exec env LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1 SDL_AUDIO_DRIVER=dummy ./Tomb_Raider_II ) > "$OUT/$1.txt" 2>&1 & G=$!
    sleep 20; kill $G 2>/dev/null; wait $G 2>/dev/null; pkill -f "$R/" 2>/dev/null; grep -h "codegen_setup:" "$OUT/$1.txt" || echo "(no update message)"; }
  root over; grep -q "codegen_setup: This folder holds version" "$OUT/over.txt" || { echo "FAILED: the old game would start without a word"; bad=1; }
  setup
  [ "$(cat "$R/build-release/psx_game_version.txt")" = "$(cat "$P/VERSION")" ] || { echo "FAILED: the program is not $(cat "$P/VERSION")"; bad=1; }
  mine > "$OUT/mine.after"; cmp -s "$OUT/mine.before" "$OUT/mine.after" && echo "card, settings and mod switch unchanged" || { echo "FAILED: the update changed the player's files"; diff "$OUT/mine.before" "$OUT/mine.after"; bad=1; }
  root after; grep -q "codegen_setup:" "$OUT/after.txt" && { echo "FAILED: the update is asked again"; bad=1; }
  cp "$R/build-release/saves/card1.mcd" "$W/saves-test/card1.mcd"
  run load env PLAYER_VIDEO=1 "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/walk.py" "$ROUTE_LOAD"
  hd_count hd-after
elif [ "$MODE" = play ]; then
  run save env PLAYER_VIDEO=1 "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/walk.py" "1500 CROSS 600 START 600 START 600 1200 LEFT 200 CROSS 200 RIGHT 200 CROSS 600 START 900 900 sound UP:120 200 SELECT 200 DOWN 200 CROSS 200 RIGHT 200 CROSS 300 CROSS 300 UP 100 CROSS 300 600 sound"
  grep -h "^cd stat" "$OUT/save.txt"
  LC_ALL=C grep -aq 'BASLUS-00437TOMB2' "$W/saves-test/card1.mcd" && echo "the save is on the card" || { echo "FAILED: no save on the card"; bad=1; }
  run load env PLAYER_VIDEO=1 "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/walk.py" "1500 CROSS 600 START 600 START 600 1200 LEFT 200 CROSS 200 CROSS 300 CROSS 300 CROSS 900 900 sound UP:120 200 1800 sound"
  grep -h "^cd stat" "$OUT/load.txt"
  hd_on                                        # HD, as a player turns it on: the switch, then the launcher's own Play makes the pack
  s=$(date +%s); run hd env PLAYER_VIDEO=1 LNG_SCRIPT="wait:60;view:mods;wait:120;shot:$OUT/mods.png;play" "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/hd_check.py"
  grep -q "\[dbg\] script" "$W/logs/game.log" || { echo "FAILED: the launcher was not shown"; bad=1; }
  cat "$R/build-release/mods/texture-packs/SLUS-00437-dualpass/status.txt" || { echo "FAILED: no HD pack"; bad=1; }
  grep -h "^applied_draws" "$OUT/hd.txt"; echo "HD step: $(($(date +%s) - s)) s"; cp -R "$W/logs/stills" "$OUT/hd-stills" 2>/dev/null
else
  hd_on
  ( cd "$R" && python3 tools/assets/tr2_hdpack.py "$CUE" --out build-release/mods/texture-packs/SLUS-00437-dualpass --ai "$C" ) > "$OUT/hdpack.txt" 2>&1 || { tail -20 "$OUT/hdpack.txt"; exit 1; }
  run soak env PLAYER_VIDEO=1 SOUND=real "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/soak.py" "${SOAK_MIN:-20}"
  grep -E "^minute|^played|^HD|minutes,|loaded|audio at|SOAK|FAIL" "$OUT/soak.txt" | cut -c1-220
fi
exit $bad
