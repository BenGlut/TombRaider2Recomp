#!/bin/bash
# build.sh [measure]: the program, in build-release/. Heavy: start it with tools/heavy_lock.sh tombraider2-build tools/run/build.sh
# measure: a second, slower program in build-measure/, whose debug server counts calls (tools/run/measure.py needs it).
set -eo pipefail
source "$(dirname "$0")/env.sh"
DIR=build-release; EXTRA=("--cmake-extra=-DPython3_EXECUTABLE=$PY"); [ "$1" = measure ] && { DIR=build-measure; EXTRA+=(--cmake-extra=-DPSX_DEBUG_TOOLS=ON); }
# boot_exe, CMakeLists.txt and codegen_setup.c name the generated code: all must name [game] exe.
bash psxrecomp/tools/ci/check_boot_exe.sh . >&2
EXE="$(sed -nE 's/^exe = "(.*)"/\1/p' game.toml)"; EXE="${EXE##*/}"
grep -qx "boot_exe = \"$EXE\"" game.toml || { echo "[prepare_disc] boot_exe is not $EXE" >&2; exit 1; }
T=$(date +%s)
"$PY" psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir $DIR --exe-basename Tomb_Raider_II --no-pgo --no-toolchain-download "${EXTRA[@]}" 2>&1 | tee logs/$DIR.log | tail -40
[ "$(stat -f %m $DIR/Tomb_Raider_II)" -ge "$T" ] || { echo "$DIR/Tomb_Raider_II is not new" >&2; exit 1; }
echo "BUILD done"
