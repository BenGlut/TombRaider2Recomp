# Tomb Raider II Recompiled

Tomb Raider II for the PlayStation (USA (NTSC), disc SLUS-00437), translated to native code for macOS, Windows and Linux with
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp).

**Early work: there is nothing to download yet.** On macOS, built from source and played by script: title screen, New Game, the first level
(The Great Wall), the inventory, the CD music, a save on the memory card and its load after a restart. Not tried: the other levels, a whole
level, speed, Windows, Linux, the French disc. [NOTES.md](NOTES.md) has the figures.

You need your own copy of the game. No code, picture or sound from the disc is stored here: the game is built on your computer from your
own disc image, a `.cue` file with **all** its 61 `.bin` files (the music is on 60 of them).

## Build from source (tried on macOS only)

```bash
git clone --recursive <this repository>
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Tomb_Raider_II
```

It needs a C and C++ compiler, CMake, Ninja and Python 3.11 or newer.

Unofficial fan project. Tomb Raider II belongs to its owners. Licence: [LICENSE](LICENSE).
