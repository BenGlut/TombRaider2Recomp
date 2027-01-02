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

## 0.3.0: the half size textures (2027-01-02)

`tools/run/hd_miss.py` (measure build) lists the textured primitives of a few frames that find no picture. In 0.2.0 most of them were 32 x 32
boxes in the lower right quarter of a page: far away the game draws a face with the half size copy of its texture at (128 + u/2, 128 + v/2) of
the same page and palette, which no record of the level names. `tr2_textures.far()` adds them: 49,934 -> 83,453 names (pack version 6).

Counted with `tools/run/hd.sh` on a Mac mini M4 (engine 1acccd5c), applied / textured draws: Lara's Home standing 99 % (0.2.0: 60 %), walking 99 %
(68 %), loading 98 % (62 %), The Great Wall standing 99 % (86 %), running and firing 100 % (84 %). The pack took 225 s, 1.9 GB.

## 0.3.0, the kit trials (2027-01-02, run 53291334339, commit 62bf943; the release kits of 336cfeb differ by two comments)

- macOS update over the public 0.2.0 (`kit_trial.sh update`, JARVIS): card, settings and mod switch unchanged, the old save loads, the pack is made
  again (49,934 -> 83,453 pictures); at the start of the Great Wall 1,038,450 / 1,097,336 draws before, 1,085,597 / 1,096,613 after.
- Speed and sound, one minute (run 53284188258): 59.98 VBlanks a second, 0 gaps, 60 s of sound in 60 s, miss_total 0.
- Windows (R2D2): built (generate 65 s, build 75 s), title, Lara's Home, a run. Speed and sound not measured.
- Linux (Docker, x86-64, run 53284188258): built from the kit. `linux_kit.sh` says "the code is not compiled": this disc's start screen waits
  for a button, and macOS compiles nothing there either. A run that presses the buttons: 35,511 VBlanks, 2 code files in `cache/`, 93.4 % of the
  guest instructions native, none interpreted after the title menu was reached. It stayed on the title menu: no level was played on Linux.

## HD textures: 0.2.0

Branch `work-0.2.0`. `tools/assets/tr2_hdpack.py` reads the level textures, the screen pictures (PIX, PIXUS) and the start menu's pictures
(MENU.FF); `tools/run/hd.sh` builds the pack and counts it (figures and what is left out: `docs/hd-coverage.json`).

The engine is branch `tombraider2-20261229` of BenGlut/psxrecomp (`framework_pins.txt`): without its commit cca5b80d ("a see-through primitive
takes the game's texel bit when its picture is named without ST") Lara's shadow is solid black with the pack on. Shadow against the floor in Lara's
Home (2026-12-29, JARVIS): 0.45 with and without the pack, 0.02 before. It also has fa0eea8d (a texture page past the right edge of VRAM).

With the pack on (2026-12-29, JARVIS, the 0.2.0 kit of run 52494601970, `tools/run/kit_trial.sh soak`, a new player's video settings, the
computer's sound device at volume 0): `soak.py` read Lara's life and place every half minute: played 20.0 of 20.0 minutes, 0 deaths, sound heard
751 s; its pictures show her in the level. 59.99 to 60.01 VBlanks a second, 0 sound gaps, the device took 1201 s of sound in 1201 s, `miss_total` 0,
27,159,477 of 29,262,433 draws with an HD picture, `ps` rss at most 1,047 MB. A short run first proved that the saved state loads. An earlier run of
the same length had a memory footprint of at most 1,289 MB (`footprint`). On the way to the second level (`route_end.py`) the footprint was at
most 1,110 MB and Venice was seen in HD; the drive-position check missed `VENICE.PSX` as on 0.1.0. A dummy sound device took only 0.966 of the
sound: judge the sound on a real device.

Dithering (rule C92, 2026-12-29, the same two places at 4x, HD on, the three modes): "on" shows the console's 4x4 pattern as dots 4 pixels wide over
the textures and Lara, "fine" a smaller grain that darkens the dark places of The Great Wall, "off" neither: `game.toml` sets `"off"`.

## 0.2.0, the film take (2026-12-29, JARVIS)

`tools/run/take.sh` (debug tools program of the 0.2.0 sources): in Lara's Home, 450 pictures twice by the same inputs from one save state, HD on with
dithering off, then original pictures with dithering on; `hero/take-0.2.0/` on JARVIS, 1280 x 720. The HD pass plays straight on from the save: a
state load drops the HD pictures until the next level load. The renderer's pictures are 1456 x 960 (a television shows them 4:3): the 16:9 cut
scales them to 1280 wide. `sound.wav`: The Great Wall's music of trigger 57 (Lara put there by a memory write).

## 0.2.0, the macOS kit (2026-12-29, JARVIS)

Kit run 52494601970 (commit e10fc36, SHA-256 eac89ac2...). `tools/run/kit_trial.sh update`: the 0.1.0 kit set up in 90 s, the 0.2.0 zip unzipped over
it: the program asks to "Generate & rebuild to update to 0.2.0", the rebuild takes 38 s, the new engine is in the program and it is not asked again.
`kit_trial.sh play`: set up in 57 s (255 MB), New Game, the save written and loaded after a new start; HD ticked and the pack made by the launcher's
Play (49,934 HD pictures), 1,038,420 of 1,097,195 draws of the start of The Great Wall take an HD picture; the HD step took 317 s with the game run.

## 0.1.0, the macOS kit as a new player gets it (2026-12-28, JARVIS)

Kit of commit 55d9619 (`shared/mac_kit.sh`, 56 MB, SHA-256 5e6002e0..., audit OK). `tools/run/kit_trial.sh play`: unzipped into an empty folder, set up
from the disc in 95 s (259 MB built), New Game, The Great Wall, the save written (`BASLUS-00437TOMB2` on the card), a new start, the save loaded
and Lara walks. 0 sound gaps, `miss_total` 0 (sound counted on a dummy device).

`tools/run/kit_trial.sh soak` (BB8, the same kit, a new player's video settings, the computer's sound device at volume 0): 30.0 minutes without a
stop, 59.81 to 59.82 VBlanks a second in every minute, 0 sound gaps, the device took 1800 s of sound in 1800 s, `miss_total` 0, at most 187 MB. Lara
walks and turns near the start of The Great Wall. Real play (rule C98, its pictures looked at again 2026-12-29): she is alive in the level in every
picture up to minute 28, and an animal killed her then: 28 of the 30 minutes, about 1,090 s of sound heard. That script read neither her life nor her
place (`soak.py` now does). An earlier run with wider walks (JARVIS) was on the Game Over screen from about minute 15. About 2 million instructions were interpreted in the 30 minutes.

## End of The Great Wall, Venice, music (2026-12-28, JARVIS, measure build)

`tools/run/route_end.py`: New Game, then Lara is moved to the finish square (room 65, read from `DATA/WALL.PSX` by `tools/run/level.py`) by a memory
write: a shortcut of the test, not the player's walk (her item found at 0x8019cf64, room number 28 bytes before her position). The statistics of
The Great Wall, the save screen, the loading and Venice follow (pictures looked at; `VENICE.PSX` was not caught by the drive-position check, which
reported a failure for that alone). The console's level-skip moves did not take in the tries made by script.

`tools/run/music.py`: at the main menu the CD plays audio track 60; 10 s of the CD input equal the disc's samples times 1.5625 (the CD volume the game
sets, loud peaks stopping at full scale) for 99.47 % of them; the rest are the last 50 ms.

The game's own control screen (Control Method 1): L2 flare, R2 step, L1 look, R1 walk, Triangle weapon, Square jump, Circle roll, Cross action.

