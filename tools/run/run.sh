#!/bin/bash
# run.sh <build folder> <script.py> [arguments]: start the game hidden and silent on port 4477 with its own memory cards, run the script, stop the game.
# A game run is heavy: tools/heavy_lock.sh tombraider2-first tools/run/run.sh build-release tools/run/first_run.py
# Started over SSH the game may get no window: it is then started again with --headless. The pictures come from the game's video memory, and it runs
# as fast as it can: no speed measured there counts. GAME_WINDOW=--headless asks for that at once.
# LNG_SCRIPT set: the launcher is shown (hidden window) and runs it; its Play makes what a mod needs first (the HD pack), so the wait is long.
# PSX_VSYNC=0: with the screen of the computer asleep, a picture that waits for the screen never comes and the game stops after a few frames.
# PSX_X_INPUT_INJECT_FULL=1: the script may plug the pads in; without it a computer with no pad gives the game none.
source "$(dirname "$0")/env.sh"; DIR="$1"; SCRIPT="$2"; shift 2; rm -rf logs/shots logs/walk; mkdir -p logs/shots saves-test
# PLAYER_VIDEO=1: a new player's video settings, for the measures of a kit. SOUND=real: the computer's sound device with the volume at 0.
export PSX_VSYNC=0 PSX_X_INPUT_INJECT_FULL=1 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy PSX_DEBUG_SERVER=1
if [ -z "${PLAYER_VIDEO:-}" ]; then          # IR=4x: draw at four times the console's resolution (film, pictures)
  export PSX_INTERNAL_RESOLUTION="${IR:-native}" PSX_AA_MODE=off
  [ -n "${IR:-}" ] || export PSX_SUPERSAMPLE=1.0
fi
export TR2_PORT="${TR2_PORT:-4477}"
listening() { lsof -nP -iTCP:$TR2_PORT -sTCP:LISTEN >/dev/null 2>&1; }
listening && { echo "port $TR2_PORT is in use"; exit 1; }
S="$DIR/settings.toml"; MUTED=""
if [ "${SOUND:-}" = real ]; then
  unset SDL_AUDIO_DRIVER SDL_AUDIODRIVER; rm -f logs/settings.before; [ -f "$S" ] && cp "$S" logs/settings.before; printf '[audio]\nvolume = 0\n' > "$S"; MUTED=1
fi
restore() { [ -n "$MUTED" ] || return 0; if [ -f logs/settings.before ]; then mv logs/settings.before "$S"; else rm -f "$S"; fi; }
CUE="$(ls ISO/*.cue | head -1)"; G=""; trap '[ -n "$G" ] && { kill $G 2>/dev/null; wait $G 2>/dev/null; }; restore' EXIT
start() {                                   # 0 = the game runs and its debug server listens
  echo "window: $1"
  local how="--no-launcher $1" tries=120
  [ -n "${LNG_SCRIPT:-}" ] && { how=""; tries=1800; export LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1 LNG_FORCE_USABLE_BOUNDS=1920x1080; }
  ( cd "$DIR" && exec ./Tomb_Raider_II $how --game game.toml --disc "$W/$CUE" --memcard-dir "$W/saves-test" --debug-port $TR2_PORT ) > logs/game.log 2>&1 &
  G=$!
  for _ in $(seq $tries); do listening && return 0; kill -0 $G 2>/dev/null || return 1; sleep 0.5; done
  return 1
}
MODE="${GAME_WINDOW:---hidden-window}"
if ! start "$MODE"; then
  echo "the game did not start:"; tail -5 logs/game.log; cp logs/game.log logs/game-first-try.log
  [ "$MODE" = --headless ] && exit 1
  kill $G 2>/dev/null; wait $G 2>/dev/null; start --headless || { tail -20 logs/game.log; exit 1; }
fi
"$PY" "$SCRIPT" "$@"; RC=$?
tail -20 logs/game.log; exit $RC
