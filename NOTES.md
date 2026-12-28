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

## Compiled ahead: `TOMB2.EXE` (2026-12-28, SKYNET): a level is reached

- `[game] exe = disc/TOMB2.EXE` (0x00010000) and `[prepare_disc] boot_exe = "TOMB2.EXE"`: the engine names the generated files
  after `boot_exe`, so it, `CMakeLists.txt` and `codegen_setup.c` must all name the program compiled ahead (`build.sh` checks it).
  `known_boot_sha256` is now the hash of `TOMB2.EXE`, the game itself rather than the loader.
- The disc still boots the loader; the engine's text guard compares the bytes in RAM, so the loader and `MAIN.EXE` run interpreted.
  `seeds/ghidra_funcs.txt`: the JAL targets of `TOMB2.EXE` (2019 functions).
- `first_run.py`, exit 0: 42 pictures (37 different), `dispatch_stats` miss_total 0, segment_miss_total 148 (19 addresses, not
  looked at). 81.8 VBlanks a second in a hidden window: not a published speed.
- Seen in the pictures: Eidos logo, `MAIN.EXE`'s title screen, the intro film, copyright screen, main menu, Lara's Home loading
  screen, then Lara standing in the level (the later presses of START only toggle `Paused`). Drawing not compared with a console.
- `guest instructions`: native 2,609,871,044, interpreted 1,954,764,868 (42.8 %). `TOMB2.EXE`'s entry is reached at VBlank 8075;
  until then `MAIN.EXE`'s title screen waits for a press and runs from RAM. In a level nothing more is interpreted (below).
- French disc (same shape): `exe = disc/SLES_007.19`, its own seeds.

## New game, save and load (2026-12-28, SKYNET, hidden window)

`tools/run/walk.py` routes; sound goes to a dummy driver, so it is counted, not heard.

- The way: `MAIN.EXE`'s title takes CROSS, not START; START skips the films; the main menu opens on Lara's Home; the passport
  is one LEFT; it opens on Load Game, RIGHT is New Game. In a level SELECT opens the inventory, DOWN the options ring; the
  passport there has Save Game one RIGHT. "Are you sure?" starts on No.
- New Game: intro film, The Great Wall, Lara walks, the inventory opens. The save is written: the card holds `BASLUS-00437TOMB2`.
- After a cold start, Load Game lists The Great Wall, Current Position; it brings Lara back into the level.
- In the loaded level, between two readings 2800 VBlanks apart: interpreted instructions 424,564,754 and 424,564,754 (no more),
  `miss_total` 0, CD state 0x82 (playing), 1,358,102 more audible CD samples, 0 underruns.

The load route:

```bash
tools/run/run.sh build-release tools/run/walk.py "1500 CROSS 600 START 600 START 600 1200 LEFT 200 CROSS 200 CROSS 300 CROSS 300 CROSS 900 900 sound UP:120 200 1800 sound"
```

## Engine

- The builds use one commit over the pin, from the Tomb Raider 1 project: GetlocP names the track and index under the head when the
  drive is stopped. Without it Tomb Raider I waits on a black screen after Start Game and its CD music never starts. Its effect on
  Tomb Raider II is not measured. The commit is in the local submodule only (branch `tomb-raider-ii-20261228`); the committed
  submodule still names the pin.

## Saves, music, films (read on the disc)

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

## Engine 042dc5e4 (2026-12-28, SKYNET, hidden window)

Rebuilt (generate + build, exit 0), then the load route from the same test card: the save loads into The Great Wall and Lara walks. In the level,
between two readings 2140 VBlanks apart: interpreted instructions unchanged (410,428,366), miss_total 0, cd_in audible 4,052,682 -> 5,421,128,
underruns 0. New Game and saving were not played again on this engine.

## Level textures (read on the disc, `tools/assets/tr2_textures.py`)

A level file `DATA/*.PSX` (25 of them): u32 count of sound offsets, the offsets, u32 size, the samples; further on a u32 page count, the pages
(256 x 256, 4 bits, 32,768 bytes each), a u16 palette count, the palettes of 16 colours, then the tables of 16-byte face and sprite records, the
same records as in the first game. One place matches in each of the 25 files. The loading and title pictures (`PIX/`, `PIXUS/`) are not level
files: they are not read yet.
