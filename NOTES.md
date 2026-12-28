# Tomb Raider II (USA (NTSC)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 61 tracks, 60 of them CD audio.
- Track 1: 297,151,680 bytes, MD5 93a2c07c3e0595721dffd514487ceccf, SHA-1 5ac3b935ba2cf4f225a328540c4bdfc38d9cb087, CRC-32 b657959a.
- Serial SLUS-00437, volume TOMB_RAIDER_2. Program SLUS_004.37: load 0x80010000, entry 0x80013D6C, size 0x5800.

## Code

Read on the American disc (`tools/study/ls_disc.py`, `scan_code.py`, `mipsdis.py`); nothing seen running yet.

- Four files hold code, no other data file does (72 read): the level files `DATA/*.PSX` carry none.
- `SLUS_004.37` (= `PSX.EXE`): boot loader, 0x80010000, size 0x5800. It starts `MAIN.EXE` with BIOS `Exec`.
- `MAIN.EXE`: 0x80018000, size 0x37000. It starts `cdrom:\TOMB2.EXE` with BIOS `LoadExec`.
- `TOMB2.EXE`, the game: size 0x7A000 at 0x00010000, entry 0x00074FD0. It runs without the KSEG0 bit (crt0 and `jal` targets).
- French disc (SLES-00719): one program, `SLES_007.19`, 0x00010000, size 0x7A800, entry 0x0007519C: the game itself.
- `overlay_region_floor = "0x10000"` in `game.toml`, because `TOMB2.EXE` loads inside the loader's text.

What follows from it, to be tried:

- As the project is made, only the loader is compiled ahead. `TOMB2.EXE` is left to the engine's overlay compiler at run time (KUSEG
  shards, psxrecomp `docs/SEGMENT_AWARE_CODE.md` PR E). The ahead-of-time profile only makes KSEG0 shards (`docs/AOT_SHARDING.md`), so
  `aot/overlays.json` can cover `MAIN.EXE` but not the game.
- To try: `TOMB2.EXE` as the statically compiled program (`[game] exe`, load 0x00010000) while the disc still boots the loader. The
  French disc compiles its game statically by nature.

## Saves, music, films (read on the disc; not seen running)

- Memory card through the BIOS files (`bu00:`, `_bu_init`). The save's file name is not in the program or the script as plain text.
- Music: 60 audio tracks (2 to 61), no XA music file on the disc.
- `DATA/TOMBPSX.DAT`: the game's script (text XOR 0xA6): level list, films, menu words.
- Films: `FMV/*.FMV` (named by the script) and `MOVIES/*.STR`.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4477. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh tombraider2-gen tools/run/generate.sh
tools/heavy_lock.sh tombraider2-build tools/run/build.sh
tools/heavy_lock.sh tombraider2-first tools/run/run.sh build-release tools/run/first_run.py
```
