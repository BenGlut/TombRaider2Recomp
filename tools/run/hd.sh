#!/bin/bash
# hd.sh "<walk.py steps>": make the HD pack (both passes) in the build folder once, switch the mod on, walk the steps.
# Draws replaced: the difference of applied_draws and draw_queries between two "hd" steps (rule C29).
source "$(dirname "$0")/env.sh"
P=build-release/mods/texture-packs/SLUS-00437-dualpass
A="$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424"; [ -d "$A" ] || A="$HOME/.cache/tr2-hd"
"$PY" tools/assets/tr2_hdpack.py ISO/*\(USA\)*.cue --out "$P" --ai "$A" > logs/hdpack.txt 2>&1 || { tail -20 logs/hdpack.txt; exit 1; }
tail -6 logs/hdpack.txt; du -sh "$P"; ls "$P/replacements" | wc -l
printf 'format_version = 2\n\n[[package]]\nid = "tr2.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "tr2.hd-textures"\nid = "hd-textures"\nenabled = true\n' > build-release/mods/state.toml
tools/run/run.sh build-release tools/run/walk.py "$1"; rc=$?
rm -f build-release/mods/state.toml
rm -rf logs/hd-shots; cp -R logs/walk logs/hd-shots; cp logs/game.log logs/game-hd.log
exit $rc
