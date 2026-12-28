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

## First run (2026-12-28, BB8, loader compiled ahead only)

- `first_run.py`, 185 s, exit 0: 60.1 VBlanks a second, 39 pictures (21 different), `dispatch_stats` miss_total 0.
- Seen in the pictures: the Eidos films, the title screen, the start of the intro film, the copyright screen, the main menu with
  `Lara's Home` selected. No level was entered. Sound was not measured.
- `dirty_ram_stats`: 2,366,292,428 instructions run by the interpreter: the game itself was not compiled (no KUSEG shard built at run time).

## Compiled ahead: `TOMB2.EXE` (queued, not proven yet)

- `[game] exe = disc/TOMB2.EXE` (0x00010000), extracted by `prepare_disc.extra_files`; the disc still boots the loader, and the engine's
  text guard compares the bytes in RAM, so the loader and `MAIN.EXE` run interpreted. `seeds/ghidra_funcs.txt`: the JAL targets of `TOMB2.EXE`.
- To watch: the engine latches "game started" at the game's entry, so `MAIN.EXE` runs under the boot speed-up: are its pictures still right?
- French disc (same shape): `exe = disc/SLES_007.19`, its own seeds.

## Engine

- `psxrecomp` carries one commit over the pin, from the Tomb Raider 1 project: GetlocP names the track and index under the head when the
  drive is stopped. Without it Tomb Raider waits on a black screen after Start Game and its CD music never starts (proven on Tomb Raider 1).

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
