# Tomb Raider II (USA (NTSC)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 61 tracks, 60 of them CD audio.
- Track 1: 297,151,680 bytes, MD5 93a2c07c3e0595721dffd514487ceccf, SHA-1 5ac3b935ba2cf4f225a328540c4bdfc38d9cb087, CRC-32 b657959a.
- Serial SLUS-00437, volume TOMB_RAIDER_2. Program SLUS_004.37: load 0x80010000, entry 0x80013D6C, size 0x5800.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x80015800, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4477. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh tombraider2-gen tools/run/generate.sh
tools/heavy_lock.sh tombraider2-build tools/run/build.sh
tools/heavy_lock.sh tombraider2-first tools/run/run.sh build-release tools/run/first_run.py
```
