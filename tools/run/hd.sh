#!/bin/bash
# hd.sh: make the HD pack (both passes) in the build folder, switch the mod on, play the two routes of hd_scenes*.py and count the draws
# replaced (rule C29). logs/hd-names.txt: the pack's names; logs/hd-dumps.txt: the names the game asked for. No picture leaves the build folder.
source "$(dirname "$0")/env.sh"
P=build-release/mods/texture-packs/SLUS-00437-dualpass
A="$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424"; [ -d "$A" ] || A="$HOME/.cache/tr2-hd"
rm -rf "$P"                                                  # a count starts from a pack made from nothing
"$PY" tools/assets/tr2_hdpack.py ISO/*\(USA\)*.cue --out "$P" --ai "$A" > logs/hdpack.txt 2>&1 || { tail -20 logs/hdpack.txt; exit 1; }
tail -6 logs/hdpack.txt; du -sh "$P"; ls "$P/replacements" | wc -l; ls "$P/replacements" | grep -cE 'C16'
[ -d "$P/screens-work" ] && { echo 'the screens folder was left behind'; exit 1; }
printf 'DumpC16Textures: true\n' >> "$P/config.yaml"          # for the dumps of this run: a 16 bit picture drawn as a texture is named too
rm -rf "$P/dumps" logs/hd-scenes.json logs/stills
printf 'format_version = 2\n\n[[package]]\nid = "tr2.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "tr2.hd-textures"\nid = "hd-textures"\nenabled = true\n' > build-release/mods/state.toml
rc=0
for s in hd_scenes.py hd_scenes2.py; do IR=4x tools/run/run.sh build-release tools/run/$s || rc=1; cp logs/game.log "logs/game-${s%.py}.log"; done
rm -f build-release/mods/state.toml
ls "$P/dumps" 2>/dev/null > logs/hd-dumps.txt; rm -rf logs/hd-dumped; cp -R "$P/dumps" logs/hd-dumped 2>/dev/null; ls "$P/replacements" > logs/hd-names.txt
rm -rf logs/hd-shots; mv logs/stills logs/hd-shots; cp logs/hd-scenes.json logs/hd-scenes-on.json
# the same two routes with the mod off, for the old pictures beside the new ones
for s in hd_scenes.py hd_scenes2.py; do IR=4x tools/run/run.sh build-release tools/run/$s > /dev/null || rc=1; done
rm -rf logs/hd-shots-off; mv logs/stills logs/hd-shots-off; mv logs/hd-scenes-on.json logs/hd-scenes.json
exit $rc
